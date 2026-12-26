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

PULSOS, FPS, P = 12, 30, .75      # pulsos, cuadros por segundo y duración del pulso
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
    q, N, i = cable(c, .0012 + r * g, m)
    q = q + N * (.0007 * g[:, None] * np.sin(np.linspace(0, 2 * np.pi, m + 1)[None] * 9 + 6 * t[:, None]))[..., None]
    u = np.stack(np.broadcast_arrays(np.cos(np.linspace(0, 6.283, m + 1))[None], np.sin(np.linspace(0, 6.283, m + 1))[None], t[:, None] * .22), -1)
    return q, i, u


def huesos(B):
    """Huesos lisos y cerrados, cada uno separado del vecino como en una articulación real."""
    from scipy.ndimage import gaussian_filter
    ps, cs, n = [], [], 0
    for g in B:
        d = .0026 if max(max(x[2:]) for x in g) > .009 else .0016
        p = np.array([x[i] for x in g for i in (0, 1)], float); m = max(max(x[2:]) for x in g) + .012
        lo = p.min(0) - m
        D = SA.campo(SA.grilla(lo, p.max(0) + m, d), lo, d, g, .012, .05)
        P, ix = SA.malla_lisa(gaussian_filter(np.minimum(D, .05), 1.), d, lo)
        ps.append(P); cs.append(ix + n); n += len(P)
    return np.concatenate(ps), np.concatenate(cs)


def pierna(E, q, n="a"):
    z = q[n]
    r, t, e, nn, k = z["r"], z["t"], z["e"], z["nn"], z["k"]
    lat = np.array((0, 1., 0))
    hueso = E.m("hueso", lambda: V.tejido("hueso", (.90, .80, .62), (.72, .58, .40), dens=0, relieve=.10, sss=.35, radio=.03, escala=9., mojado=.35))
    m1 = E.m("gem", lambda: V.tejido("gem", (.74, .085, .06), (.42, .03, .025), dens=0, tipo="musculo", relieve=.22, sss=.35, radio=.03, mojado=.5, color=True))
    ten = E.m("ten", lambda: V.tejido("ten", (.93, .86, .74), (.78, .66, .52), dens=0, relieve=.12, sss=.4, radio=.02, escala=8., mojado=.6))
    f = (r - z["h"]) / np.linalg.norm(r - z["h"])
    pie = z["bola"] - t; pie = pie / np.linalg.norm(pie)
    B = []                                   # cada hueso es un grupo de piezas redondeadas que se funden
    B.append([(z["h"], r - f * .10, .0165, .0165), (r - f * .10, r - f * .034, .0165, .0245)] + [(r - f * .026 + lat * y - nn * .006, r - f * .018 + lat * y + nn * .008, .0205, .0200) for y in (-.017, .017)])
    B.append([(r + e * .023 + lat * y, r + e * .026 + lat * y, .0155, .0155) for y in (-.015, .015)] + [(r + e * .030, r + e * .095 - nn * .004, .0230, .0135), (r + e * .095 - nn * .004, t - e * .060, .0135, .0110), (t - e * .060, t - e * .026, .0110, .0165), (t - e * .024 + lat * .014, t - e * .004 + lat * .021, .0100, .0065)])
    B.append([(r + e * .042 + nn * .012 - lat * .026, r + e * .050 + nn * .012 - lat * .026, .0095, .0085), (r + e * .05 + nn * .012 - lat * .026, r + e * .12 + nn * .010 - lat * .024, .0070, .0056), (r + e * .12 + nn * .010 - lat * .024, t - e * .05 + nn * .004 - lat * .022, .0056, .0060), (t - e * .05 + nn * .004 - lat * .022, t + e * .004 - lat * .024, .0065, .0090)])
    B.append([(r - nn * .043 - e * .006, r - nn * .043 + e * .006, .0110, .0085)])
    B.append([(t - pie * .006, t + pie * .012, .0165, .0140)])
    B.append([(t + (z["tal"] - t) * .55 + pie * .006, z["tal"], .0135, .0180), (t + (z["tal"] - t) * .55 + pie * .006, t + pie * .030 + (z["tal"] - t) * .30, .0125, .0095)])
    B.append([(t + pie * .040 - lat * .012, t + pie * .040 + lat * .012, .0120, .0125)])
    up = np.cross(lat, pie); up = up * np.sign(up @ (t - z["tal"]))
    for i in range(5):
        y = (-.022 + .011 * i) * lat
        g = .0062 + .0018 * (i == 4)
        dd = z["ded"] + (-.016, 0, -.004) - (z["bola"] + (-.014, 0, .004)); L = np.linalg.norm(dd); dd = dd / L
        bo = z["bola"] + (-.014, 0, .004) + y * 1.05
        B.append([(t + pie * .060 + y * .65, bo - pie * .012, g, g * .80), (bo - pie * .008, bo - pie * .006, g * 1.12, g * 1.12)])
        B.append([(bo + dd * .010, bo + dd * L * .50, g * .95, g * .75)])
        B.append([(bo + dd * (L * .50 + .010), bo + dd * L * .92, g * .78, g * .62)])
    E.malla("huesos", *huesos(B), hueso)
    from scipy.interpolate import CubicSpline
    E.malla("menisco", *huesos([[(r + e * .0045 - lat * .017 - nn * .006, r + e * .0045 - lat * .017 + nn * .006, .0125, .0125), (r + e * .0045 + lat * .017 - nn * .006, r + e * .0045 + lat * .017 + nn * .006, .0125, .0125)]]), ten)
    ff = np.array((f[2], 0, -f[0]))
    c = CubicSpline(np.arange(4), np.array([r - f * .105 - ff * .026, r - f * .045 - ff * .037, r - nn * .0445 + e * .004, r + e * .062 - nn * .0225]))(np.linspace(0, 3, 50))        # tendón de la rótula
    q2, _, ix3 = cable(c, np.interp(np.linspace(0, 1, 50), [0, .3, .65, .95, 1], [.0010, .0052, .0050, .0045, .0010]), 20)
    E.malla("rotuliano", q2, ix3, ten, np.stack(np.broadcast_arrays(np.linspace(0, 1, 21)[None] * 2, np.linspace(0, 1, 50)[:, None] * .6, 0.), -1))
    # gemelo (dos cabezas), sóleo y tendón de Aquiles hasta el hueso del talón
    ac = 1 - k                                                       # 1 = acortado, con el talón arriba
    union = r + e * (.215 - .012 * ac) + nn * .029
    fin = z["tal"] + nn * .012 - pie * .008
    w2 = np.linspace(0, 1, 60)[:, None]
    ini = union - e * .060
    ct = ini * (1 - w2) + fin * w2 + nn * (.010 * np.sin(np.pi * w2) * (1 - w2))      # tendón de Aquiles: nace ancho y fino bajo el gemelo y se prende al talón
    for i, y in enumerate((-.017, .017)):
        a = r - f * .030 + nn * .014 + lat * y
        g, ix2, u = huso(a, ct[22] + lat * y * .25, .0215 + .0065 * ac, nn * (.012 + .008 * ac), corre=.40 - .03 * ac, n=110, m=48)
        c = np.ones((g.shape[0] * g.shape[1], 3)) * (1.0 + .35 * ac, 1.0 + .15 * ac, 1.0 + .06 * ac)
        E.malla(f"gemelo{i}", g, ix2, m1, u, c)
    g, ix2, u = huso(r + e * .070 + nn * .012, ct[40], .0215 + .003 * ac, nn * .004, corre=.45, n=110, m=48)
    E.malla("soleo", g, ix2, m1, u, np.ones((g.shape[0] * g.shape[1], 3)) * (.80, .62, .60))
    ta = t - e * .075 - nn * .019
    g, ix2, u = huso(r + e * .045 - nn * .020 - lat * .012, ta, .0135 + .002 * k, -nn * .006, corre=.34, n=110, m=48)
    E.malla("tibial", g, ix2, m1, u, np.ones((g.shape[0] * g.shape[1], 3)) * .85)
    c = CubicSpline(np.arange(4), np.array([ta - e * .05, ta, t + pie * .012 + up * .022, t + pie * .052 + up * .010]))(np.linspace(0, 3, 50))
    q2, _, ix3 = cable(c, np.interp(np.linspace(0, 1, 50), [0, .3, 1], [.0010, .0040, .0042]), 20)
    E.malla("tentib", q2, ix3, ten, np.stack(np.broadcast_arrays(np.linspace(0, 1, 21)[None] * 2, np.linspace(0, 1, 50)[:, None] * .6, 0.), -1))
    q2, _, ix3 = cable(ct, np.interp(w2[:, 0], [0, .30, .55, .85, 1], [.0010, .0100, .0076, .0074, .0105]), 30)
    E.malla("aquiles", q2, ix3, ten, np.stack(np.broadcast_arrays(np.linspace(0, 1, 31)[None] * 2, w2 * .6, 0.), -1))
    # vena profunda entre los músculos: la sangre avanza hacia el corazón cuando el gemelo aprieta
    c = np.array([t - e * .01 + nn * .016 + lat * .004, r + e * .30 + nn * .018 + lat * .006, r + e * .18 + nn * .014 + lat * .010, r + e * .06 + nn * .012 + lat * .006, r - f * .05 + nn * .018])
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
        if self.on and k in ("cue_piel_a", "cue_media_a"):
            return self.E.malla("vid" + k, Pp, ix, self.E.m("vidrio", vidrio))
        if self.on and k == "aros_a":
            return None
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
    """Proyección de las articulaciones en la pantalla (0 a 1), un renglón por fotograma a 60 por segundo."""
    sal = []
    for f in range(TOTAL * 2):                       # a 60 por segundo
        b = f / 2 / FPS / P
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
        un = a["r"] + a["e"] * (.155 - .012 * (1 - a["k"])) + a["nn"] * .029          # el mismo recorrido del tendón que en pierna()
        fin = a["tal"] + a["nn"] * .012 - pie * .008
        ct = lambda w: un * (1 - w) + fin * w + a["nn"] * (.010 * math.sin(math.pi * w) * (1 - w))
        s = q["s"]
        sal.append(dict(k=round(a["k"], 3), ang=round(an, 1), rod=pr(a["r"]), tob=pr(a["t"]), dedos=pr(a["bola"]), talon=pr(a["tal"]), gem=pr(a["r"] + a["e"] * .11 + a["nn"] * .055), sol=pr(ct(.40) - a["e"] * .055), aq=pr(ct(.78)), tib=pr(a["r"] + a["e"] * .16 - a["nn"] * .012), vena=pr(a["r"] + a["e"] * .28 + a["nn"] * .018),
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
