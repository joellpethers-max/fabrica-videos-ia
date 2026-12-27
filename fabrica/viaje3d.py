#!/usr/bin/env python3
"""El viaje de un glóbulo rojo, fotorrealista y hecho solo con código (Blender: pip install bpy numpy scipy scikit-image).

Uso: python viaje3d.py CARPETA --cuadros 0:1440:1 [--ancho 1080 --alto 1920 --muestras 32]
Escribe CARPETA/viaje_0000.png... Cada fotograma se calcula solo, así que se puede repartir entre muchas máquinas.
Recorrido real: pantorrilla -> vena con válvulas -> corazón derecho -> pulmón -> corazón izquierdo -> aorta -> músculo.
Simplificado a propósito: hay muchos menos glóbulos que en la sangre real (taparían todo) y no están a escala con los vasos.
"""
import argparse
import math
import os
import sys
import time
from functools import lru_cache
from pathlib import Path

import bpy
import numpy as np
from scipy.ndimage import gaussian_filter1d
from mathutils import Matrix, Vector

sys.path.insert(0, str(Path(__file__).resolve().parent))
import formas3d as F  # noqa: E402
from formas3d import Camino, cable, esfera, globulo, hojas, ruido, tubo  # noqa: E402

FPS, P, PULSOS = 30, .75, 64            # 80 latidos por minuto, 64 pulsos = 48 s
TOTAL = int(PULSOS * P * FPS)
OSCURA, VIVA = np.array((.115, .003, .011)), np.array((.62, .018, .012))   # sangre con poco y con mucho oxígeno


def sua(t, a, d):
    x = np.clip((t - a) / d, 0, 1)
    return x * x * (3 - 2 * x)


def mez(a, b, k):
    return np.asarray(a) * (1 - k) + np.asarray(b) * k


def tramo(b, *q):
    """Interpola sin tirones entre (pulso, valor)."""
    from scipy.interpolate import PchipInterpolator
    x, y = zip(*q)
    return PchipInterpolator(x, np.array(y, float))(np.clip(b, x[0], x[-1]))


# ---------- Materiales ----------
class Nodos:
    def __init__(self, nombre):
        self.m = bpy.data.materials.new(nombre)
        self.m.use_nodes = True
        self.n, self.l = self.m.node_tree.nodes, self.m.node_tree.links
        self.b, self.sal = self.n["Principled BSDF"], self.n["Material Output"]

    def __call__(self, tipo, sal=0, **k):
        x = self.n.new("ShaderNode" + tipo)
        for q, v in k.items():
            if q.startswith("_"):
                setattr(x, q[1:], v)
        for q, v in k.items():
            if not q.startswith("_"):
                e = x.inputs[int(q[1:]) if q[0] == "i" and q[1:].isdigit() else q.replace("_", " ")]
                self.une(v, e)
        return x.outputs[sal]

    def une(self, v, e):
        if isinstance(v, bpy.types.NodeSocket):
            self.l.new(v, e)
        else:
            e.default_value = (*v, 1) if hasattr(v, "__len__") and len(v) == 3 and e.type == "RGBA" else v

    def mate(self, op, a, b=0., c=0.):
        return self("Math", _operation=op, i0=a, i1=b, i2=c)

    def rampa(self, v, a, b, c=0., d=1.):
        return self("MapRange", _interpolation_type="SMOOTHSTEP", Value=v, From_Min=a, From_Max=b, To_Min=c, To_Max=d)

    def mix(self, k, a, b):
        x = self.n.new("ShaderNodeMix")
        x.data_type = "RGBA"
        for v, e in ((k, x.inputs[0]), (a, x.inputs[6]), (b, x.inputs[7])):
            self.une(v, e)
        return x.outputs[2]

    def ruido(self, v, escala, detalle=4., asp=.55, dist=0.):
        return self("TexNoise", Vector=v, Scale=escala, Detail=detalle, Roughness=asp, Distortion=dist)

    def fin(self, sh, niebla, dens):
        """La sangre y el plasma no son transparentes del todo: lo lejano se pierde en la bruma."""
        if dens:
            z = self("CameraData", 1)
            f = self.mate("SUBTRACT", 1., self.mate("EXPONENT", self.mate("MULTIPLY", z, -dens)))
            sh = self("MixShader", i0=f, i1=sh, i2=self("Emission", Color=niebla, Strength=1.))
        self.l.new(sh, self.sal.inputs[0])
        return self.m


def tejido(nombre, base, hondo, niebla=(.02, .002, .003), dens=.08, vasos=0., vaso=(.12, .003, .008), tipo="", escala=1., relieve=.5, sss=.35, radio=.25,
           fino=0., color=False, rug=.34, mojado=1., brillo=0.):
    """Mucosa viva: color irregular, vasitos, relieve fino, luz que se mete en la carne y película de líquido encima."""
    q = Nodos(nombre)
    u = q("Attribute", 1, _attribute_name="u")
    if escala != 1:
        u = q("VectorMath", _operation="SCALE", Vector=u, Scale=escala)
    g = q.ruido(u, 1.6, 2., .6)
    f = q.ruido(u, 9., 2., .62)
    col = q.mix(q.rampa(g, .32, .68), hondo, base)
    col = q.mix(q.mate("MULTIPLY", q.rampa(f, .45, .75), .35), col, tuple(min(1, c * 1.5 + .03) for c in base))
    h = q.mate("ADD", q.mate("MULTIPLY", g, .8), q.mate("MULTIPLY", f, .32))
    if tipo == "celdas":            # endotelio: mosaico de células alargadas con su núcleo
        w = q("VectorMath", _operation="MULTIPLY", i0=u, i1=(3.2, 3.2, 1.5))
        w = q("VectorMath", _operation="ADD", i0=w, i1=q("VectorMath", _operation="SCALE", Vector=q("TexNoise", 1, Vector=u, Scale=2.), Scale=.5))
        e = q("TexVoronoi", _feature="DISTANCE_TO_EDGE", Vector=w, Scale=1.)
        d = q("TexVoronoi", Vector=w, Scale=1.)
        borde, nuc = q.rampa(e, .0, .12), q.rampa(d, .34, .12)
        h = q.mate("ADD", h, q.mate("ADD", q.mate("MULTIPLY", borde, .7), q.mate("MULTIPLY", nuc, .9)))
        col = q.mix(q.mate("MULTIPLY", nuc, .5), q.mix(borde, tuple(c * .45 for c in hondo), col), tuple(c * .55 for c in hondo))
    if tipo == "musculo":           # estrías cruzadas y haces de fibras
        x = q("SeparateXYZ", 2, Vector=u)
        o = q.mate("SINE", q.mate("ADD", q.mate("MULTIPLY", x, 74.), q.mate("MULTIPLY", g, 9.)))
        fib = q.ruido(q("VectorMath", _operation="MULTIPLY", i0=u, i1=(9., 9., .5)), 1., 3.)
        h = q.mate("ADD", q.mate("MULTIPLY", h, .5), q.mate("ADD", q.mate("MULTIPLY", o, .035), q.mate("MULTIPLY", fib, .7)))
        col = q.mix(q.mate("MULTIPLY", q.rampa(o, -.2, .8), .30), col, tuple(min(1, c * 2.1 + .05) for c in base))
    if tipo == "elastica":          # arteria: pliegues finos a lo ancho
        fib = q.ruido(q("VectorMath", _operation="MULTIPLY", i0=u, i1=(.7, .7, 13.)), 1., 3.)
        h = q.mate("ADD", h, q.mate("MULTIPLY", fib, .9))
    if tipo == "red":               # red de capilares por encima del alvéolo
        e = q("TexVoronoi", _feature="DISTANCE_TO_EDGE", Vector=q("VectorMath", _operation="ADD", i0=u, i1=q("VectorMath", _operation="SCALE", Vector=q("TexNoise", 1, Vector=u, Scale=1.5), Scale=.55)), Scale=2.6)
        r = q.rampa(e, .085, .03)
        h = q.mate("ADD", q.mate("MULTIPLY", h, .35), q.mate("MULTIPLY", r, 1.6))
        col = q.mix(q.mate("MULTIPLY", r, .92), col, vaso)
    if vasos:                       # vasitos sinuosos de tres tamaños
        for e, an, k in ((.9, .013, .75), (3.4, .018, .6)):
            v = q.mate("ABSOLUTE", q.mate("SUBTRACT", q.ruido(u, e, 1., .4), .5))
            col = q.mix(q.mate("MULTIPLY", q.rampa(v, an, an * .3), vasos * k), col, vaso)
    if color:
        c = q("Attribute", 0, _attribute_name="c")
        x = q.n.new("ShaderNodeMix"); x.data_type, x.blend_type = "RGBA", "MULTIPLY"; x.inputs[0].default_value = 1.
        q.une(col, x.inputs[6]); q.une(c, x.inputs[7]); col = x.outputs[2]
    if fino:
        h = q.mate("ADD", h, q.mate("MULTIPLY", q.ruido(u, 42., 3.), fino))
    n = q("Bump", Strength=relieve, Distance=.06, Height=h)
    b = q.b.inputs
    q.une(col, b["Base Color"]); q.une(n, b["Normal"])
    b["Roughness"].default_value = rug
    b["Subsurface Weight"].default_value, b["Subsurface Scale"].default_value = sss, radio
    b["Subsurface Radius"].default_value = (1., .28, .18)
    b["Coat Weight"].default_value, b["Coat Roughness"].default_value, b["Coat IOR"].default_value = mojado, .20, 1.36
    q.une(n, b["Coat Normal"])
    if brillo:
        q.une(col, b["Emission Color"]); b["Emission Strength"].default_value = brillo
    q.b.subsurface_method = "BURLEY"
    return q.fin(q.b.outputs[0], niebla, dens)


def membrana(nombre, col, niebla=(.02, .002, .003), dens=.08, deja=.55, claro=0., vena=(.35, .03, .03), tipo=""):
    """Hoja fina que deja pasar la luz: válvulas, pared de capilar, alvéolo."""
    q = Nodos(nombre)
    u = q("Attribute", 1, _attribute_name="u")
    fib = q.ruido(q("VectorMath", _operation="MULTIPLY", i0=u, i1=(9., 1.6, 1.)), 1., 2., .6)
    g = q.ruido(u, 3., 2.)
    c = q.mix(q.mate("MULTIPLY", q.rampa(fib, .4, .7), .55), col, tuple(min(1, x * 1.35 + .05) for x in col))
    v = q.mate("ABSOLUTE", q.mate("SUBTRACT", q.ruido(u, 2.2, 2., .4, .8), .5))
    c = q.mix(q.mate("MULTIPLY", q.rampa(v, .014, .003), .12), c, vena)
    h = q.mate("ADD", fib, q.mate("MULTIPLY", g, .6))
    if tipo == "celdas":
        w = q("VectorMath", _operation="MULTIPLY", i0=u, i1=(2.2, 2.2, 1.1))
        w = q("VectorMath", _operation="ADD", i0=w, i1=q("VectorMath", _operation="SCALE", Vector=q("TexNoise", 1, Vector=u, Scale=2.), Scale=.5))
        e, d = q("TexVoronoi", _feature="DISTANCE_TO_EDGE", Vector=w, Scale=1.), q("TexVoronoi", Vector=w, Scale=1.)
        borde, nuc = q.rampa(e, .0, .07), q.rampa(d, .36, .10)
        h = q.mate("ADD", q.mate("MULTIPLY", g, .5), q.mate("ADD", q.mate("MULTIPLY", borde, .6), q.mate("MULTIPLY", nuc, 1.6)))
        c = q.mix(q.mate("MULTIPLY", nuc, .65), q.mix(borde, vena, col), tuple(x * .45 for x in vena))
    n = q("Bump", Strength=.20, Distance=.05, Height=h)
    q.une(c, q.b.inputs["Base Color"]); q.une(n, q.b.inputs["Normal"])
    q.b.inputs["Roughness"].default_value = .3
    q.b.inputs["Coat Weight"].default_value, q.b.inputs["Coat Roughness"].default_value = 1., .10
    s = q("MixShader", i0=deja, i1=q.b.outputs[0], i2=q("BsdfTranslucent", Color=c, Normal=n))
    if claro:
        fr = q("LayerWeight", 1, Blend=.35)
        s = q("MixShader", i0=q.mate("MULTIPLY", q.mate("SUBTRACT", 1., fr), claro), i1=s, i2=q("BsdfTransparent", Color=(1., .93, .9)))
    return q.fin(s, niebla, dens)


def mat_globulo(nombre, niebla, dens):
    q = Nodos(nombre)
    o = q("ObjectInfo", 1)
    g = q.ruido(q("TexCoord", 3), 3., 2.)
    c = q.mix(q.mate("MULTIPLY", q.rampa(g, .35, .7), .4), o, q.mix(.12, o, (.9, .12, .06)))
    b = q.b.inputs
    q.une(c, b["Base Color"])
    q.une(q("Bump", Strength=.10, Distance=.03, Height=g), b["Normal"])
    b["Roughness"].default_value, b["Subsurface Weight"].default_value, b["Subsurface Scale"].default_value = .36, .45, .06
    b["Subsurface Radius"].default_value = (1., .2, .12)
    b["Coat Weight"].default_value, b["Coat Roughness"].default_value = .7, .16
    return q.fin(q.b.outputs[0], niebla, dens)


def liso(nombre, col, rug=.4, metal=0., brillo=0., coat=0., sss=0., relieve=0., escala=60., tela=0., color=False, var=0.):
    q = Nodos(nombre)
    b = q.b.inputs
    b["Base Color"].default_value = (*col, 1)
    b["Roughness"].default_value, b["Metallic"].default_value, b["Coat Weight"].default_value = rug, metal, coat
    b["Subsurface Weight"].default_value, b["Subsurface Scale"].default_value = sss, .03
    b["Subsurface Radius"].default_value = (1., .35, .2)
    b["Sheen Weight"].default_value = tela
    if color:
        c = q("Attribute", 0, _attribute_name="c")
        q.une(c, b["Base Color"])
    if brillo:
        b["Emission Color"].default_value, b["Emission Strength"].default_value = (*col, 1), brillo
    if relieve or var:
        g = q.ruido(q("TexCoord", 3), escala, 6., .6)
        if relieve:
            q.une(q("Bump", Strength=relieve, Distance=.01, Height=g), b["Normal"])
        if var:
            q.une(q.rampa(g, .3, .7, max(rug - var, .04), rug + var), b["Roughness"])
    return q.fin(q.b.outputs[0], (0, 0, 0), 0)


def madera(nombre, a, b_, escala=1., rug=.35, tablas=0.):
    q = Nodos(nombre)
    u = q("TexCoord", 3)
    w = q("VectorMath", _operation="MULTIPLY", i0=u, i1=(1.1 * escala, 14. * escala, 14. * escala))
    g = q.ruido(w, 1.2, 7., .62, 1.1)
    c = q.mix(q.rampa(g, .35, .68), a, b_)
    n = g
    if tablas:
        x = q("TexBrick", 1, Vector=u, Color1=(1, 1, 1), Color2=(.62, .62, .62), Mortar=(.15, .15, .15), Scale=1., Mortar_Size=.004, Brick_Width=1.6, Row_Height=tablas)
        y = q("TexBrick", 0, Vector=u, Color1=(1, 1, 1), Color2=(.62, .62, .62), Mortar=(.12, .12, .12), Scale=1., Mortar_Size=.004, Brick_Width=1.6, Row_Height=tablas)
        z = q.n.new("ShaderNodeMix"); z.data_type, z.blend_type = "RGBA", "MULTIPLY"; z.inputs[0].default_value = 1.
        q.une(c, z.inputs[6]); q.une(y, z.inputs[7]); c = z.outputs[2]
        n = q.mate("SUBTRACT", g, q.mate("MULTIPLY", x, 2.))
    q.une(c, q.b.inputs["Base Color"])
    q.b.inputs["Roughness"].default_value, q.b.inputs["Coat Weight"].default_value, q.b.inputs["Coat Roughness"].default_value = rug, .35, .2
    q.une(q("Bump", Strength=.12, Distance=.01, Height=n), q.b.inputs["Normal"])
    return q.fin(q.b.outputs[0], (0, 0, 0), 0)


# ---------- Escenario: objetos que se rehacen en cada fotograma ----------
class Set:
    def __init__(self):
        self.huellas = {}
        self.o, self.usado, self.mat, self.luz = {}, set(), {}, {}
        sc = bpy.context.scene
        self.cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam"))
        sc.collection.objects.link(self.cam); sc.camera = self.cam
        self.cam.data.sensor_fit, self.cam.data.sensor_height = "VERTICAL", 36
        self.cam.data.clip_start = .01
        w = bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True
        self.fondo = w.node_tree.nodes["Background"]

    def m(self, clave, f):
        if clave not in self.mat:
            self.mat[clave] = f()
        return self.mat[clave]

    def malla(self, k, P, idx, m, U=None, C=None):
        self.usado.add(k)
        P = np.asarray(P, "f4").reshape(-1, 3)
        idx = np.asarray(idx).reshape(-1, 3)
        o = self.o.get(k)
        huella = (len(P), len(idx), hash(idx.astype("i4").tobytes()))      # no alcanza con contar puntos: la malla puede unirse distinto
        if o is None or self.huellas.get(k) != huella:
            self.huellas[k] = huella
            me = bpy.data.meshes.new(k)
            me.vertices.add(len(P)); me.loops.add(idx.size); me.polygons.add(len(idx))
            me.loops.foreach_set("vertex_index", idx.reshape(-1).astype("i4"))
            me.polygons.foreach_set("loop_start", np.arange(0, idx.size, 3, dtype="i4"))
            me.attributes.new("u", "FLOAT_VECTOR", "POINT")
            me.attributes.new("c", "FLOAT_COLOR", "POINT")
            me.materials.append(m)
            if o is None:
                o = self.o[k] = bpy.data.objects.new(k, me)
                bpy.context.scene.collection.objects.link(o)
            else:
                vieja, o.data = o.data, me
                bpy.data.meshes.remove(vieja)
        me = o.data
        me.vertices.foreach_set("co", P.reshape(-1))
        me.attributes["u"].data.foreach_set("vector", np.asarray(P if U is None else U, "f4").reshape(-1))
        c = np.ones((len(P), 4), "f4")
        if C is not None:
            c[:, :3] = np.asarray(C, "f4").reshape(-1, 3)
        me.attributes["c"].data.foreach_set("color", c.reshape(-1))
        me.materials[0] = m
        me.update()
        me.shade_smooth()
        return o

    def copia(self, k, base, M, col, m):
        """Copia liviana de una malla fija: base = (clave, función que da P, idx)."""
        self.usado.add(k)
        if k not in self.o:
            cl, f = base
            me = bpy.data.meshes.get(cl)
            if me is None:
                Pp, ix = f()
                Pp = np.asarray(Pp).reshape(-1, 3)
                _, prim, inv = np.unique(np.round(Pp, 5), axis=0, return_index=True, return_inverse=True)      # sin puntos repetidos en los polos
                Pp, ix = Pp[prim], inv.reshape(-1)[np.asarray(ix).reshape(-1, 3)]
                ix = ix[(ix[:, 0] != ix[:, 1]) & (ix[:, 1] != ix[:, 2]) & (ix[:, 0] != ix[:, 2])]
                me = bpy.data.meshes.new(cl)
                me.from_pydata(Pp.tolist(), [], np.asarray(ix).reshape(-1, 3).tolist())
                me.shade_smooth()
                me.materials.append(None)
            o = self.o[k] = bpy.data.objects.new(k, me)
            bpy.context.scene.collection.objects.link(o)
            o.material_slots[0].link = "OBJECT"
        o = self.o[k]
        if o.material_slots[0].material != m:
            o.material_slots[0].material = m
        o.matrix_world = Matrix(M)
        o.color = (*map(float, col), 1)
        return o

    def foco(self, k, loc, fuerza, col=(1, 1, 1), tam=.2, hacia=None, tipo="POINT"):
        self.usado.add("L" + k)
        if k not in self.luz:
            d = bpy.data.lights.new(k, tipo)
            self.luz[k] = bpy.data.objects.new(k, d)
            bpy.context.scene.collection.objects.link(self.luz[k])
        o = self.luz[k]
        o.data.specular_factor = .04 if k == "fondo" else .35 if k == "cam" else 1.      # la luz del fondo no deja manchas blancas
        o.location, o.data.energy, o.data.color = loc, max(fuerza, 0), col
        if tipo == "AREA":
            o.data.size = tam
        elif tipo == "SPOT":
            o.data.shadow_soft_size, o.data.spot_size, o.data.spot_blend = tam, 2.2, .9
        else:
            o.data.shadow_soft_size = tam
        if hacia is not None:
            o.rotation_euler = (Vector(hacia) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()

    def camara(self, ojo, foco, arriba=(0, 0, 1), fov=75, enfoque=None, f=2.8, escala=1.):
        z = -(Vector(foco) - Vector(ojo)).normalized()
        x = Vector(arriba).cross(z).normalized()
        y = z.cross(x)
        M = Matrix((x, y, z)).transposed().to_4x4(); M.translation = Vector(ojo)
        self.cam.matrix_world = M
        d = self.cam.data
        d.lens = 18 / math.tan(math.radians(fov) / 2)
        d.dof.use_dof = f is not None
        if f is not None:
            d.dof.focus_distance = enfoque or (Vector(foco) - Vector(ojo)).length
            d.dof.aperture_fstop = f * d.lens / 1000 / escala   # apertura en unidades de la escena

    def cierra(self):
        for k, o in self.o.items():
            o.hide_render = k not in self.usado
        for k, o in self.luz.items():
            o.hide_render = "L" + k not in self.usado
        self.usado = set()


E = None


# ---------- Glóbulos ----------
def _mglob():
    p, _, i = globulo()
    return p, i


def _mbola():
    p, _, i = esfera(24, 32)
    return p, i


@lru_cache(8)
def semillas(n, sem):
    r = np.random.default_rng(sem)
    return dict(z=r.uniform(0, 1, n), r=np.sqrt(r.uniform(0, 1, n)), a=r.uniform(0, 2 * np.pi, n), e=r.standard_normal((n, 3)), f=r.uniform(0, 6.28, n), v=r.uniform(-1, 1, n), k=r.uniform(.9, 1.08, n))


def pon_globulos(cam, n, sem, b, avance, ini, largo, radio, tam, col, mat, ojo, embudo=None, rmin=0., giro=1.6, libre=.85, blancos=0):
    """Glóbulos arrastrados por la corriente (más rápida en el centro), siempre entre ini e ini+largo del camino."""
    q = semillas(n, sem)
    rr = rmin + (1 - rmin) * q["r"]
    s = ini + (q["z"] * largo + avance * (1.25 - .7 * rr ** 2) - ini) % largo
    R = radio(s, q["a"]) - tam * 1.15
    rad = rr * np.maximum(R, .02)
    if embudo is not None:
        rad = np.minimum(rad, np.maximum(embudo(s), .0))
    X = cam.punto(s, q["a"] + .1 * q["v"] * b, rad)
    G = F.giros(q["e"], q["f"] + giro * q["v"] * b)
    d = np.linalg.norm(X - ojo, axis=1)
    for i in range(n):
        if d[i] < libre or s[i] > cam.L - .1:
            continue
        M = np.eye(4); k = tam * q["k"][i] * float(sua(d[i], libre, .4) * .3 + .7)
        M[:3, :3], M[:3, 3] = G[i] * k, X[i]
        if i < blancos:
            M[:3, :3] = G[i] * k * 1.25
            E.copia(f"b{sem}_{i}", ("blanco", _mblanco), M, (.75, .66, .6), E.m("blanco", lambda: tejido("blanco", (.72, .62, .55), (.55, .42, .40), dens=.08, relieve=.8, sss=.5, radio=.1)))
        else:
            c = col(s[i], i) if callable(col) else col
            E.copia(f"g{sem}_{i}", ("globulo", _mglob), M, c, mat)


def _mblanco():
    p, _, i = esfera(60, 80)
    p = p * (1 + .10 * ruido(p * .28)[..., None] + .05 * ruido(p * .7, 1)[..., None])
    return p, i


def protagonista(X, T, b, tam, col, mat, k=1.):
    """El glóbulo que seguimos: siempre adelante, girando despacio."""
    ej = np.array([[.55, .2, .8]]) + .1 * np.array([[math.sin(b), 0, math.cos(b * .7)]])
    G = F.giros(ej, np.array([.9 + .42 * b]))[0]
    M = np.eye(4); M[:3, :3], M[:3, 3] = G * tam * k, X
    E.copia("heroe", ("globulo", _mglob), M, col, mat)


def linterna(ojo, foco, arriba, fuerza, col=(1, .93, .86), lado=.32, tam=.10, k="cam"):
    o, f = np.array(ojo), np.array(foco)
    d = (f - o) / np.linalg.norm(f - o)
    x = np.cross(d, arriba); x /= np.linalg.norm(x)
    y = np.cross(x, d)
    E.foco(k, o - d * .12 + x * lado * .75 + y * lado, fuerza, col, tam)


# ---------- Tomas ----------
def lobulos(A, S, dens, sem, ancho):
    """Distancia a los dos centros más cercanos en la pared desenrollada: sirve para los lóbulos de grasa."""
    from scipy.spatial import cKDTree
    r = np.random.default_rng(sem)
    lo = S.max() - S.min() + 2
    n = int(dens * lo * ancho)
    p = np.stack([r.uniform(0, ancho, n), r.uniform(S.min() - 1, S.max() + 1, n)], 1)
    p = np.concatenate([p, p + (ancho, 0), p - (ancho, 0)])
    d, i = cKDTree(p).query(np.stack([(A / (2 * np.pi) * ancho).ravel(), S.ravel()], 1), k=2)
    return d[:, 0].reshape(A.shape), d[:, 1].reshape(A.shape), i[:, 0].reshape(A.shape) % n


@lru_cache(1)
def _capas():
    cam = Camino([(0, 0, 0), (.1, 6, .1), (-.15, 12, 0), (.1, 18, -.1), (0, 26, 0)])
    s = np.linspace(-1.2 + 1.2, 25, 620)
    a = np.linspace(0, 2 * np.pi, 301)
    S, A = np.meshgrid(s, a, indexing="ij")
    d1, d2, i = lobulos(A, S, 5., 4, 6.3)
    e1, e2, _ = lobulos(A, S, 60., 5, 6.3)
    g = ruido(np.stack([np.cos(A) * .25, np.sin(A) * .25, S * .22], -1))
    fi = ruido(np.stack([np.cos(A) * .9, np.sin(A) * .9, S * .05], -1), 1)
    piel, gra, mus = 1 - sua(S, 2.0, .5), sua(S, 2.1, .5) * (1 - sua(S, 9., .8)), sua(S, 9., .8)
    lob = np.sqrt(np.clip(1 - (d1 / .42) ** 2, 0, 1))
    fib = np.abs(np.sin(A * 9 + 1.5 * fi + .15 * S))
    R = 1.05 + .10 * g - gra * .30 * lob - mus * .17 * fib ** .7 - piel * .02 * np.sqrt(np.clip(1 - (e1 / .1) ** 2, 0, 1))
    t = (.5 + .5 * np.sin(i * 12.9))[..., None]
    cp = mez((.80, .30, .13), (.50, .07, .05), sua(S, .5, 1.3)[..., None])
    cg = mez((.92, .52, .10), (1., .72, .26), t) * (.55 + .5 * lob[..., None])
    cm = mez((.42, .04, .035), (.80, .14, .10), (fib ** .8)[..., None])
    C = piel[..., None] * cp + gra[..., None] * cg + mus[..., None] * cm
    p, _, X, Y = cam.en(s)
    Q = p[:, None] + (R * np.cos(A))[..., None] * X[:, None] + (R * np.sin(A))[..., None] * Y[:, None]
    return cam, Q, np.stack([np.cos(A), np.sin(A), S], -1), C, F.tri(len(s), 301)


def capas(b, k):
    """Atravesar piel, grasa y músculo. k: 0 afuera, 1 al llegar a la vena."""
    cam, Q, U, C, ix = _capas()
    E.malla("capas", Q, ix, E.m("capas", lambda: tejido("capas", (1, 1, 1), (.75, .75, .75), niebla=(.05, .006, .005), dens=.07, color=True, relieve=.22, sss=.45, radio=.2, rug=.45, mojado=.35)), U, C)
    s = .4 + 21.5 * k
    p, t, x, y = cam.en(np.array([s, s + 2.5]))
    E.camara(p[0], p[1], x[0] * math.cos(.5 * k) + y[0] * math.sin(.5 * k), 88, 2.2, 16.)
    linterna(p[0], p[1], x[0], 60 + 45 * float(sua(s, 7.5, 3)))
    E.foco("fondo", cam.en(np.array([min(s + 6, 25)]))[0][0], 40 + 40 * float(sua(s, 6, 3)), (1, .5, .35), .4)


# --- Vena ---
VALV = (7., 13., 19., 25.)
BOMBA = (13, 15, 17, 19)


@lru_cache(1)
def cam_vena():
    return Camino([(0, 0, 0), (.25, 6, .2), (-.35, 12, .5), (.3, 19, .1), (-.2, 26, .5), (.1, 34, 0), (0, 44, 0)])


def apreton(b):
    return float(sum(sua(b, q - .05, .28) * (1 - sua(b, q + .55, .8)) for q in BOMBA))


def flujo_vena(b):
    f = .10 * (b - 7) - .16 * math.sin((b - 7) * math.pi / 2) if b < 13 else .6
    return f + sum(5.6 * float(sua(b, q, 1.15)) for q in BOMBA)


def r_vena(q):
    def r(S, A):
        x = np.stack([np.cos(A) * .22, np.sin(A) * .22, S * .10], -1)
        sen = sum(.20 * np.exp(-((S - v + .35) / .75) ** 2) for v in VALV)          # la vena se ensancha detrás de cada válvula
        pl = .012 * ruido(np.stack([np.cos(A) * .9, np.sin(A) * .9, S * .06], -1), 1)
        return (1.12 + .16 * ruido(x) + pl + sen) * (1 - q * (.30 * np.cos(A) ** 2 + .05))
    return r


def vena(b):
    cam, q = cam_vena(), apreton(b)
    s = float(tramo(b, (7, .8), (10, 3.0), (13, 4.2)) if b < 13 else 4.2 + sum(6. * float(sua(b, x + .12, 1.35)) for x in BOMBA))
    s += .05 * math.sin(b * 2.1)
    N, D = (.055, .005, .006), .085
    r = r_vena(q)
    S = np.linspace(max(s - 1.2, 0), s + 21, 430)
    Pp, _, U, ix = tubo(cam, S, r, 220)
    E.malla("vena", Pp, ix, E.m("vena", lambda: tejido("vena", (.78, .27, .21), (.52, .10, .095), N, D, vasos=.30, relieve=.16, sss=.5, radio=.35, rug=.42, mojado=.45)), U)
    mv = E.m("hoja", lambda: membrana("hoja", (.80, .50, .42), N, D, .5))
    for i, v in enumerate(VALV):
        if not s - 1.5 < v < s + 17:
            continue
        ab = 0.
        for j, x in enumerate(BOMBA):
            if j == i or (j < i and False):
                ab = max(ab, float(sua(b, x - .02, .30) * (1 - sua(b, x + 1.35, .45))))
        reb = .05 * math.sin(b * math.pi) * (1 - ab) + (.12 * math.exp(-(b - BOMBA[i] - 1.7) * 4) if b > BOMBA[i] + 1.7 else 0)
        for j, (Q, _, u, ix2) in enumerate(hojas(cam, v, 1.17 * (1 - .14 * q), 2, ab, 1.5, reb, fase=.5 + 1.1 * i, t=b, pared=r)):
            E.malla(f"hoja{i}_{j}", Q, ix2, mv, u)
    p, t, x, y = cam.en(np.array([s, s + 3.]))
    ojo, foco = p[0] + .10 * math.sin(b * .9) * x[0] + .08 * math.cos(b * .7) * y[0], p[1]
    mg = E.m("gv", lambda: mat_globulo("gv", N, D))
    prox = next((v for i, v in enumerate(VALV) if v > s - .2 and not (b > BOMBA[i] and b < BOMBA[i] + 1.4)), 99)

    def embudo(z):                    # delante de una válvula cerrada los glóbulos se amontonan en el medio
        e = np.full(len(z), 9.)
        for i, v in enumerate(VALV):
            cerr = 1 - float(sua(b, BOMBA[i], .3) * (1 - sua(b, BOMBA[i] + 1.35, .45)))
            m = (z > v - 1.6) & (z < v + .15)
            e[m] = np.minimum(e[m], .72 - (.70 * cerr) * np.clip((z[m] - v + 1.6) / 1.6, 0, 1))
        return e
    pon_globulos(cam, 230, 1, b, flujo_vena(b), max(s - .8, 0), 19., lambda S_, A_: r(S_, A_), .155, OSCURA, mg, ojo, embudo, .22, blancos=3)
    sh = min(s + 1.75 + .15 * math.sin(b * 1.3), prox - .75 if b < 13 else 99)
    ph = cam.punto(np.array([sh]), np.array([.6 + .15 * b]), np.array([.17]))[0]
    protagonista(ph, None, b, .20, OSCURA * 1.35, mg)
    E.camara(ojo, foco, x[0] * math.cos(.04 * b) + y[0] * math.sin(.04 * b), 80, np.linalg.norm(ph - ojo) + .3, 16.)
    linterna(ojo, foco, x[0], 190 + 50 * q)
    pl = cam.en(np.array([min(s + 8.5, 43)]))[0][0]
    E.foco("fondo", pl, 120, (1, .45, .30), .8)


# --- Corazón derecho ---
@lru_cache(1)
def cam_cor():
    return Camino([(0, 0, 0), (.2, 5, .1), (0, 10, 0), (.3, 15, .5), (1.2, 20, 2.0), (2.6, 25, 4.6), (3.6, 30, 8.0), (4.2, 37, 12)])


def r_cor(ap):
    def r(S, A):
        base = np.interp(S, [0, 3, 6.4, 7.2, 8.5, 12, 16, 19.5, 21.5, 24, 40], [1.9, 2.8, 2.5, 1.95, 2.6, 3.0, 2.6, 1.55, 1.30, 1.45, 1.4])
        x = np.stack([np.cos(A) * .36, np.sin(A) * .36, S * .045], -1)
        cos_ = np.exp(-(ruido(x) / .20) ** 2)        # columnas carnosas
        cos2 = np.exp(-(ruido(x * (1.4, 1.4, 1.6), 1) / .22) ** 2)
        k = np.interp(S, [0, 1, 5, 7, 8, 9.5, 17, 20], [.1, .5, .5, .04, .1, 1, 1, .05])
        return base * (1 - ap * .24 * np.interp(S, [6.5, 9, 18, 21], [0, 1, 1, .2])) - k * (.40 * cos_ + .06 * cos2) + .10 * ruido(np.stack([np.cos(A) * .2, np.sin(A) * .2, S * .06], -1), 2)
    return r


def corazon(b):
    cam = cam_cor()
    ap = float(sua(b, 27, .4) * (1 - sua(b, 28.6, .6))) + .10 * float(sua(b, 23, .3) * (1 - sua(b, 23.6, .6)))
    s = float(tramo(b, (21, .8), (23, 3.6), (24, 6.2), (25, 9.2), (27, 12.6), (28, 17.4), (29, 24.5)))
    N, D = (.050, .004, .004), .060
    r = r_cor(ap)
    Pp, _, U, ix = tubo(cam, np.linspace(max(s - 1.5, 0), s + 20, 470), r, 300)
    E.malla("cor", Pp, ix, E.m("cor", lambda: tejido("cor", (.70, .15, .105), (.40, .040, .036), N, D, vasos=.18, relieve=.16, sss=.5, radio=.4, rug=.42, mojado=.5)), U)
    # tricúspide: tres velos con cuerdas que los sostienen
    ab = float(sua(b, 22.9, .5) * (1 - sua(b, 26.9, .35)))
    mv = E.m("velo", lambda: membrana("velo", (.84, .56, .46), N, D, .5))
    mc = E.m("cuerda", lambda: tejido("cuerda", (.86, .66, .54), (.68, .42, .34), N, D, relieve=.3, sss=.5, radio=.08))
    ps, cs, n0 = [], [], 0
    rg = np.random.default_rng(5)
    if s < 16:
        for i, (Q, _, u, ix2) in enumerate(hojas(cam, 7., 2.02, 3, ab, 2.4, 0, True, fase=.4, t=b, pared=r)):
            E.malla(f"velo{i}", Q, ix2, mv, u)
            for g in range(3):
                an = .4 + 2 * np.pi * (i + .5 + .20 * (g - 1)) / 3
                sp = 12.6 + .5 * g
                base = cam.punto(np.array([sp]), np.array([an]), np.array([float(r(np.array([sp]), np.array([an]))[0]) - .75]))[0]
                for h in range(4):
                    v = Q[-1, int(np.clip(8 + (g * 4 + h) * 6.6, 4, 85))]
                    w = np.linspace(0, 1, 14)[:, None]
                    c = v * (1 - w) + base * w + (np.sin(w * np.pi) * (.10 * (1 - .8 * (1 - ab)))) * rg.standard_normal(3)
                    q, _, t3 = cable(c, .020 + .022 * w[:, 0] ** 2 + .012 * (1 - w[:, 0]) ** 4, 8)
                    ps.append(q.reshape(-1, 3)); cs.append(t3 + n0); n0 += len(ps[-1])
        E.malla("cuerdas", np.concatenate(ps), np.concatenate(cs), mc)
        ps, cs, n0 = [], [], 0
        for i in range(3):              # músculos papilares
            for g in range(3):
                an = .4 + 2 * np.pi * (i + .5 + .20 * (g - 1)) / 3
                sp = 12.6 + .5 * g
                w = np.linspace(0, 1, 26)
                R = float(r(np.array([sp]), np.array([an]))[0])
                c = cam.punto(sp + 1.5 * (1 - w), np.full(26, an), R + .3 - (1.02) * np.sin(w * np.pi / 2))
                q, _, t3 = cable(c, np.interp(w, [0, .5, .9, 1], [.52, .33, .15, .02]), 26)
                q = q + .02 * ruido(q * .2)[..., None]
                ps.append(q.reshape(-1, 3)); cs.append(t3 + n0); n0 += len(ps[-1])
        E.malla("papilar", np.concatenate(ps), np.concatenate(cs), E.m("cor", None))
    ps, cs, n0 = [], [], 0
    for j in range(26):                 # trabéculas sueltas que cruzan de pared a pared
        s0, a0, da, ds = rg.uniform(9, 18), rg.uniform(0, 6.28), rg.uniform(.5, 1.0) * rg.choice([-1, 1]), rg.uniform(-1.2, 1.2)
        if not s - 1 < s0 < s + 16:
            continue
        w = np.linspace(0, 1, 60)
        A = a0 + da * w
        R = gaussian_filter1d(r(s0 + ds * w, A), 9, mode='nearest')
        c = cam.punto(s0 + ds * w, A, R + .16 - .44 * np.sin(np.pi * w))
        q, _, t3 = cable(c, .075 + .05 * rg.random() + .10 * (np.abs(w - .5) * 2) ** 3, 18)
        ps.append(q.reshape(-1, 3)); cs.append(t3 + n0); n0 += len(ps[-1])
    if ps:
        E.malla("trab", np.concatenate(ps), np.concatenate(cs), E.m("cor", None))
    ap2 = float(sua(b, 27.35, .4))      # válvula pulmonar
    if s < 24:
        for i, (Q, _, u, ix2) in enumerate(hojas(cam, 21.8, 1.36, 3, ap2, 1.3, 0, fase=1., t=b, pared=r)):
            E.malla(f"pulm{i}", Q, ix2, mv, u)
    p, t, x, y = cam.en(np.array([s, min(s + 3.4, cam.L - 1)]))
    ojo = p[0] + .12 * math.sin(b * .8) * x[0] + .1 * math.cos(b * .9) * y[0]
    mg = E.m("gc", lambda: mat_globulo("gc", N, D))

    def embudo(z):
        e = np.full(len(z), 9.)
        m = (z > 6.6) & (z < 9.6); e[m] = 1.15 if ab > .4 else .05
        m = (z > 20.4) & (z < 22.1); e[m] = .85 if ap2 > .4 else .1
        return e
    av = float(tramo(b, (21, 0), (23, 2.2), (25, 8), (27, 11), (28, 17), (29, 26)))
    pon_globulos(cam, 260, 2, b, av, max(s - .8, 0), 19., r, .16, OSCURA, mg, ojo, embudo, .2, blancos=3)
    ph = cam.punto(np.array([s + 2.1]), np.array([.8 + .12 * b]), np.array([.20]))[0]
    protagonista(ph, None, b, .21, OSCURA * 1.35, mg)
    E.camara(ojo, p[1], x[0] * math.cos(.05 * b) + y[0] * math.sin(.05 * b), 84, np.linalg.norm(ph - ojo) + .5, 14.)
    linterna(ojo, p[1], x[0], 720, lado=.5, tam=.14)
    E.foco("fondo", cam.en(np.array([min(s + 9, cam.L - 1)]))[0][0], 300, (1, .42, .28), 1.1)


# --- Pulmón por fuera ---
@lru_cache(1)
def cam_alv():
    return Camino([(0, 0, 0), (.3, 4, .2), (.9, 8, -.3), (.2, 12, -.5), (-.6, 16, .1), (0, 21, .3), (.5, 28, 0)])


@lru_cache(1)
def _alveolos():
    """Racimos de globitos de aire apretados alrededor del camino."""
    cam, rg = cam_alv(), np.random.default_rng(11)
    q = []
    for _ in range(9000):
        s, a, r = rg.uniform(1.5, 26), rg.uniform(0, 6.283), rg.uniform(1.9, 4.8)
        R = rg.uniform(.72, 1.08)
        if r - R < .78:
            continue
        c = cam.punto(np.array([s]), np.array([a]), np.array([r]))[0]
        if all(np.linalg.norm(c - d) > (R + e) * .80 for d, e in q):
            q.append((c, R))
    return q


def alveolos(b):
    cam = cam_alv()
    s = float(tramo(b, (29, 0.3), (31, 5.5), (33, 14.5)))
    N, D = (.33, .17, .15), .060
    m = E.m("alv", lambda: tejido("alv", (.93, .50, .42), (.80, .33, .27), N, D, vaso=(.42, .012, .016), tipo="red", relieve=.6, sss=.85, radio=.5, fino=.05, rug=.28, brillo=.06))
    resp = 1 + .035 * math.sin(b * math.pi / 2)
    for i, (c, R) in enumerate(_alveolos()):
        M = np.eye(4) * R * resp; M[3, 3] = 1; M[:3, 3] = c
        k = f"alv{i}"
        E.usado.add(k)
        if k not in E.o:
            p, _, ix = esfera(64, 84)
            p = p * (1 + .05 * ruido(p * .22 + i * .37)[..., None])
            E.malla(k, p, ix, m, p * 1.0 + i * 3.7)
        E.o[k].matrix_world = Matrix(M)
    # arteriola con la fila de glóbulos adentro, que se enciende al tomar oxígeno
    z = np.linspace(.2, 27, 260)
    an = 4.4 + .35 * np.sin(z * .5)
    c = cam.punto(z, an, np.full(260, .62))
    q, _, ix = cable(c, .20 + .012 * np.sin(z * 5), 28)
    E.malla("arteriola", q, ix, E.m("arteriola", lambda: membrana("arteriola", (.72, .20, .17), N, D, .5, .75)), np.stack(np.broadcast_arrays(np.linspace(0, 1.2, 29)[None], z[:, None], 0.), -1))
    mg = E.m("ga", lambda: mat_globulo("ga", N, D))
    p, t, x, y = cam.en(np.array([s, s + 3.]))
    for i in range(70):
        zz = (i * .40 + 1.9 * (b - 29)) % 27
        ox = float(sua(zz, 10, 7)) * float(sua(b, 30.5, 1.5))
        X, T, _, _ = cam.en(np.array([zz]))
        X = cam.punto(np.array([zz]), np.array([4.4 + .35 * math.sin(zz * .5)]), np.array([.62]))[0]
        G = F.giros(np.array([[1., .3 * math.sin(i), .2]]), np.array([1.3 + .5 * math.sin(i * 2.1 + b)]))[0]
        M = np.eye(4); M[:3, :3], M[:3, 3] = G * .155, X
        E.copia(f"a{i}", ("globulo", _mglob), M, mez(OSCURA, VIVA, ox) * 1.3, mg)
    E.camara(p[0] + .25 * y[0], p[1] - .1 * y[0], x[0] * math.cos(.1 * b) + y[0] * math.sin(.1 * b), 82, 3., 18.)
    linterna(p[0], p[1], x[0], 60, (1, .95, .9), .6, .25)
    E.foco("fondo", cam.en(np.array([min(s + 10, 27)]))[0][0], 420, (1, .80, .66), 1.)


# --- Capilar del pulmón ---
@lru_cache(1)
def cam_cap():
    return Camino([(0, 0, 0), (.2, 5, .1), (-.3, 10, .4), (.4, 15, .1), (0, 20, -.4), (.3, 27, .1), (0, 36, 0)])


def paracaidas(tam):
    """Glóbulo que se dobla para pasar por un capilar más angosto que él."""
    def f():
        p, _, i = globulo()
        p = p.copy()
        r2 = p[..., 0] ** 2 + p[..., 2] ** 2
        q = p.copy(); q[..., 1] = p[..., 1] * 1.25 - .55 * r2 + .25
        q[..., 0] *= .86; q[..., 2] *= .86
        return q, i
    return f


def capilar(b):
    cam = cam_cap()
    s = float(tramo(b, (33, .8), (35, 6.5), (37, 13.), (39, 20.)))
    N, D = (.16, .045, .04), .085
    r = lambda S, A: .60 + .05 * ruido(np.stack([np.cos(A) * .25, np.sin(A) * .25, S * .14], -1)) + .03 * np.sin(S * 1.9)
    Pp, _, U, ix = tubo(cam, np.linspace(max(s - .8, 0), s + 15, 420), r, 160)
    E.malla("cap", Pp, ix, E.m("cap", lambda: membrana("cap", (.88, .47, .39), N, D, .72, .35, (.40, .05, .05), "celdas")), U * (1, 1, 1.3))
    ma = E.m("alv2", lambda: tejido("alv2", (1., .72, .62), (.9, .52, .44), N, .05, vaso=(.55, .03, .03), tipo="red", relieve=.5, sss=.8, radio=.5, brillo=.55))
    rg = np.random.default_rng(8)
    for i in range(44):                # el aire está del otro lado de la pared
        z0, a0 = i * .85, i * 2.4 + rg.uniform(-.4, .4)
        R = rg.uniform(.8, 1.2)
        c = cam.punto(np.array([min(z0, 35)]), np.array([a0]), np.array([.80 + R]))[0]
        k = f"alw{i}"
        E.usado.add(k)
        if k not in E.o:
            p, _, ix = esfera(48, 64)
            E.malla(k, p, ix, ma, p + i * 2.3)
        M = np.eye(4) * R; M[3, 3] = 1; M[:3, 3] = c
        E.o[k].matrix_world = Matrix(M)
    mg = E.m("gp", lambda: mat_globulo("gp", N, D))
    p, t, x, y = cam.en(np.array([s, s + 2.2]))
    paso = 1.18
    base = s + 1.55
    for i in range(-2, 13):
        z = base + i * paso + .06 * math.sin(b * 2 + i)
        if z < .2 or z > cam.L - .3 or z < s + .7:
            continue
        ox = float(sua(b + .28 * i, 34.2, 2.6))
        X, T, A, B = cam.en(np.array([z]))
        ti = .30 + .55 * math.sin(i * 1.7 + 1.1 + b * 1.1)
        v = T[0] + ti * A[0] + .18 * math.cos(i * 2.3 + b) * B[0]; v /= np.linalg.norm(v)
        u = np.cross(v, B[0]); u /= np.linalg.norm(u)
        M = np.eye(4); M[:3, 0], M[:3, 1], M[:3, 2] = u * .45, v * .45, np.cross(u, v) * .45
        M[:3, 3] = X[0] + .04 * math.sin(i + b) * A[0]
        E.copia(f"par{i}", ("paracaidas", paracaidas(1)), M, mez(OSCURA * 1.2, VIVA * 1.15, ox), mg)
    # oxígeno: puntitos que pasan del aire a la sangre
    q = semillas(130, 21)
    mo = E.m("oxi", lambda: liso("oxi", (.75, .93, 1.), brillo=9.))
    for i in range(130):
        f = (q["f"][i] / 6.28 + .42 * b) % 1
        z = s + .9 + q["z"][i] * 9
        rr = float(mez(.62, .10, sua(f, 0, 1)))
        X = cam.punto(np.array([z + .3 * f]), np.array([q["a"][i] + .5 * f]), np.array([rr]))[0]
        g = .010 * math.sin(math.pi * f) ** .5 * float(sua(b, 33.6, .8)) * (1 - .8 * float(sua(b, 37.5, 1)))
        if g < .002:
            continue
        M = np.eye(4) * g; M[3, 3] = 1; M[:3, 3] = X
        E.copia(f"o{i}", ("bola", _mbola), M, (1, 1, 1), mo)
    ojo = p[0] + .08 * math.sin(b) * x[0]
    E.camara(ojo, p[1], x[0] * math.cos(.12 * b) + y[0] * math.sin(.12 * b), 86, 1.5, 16.)
    linterna(ojo, p[1], x[0], 34, lado=.42, tam=.06)
    for j, d in enumerate((2.5, 6.5, 10.5)):
        z = min(s + d, 35)
        E.foco(f"aire{j}", cam.punto(np.array([z]), np.array([2.1 + j * 2.2]), np.array([1.6]))[0], 130, (1, .90, .82), .8)


# --- Aorta ---
@lru_cache(1)
def cam_aor():
    return Camino([(0, 0, 0), (0, 5, .3), (.2, 10, 1.6), (.6, 14, 5.), (.8, 17.5, 9.), (.8, 22, 11.4), (.5, 27, 10.6), (.2, 30.5, 7.), (0, 31.8, 1.), (-.4, 32.2, -6), (.3, 31.6, -14), (-.3, 32.3, -22), (.2, 31.8, -30), (0, 32, -44)])


RAMAS_A = ((18.5, 0.), (21.6, .16), (24.4, -.1), (38., 1.7), (42.5, 4.2), (48., .8), (53, 3.0))


def r_aor(q):
    def r(S, A):
        base = np.interp(S, [0, 4, 5.5, 7.2, 9.5, 30, 46, 60, 80], [2.3, 1.75, 1.6, 1.95, 1.7, 1.6, 1.25, .95, .8]) * (1 + .055 * q)
        R = base + .05 * ruido(np.stack([np.cos(A) * .25, np.sin(A) * .25, S * .07], -1)) + .018 * ruido(np.stack([np.cos(A) * .4, np.sin(A) * .4, S * .8], -1), 1)
        for z, a in RAMAS_A:            # bocas de las arterias que salen
            da = (A - a + np.pi) % (2 * np.pi) - np.pi
            d = np.hypot((S - z), da * base)
            k = .62 if z < 30 else .34
            R = R + 2.6 * k * (1 - sua(d, k * .55, k * .75)) - .05 * np.exp(-((d - k) / .16) ** 2)
        return R
    return r


def aorta(b):
    cam = cam_aor()
    q = float(sum(sua(b, x, .22) * (1 - sua(b, x + .35, .6)) for x in range(40, 48)))
    s = float(tramo(b, (39, 1.2), (40, 1.7), (40.6, 5.2), (41.5, 11.), (43, 20.), (45, 33.), (46.5, 43.), (48, 54.)))
    N, D = (.050, .004, .0035), .070
    r = r_aor(q)
    Pp, _, U, ix = tubo(cam, np.linspace(max(s - 1.5, 0), min(s + 23, cam.L - .1), 520), r, 260)
    E.malla("aor", Pp, ix, E.m("aor", lambda: tejido("aor", (.80, .36, .25), (.56, .13, .09), N, D, vasos=.22, vaso=(.42, .03, .025), tipo="elastica", relieve=.20, sss=.5, radio=.4, rug=.42, mojado=.5)), U)
    if s < 12:
        ab = float(sua(b, 39.98, .28) * (1 - sua(b, 42, .5)))
        for i, (Q, _, u, ix2) in enumerate(hojas(cam, 6., 1.68, 3, ab, 1.55, .04 * math.sin(b * 6), fase=.5, t=b * 3, pared=r)):
            E.malla(f"aov{i}", Q, ix2, E.m("aov", lambda: membrana("aov", (.86, .62, .50), N, D, .5)), u)
    p, t, x, y = cam.en(np.array([s, s + 3.2]))
    ojo = p[0] + .14 * math.sin(b * 1.7) * x[0] + .1 * math.cos(b * 1.4) * y[0]
    mg = E.m("gr", lambda: mat_globulo("gr", N, D))
    av = float(tramo(b, (39, 0), (40, .25), (41, 11), (43, 24), (45, 39), (48, 64)))

    def embudo(z):
        e = np.full(len(z), 9.)
        m = (z > 4.2) & (z < 6.3); e[m] = 1.05 if b > 40.1 else .15
        return e
    pon_globulos(cam, 330, 3, b, av, max(s - .8, 0), 21., lambda S, A: np.minimum(r(S, A), 1.75), .15, VIVA, mg, ojo, embudo, .2, giro=2.6, blancos=3)
    ph = cam.punto(np.array([s + 2.0 if b > 40.2 else min(s + 2., 3.9)]), np.array([.8 + .3 * b]), np.array([.22]))[0]
    protagonista(ph, None, b * 1.3, .20, VIVA * 1.25, mg)
    v = .10 * b + .5 * math.sin(b * .5)
    E.camara(ojo, p[1], x[0] * math.cos(v) + y[0] * math.sin(v), 88 + 8 * q, np.linalg.norm(ph - ojo) + .5, 16.)
    luz = float(mez(.55, 1, sua(b, 39.95, .25)))
    linterna(ojo, p[1], x[0], 190 * luz, lado=.45, tam=.12)
    E.foco("fondo", cam.en(np.array([min(s + 9, cam.L - 1)]))[0][0], 260 * luz, (1, .60, .38), .7)


# --- Capilares entre las fibras del músculo ---
@lru_cache(1)
def cam_mus():
    return Camino([(0, 0, 0), (.1, 6, .1), (-.15, 12, .1), (.1, 18, 0), (-.1, 30, .1), (0, 48, 0)])


def musculo(b):
    cam = cam_mus()
    c_ = float(sum(sua(b, x, .22) * (1 - sua(b, x + .45, .5)) for x in range(48, 56)))
    s = float(tramo(b, (48, .6), (52, 10.), (56, 22.)))
    N, D = (.05, .005, .004), .065
    rg = np.random.default_rng(3)
    m = E.m("fib", lambda: tejido("fib", (.68, .105, .070), (.40, .035, .028), N, D, tipo="musculo", relieve=.20, sss=.45, radio=.2, rug=.48, mojado=.22))
    ps, us, cs, n0 = [], [], [], 0
    z = np.linspace(max(s - 1., 0), s + 16, 330)
    n = 0
    for anillo, (rad, k) in enumerate(((1.62, 9), (2.75, 15))):
        for i in range(k):               # fibras largas y paralelas, apretadas; se engrosan al contraerse
            a0 = 2 * np.pi * (i + .5 * anillo) / k + rg.uniform(-.06, .06)
            g = (rad * math.sin(math.pi / k)) * 1.03 * (1 + .09 * c_)
            c = cam.punto(z, a0 + .05 * np.sin(z * .35 + i), np.full(len(z), rad + .03 * i % .07))
            q, nn, ix = cable(c, g * (1 + .035 * np.sin(z * .9 + i * 2)), 44)
            f = ruido(np.stack([np.cos(np.linspace(0, 6.283, 45))[None] * .35 + i * .13, np.sin(np.linspace(0, 6.283, 45))[None] * .35 + z[:, None] * 0, z[:, None] * .05], -1) if False else q * .33)
            q = q + nn * (.035 * f)[..., None]
            ps.append(q.reshape(-1, 3)); cs.append(ix + n0); n0 += len(ps[-1])
            an = np.linspace(0, 2 * np.pi, 45)
            us.append(np.stack(np.broadcast_arrays(np.cos(an)[None] * .6 + i * 2.1, np.sin(an)[None] * .6 + anillo * 3, z[:, None] * (1 + .10 * c_)), -1).reshape(-1, 3))
    E.malla("fib", np.concatenate(ps), np.concatenate(cs), m, np.concatenate(us))
    # capilares transparentes que serpentean pegados a las fibras
    mc = E.m("capm", lambda: membrana("capm", (.62, .13, .10), N, D, .35, .85))
    mg = E.m("gm", lambda: mat_globulo("gm", N, D))
    for j, (a0, r0, v) in enumerate(((3.9, .74, 1.), (.75, .86, .8), (2.35, .88, 1.15))):
        fa = lambda zz: a0 + .28 * np.sin(zz * .55 + j * 2)
        fr = lambda zz: r0 + .05 * np.sin(zz * .8 + j)
        c = cam.punto(z, fa(z), fr(z))
        q, _, ix = cable(c, (.150 if j == 0 else .125) + .008 * np.sin(z * 4), 26)
        E.malla(f"capm{j}", q, ix, mc, np.stack(np.broadcast_arrays(np.linspace(0, 1.2, 27)[None], z[:, None] * .8, 0.), -1))
        for i in range(94):
            zz = (i * .47 + v * (1.6 * (b - 48) + .35 * np.floor(b) + .35 * float(sua(b % 1, 0, .3)))) % 44.2
            if not z[0] + .5 < zz < min(z[-1], 47):
                continue
            X, T, A, B = cam.en(np.array([zz]))
            X = cam.punto(np.array([zz]), np.array([fa(zz)]), np.array([fr(zz)]))[0]
            if np.linalg.norm(X - cam.en(np.array([s]))[0][0]) < .35:
                continue
            u = np.cross(T[0], B[0]); vv = T[0] + .25 * math.sin(i * 1.9 + b) * A[0]; vv /= np.linalg.norm(vv)
            u = np.cross(vv, B[0]); u /= np.linalg.norm(u)
            M = np.eye(4); M[:3, 0], M[:3, 1], M[:3, 2] = u * .125, vv * .125, np.cross(u, vv) * .125
            M[:3, 3] = X
            ox = 1 - float(sua(zz, s + 1, 9)) * float(sua(b, 50, 4))
            E.copia(f"m{j}_{i}", ("paracaidas", paracaidas(1)), M, mez(OSCURA * 1.3, VIVA * 1.3, ox), mg)
    q = semillas(90, 31)                # el oxígeno sale hacia las fibras
    mo = E.m("oxi", lambda: liso("oxi", (.75, .93, 1.), brillo=9.))
    for i in range(90):
        f = (q["f"][i] / 6.28 + .45 * b) % 1
        zz = s + 1. + q["z"][i] * 8
        X = cam.punto(np.array([zz]), np.array([3.9 + .28 * math.sin(zz * .55) + 1.1 * q["v"][i] * f]), np.array([.72 + .40 * f]))[0]
        g = .009 * math.sin(math.pi * f) ** .5 * float(sua(b, 49, 1))
        if g > .002:
            M = np.eye(4) * g; M[3, 3] = 1; M[:3, 3] = X
            E.copia(f"o{i}", ("bola", _mbola), M, (1, 1, 1), mo)
    p, t, x, y = cam.en(np.array([s, s + 2.6]))
    cor = .10 * (math.cos(3.9) * x[0] + math.sin(3.9) * y[0])
    p = p - np.array([cor * 1.05, -cor * .55])
    E.camara(p[0], p[1], x[0] * math.cos(.2 + .05 * (b - 48)) + y[0] * math.sin(.2 + .05 * (b - 48)), 80, 2.6, 22.)
    linterna(p[0], p[1], x[0], 90 + 60 * c_, lado=.4, tam=.1)
    E.foco("fondo", cam.en(np.array([min(s + 8, 47)]))[0][0], 260 + 200 * c_, (1, .55, .36), .5)


# --- Sala: Pipo en el reformer ---
import sala3d  # noqa: E402

GUION = ((0, 5, "sala"), (5, 7, "entra"), (7, 21, "vena"), (21, 29, "corazon"), (29, 33, "alveolos"), (33, 39, "capilar"), (39, 48, "aorta"), (48, 56, "musculo"), (56, 57.5, "sale"), (57.5, 64, "sala"))


def tomar(b):
    E.fondo.inputs[0].default_value, E.fondo.inputs[1].default_value = (.02, .004, .004, 1), 1.
    n = next(x for a, z, x in GUION if a <= b < z)
    if n == "alveolos":
        E.fondo.inputs[0].default_value = (.33, .17, .15, 1)
    if n == "entra":
        capas(b, float((b - 5) / 2) ** 1.25)
    elif n == "sale":
        capas(b, 1 - float((b - 56) / 1.5) ** .9)
    elif n == "sala":
        sala3d.sala(E, b)
    else:
        globals()[n](b)
    E.cierra()


CAPAS = 6                    # cuántas hojas transparentes seguidas se atraviesan; si faltan, lo de atrás sale negro


def calcular(carpeta, cuadros, ancho, alto, muestras):
    global E
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    E = Set()
    r, c = sc.render, sc.cycles
    r.engine = "CYCLES"
    c.device, c.samples, c.use_denoising, c.denoiser = "CPU", muestras, True, "OPENIMAGEDENOISE"
    c.use_adaptive_sampling, c.adaptive_threshold = True, .03
    c.max_bounces, c.diffuse_bounces, c.glossy_bounces, c.transmission_bounces, c.transparent_max_bounces, c.sample_clamp_indirect = 3, 2, 1, 2, CAPAS, 4
    c.caustics_reflective = c.caustics_refractive = False
    r.resolution_x, r.resolution_y, r.resolution_percentage = ancho, alto, 100
    r.image_settings.file_format = "PNG"
    r.use_persistent_data = False
    sc.view_settings.view_transform = "AgX"
    sc.view_settings.look = "AgX - Medium High Contrast"
    mitad = .5 if os.environ.get("MITAD") else 0.      # los cuadros intermedios, para llegar a 60 por segundo
    for f in cuadros:
        t0 = time.time()
        c.seed = f % 5
        tomar((f + mitad) / FPS / P)
        t1 = time.time()
        r.filepath = str(Path(carpeta).resolve() / f"viaje_{f:04d}.png")
        bpy.ops.render.render(write_still=True)
        print(f"{f}: {t1 - t0:.1f} + {time.time() - t1:.1f} s", flush=True)


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("carpeta")
    ap.add_argument("--cuadros", default=f"0:{TOTAL}:1", help="desde:hasta:paso, o números separados por comas")
    ap.add_argument("--ancho", type=int, default=1080)
    ap.add_argument("--alto", type=int, default=1920)
    ap.add_argument("--muestras", type=int, default=32)
    a = ap.parse_args()
    Path(a.carpeta).mkdir(parents=True, exist_ok=True)
    q = range(*map(int, a.cuadros.split(":"))) if ":" in a.cuadros else list(map(int, a.cuadros.split(",")))
    calcular(a.carpeta, q, a.ancho, a.alto, a.muestras)
