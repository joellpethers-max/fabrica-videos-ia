#!/usr/bin/env python3
"""Análisis biomecánico del running en 3D: pierna transparente con huesos, gemelo, sóleo y tendón de Aquiles; después, la cadera.

Uso: python biomec3d.py CARPETA --cuadros 0:270:1 [--ancho 810 --alto 1440 --muestras 16]
     python biomec3d.py CARPETA --puntos     escribe biomec.json: dónde cae cada articulación en la pantalla (para dibujar ángulos)
"""
import argparse
import json
import math
import time
from pathlib import Path

import numpy as np

import sala3d as SA
import viaje3d as V
from formas3d import cable, esfera, ruido, tri

PULSOS, FPS, P = 12, 30, .75
TOTAL = int(PULSOS * P * FPS)
CORTE = 6                     # hasta acá la pierna de cerca; después, la cadera


def talones(b):
    """1 = talón abajo. Las dos piernas se turnan: baja y sube en dos pulsos."""
    w = .5 - .5 * math.cos(math.pi * b)
    return float(V.sua(w, .06, .88))


def pose(b, _=None):
    w = talones(b)
    mece = float(V.sua(b, 6, .3) * (1 - V.sua(b, 8.7, .4)))            # el error: la cadera se hamaca con cada pierna
    s = math.sin(math.pi * (b - .5)) * mece
    x = .475
    q = dict(cad=np.array((x, .045 * s, .755)), hom=np.array((x - .50, 0, .765)), s=s)
    for n, y, k in (("a", -.095, w), ("b", .095, 1 - w)):
        bola = SA.BARRA + (-.030, y, .030)
        an = float(V.mez(math.radians(206), math.radians(284), k))
        tob = bola + .150 * np.array((math.cos(an), 0, math.sin(an))) + (-.03, 0, 0)
        d = np.array((math.cos(an), 0, math.sin(an)))
        h = q["cad"] + (.02 + (.030 if n == "a" else -.030) * s, y * .95, (-.030 if n == "a" else .030) * s)
        r = SA.rodilla(h, tob)
        e = (tob - r) / np.linalg.norm(tob - r)
        nn = np.array((e[2], 0, -e[0]))
        q[n] = dict(h=h, r=r, t=tob, tal=tob + .040 * nn + .030 * d, bola=bola, ded=bola + (.028, 0, .058), k=k, e=e, nn=nn)
    return q


def huso(a, b, r, panza, n=60, m=26, corre=.42, chato=1.):
    """Vientre muscular entre dos puntos, con la panza corrida hacia el lado `panza`."""
    a, b = np.asarray(a, float), np.asarray(b, float)
    t = np.linspace(0, 1, n)
    g = np.sin(np.pi * t ** (math.log(.5) / math.log(corre))) ** 1.15
    c = a + (b - a) * t[:, None] + np.asarray(panza) * g[:, None]
    q, N, i = cable(c, .006 + r * g, m)
    q = q + N * (.0016 * np.sin(np.linspace(0, 2 * np.pi, m + 1)[None] * 9 + 6 * t[:, None]))[..., None]
    u = np.stack(np.broadcast_arrays(np.cos(np.linspace(0, 6.283, m + 1))[None], np.sin(np.linspace(0, 6.283, m + 1))[None], t[:, None] * .22), -1)
    return q, i, u


def pierna(E, q, n="a"):
    z = q[n]
    r, t, e, nn, k = z["r"], z["t"], z["e"], z["nn"], z["k"]
    lat = np.array((0, 1., 0))
    hueso = E.m("hueso", lambda: V.tejido("hueso", (.90, .80, .62), (.72, .58, .40), dens=0, relieve=.25, sss=.35, radio=.03, escala=9., mojado=.4))
    m1 = E.m("gem", lambda: V.tejido("gem", (.74, .085, .06), (.42, .03, .025), dens=0, tipo="musculo", relieve=.35, sss=.35, radio=.03, mojado=.6, color=True))
    ten = E.m("ten", lambda: V.tejido("ten", (.93, .86, .74), (.78, .66, .52), dens=0, relieve=.3, sss=.4, radio=.02, escala=8., mojado=.8))
    f = (r - z["h"]) / np.linalg.norm(r - z["h"])
    w = np.linspace(0, 1, 40)
    piezas = [cable(z["h"] + (r - z["h"]) * w[:, None], np.interp(w, [0, .12, .8, .93, 1], [.022, .017, .017, .030, .026]), 20)[::2]]
    piezas.append(cable(r + e * .022 + (t - r - e * .03) * w[:, None] - nn * .010, np.interp(w, [0, .06, .2, .85, 1], [.026, .029, .0145, .0125, .019]), 20)[::2])      # tibia
    piezas.append(cable(r + e * .045 + (t - r - e * .035) * w[:, None] + nn * .010 - lat * .024, np.interp(w, [0, .06, .2, .88, 1], [.010, .011, .0065, .007, .011]), 14)[::2])   # peroné
    s, _, ix = esfera(26, 34); s = s.reshape(-1, 3)

    def bola(c, ex, a, bb, cc):
        ex = np.asarray(ex, float) / np.linalg.norm(ex); ez = np.cross(ex, lat)
        p = s * (1 + .10 * ruido(s * .3 + c[0])[:, None])
        return c + p[:, :1] * a * ex + p[:, 1:2] * bb * lat + p[:, 2:] * cc * ez, ix
    piezas.append(bola(r - nn * .043 + e * .002, e, .021, .021, .011))                       # rótula
    pie = z["bola"] - t; pie = pie / np.linalg.norm(pie)
    piezas += [bola(t + pie * .004, pie, .027, .019, .019), bola(z["tal"], z["tal"] - t - pie * .02, .030, .020, .021), bola(t + pie * .045 - np.cross(pie, lat) * .0, pie, .026, .022, .015)]
    for i in range(4):
        y = (-.024 + .016 * i) * lat
        piezas.append(cable(np.array([t + pie * .055 + y * .7, t + pie * .10 + y, z["bola"] + y * 1.15 + (-.010, 0, .004)]), .0058, 12)[::2])
        piezas.append(cable(np.array([z["bola"] + y * 1.15 + (-.006, 0, .010), z["ded"] * .5 + z["bola"] * .5 + y * 1.2 + (-.010, 0, 0), z["ded"] + y * 1.2 + (-.018, 0, 0)]), .0052, 12)[::2])
    E.malla("huesos", *SA.junta(piezas), hueso)
    # gemelo (dos cabezas), sóleo y tendón de Aquiles hasta el hueso del talón
    ac = 1 - k                                                       # 1 = acortado, con el talón arriba
    union = r + e * (.215 - .012 * ac) + nn * .029
    for i, y in enumerate((-.020, .020)):
        a = r - f * .030 + nn * .016 + lat * y
        g, ix2, u = huso(a, union + lat * y * .35, .0205 + .0075 * ac, nn * (.011 + .010 * ac), corre=.40 - .03 * ac)
        c = np.ones((g.shape[0] * g.shape[1], 3)) * (1.0 + .55 * ac, 1.0 + .25 * ac, 1.0 + .1 * ac)
        E.malla(f"gemelo{i}", g, ix2, m1, u, c)
    g, ix2, u = huso(r + e * .075 + nn * .012, r + e * .315 + nn * .034, .021 + .004 * ac, nn * .012, corre=.45)
    E.malla("soleo", g, ix2, m1, u, np.ones((g.shape[0] * g.shape[1], 3)) * (.80, .62, .60))
    g, ix2, u = huso(r + e * .05 - nn * .024 - lat * .012, t - e * .05 - nn * .018, .012 + .003 * k, -nn * .007, corre=.32)
    E.malla("tibial", g, ix2, m1, u, np.ones((g.shape[0] * g.shape[1], 3)) * .85)
    w2 = np.linspace(0, 1, 26)[:, None]
    fin = z["tal"] + (z["tal"] - t) * .35
    c = (union - e * .03) * (1 - w2) + fin * w2 + nn * (.004 * np.sin(np.pi * w2))
    q2, _, ix3 = cable(c, np.interp(w2[:, 0], [0, .25, .8, 1], [.020, .0095, .0085, .012]), 18)
    E.malla("aquiles", q2, ix3, ten, np.stack(np.broadcast_arrays(np.linspace(0, 1, 19)[None] * 2, w2 * .6, 0.), -1))
    # vena profunda entre los músculos: la sangre avanza hacia el corazón cuando el gemelo aprieta
    c = np.array([t - e * .01 + nn * .016 + lat * .004, r + e * .30 + nn * .018 + lat * .006, r + e * .18 + nn * .014 + lat * .010, r + e * .06 + nn * .012 + lat * .006, r - f * .05 + nn * .018])
    from scipy.interpolate import CubicSpline
    c = CubicSpline(np.arange(5), c)(np.linspace(0, 4, 60))
    q3, _, ix4 = cable(c, .0075 - .0022 * ac * np.exp(-((np.linspace(0, 1, 60) - .5) / .22) ** 2), 16)
    E.malla("vena", q3, ix4, E.m("venaz", lambda: V.liso("venaz", (.13, .035, .20), .3, coat=.8, sss=.2)))


class Rayos:
    """Deja transparente la pierna de adelante de todo lo que dibuja la sala."""
    def __init__(self, E, q, on):
        self.E, self.q, self.on = E, q, on

    def __getattr__(self, k):
        return getattr(self.E, k)

    def malla(self, k, Pp, ix, m, U=None, C=None):
        if self.on and k in ("cue0", "cue1", "cue2", "aros"):
            Pp = np.asarray(Pp).reshape(-1, 3); ix = np.asarray(ix).reshape(-1, 3)
            c = Pp[ix].mean(1)
            corte = (self.q["a"]["h"][0] + self.q["a"]["r"][0]) / 2 - .002
            z = (c[:, 1] < -.004) & (c[:, 0] > corte)
            if k == "aros":
                z = z & (c[:, 0] > corte + .06)
            elif z.any():
                u, inv = np.unique(ix[z], return_inverse=True)
                self.E.malla("vid" + k, Pp[u], inv.reshape(-1, 3), self.E.m("vidrio", vidrio))
            u, inv = np.unique(ix[~z], return_inverse=True)
            col = None if C is None else np.asarray(C).reshape(-1, 3)[u]
            return self.E.malla(k, Pp[u], inv.reshape(-1, 3), m, C=col)
        return self.E.malla(k, Pp, ix, m, U, C)


def vidrio():
    """Piel de cristal: transparente de frente, con brillo y color en el contorno."""
    q = V.Nodos("vidrio")
    fr = q("LayerWeight", 1, Blend=.30)
    k = q.rampa(fr, .25, 1., .05, .72)
    b = q.b.inputs
    b["Base Color"].default_value, b["Roughness"].default_value, b["Coat Weight"].default_value = (1., .46, .16, 1), .25, 1.
    b["Emission Color"].default_value, b["Emission Strength"].default_value = (1., .50, .20, 1), .25
    s = q("MixShader", i0=k, i1=q("BsdfTransparent", Color=(1., .96, .92)), i2=q.b.outputs[0])
    return q.fin(s, (0, 0, 0), 0)


def camara(b, q):
    if b < CORTE:
        z = b / CORTE
        r, t = pose(0)["a"]["r"], pose(1)["a"]["t"]
        f = np.array((1.015, -.06, .845))
        return f + np.array((-.12 + .16 * z, -1.40, .12)), f, (.12, 0, 1.), 42
    z = (b - CORTE) / 6
    f = np.array((.62, 0, .82))
    return np.array((2.55 - .12 * z, -1.35, 2.15)), f, (0, 0, 1), 42


def puntos():
    """Proyección de las articulaciones en la pantalla (0 a 1), un renglón por fotograma."""
    sal = []
    for f in range(TOTAL):
        b = f / FPS / P
        q = pose(b)
        o, fo, up, fov = camara(b, q)
        z = np.subtract(fo, o); z = z / np.linalg.norm(z)
        x = np.cross(z, up); x /= np.linalg.norm(x); y = np.cross(x, z)
        F_ = 1 / math.tan(math.radians(fov) / 2)

        def pr(p):
            d = np.asarray(p) - o
            w = d @ z
            return [round(float(.5 + .5 * (d @ x) / w * F_ * 16 / 9), 4), round(float(.5 - .5 * (d @ y) / w * F_), 4)]
        a = q["a"]
        v1, v2 = a["r"] - a["t"], a["bola"] - a["t"]
        an = math.degrees(math.acos(v1 @ v2 / np.linalg.norm(v1) / np.linalg.norm(v2)))
        pie = v2 / np.linalg.norm(v2)
        s = q["s"]
        sal.append(dict(k=round(a["k"], 3), ang=round(an, 1), rod=pr(a["r"]), tob=pr(a["t"]), dedos=pr(a["bola"]), talon=pr(a["tal"]), gem=pr(a["r"] + a["e"] * .11 + a["nn"] * .055), sol=pr(a["r"] + a["e"] * .24 + a["nn"] * .034),
                        aq=pr(a["r"] + a["e"] * .33 + a["nn"] * .036), tib=pr(a["r"] + a["e"] * .16 - a["nn"] * .012), vena=pr(a["r"] + a["e"] * .28 + a["nn"] * .018),
                        ca=pr(q["cad"] + (-.02 + .035 * s, -.135, .085 - .035 * s)), cb=pr(q["cad"] + (-.02 - .035 * s, .135, .085 + .035 * s)), s=round(s, 3)))
    return sal


def tomar(b):
    E = V.E
    q = pose(b)
    SA.pose = pose
    cerca = b < CORTE
    SA.sala(Rayos(E, q, cerca), b + 60 if b < 8.9 else 58)
    if cerca:
        pierna(E, q)
        E.foco("detalle", (1.15, -1.1, 1.5), 9, (1., .93, .86), .35, (1.05, 0, .85), "AREA")
    o, f, up, fov = camara(b, q)
    E.camara(o, f, up, fov, np.linalg.norm(f - o), 70)
    E.cierra()


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("carpeta")
    ap.add_argument("--cuadros", default=f"0:{TOTAL}:1")
    ap.add_argument("--puntos", action="store_true")
    ap.add_argument("--ancho", type=int, default=810)
    ap.add_argument("--alto", type=int, default=1440)
    ap.add_argument("--muestras", type=int, default=16)
    a = ap.parse_args()
    Path(a.carpeta).mkdir(parents=True, exist_ok=True)
    if a.puntos:
        (Path(a.carpeta) / "biomec.json").write_text(json.dumps(puntos()))
    else:
        c = range(*map(int, a.cuadros.split(":"))) if ":" in a.cuadros else list(map(int, a.cuadros.split(",")))
        V.tomar = tomar
        V.calcular(a.carpeta, c, a.ancho, a.alto, a.muestras)
