#!/usr/bin/env python3
"""Escenas 3D fotorrealistas hechas solo con código (Blender como módulo: pip install bpy).

Uso:  python escenas3d.py ESCENA CARPETA [--desde 0] [--hasta 135] [--paso 1] [--ancho 720] [--alto 1280] [--muestras 28]

Escribe CARPETA/ESCENA_0000.png... Cada escena es una función que construye la geometría y devuelve
mover(t), con t de 0 a 1 a lo largo de los TOTAL fotogramas: cualquier trozo se puede calcular por separado.
El centro de interés va entre el 28 % y el 60 % de la altura (arriba va el rótulo y abajo los subtítulos).
"""
import argparse
import math
import random
import time
from pathlib import Path

TOTAL = 135          # 4,5 s a 30 fps
FUENTE = Path(__file__).resolve().parent / "fuentes" / "Inter-Black.otf"
ROJO, BLANCO, AZUL = (1, .04, .015), (1, .8, .58), (.03, .2, 1)
ESCENAS = {}


def escena(f):
    ESCENAS[f.__name__] = f
    return f


try:
    import bpy  # primero: bmesh y mathutils los trae él
    import bmesh
    from mathutils import Matrix, Vector
except ImportError:  # sin Blender solo se puede consultar NOMBRES
    bpy = None

NOMBRES = ("binario", "chip", "palancas", "orbes", "estados", "oblea", "bombillas", "neuronas",
           "memristor", "cerebro", "capas", "trio")


# ---------- Materiales ----------
def mat(col, metal=0.0, rough=.5, coat=0.0, var=0.0, bump=0.0, escala=40.0, **extra):
    """Material físico; var = variación de brillo (huellas, desgaste), bump = grano de la superficie."""
    m = bpy.data.materials.new("m")
    m.use_nodes = True
    n, l = m.node_tree.nodes, m.node_tree.links
    b = n["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*col, 1)
    b.inputs["Metallic"].default_value = metal
    b.inputs["Roughness"].default_value = rough
    b.inputs["Coat Weight"].default_value = coat
    for k, v in extra.items():
        b.inputs[k.replace("_", " ")].default_value = v
    if var or bump:
        tc, t = n.new("ShaderNodeTexCoord"), n.new("ShaderNodeTexNoise")
        t.inputs["Scale"].default_value, t.inputs["Detail"].default_value = escala, 8
        l.new(tc.outputs["Object"], t.inputs["Vector"])
        if var:
            r = n.new("ShaderNodeMapRange")
            r.inputs["To Min"].default_value, r.inputs["To Max"].default_value = max(.03, rough - var), min(1, rough + var)
            l.new(t.outputs[0], r.inputs["Value"])
            l.new(r.outputs[0], b.inputs["Roughness"])
        if bump:
            u = n.new("ShaderNodeBump")
            u.inputs["Strength"].default_value, u.inputs["Distance"].default_value = bump, .01
            l.new(t.outputs[0], u.inputs["Height"])
            l.new(u.outputs[0], b.inputs["Normal"])
    return m


def mat_luz():
    """Luz cuyo color e intensidad salen de cada objeto (obj.color = r, g, b, fuerza/100)."""
    m = bpy.data.materials.new("luz")
    m.use_nodes = True
    n, l = m.node_tree.nodes, m.node_tree.links
    b, o, x = n["Principled BSDF"], n.new("ShaderNodeObjectInfo"), n.new("ShaderNodeMath")
    x.operation, x.inputs[1].default_value = "MULTIPLY", 100
    b.inputs["Base Color"].default_value = (.03, .03, .035, 1)
    b.inputs["Roughness"].default_value = .25
    l.new(o.outputs["Color"], b.inputs["Emission Color"])
    l.new(o.outputs["Alpha"], x.inputs[0])
    l.new(x.outputs[0], b.inputs["Emission Strength"])
    return m


def mat_vidrio(tinte=(1, 1, 1), brillo=.06):
    """Vidrio fino: transparente de frente y reflectante en los bordes (sin ruido ni refracción cara)."""
    m = bpy.data.materials.new("vidrio")
    m.use_nodes = True
    n, l = m.node_tree.nodes, m.node_tree.links
    n.remove(n["Principled BSDF"])
    tr, gl, mx, fr = (n.new(x) for x in ("ShaderNodeBsdfTransparent", "ShaderNodeBsdfAnisotropic",
                                         "ShaderNodeMixShader", "ShaderNodeLayerWeight"))
    tr.inputs[0].default_value = (*tinte, 1)
    gl.inputs["Roughness"].default_value = brillo
    fr.inputs[0].default_value = .22
    l.new(fr.outputs["Fresnel"], mx.inputs[0])
    l.new(tr.outputs[0], mx.inputs[1])
    l.new(gl.outputs[0], mx.inputs[2])
    l.new(mx.outputs[0], n["Material Output"].inputs[0])
    return m


# ---------- Geometría (sin bpy.ops: mucho más rápido) ----------
_mallas = {}


def poner(datos, loc=(0, 0, 0), esc=(1, 1, 1), rot=(0, 0, 0), color=None, padre=None):
    o = bpy.data.objects.new("o", datos)
    o.location, o.scale, o.rotation_euler = loc, esc, rot
    if color:
        o.color = color
    o.parent = padre
    bpy.context.scene.collection.objects.link(o)
    return o


def _malla(clave, m, hacer, suave=False):
    clave = (*clave, m.as_pointer() if m else 0)
    if clave not in _mallas:
        bm, me = bmesh.new(), bpy.data.meshes.new("x")
        hacer(bm)
        bm.to_mesh(me)
        bm.free()
        if suave:
            for p in me.polygons:
                p.use_smooth = True
        me.materials.append(m)
        _mallas[clave] = me
    return _mallas[clave]


def caja(loc, tam, m, bisel=.015, **k):
    tam = tuple(round(x, 4) for x in tam)

    def hacer(bm):
        bmesh.ops.create_cube(bm, size=1, matrix=Matrix.Diagonal((*tam, 1)))
        if bisel:
            bmesh.ops.bevel(bm, geom=bm.edges[:], offset=min(bisel, min(tam) * .45), segments=3, profile=.5, affect="EDGES")
    return poner(_malla(("caja", tam, bisel), m, hacer), loc, **k)


def esfera(loc, r, m, **k):
    return poner(_malla(("esf", r), m, lambda bm: bmesh.ops.create_uvsphere(bm, u_segments=48, v_segments=24, radius=r), True), loc, **k)


def torno(loc, perfil, m, seg=64, **k):
    """Sólido de revolución: perfil = [(radio, z), ...]."""
    def hacer(bm):
        anillos = [[bm.verts.new((r * math.cos(2 * math.pi * i / seg), r * math.sin(2 * math.pi * i / seg), z))
                    for i in range(seg)] for r, z in perfil]
        for a, b in zip(anillos, anillos[1:]):
            for i in range(seg):
                bm.faces.new((a[i], a[(i + 1) % seg], b[(i + 1) % seg], b[i]))
        bmesh.ops.remove_doubles(bm, verts=bm.verts[:], dist=1e-5)
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    o = poner(_malla(("torno", tuple(perfil), seg), m, hacer, True), loc, **k)
    return o


def cilindro(loc, r, h, m, bisel=.03, **k):
    b = min(bisel, r * .4, h * .4)
    return torno(loc, [(0, -h / 2), (r - b, -h / 2), (r - b * .3, -h / 2 + b * .3), (r, -h / 2 + b), (r, h / 2 - b),
                       (r - b * .3, h / 2 - b * .3), (r - b, h / 2), (0, h / 2)], m, **k)


def tubo(puntos, r, m, radios=None, tipo="POLY", **k):
    c = bpy.data.curves.new("t", "CURVE")
    c.dimensions, c.bevel_depth, c.bevel_resolution, c.use_fill_caps = "3D", r, 3, True
    s = c.splines.new(tipo)
    if tipo == "NURBS":
        s.order_u, s.use_endpoint_u, c.resolution_u = 4, True, 6
    s.points.add(len(puntos) - 1)
    for i, (p, q) in enumerate(zip(s.points, puntos)):
        p.co = (*q, 1)
        p.radius = radios[i] if radios else 1
    c.materials.append(m)
    return poner(c, **k)


_textos = {}


def texto(t, loc, tam, m, grosor=.03, rot=(0, 0, 0), **k):
    clave = (t, tam, grosor, m.as_pointer())
    if clave not in _textos:
        c = bpy.data.curves.new("txt", "FONT")
        c.body, c.size, c.extrude, c.bevel_depth, c.bevel_resolution = t, tam, grosor, grosor * .25, 2
        c.align_x, c.align_y = "CENTER", "CENTER"
        c.font = bpy.data.fonts.load(str(FUENTE), check_existing=True)
        c.materials.append(m)
        _textos[clave] = c
    return poner(_textos[clave], loc, rot=rot, **k)


# ---------- Luz y cámara ----------
def foco(loc, tam, fuerza, col=(1, 1, 1), a=(0, 0, 0)):
    d = bpy.data.lights.new("a", "AREA")
    d.size, d.energy, d.color = tam, fuerza, col
    o = poner(d, loc)
    o.rotation_euler = (Vector(a) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
    return o


def ambiente(col, fuerza=1.0):
    w = bpy.data.worlds.new("w")
    bpy.context.scene.world = w
    w.use_nodes = True
    f = w.node_tree.nodes["Background"]
    f.inputs[0].default_value, f.inputs[1].default_value = (*col, 1), fuerza


def camara(lente=58, apertura=.2):
    c = bpy.data.cameras.new("c")
    o = poner(c)
    c.lens, c.dof.use_dof, c.dof.aperture_fstop = lente, True, apertura
    bpy.context.scene.camera = o

    def mirar(desde, a, enfoque=None):
        o.location = desde
        o.rotation_euler = (Vector(a) - Vector(desde)).to_track_quat("-Z", "Y").to_euler()
        c.dof.focus_distance = (Vector(enfoque or a) - Vector(desde)).length
    return mirar


def orbita(ang, radio, z):
    return radio * math.cos(math.radians(ang)), radio * math.sin(math.radians(ang)), z


def suave(x):
    x = min(max(x, 0), 1)
    return x * x * (3 - 2 * x)


def punto(p, u):
    """Punto a una fracción u (0-1) del recorrido p."""
    largos = [math.dist(a, b) for a, b in zip(p, p[1:])]
    s = u * sum(largos)
    for a, b, q in zip(p, p[1:], largos):
        if s <= q:
            return tuple(i + (j - i) * s / q for i, j in zip(a, b))
        s -= q
    return tuple(p[-1])


# ---------- Escenas ----------
@escena
def binario():
    """Fichas negras con 0 apagado y 1 encendido que giran: solo dos estados."""
    rnd = random.Random(3)
    negro, luz = mat((.012, .013, .016), 0, .22, coat=.8, var=.1, escala=9), mat_luz()
    gris = mat((.16, .18, .21), .8, .35)
    caja((0, 0, -1.3), (30, 40, .2), mat((.01, .012, .016), 0, .3), 0)
    fichas = []
    for i in range(-5, 6):
        for j in range(-5, 11):
            e = poner(None, (i * 1.08, j * 1.08, 0))
            caja((0, 0, 0), (1, 1, .22), negro, .06, padre=e)
            texto("0", (0, 0, .115), .82, gris, .008, padre=e)
            texto("1", (0, 0, -.115), .82, luz, .008, rot=(math.pi, 0, 0), color=(.12, .5, 1, .09), padre=e)
            fichas.append((e, rnd.random() < .45, rnd.uniform(.03, 1.5), rnd.uniform(.03, 1.5)))
    foco((-6, 9, 7), 6, 520, (.6, .75, 1))
    foco((7, -2, 5), 3, 160, (1, .75, .5))
    ambiente((.012, .018, .03))
    mirar = camara(45, .22)

    def mover(t):
        for e, uno, a, b in fichas:
            giro = (1 if uno else 0) + suave((t - a) / .13) + suave((t - b) / .13)
            e.rotation_euler.x = math.pi * giro
        mirar((1.6 - 1.6 * t, -6.3 + 1.3 * t, 5.7 - .5 * t), (.1, .1 + 1.1 * t, 0), (.1, .5 + 1.1 * t, .1))
    return mover


def _placa(rnd, paleta, compacta=False):
    """Placa base con chip central. Devuelve los recorridos de las pistas."""
    mascara = mat((.004, .022, .016), 0, .32, coat=.6, var=.12, bump=.12, escala=30)
    pista, oro = mat((.012, .07, .045), .35, .3, coat=.6), mat((1, .62, .22), 1, .22, var=.1, escala=60)
    estano, epoxi = mat((.75, .76, .78), 1, .28, var=.12, escala=80), mat((.012, .012, .014), 0, .5, var=.12, bump=.35, escala=220)
    tapa, ceramica = mat((.62, .63, .66), 1, .27, var=.1, bump=.05, escala=50), mat((.32, .2, .11), 0, .45)
    negro, sustrato = mat((.02, .02, .022), 0, .4), mat((.01, .05, .03), 0, .35, coat=.5)
    caja((0, 0, -.1), (26, 26, .2), mascara, 0)
    caja((0, 0, .10), (4.4, 4.4, .18), sustrato)
    caja((0, 0, .32), (3.5, 3.5, .28), tapa, .07)
    caja((0, 0, .462), (2.5, 2.5, .012), tapa, .004)
    recorridos = []
    for lado in range(4):
        for k in range(17):
            a = -2 + k * .25
            s, fan, e1 = (1 if a >= 0 else -1), abs(a) * .9, 2.7 + (2 - abs(a)) * .55
            p = [(a, 2.2), (a, e1), (a + s * fan, e1 + fan), (a + s * fan, 12.5)]
            for _ in range(lado):
                p = [(-y, x) for x, y in p]
            recorridos.append(p)
            tubo([(x, y, 0) for x, y in p], .035, pista, loc=(0, 0, .004), esc=(1, 1, .35))
            caja((*p[0], .03), (.12, .12, .05), oro, .02)
    usados = []
    for _ in range(900):
        x, y, t = rnd.uniform(-9, 9), rnd.uniform(-9, 9), rnd.random()
        r = .95 if t < .05 else .62 if t < .14 else .34
        if max(abs(x), abs(y)) < 3.3 or any((x - a) ** 2 + (y - b) ** 2 < (r + q) ** 2 for a, b, q in usados):
            continue
        usados.append((x, y, r))
        if r == .95:
            caja((x, y, .17), (1.05, 1.05, .2), epoxi, .02)
            for s in (-1, 1):
                for j in range(7):
                    q = -.42 + j * .14
                    caja((x + s * .6, y + q, .07), (.2, .06, .04), estano, .01)
                    caja((x + q, y + s * .6, .07), (.06, .2, .04), estano, .01)
        elif r == .62:
            cilindro((x, y, .42), .42, .75, tapa, .06)
            caja((x, y, .04), (.92, .92, .08), negro, .03)
        else:
            g = (0, 0, rnd.choice((0, math.pi / 2)))
            e = poner(None, (x, y, .08), rot=g)
            caja((0, 0, 0), (.3, .17, .14), rnd.choice((ceramica, ceramica, negro)), .012, padre=e)
            for s in (-1, 1):
                caja((s * .17, 0, 0), (.08, .18, .15), estano, .015, padre=e)
    return recorridos


@escena
def chip():
    """Chip sobre su placa con pulsos de tres colores."""
    rnd, luz = random.Random(4), mat_luz()
    pulsos = []
    for p in _placa(rnd, None):
        for r in range(2):
            c, f = rnd.choice(((ROJO, .38), (BLANCO, .26), (AZUL, .5)))
            pulsos.append((esfera((0, 0, 0), .062, luz, esc=(1, 1, .7), color=(*c, f)), p, rnd.random() / 2 + r * .5, rnd.uniform(.3, .55)))
    foco((-7, 6, 6), 4, 420, (.62, .78, 1))
    foco((8, 3, 4), 2.5, 260, (1, .72, .45))
    foco((0, 10, 5), 6, 260, (.75, .85, 1))
    ambiente((.01, .014, .022))
    mirar = camara(58, .16)

    def mover(t):
        for o, p, fase, v in pulsos:
            o.location = (*punto(p, (fase + v * t) % 1), .06)
        mirar(orbita(-118 + 24 * t, 10.8 - 1.6 * t, 6.1 - 1.2 * t), (0, -.6, .2), (0, -1.7, .4))
    return mover


@escena
def palancas():
    """Panel de ordenador antiguo con interruptores de tres posiciones."""
    rnd, luz = random.Random(11), mat_luz()
    panel = mat((.1, .125, .12), .1, .5, coat=.25, var=.16, bump=.3, escala=14)
    cromo, bronce = mat((.8, .8, .82), 1, .16, var=.08, escala=25), mat((.55, .38, .17), 1, .3, var=.12, escala=30)
    blanco = mat((.75, .72, .62), 0, .55)
    caja((0, 0, -.15), (16, 22, .3), panel, .05)
    mandos = []
    for i in range(-2, 3):
        for j in range(-3, 5):
            x, y = i * 1.75, j * 2.3
            cilindro((x, y, .05), .42, .1, bronce, .03)
            cilindro((x, y, .13), .27, .12, cromo, .04, seg=6)
            e = poner(None, (x, y, .16))
            torno((0, 0, 0), [(0, -.05), (.09, 0), (.1, .3), (.15, .72), (.185, .86), (.17, .98), (.09, 1.05), (0, 1.06)], cromo, padre=e)
            for s, r in ((-1, "−"), (0, "0"), (1, "+")):
                texto(r, (x + s * .52, y + .64, .003), .4, blanco, .003)
            cilindro((x, y + 1.05, .03), .17, .08, cromo, .02)
            b = esfera((x, y + 1.05, .06), .115, luz)
            estados = [rnd.choice((-1, 0, 1))]
            for _ in range(3):
                estados.append(rnd.choice([v for v in (-1, 0, 1) if v != estados[-1]]))
            mandos.append((e, b, estados, [rnd.uniform(.05, .3), rnd.uniform(.38, .62), rnd.uniform(.7, .95)]))
    for x in (-7.6, 7.6):
        for y in range(-10, 11, 4):
            cilindro((x, y, .02), .2, .08, bronce, .03)
    foco((-5, 5, 6), 3, 480, (1, .8, .56))
    foco((6, -3, 5), 2, 120, (.6, .75, 1))
    foco((0, 12, 4), 5, 260, (1, .85, .65))
    ambiente((.02, .017, .013))
    mirar = camara(56, .16)

    def mover(t):
        for e, b, est, mom in mandos:
            v = est[0]
            for k, m in enumerate(mom):
                v += (est[k + 1] - est[k]) * suave((t - m) / .045)
            e.rotation_euler.y = math.radians(27) * v
            c = ROJO if v < -.5 else AZUL if v > .5 else BLANCO
            b.color = (*c, .1 * (.15 + .85 * min(1, abs(abs((v % 1) - .5)) * 2)))
        mirar((-2.1 + 1.5 * t, -7.2 + .9 * t, 7.2 - .7 * t), (0, .1 + .5 * t, .3), (0, 0, .8))
    return mover


@escena
def orbes():
    """Tres esferas de vidrio con luz: −1, 0 y +1."""
    luz, vidrio = mat_luz(), mat_vidrio()
    metal, suelo = mat((.7, .7, .73), 1, .2, var=.08, escala=20), mat((.012, .012, .015), 0, .12, coat=1, var=.07, escala=3)
    negro = mat((.02, .02, .023), .3, .35)
    caja((0, 0, -.1), (60, 60, .2), suelo, 0)
    nucleos = []
    for k, (c, r) in enumerate(((ROJO, "−1"), (BLANCO, "0"), (AZUL, "+1"))):
        x = (k - 1) * 1.9
        cilindro((x, 0, .35), .78, .7, negro, .05)
        cilindro((x, 0, .74), .6, .1, metal, .03)
        esfera((x, 0, 1.62), .88, vidrio)
        o = esfera((x, 0, 1.62), .3, luz)
        texto(r, (x, -.8, .33), .5, metal, .035, rot=(math.pi / 2, 0, 0))
        hilos = []
        for j in range(3):
            pts = [(.56 * math.cos(a) * math.cos(j * 1.05), .56 * math.cos(a) * math.sin(j * 1.05), .56 * math.sin(a))
                   for a in (2 * math.pi * i / 48 for i in range(49))]
            hilos.append(tubo(pts, .012, luz, loc=(x, 0, 1.62)))
        nucleos.append((o, hilos, c, k))
    foco((-6, 4, 14), 4, 900, (.7, .8, 1))
    foco((6, 3, 6), 3, 260, (1, .8, .6))
    foco((0, -9, 6), 5, 110)
    ambiente((.008, .01, .016))
    mirar = camara(43, .3)

    def mover(t):
        for o, hilos, c, k in nucleos:
            v = .35 + .65 * suave((t - .08 - k * .2) / .14)
            o.color = (*c, .16 * v * (1 + .1 * math.sin(20 * t + k)))
            for j, h in enumerate(hilos):
                h.color = (*c, .05 * v)
                h.rotation_euler = (t * 3 + j, t * 2.2 + k, t * 4)
        mirar((-2.4 + 4.8 * t, -13.2 + .8 * t, 3.3), (0, 0, .85), (0, -.6, 1.2))
    return mover


@escena
def estados():
    """Una pieza con dos huecos posibles frente a otra con tres."""
    luz, vidrio = mat_luz(), mat_vidrio((.93, .97, 1))
    metal, suelo = mat((.72, .72, .75), 1, .24, var=.1, escala=25), mat((.014, .014, .018), 0, .16, coat=1, var=.08, escala=3)
    negro = mat((.018, .018, .021), .4, .32, coat=.4)
    caja((0, 0, -.1), (60, 60, .2), suelo, 0)
    torres = []
    for x, n, cols in ((-1.35, 2, (BLANCO, AZUL)), (1.35, 3, (ROJO, BLANCO, AZUL))):
        caja((x, 0, .35), (2.3, 1.9, .7), negro, .08)
        texto(str(n), (x, -.97, .36), .62, metal, .035, rot=(math.pi / 2, 0, 0))
        luces = []
        for k in range(n):
            z = 1.3 + k * 1.15
            caja((x, 0, z), (1.75, 1.4, .92), vidrio, .1)
            luces.append((esfera((x, 0, z), .27, luz), cols[k]))
            caja((x, 0, z - .52), (1.9, 1.5, .08), metal, .03)
        caja((x, 0, 1.3 + n * 1.15 - .57), (1.9, 1.5, .08), metal, .03)
        torres.append((luces, n))
    foco((-6, 3, 8), 4, 420, (.68, .8, 1))
    foco((7, 1, 6), 3, 320, (1, .78, .55))
    foco((0, -10, 7), 5, 130)
    ambiente((.01, .012, .018))
    mirar = camara(46, .32)

    def mover(t):
        for luces, n in torres:
            pos = t * 6 % n
            for k, (o, c) in enumerate(luces):
                d = min(abs(pos - k - .5), n - abs(pos - k - .5))
                o.color = (*c, .003 + .17 * suave((.62 - d) / .2))
        mirar((2.6 - 5 * t, -13.6 + .5 * t, 4.3), (0, 0, 1.55), (0, -.7, 2))
    return mover


@escena
def oblea():
    """Oblea de silicio irisada con cientos de chips; una luz la recorre."""
    m = mat((.5, .5, .5), 1, .16)
    n, l = m.node_tree.nodes, m.node_tree.links
    b = n["Principled BSDF"]
    tc, geo, lw = n.new("ShaderNodeTexCoord"), n.new("ShaderNodeNewGeometry"), n.new("ShaderNodeLayerWeight")
    sep, hue, sumar = n.new("ShaderNodeSeparateXYZ"), n.new("ShaderNodeHueSaturation"), n.new("ShaderNodeMath")
    l.new(geo.outputs["Position"], sep.inputs[0])
    l.new(lw.outputs["Facing"], sumar.inputs[0])
    sumar.operation, sumar.inputs[1].default_value, sumar.inputs[2].default_value = "MULTIPLY_ADD", 1.7, 0
    mezcla = n.new("ShaderNodeMath")
    mezcla.operation, mezcla.inputs[1].default_value = "MULTIPLY_ADD", .085
    l.new(sep.outputs[0], mezcla.inputs[0])
    l.new(sumar.outputs[0], mezcla.inputs[2])
    frac = n.new("ShaderNodeMath")
    frac.operation = "FRACT"
    l.new(mezcla.outputs[0], frac.inputs[0])
    hue.inputs["Color"].default_value = (.95, .33, .3, 1)
    l.new(frac.outputs[0], hue.inputs["Hue"])
    # bloques de circuito dentro de cada chip
    vor = n.new("ShaderNodeTexVoronoi")
    vor.distance, vor.inputs["Scale"].default_value = "CHEBYCHEV", 15
    l.new(tc.outputs["Object"], vor.inputs["Vector"])
    osc = n.new("ShaderNodeMix")
    osc.data_type, osc.blend_type = "RGBA", "MULTIPLY"
    osc.inputs["Factor"].default_value = .55
    l.new(hue.outputs[0], osc.inputs["A"])
    bn = n.new("ShaderNodeRGBToBW")
    l.new(vor.outputs["Color"], bn.inputs[0])
    l.new(bn.outputs[0], osc.inputs["B"])
    l.new(osc.outputs["Result"], b.inputs["Base Color"])
    rr = n.new("ShaderNodeMapRange")
    rr.inputs["To Min"].default_value, rr.inputs["To Max"].default_value = .1, .32
    l.new(bn.outputs[0], rr.inputs["Value"])
    l.new(rr.outputs[0], b.inputs["Roughness"])
    cilindro((0, 0, -.06), 9, .1, mat((.32, .33, .36), 1, .12), .03, seg=256)
    for i in range(-12, 13):
        for j in range(-12, 13):
            if math.hypot(i * .72, j * .72) < 8.4:
                caja((i * .72, j * .72, 0), (.67, .67, .03), m, .008)
    caja((0, 0, -1.2), (60, 60, .2), mat((.01, .011, .014), 0, .25, coat=.5), 0)
    a = foco((-6, 6, 5), 3, 120, (.85, .92, 1))
    foco((7, 7, 5), 4, 150, (1, .85, .7))
    foco((0, 12, 7), 7, 170, (.8, .88, 1))
    ambiente((.02, .024, .034))
    mirar = camara(55, .14)

    def mover(t):
        a.location = (-8 + 13 * t, 6, 4.5)
        a.rotation_euler = (Vector((0, 0, 0)) - a.location).to_track_quat("-Z", "Y").to_euler()
        mirar(orbita(-112 + 26 * t, 8.6 - .8 * t, 4.7 - .7 * t), (0, 0, 0), (0, -.9, 0))
    return mover


def _bombilla(x, y, luz, vidrio, metal, negro, esc=1.0):
    e = poner(None, (x, y, 0), (esc,) * 3)
    perfil = [(.34, .62), (.35, .8), (.42, 1.05), (.62, 1.4), (.8, 1.75), (.86, 2.1), (.8, 2.45), (.62, 2.75), (.35, 2.93), (0, 2.98)]
    fino = []
    for p, q in zip(perfil, perfil[1:]):
        fino += [(p[0] + (q[0] - p[0]) * k / 3, p[1] + (q[1] - p[1]) * k / 3) for k in range(3)]
    for _ in range(3):
        fino = [fino[0]] + [tuple((a[i] + 2 * b[i] + c[i]) / 4 for i in (0, 1)) for a, b, c in zip(fino, fino[1:], fino[2:])] + [fino[-1]]
    torno((0, 0, 0), [*fino, (0, fino[-1][1] + .01)], vidrio, padre=e)
    rosca = [(.3, .05)]
    for k in range(5):
        rosca += [(.35, .1 + k * .1), (.31, .15 + k * .1)]
    torno((0, 0, 0), [(0, .04), *rosca, (.36, .62), (.33, .68)], metal, padre=e)
    cilindro((0, 0, .02), .2, .06, negro, .01, padre=e)
    torno((0, 0, 0), [(.12, .6), (.1, 1.0), (.05, 1.25), (0, 1.27)], vidrio, padre=e)
    for s in (-1, 1):
        tubo([(s * .05, 0, .9), (s * .07, 0, 1.3), (s * .3, 0, 1.95)], .012, metal, padre=e)
    return e


@escena
def bombillas():
    """Cinco bombillas: apagada, tres intensidades intermedias y encendida."""
    luz, vidrio = mat_luz(), mat_vidrio()
    metal, negro = mat((.78, .62, .36), 1, .25, var=.1, escala=30), mat((.02, .02, .02), 0, .4)
    caja((0, 0, -.1), (60, 60, .2), mat((.05, .026, .014), 0, .3, coat=.6, var=.14, bump=.25, escala=5), 0)
    filam = []
    for k in range(5):
        x, y = (k - 2) * .8, (2 - k) * 1.5
        e = _bombilla(x, y, luz, vidrio, metal, negro, .8)
        cilindro((x, y, -.02), .5, .1, metal, .03)
        pts = [(-.3 + .6 * i / 140, .035 * math.cos(i * .9), 1.95 + .035 * math.sin(i * .9) + .07 * math.sin(math.pi * i / 140)) for i in range(141)]
        f = tubo(pts, .011, luz, padre=e)
        d = bpy.data.lights.new("p", "POINT")
        d.shadow_soft_size, d.color = .12, (1, .6, .27)
        filam.append((f, d, k / 4))
        poner(d, (x, y, 1.6))
    foco((-6, 5, 13), 4, 480, (.55, .7, 1))
    foco((6, 5, 5), 3, 90, (.6, .75, 1))
    ambiente((.006, .008, .013))
    mirar = camara(46, .6)

    def mover(t):
        for f, d, nivel in filam:
            v = nivel * suave((t - .05 - nivel * .35) / .25)
            v *= 1 + .03 * math.sin(40 * t + nivel * 9)
            f.color = (1, .42 + .2 * v, .12 + .22 * v, .003 + .65 * v ** 3.2)
            d.energy = 150 * v ** 2.6
        mirar((-1.6 + 1.8 * t, -13.2 + .9 * t, 5.6), (0, 0, .75), (0, 0, 1.5))
    return mover


def _rama(rnd, p, d, largo, r, nivel, ramas):
    pts, rad = [p], [r]
    for i in range(7):
        d = (d + Vector([rnd.gauss(0, .2) for _ in range(3)])).normalized()
        p = p + d * largo / 7
        pts.append(p)
        rad.append(r * (1 - .55 * (i + 1) / 7))
    ramas.append((pts, rad))
    if nivel:
        for _ in range(2 if nivel > 1 else 3):
            d2 = (d + Vector([rnd.gauss(0, .6) for _ in range(3)])).normalized()
            _rama(rnd, p, d2, largo * rnd.uniform(.62, .85), rad[-1], nivel - 1, ramas)


def _neurona(rnd, centro, esc, carne, nucleo, brazos=7, nivel=3, padre=None, plano=.55):
    ramas = []
    for k in range(brazos):
        a = 2 * math.pi * k / brazos + rnd.uniform(-.25, .25)
        d = Vector((math.cos(a), math.sin(a) * .8, rnd.uniform(-plano, plano) + .25 * math.sin(a))).normalized()
        _rama(rnd, centro + d * .2 * esc, d, rnd.uniform(1.1, 1.6) * esc, .1 * esc, nivel, ramas)
    for pts, rad in ramas:
        tubo(pts, 1, carne, rad, "NURBS", padre=padre)
    esfera(centro, .3, carne, esc=(esc * 1.1, esc, esc), padre=padre)
    esfera(centro, .3, nucleo, esc=(esc * .5,) * 3, padre=padre)
    return ramas


def _mat_carne(col, brillo):
    """Tejido translúcido con borde luminoso, como en microscopía."""
    m = mat(col, 0, .38, coat=.4, var=.1, bump=.5, escala=9)
    n, l = m.node_tree.nodes, m.node_tree.links
    b, lw, x = n["Principled BSDF"], n.new("ShaderNodeLayerWeight"), n.new("ShaderNodeMath")
    lw.inputs[0].default_value = .35
    x.operation, x.inputs[1].default_value = "MULTIPLY", brillo
    l.new(lw.outputs["Facing"], x.inputs[0])
    l.new(x.outputs[0], b.inputs["Emission Strength"])
    b.inputs["Emission Color"].default_value = (*col, 1)
    return m


@escena
def neuronas():
    """Red de neuronas con impulsos eléctricos recorriendo las ramas."""
    rnd, luz = random.Random(8), mat_luz()
    carne = _mat_carne((.1, .3, .75), 1.1)
    todas = _neurona(rnd, Vector((0, 0, 0)), 1.25, carne, luz, 8, 3)
    for c, s in (((-3.2, 3.2, 2.6), .95), ((3.3, 2.6, -1.8), 1), ((2.4, 6.5, 3.4), 1), ((-3.8, 5, -2.8), 1.1),
                 ((.3, 9, .5), 1.2), ((-2.4, -2.6, -3.6), .6)):
        todas += _neurona(rnd, Vector(c), s, carne, luz, 6, 2)
    for o in bpy.data.objects:
        if o.type == "MESH" and o.data.materials and o.data.materials[0] == luz:
            o.color = (1, .35, .08, .05)
    pulsos = []
    for pts, _ in todas:
        if rnd.random() < .75:
            pulsos.append((esfera((0, 0, 0), .05, luz, color=(1, .45, .1, .3)), [tuple(p) for p in pts], rnd.random(), rnd.uniform(1, 2)))
    foco((-6, -4, 6), 4, 260, (.5, .7, 1))
    foco((6, 3, 4), 3, 320, (.9, .35, .8))
    foco((0, 10, -5), 6, 300, (.2, .5, 1))
    ambiente((.004, .008, .02))
    mirar = camara(52, .2)

    def mover(t):
        for o, p, fase, v in pulsos:
            u = (fase + v * t) % 1
            o.location = punto(p, u)
            o.scale = (.4 + .9 * math.sin(math.pi * u),) * 3
        mirar(orbita(-104 + 26 * t, 10.4 - 1.2 * t, 1.2), (0, 0, -.55), (0, -.5, 0))
    return mover


@escena
def memristor():
    """Rejilla de memristores: hilos cruzados y, en cada cruce, un punto que guarda un valor continuo."""
    rnd, luz = random.Random(5), mat_luz()
    cobre, plata = mat((.95, .46, .24), 1, .22, var=.1, bump=.08, escala=18), mat((.78, .8, .84), 1, .2, var=.1, bump=.08, escala=18)
    oxido = mat((.02, .022, .03), 0, .3, coat=.6)
    caja((0, 0, -.5), (40, 40, .6), mat((.012, .016, .028), 0, .22, coat=.8, var=.1, escala=6), 0)
    n = 7
    for i in range(-n, n + 1):
        caja((0, i * 1.0, 0), (22, .5, .24), cobre, .05)
        caja((i * 1.0, 0, .98), (.5, 22, .24), plata, .05)
    celdas = []
    for i in range(-n, n + 1):
        for j in range(-n, n + 1):
            cilindro((i, j, .22), .2, .2, oxido, .02, seg=32)
            o = cilindro((i, j, .52), .19, .4, luz, .03, seg=32)
            cilindro((i, j, .79), .2, .14, oxido, .02, seg=32)
            celdas.append((o, rnd.random(), rnd.random(), rnd.uniform(.5, 1.5)))
    foco((-7, 6, 7), 4, 520, (.62, .78, 1))
    foco((8, 1, 5), 3, 300, (1, .75, .5))
    foco((0, 12, 6), 6, 420, (.8, .88, 1))
    ambiente((.012, .015, .024))
    mirar = camara(55, .17)

    def mover(t):
        for o, a, b, v in celdas:
            s = .5 + .5 * math.sin(2 * math.pi * (b + v * t))
            f = a * .5 + s * .5
            o.color = (1, .16 + .4 * f, .02 + .12 * f, .008 + .16 * f ** 2.2)
        mirar(orbita(-122 + 22 * t, 7.6 - .8 * t, 4.7 - .8 * t), (0, 0, .4), (0, -.9, .9))
    return mover


@escena
def cerebro():
    """Una sola bombilla con una neurona viva dentro: la mente que funciona con 20 vatios."""
    rnd, luz, vidrio = random.Random(21), mat_luz(), mat_vidrio()
    metal, negro = mat((.78, .62, .36), 1, .25, var=.1, escala=30), mat((.02, .02, .02), 0, .4)
    caja((0, 0, -.1), (60, 60, .2), mat((.05, .026, .014), 0, .3, coat=.6, var=.14, bump=.25, escala=5), 0)
    e = _bombilla(0, 0, luz, vidrio, metal, negro, 1.7)
    cilindro((0, 0, -.02), .95, .12, metal, .04)
    texto("20 W", (0, -1.55, .24), .5, metal, .04, rot=(math.radians(62), 0, 0))
    centro = poner(None, (0, 0, 2.08), padre=e)
    ramas = _neurona(rnd, Vector((0, 0, 0)), .22, _mat_carne((1, .42, .16), 3.2), luz, 9, 2, centro, 1.1)
    for o in bpy.data.objects:
        if o.type == "MESH" and o.parent == centro and o.data.materials[0] == luz:
            o.color = (1, .6, .25, .4)
    pulsos = [(esfera((0, 0, 0), .014, luz, color=(1, .7, .35, .7), padre=centro), [tuple(p) for p in pts], rnd.random(), rnd.uniform(1, 2.2))
              for pts, _ in ramas]
    foco((0, -7, 3), 1.5, 45, (1, .8, .6), (0, -1.5, 0))
    d = bpy.data.lights.new("p", "POINT")
    d.shadow_soft_size, d.color = .3, (1, .55, .22)
    poner(d, (0, 0, 3.55))
    foco((-6, 5, 7), 4, 220, (.5, .68, 1))
    foco((6, 5, 6), 3, 140, (.6, .75, 1))
    ambiente((.006, .008, .013))
    mirar = camara(58, .3)

    def mover(t):
        for o, p, fase, v in pulsos:
            u = (fase + v * t) % 1
            o.location = punto(p, u)
        centro.rotation_euler.z = 1.1 * t
        d.energy = 150 * (.85 + .15 * math.sin(9 * t))
        mirar((-2.2 + 3.2 * t, -14.5 + 1.6 * t, 3.6), (0, 0, 1.9), (0, -.3, 3))
    return mover


@escena
def capas():
    """Chip de muchas plantas, como un rascacielos, con luz subiendo entre capas."""
    rnd, luz = random.Random(17), mat_luz()
    vidrio, metal = mat_vidrio((.8, .9, 1), .08), mat((.72, .73, .77), 1, .22, var=.1, escala=30)
    oro, negro = mat((1, .62, .22), 1, .22), mat((.014, .016, .022), .3, .28, coat=.6, var=.1, escala=8)
    caja((0, 0, -.1), (60, 60, .2), mat((.01, .012, .017), 0, .14, coat=1, var=.07, escala=3), 0)
    caja((0, 0, .15), (4.6, 4.6, .3), negro, .08)
    n, h = 8, .78
    for k in range(n):
        z = .7 + k * h
        caja((0, 0, z), (3.7, 3.7, .1), negro, .03)
        caja((0, 0, z + .075), (3.9, 3.9, .03), vidrio, .01)
        for _ in range(26):
            x, y = rnd.randrange(-7, 8) * .23, rnd.randrange(-7, 8) * .23
            caja((x, y, z + .1), (rnd.choice((.2, .4, .62)), rnd.choice((.2, .4)), .07), rnd.choice((metal, negro, oro)), .012)
        for s in (-1, 1):
            for j in range(9):
                caja((-1.6 + j * .4, s * 1.86, z), (.12, .05, .05), luz, .01, color=(*(AZUL, BLANCO, ROJO)[k % 3], .1))
                caja((s * 1.86, -1.6 + j * .4, z), (.05, .12, .05), luz, .01, color=(*(AZUL, BLANCO, ROJO)[k % 3], .1))
    caja((0, 0, .7 + n * h - .3), (3.9, 3.9, .16), metal, .05)
    vias, alto = [], n * h - .05
    for x in (-1.5, -.75, 0, .75, 1.5):
        for y in (-1.5, -.75, 0, .75, 1.5):
            cilindro((x, y, alto / 2 + .2), .035, alto, oro, .005, seg=16)
            for r in range(2):
                vias.append((esfera((x, y, 0), .075, luz, esc=(1, 1, 2.2), color=(*rnd.choice((ROJO, BLANCO, AZUL)), .4)), rnd.random() + r * .5, rnd.uniform(.7, 1.4)))
    foco((-7, 3, 9), 4, 560, (.62, .78, 1))
    foco((7, 0, 7), 3, 420, (1, .74, .5))
    foco((0, -9, 9), 5, 420)
    ambiente((.01, .013, .022))
    mirar = camara(44, .35)

    def mover(t):
        for o, fase, v in vias:
            o.location.z = .4 + alto * ((fase + v * t) % 1)
        mirar(orbita(-128 + 34 * t, 14.6 - .8 * t, 4.4 + 3.2 * t), (0, 0, 2.6), (0, -1.2, 3.6))
    return mover


@escena
def trio():
    """Cubo de luces (binario), metal líquido (analógico) y cristal (cuántico) unidos por la luz."""
    rnd, luz = random.Random(2), mat_luz()
    negro, metal = mat((.014, .014, .018), .3, .25, coat=.8), mat((.72, .73, .77), 1, .22, var=.1, escala=30)
    caja((0, 0, -.1), (60, 60, .2), mat((.012, .012, .016), 0, .13, coat=1, var=.07, escala=3), 0)
    sitios = [(-1.6, -.6), (1.6, -.6), (0, 2)]
    for x, y in sitios:
        cilindro((x, y, .3), 1.15, .6, negro, .06)
        cilindro((x, y, .63), .95, .06, metal, .02)
    # binario
    cubo = poner(None, (*sitios[0], 1.75))
    caja((0, 0, 0), (1.35, 1.35, 1.35), negro, .06, padre=cubo)
    leds = []
    for eje in range(3):
        for s in (-1, 1):
            for a in range(5):
                for b in range(5):
                    p = [(a - 2) * .25, (b - 2) * .25]
                    p.insert(eje, s * .675)
                    q = [.13, .13]
                    q.insert(eje, .03)
                    leds.append((caja(p, q, luz, .008, padre=cubo), rnd.random(), rnd.randrange(4, 9)))
    # analógico: esfera de metal líquido que ondula
    liquido = bpy.data.objects.new("liq", bpy.data.meshes.new("liq"))
    bpy.context.scene.collection.objects.link(liquido)
    bm = bmesh.new()
    bmesh.ops.create_icosphere(bm, subdivisions=6, radius=.86)
    bm.to_mesh(liquido.data)
    bm.free()
    liquido.location = (*sitios[1], 1.85)
    liquido.data.materials.append(mat((1, .66, .3), 1, .14))
    for p in liquido.data.polygons:
        p.use_smooth = True
    base = [v.co.copy() for v in liquido.data.vertices]
    # cuántico: cristal con núcleo de luz y anillos
    cristal = poner(None, (*sitios[2], 2.15))
    g = _malla(("cristal",), mat((.6, .75, 1), 0, .03, Transmission_Weight=1.0, IOR=1.45),
               lambda bm: bmesh.ops.create_icosphere(bm, subdivisions=1, radius=1))
    poner(g, esc=(.95, .95, 1.25), padre=cristal)
    esfera((0, 0, 0), .2, luz, color=(.45, .2, 1, .5), padre=cristal)
    anillos = [tubo([(1.35 * math.cos(a), 1.35 * math.sin(a), 0) for a in (2 * math.pi * i / 96 for i in range(97))], .018, luz,
                    color=(.4, .25, 1, .12), padre=cristal) for _ in range(2)]
    # la luz que los une
    pulsos = []
    for i in range(3):
        a, b = sitios[i], sitios[(i + 1) % 3]
        tubo([(*a, .03), (*b, .03)], .03, luz, color=(.25, .5, 1, .02))
        for r in range(4):
            pulsos.append((esfera((0, 0, 0), .06, luz, color=(*(ROJO, BLANCO, AZUL)[i], .5)), [(*a, .06), (*b, .06)], r / 4))
    foco((-7, 3, 8), 4, 560, (.62, .78, 1))
    foco((7, 2, 7), 3, 460, (1, .74, .5))
    foco((0, -9, 8), 6, 420, (.9, .92, 1))
    foco((6, -5, 3), 4, 220, (1, .85, .7), (1.6, -.6, 1.8))
    foco((-1, -6, 5), 2, 120, (.7, .85, 1), (1.6, -.6, 1.8))
    ambiente((.012, .015, .024))
    mirar = camara(49, .4)

    def mover(t):
        for o, fase, v in leds:
            uno = (int(t * v + fase * 7) * 7919 + int(fase * 1e6)) % 2
            o.color = (.12, .5, 1, .13 if uno else .0005)
        cubo.rotation_euler.z = .5 + .7 * t
        co = []
        for v in base:
            d = v.normalized()
            r = 1 + .07 * math.sin(5 * d.x + 9 * t) + .06 * math.sin(6 * d.z - 11 * t + 2 * d.y) + .04 * math.sin(9 * d.y + 8 * t)
            co.extend(v * r)
        liquido.data.vertices.foreach_set("co", co)
        liquido.data.update()
        cristal.rotation_euler.z = 1.3 * t
        cristal.location.z = 2.15 + .08 * math.sin(6 * t)
        for k, a in enumerate(anillos):
            a.rotation_euler = (1.1 + 2 * t, .5 + k * 1.3 + 1.5 * t, 0)
        for o, p, fase in pulsos:
            o.location = punto(p, (fase + 1.2 * t) % 1)
        mirar((-3 + 5.5 * t, -14.4 + .6 * t, 6.1), (0, .2, 1.1), (0, -.7, 1.8))
    return mover


# ---------- Cálculo ----------
def calcular(nombre, carpeta, fotogramas, ancho, alto, muestras):
    t0 = time.time()
    bpy.ops.wm.read_factory_settings(use_empty=True)
    _mallas.clear()
    _textos.clear()
    sc = bpy.context.scene
    mover = ESCENAS[nombre]()
    r, c = sc.render, sc.cycles
    r.engine = "CYCLES"
    c.device, c.samples, c.use_denoising, c.denoiser = "CPU", muestras, True, "OPENIMAGEDENOISE"
    c.use_adaptive_sampling, c.max_bounces, c.transparent_max_bounces, c.sample_clamp_indirect = True, 6, 16, 6
    c.caustics_reflective = c.caustics_refractive = False
    r.resolution_x, r.resolution_y, r.resolution_percentage, r.use_persistent_data = ancho, alto, 100, True
    r.image_settings.file_format = "PNG"
    sc.view_settings.view_transform = "AgX"
    sc.view_settings.look = "AgX - Medium High Contrast"
    print(f"{nombre}: escena lista en {time.time() - t0:.0f} s", flush=True)
    for f in fotogramas:
        t0 = time.time()
        mover(f / TOTAL)
        r.filepath = str(Path(carpeta).resolve() / f"{nombre}_{f:04d}.png")
        bpy.ops.render.render(write_still=True)
        print(f"{nombre} {f}: {time.time() - t0:.1f} s", flush=True)


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("escena", help="una escena, varias separadas por comas, o 'todas'")
    ap.add_argument("carpeta")
    ap.add_argument("--desde", type=int, default=0)
    ap.add_argument("--hasta", type=int, default=TOTAL)
    ap.add_argument("--paso", type=int, default=1)
    ap.add_argument("--ancho", type=int, default=720)
    ap.add_argument("--alto", type=int, default=1280)
    ap.add_argument("--muestras", type=int, default=28)
    a = ap.parse_args()
    Path(a.carpeta).mkdir(parents=True, exist_ok=True)
    for e in (NOMBRES if a.escena == "todas" else a.escena.split(",")):
        calcular(e, a.carpeta, range(a.desde, a.hasta, a.paso), a.ancho, a.alto, a.muestras)
