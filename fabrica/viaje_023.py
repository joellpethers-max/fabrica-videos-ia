#!/usr/bin/env python3
"""023 Footwork a una pierna: dentro de la rodilla. Espacio de la articulación (y la burbuja del crujido) -> cartílago -> hueso esponjoso -> pierna de cristal.

Simplificado a propósito: colores y tamaños no son reales. La burbuja se filmó con resonancia en nudillos; en la rodilla es una de las causas posibles.
"""
import math
from functools import lru_cache

import numpy as np

import cine3d as X
from cine3d import BM, F, SA, V, bola, cable, esfera, mez, onda, ruido, sua, tramo, tri, uni, v3  # noqa: F401

NOMBRE, BPM, PULSOS = "viaje_023", 100, 64
SA.COLOR.update(tela=(.48, .035, .06), media=(.90, .88, .84), ribete=(.95, .80, .62), muro=(.52, .47, .36), cuero=(.13, .055, .04), cielo=(1., .93, .82))
AGUA = (.10, .55, 1.)


# ---------- Ejercicio ----------
def estira(b):
    """Cada 4 pulsos empuja la barra y vuelve frenando. 1 = pierna larga."""
    f = b % 4
    return float(sua(f, .0, 1.7) * (1 - sua(f, 2.0, 1.95)))


def falla(b):
    return float(sua(b, 42.2, .5) * (1 - sua(b, 47., .7)))


def pose(b):
    k, g = estira(b), falla(b)
    x = mez(.64, .325, k)
    q = dict(cad=v3(x, 0, .755), hom=v3(x - .50, 0, .765), k=k, caja=True)
    y = -.085
    bo = SA.BARRA + (-.030, y, .030)
    an = math.radians(mez(222, 206, k))
    d = v3(math.cos(an), 0, math.sin(an))
    t = bo + .150 * d + (-.03, 0, 0)
    h = q["cad"] + v3(.02, -.090, 0)
    r = SA.rodilla(h, t) + v3(0, .105 * g * (1 - .30 * k), 0)             # el error: la rodilla se mete hacia adentro
    e = uni(t - r); nn = uni((e[2], 0, -e[0]))
    q["a"] = dict(h=h, r=r, t=t, bola=bo, ded=bo + (.028, 0, .058), tal=t + .040 * nn + .030 * d, e=e, nn=nn, k=.35 - .2 * k)
    q["b"] = X.pierna_aire(q["cad"] + v3(.02, .09, 0), 88, 4, .03 + .20 * g, 45)        # la otra pierna deja lugar: si se tocan, la piel se une y queda rota
    v1, v2 = h - r, t - r
    q["ang"] = math.degrees(math.acos(uni(v1) @ uni(v2)))
    return q


def cuarto(b):
    E = V.E
    q = pose(b)
    fin = b > 40
    susto = 0. if fin else onda(b, 1.7, .15, 3.4, .8)
    SA.sala(E, 0, q, .9 - .75 * susto, .10 * math.sin(b * math.pi / 8), .8 * susto)
    X.luces(E)
    r = q["a"]["r"]
    k = 0. if fin else onda(b, 1.72, .08, 1.85, .7)
    if k > .01:                                                           # el crujido: destello en la rodilla
        bola(E, "crh", r + v3(0, -.05, .03), .06 + .08 * k, E.m("crh", lambda: X.halo("crh", (1., .55, .12), 1.8)))
        for i in range(12):
            a = i * .5236
            c = r + v3(math.cos(a), -.35, math.sin(a)) * (.09 + .10 * (1 - k))
            bola(E, f"cr{i}", c, .006 * k, E.m("crp", lambda: X.luz("crp", (1., .60, .15), 5.)))
    o0, f0 = v3(2.42, -2.75, 1.90), v3(.42, 0, .86)
    if not fin:
        g = r + v3(.0, -.02, .0)
        z = float(sua(b, 2.0, 3.)) ** 1.6
        o, f = mez(o0 + v3(-.10, .20, -.05) * float(sua(b, 0, 2)), g + v3(.05, -.17, .06), z), mez(f0, g, min(1, z * 1.4 + .25 * float(sua(b, 1.4, .8))))
    else:
        z = float(sua(b, 53, 10.4)); an = -.60 * (1 - z)
        w = o0 - f0
        o, f = f0 + v3(w[0] * math.cos(an) - w[1] * math.sin(an), w[0] * math.sin(an) + w[1] * math.cos(an), w[2] + .25 * math.sin(math.pi * z)), f0
    L = np.linalg.norm(f - o)
    E.camara(o, f, (0, 0, 1), 44, L, 60 if L > 1 else 130)


# ---------- Dentro de la articulación ----------
NR, DR = (.16, .055, .030), .042


@lru_cache(1)
def _condilos():
    """Los dos extremos redondos del fémur con su surco al medio."""
    from scipy.ndimage import gaussian_filter
    d, lo = .085, v3(-6.6, -5., -.6)
    G = SA.grilla(lo, v3(6.6, 7.5, 8.5), d)
    el = lambda c, r: (np.sqrt((((G - c) / r) ** 2).sum(-1)) - 1) * min(r)
    D = SA.funde(el(v3(-2.75, .4, 3.0), v3(2.15, 3.7, 2.85)), el(v3(2.75, .2, 3.1), v3(2.35, 3.9, 2.95)), .35)
    D = SA.funde(D, el(v3(0, .8, 7.), v3(4.4, 3.6, 3.6)), .9)
    P, ix = SA.malla_lisa(gaussian_filter(np.clip(D, -1.5, 1.5), 1.5), d, lo)
    return P + .018 * ruido(P * .13)[:, None], ix


def platillo(x, y):
    """Altura de la meseta de la tibia: dos cunas suaves y una espina al medio."""
    z = -.42 + .045 * ((np.abs(x) - 2.75) ** 2) + .012 * y ** 2
    return np.minimum(z, .25) + .85 * np.exp(-((np.abs(x) - .42) / .38) ** 2 - ((y - .3) / 1.4) ** 2) - .5 * sua(np.hypot(x / 6.2, y / 4.6), .85, .3)


def menisco(sg):
    """Cuña en forma de C que sigue el borde del platillo."""
    a = np.linspace(-2.55, 2.55, 150)
    n = 40
    g = np.linspace(0, 2 * np.pi, n + 1)
    fin = np.sqrt(np.clip(1 - (np.abs(a) / 2.56) ** 8, 0, 1))
    # sección: triángulo redondeado, alto afuera y filoso adentro
    u = np.cos(g); w = np.sin(g)
    rad = -.85 + 1.75 * (.5 + .5 * u)
    alt = (.10 + .52 * (.5 + .5 * u) ** 1.4) * w
    R = 2.05 + (rad[None] - .35) * fin[:, None] + (1 - fin[:, None]) * -.2
    x = sg * (2.75 + .92 * R * np.cos(a)[:, None]); y = .2 + 1.32 * R * np.sin(a)[:, None]
    z = platillo(x, y) + .12 + (alt[None] + .20 + .10 * u[None]) * np.maximum(fin[:, None], .05)
    P = np.stack([x, y, z], -1)
    return P, tri(150, n + 1) if sg > 0 else tri(150, n + 1)[:, ::-1], np.stack(np.broadcast_arrays(rad[None] * 1.2, w[None] * .4, a[:, None] * 1.4), -1)


@lru_cache(1)
def _capsula():
    p, _, ix = esfera(220, 300)
    p = p.reshape(-1, 3).astype(float)
    q = p * (8.6, 9.5, 7.8)
    f = ruido(q * .055) * .9 + .35 * np.exp(-(ruido(q * .10, 1) / .18) ** 2) + .16 * ruido(q * .24, 2)
    return q * (1 - .055 * f)[:, None] + (0, .5, 2.2), ix[:, ::-1]


def articulacion(b):
    E = V.E
    X.fondo(E, NR, 1.)
    crac = 12.
    sep = .30 * float(sua(b, 9.6, 2.4)) + .10 * onda(b, crac, .12, crac + .3, 1.)     # las superficies se separan de a poco
    ap = .10 * float(sum(onda(b, t, .3, t + .5, .6) for t in (6, 8)))
    rod = .10 * math.sin(b * .8) * (1 - .7 * float(sua(b, 9, 2)))
    P, ix = _condilos()
    c, s = math.cos(rod), math.sin(rod)
    Q = (P - (0, .3, 3.)) @ np.array(((1, 0, 0), (0, c, s), (0, -s, c))) + (0, .3, 3. + sep - ap)
    car = E.m("cart3", lambda: V.tejido("cart3", (.90, .88, .84), (.72, .74, .78), NR, DR, relieve=.05, sss=.75, radio=.6, rug=.16, mojado=1.))
    E.malla("condilos", Q, ix, car, P * .5)
    x, y = np.meshgrid(np.linspace(-6.8, 6.8, 330), np.linspace(-5.6, 5.8, 280), indexing="ij")
    z = platillo(x, y) + .02 * ruido(np.stack([x, y, 0 * x], -1) * .12)
    E.malla("platillo", np.stack([x, y, z], -1).reshape(-1, 3), tri(330, 280), car, np.stack([x, y, z], -1) * .5)
    mm = E.m("meni", lambda: V.tejido("meni", (.93, .84, .68), (.74, .60, .44), NR, DR, relieve=.16, sss=.6, radio=.3, rug=.26, mojado=.9))
    for sg in (-1, 1):
        P, i2, U = menisco(sg)
        E.malla(f"meni{sg}", P, i2, mm, U)
    # ligamentos cruzados: haces de fibras que se tuercen
    ml = E.m("lig", lambda: V.tejido("lig", (.95, .90, .80), (.80, .66, .52), NR, DR, relieve=.14, sss=.5, radio=.2, rug=.28, mojado=.9))
    for j, (a, z_, R) in enumerate(((v3(.35, -1.9, -.85), v3(-.95, 2.6, 3.7), .50), (v3(-.1, 3.4, -.85), v3(.95, -.2, 3.7), .55))):
        ps = []
        w = np.linspace(0, 1, 70)
        for i in range(30):
            r0 = R * math.sqrt((i + .5) / 30); an = i * 2.39996 + 1.5 * w
            l = uni(np.cross(z_ - a, (0, 0, 1.))); m = np.cross(uni(z_ - a), l)
            k = (1.25 - .45 * np.sin(np.pi * w)) * r0
            c_ = a + (z_ + v3(0, 0, sep) - a) * w[:, None] + (k * np.cos(an))[:, None] * l * 1.3 + (k * np.sin(an))[:, None] * m * .75
            ps.append(cable(c_, .088 + .012 * math.sin(i * 1.7), 10)[::2])
        E.malla(f"lca{j}", *SA.junta(ps), ml)
    P, ix = _capsula()
    E.malla("capsula", P, ix, E.m("sino", lambda: V.tejido("sino", (.86, .36, .24), (.60, .14, .10), NR, DR, vasos=.55, vaso=(.52, .02, .03), relieve=.25, sss=.6, radio=.5, rug=.32, mojado=.9)), P * .55)
    # motas del líquido
    q = V.semillas(140, 33)
    mo = E.m("sin", lambda: X.luz("sin", (1., .72, .34), 1.6))
    for i in range(140):
        p = v3(-6 + 12 * q["z"][i], -6 + 11 * ((q["f"][i] / 6.28 + .010 * b) % 1), .1 + 1.6 * q["r"][i] + .12 * math.sin(b * .8 + i))
        bola(E, f"si{i}", p, .020 + .014 * abs(q["v"][i]), mo)
    # la burbuja: aparece de golpe entre las dos superficies
    B = v3(2.55, -.55, float(platillo(np.array(2.55), np.array(-.55))) + .30 + .3 * sep)
    k = float(sua(b, crac, .22))
    if b >= crac:
        p, _, i3 = esfera(70, 100)
        p = p.reshape(-1, 3)
        an = np.arctan2(p[:, 1], p[:, 0])
        lob = 1 + .13 * np.sin(3 * an + 1) + .08 * np.sin(5 * an + 2.2) + .04 * math.sin(b * 5) * np.cos(2 * an)
        pu = 1 + .22 * math.exp(-(b - crac) * 2.2) * math.cos((b - crac) * 9)
        E.malla("burb", B + p * np.stack([lob * 1.05, lob * .85, 0 * an + .27], 1) * k * pu, i3, E.m("burb", burbuja))
        g = V.semillas(26, 3)
        for i in range(26):
            a, r = g["a"][i], 1.05 + .75 * g["r"][i]
            bola(E, f"bu{i}", B + v3(r * math.cos(a), .85 * r * math.sin(a), .10 * g["v"][i] + .25 * (b - crac) * g["r"][i] * .3), (.035 + .06 * abs(g["v"][i])) * float(sua(b, crac + .1 + .4 * g["z"][i], .3)), E.m("burb", None))
        f = np.clip((b - crac) / 1.1, 0, 1)
        if f < 1:                                                          # onda que se expande
            a = np.linspace(0, 2 * np.pi, 160)
            R = .8 + 5.2 * f
            c_ = B + np.stack([R * np.cos(a), R * .9 * np.sin(a), 0 * a + .05], 1)
            E.malla("onda", *cable(c_, .05 * (1 - f) + .002, 8)[::2], E.m("ondam", lambda: X.luz("ondam", (1., .80, .45), 5.)))
    fl = math.exp(-max(b - crac, 0) * 3.) if b >= crac else 0
    o = np.array([float(tramo(b, *z)) for z in (((5, .9), (7.5, 1.5), (12, 2.1), (16, 2.45)), ((5, -8.0), (7.5, -6.6), (12, -4.4), (16, -3.5)), ((5, 1.9), (7.5, 1.3), (12, 1.0), (16, 1.12)))])
    f = np.array([float(tramo(b, *z)) for z in (((5, 0.), (8, .6), (12, 2.4), (16, 2.55)), ((5, 0.), (12, -.4), (16, -.4)), ((5, 1.4), (8, .9), (12, .25), (16, .02)))])
    o = o + .07 * fl * v3(math.sin(b * 60), 0, math.cos(b * 47))
    E.camara(o, f, (.10 * math.sin(b * .5), 0, 1), 70, np.linalg.norm(f - o), 12.)
    V.linterna(o, f, (1, 0, 0), 150 + 150 * float(1 - sua(b, 7, 4)), (1., .93, .84), .8, .3)
    E.foco("fondo", (0, 5.5, 1.), 420, (1., .52, .30), 1.)
    E.foco("lado", (-5.5, -3, 1.6), 160, (1., .70, .50), .8)
    E.foco("flas", B + v3(0, 0, .2), 900 * fl, (1., .86, .6), .3)


def burbuja():
    q = V.Nodos("burb")
    fr = q("LayerWeight", 1, Blend=.42)
    k = q.rampa(fr, .1, .95, .10, .85)
    b = q.b.inputs
    b["Base Color"].default_value, b["Roughness"].default_value, b["Coat Weight"].default_value = (.60, .86, 1., 1), .06, 1.
    b["Emission Color"].default_value, b["Emission Strength"].default_value = (.35, .75, 1., 1), .55
    return q.fin(q("MixShader", i0=k, i1=q("BsdfTransparent", Color=(.86, .96, 1.)), i2=q.b.outputs[0]), (0, 0, 0), 0)


# ---------- Cartílago ----------
NC, DC = (.018, .050, .135), .062


def cam_car(b):
    s = float(tramo(b, (16, -3.6), (24, 4.2)))
    return v3(.25 * math.sin(b * .7), s, .25 + .12 * math.sin(b * .9)), v3(.1, s + 4., .15), (.25 * math.sin(b * .35), 0, 1), 76


def cartilago(b):
    """Red de colágeno, células en sus huecos y agua que sale con la carga y vuelve al soltar."""
    E = V.E
    X.fondo(E, NC, 1.)
    car = float(sum(onda(b, t, .30, t + .85, .85) for t in (16.6, 18.6, 20.6, 22.6)))
    ap = lambda P: P * np.array((1 + .05 * car, 1 + .05 * car, 1 - .20 * car))
    rg = np.random.default_rng(14)
    mf = E.m("col", lambda: V.tejido("col", (.86, .82, .90), (.60, .62, .80), NC, DC, relieve=.10, sss=.7, radio=.2, rug=.32, mojado=.6))
    ps = []
    w = np.linspace(0, 1, 60)
    for i in range(330):                                                 # suben derechas y se arquean al llegar a la superficie
        x0, y0, a = rg.uniform(-7, 7), rg.uniform(-3, 13), rg.uniform(0, 6.28)
        arco = 3.6 * np.clip(w - .55, 0, 1) ** 2 * 6
        z = -7 + 12 * np.minimum(w * 1.25, 1 - .0 * w) - .9 * np.clip(w - .8, 0, 1) * 3
        c = np.stack([x0 + arco * math.cos(a) + .16 * np.sin(w * 11 + i), y0 + arco * math.sin(a) + .16 * np.cos(w * 9 + 2 * i), z], 1)
        c += .10 * rg.standard_normal(3)
        if np.min(np.hypot(c[:, 0], c[:, 2] - .2) + np.where((c[:, 1] > -4) & (c[:, 1] < 9), 0, 9)) < 1.0:
            continue
        ps.append(cable(ap(c), rg.uniform(.035, .075), 9)[::2])
    E.malla("fibras", *SA.junta(ps), mf)
    # condrocitos de a pares dentro de su hueco
    mh, mc, mn = E.m("lag", lambda: V.membrana("lag", (.70, .80, .98), NC, DC, .5, .80)), E.m("con", lambda: V.tejido("con", (.96, .56, .62), (.80, .30, .44), NC, DC, relieve=.4, sss=.7, radio=.2, rug=.3, mojado=.7, brillo=.10)), E.m("nuc", lambda: V.tejido("nuc", (.48, .12, .42), (.30, .05, .30), NC, DC, relieve=.3, sss=.4, radio=.1))
    celdas = [(-1.55, 1.2, .6), (1.75, 2.6, -.5), (-1.9, 4.6, -.9), (1.5, 6., 1.1), (-1.4, 7.6, .9), (2.1, 9., -.7), (-2.9, 2.6, 2.2), (3.4, 5.2, 2.3), (-3.6, 7., -2.4), (3.2, 1.6, -2.4), (0.4, 10.5, -1.4), (-.6, 11.5, 1.5), (4.4, 8.4, .4), (-4.6, 5., .4)]
    for i, c in enumerate(celdas):
        c = ap(np.array(c, float)); an = i * 1.3
        d = v3(math.cos(an) * .4, .15, math.sin(an) * .4)
        ej = uni(d)
        A = np.stack([ej, uni(np.cross(ej, (0, 1., .2))), np.cross(ej, uni(np.cross(ej, (0, 1., .2))))], 1) @ np.diag((1.05, .74, .74)) * .98
        M = np.eye(4); M[:3, :3], M[:3, 3] = A * np.array((1, 1, 1 - .15 * car))[:, None], c
        E.copia(f"lg{i}", ("bola", V._mbola), M, (1, 1, 1), mh)
        for j, sg in enumerate((-1, 1)):
            M = np.eye(4) ; M[:3, :3] = np.diag((.42, .42, .42 * (1 - .15 * car))); M[:3, 3] = c + sg * d * .95
            E.copia(f"cd{i}_{j}", ("blanco", V._mblanco), M, (1, 1, 1), mc)
            bola(E, f"nu{i}_{j}", c + sg * d * .95 + v3(.02, -.24, .02), .20, mn)
    # agua
    ma, mh2 = E.m("agu", lambda: X.luz("agu", AGUA, 2.6)), E.m("aguh", lambda: gota())
    q = V.semillas(230, 51)
    for i in range(230):
        p = v3(-4.5 + 9 * q["z"][i], -2.5 + 12 * (q["f"][i] / 6.28), -3.2 + 6.4 * q["r"][i])
        sal = car * (1.1 + .9 * abs(q["v"][i]))
        p = p + v3(p[0] * .10, 0, 1.) * sal * 1.5 + .10 * v3(math.sin(b * 1.3 + i), math.cos(b + 2 * i), math.sin(b * 1.7 + 3 * i))
        if np.hypot(p[0], p[2] - .2) < .5:
            continue
        g = .045 + .07 * abs(q["v"][i])
        bola(E, f"ag{i}", p, g, mh2 if i % 3 else ma)
    o, f, up, fov = cam_car(b)
    s = o[1]
    E.camara(o, f, up, fov, 3.6, 12.)
    V.linterna(o, f, (1, 0, 0), 120, (1., .97, .94), .7, .3)
    E.foco("arriba", (0, s + 5, 6.), 700 - 260 * car, (.60, .82, 1.), 1.6)
    E.foco("fondo", (1.5, s + 10, -2.), 420, (.85, .60, 1.), 1.4)


def gota():
    q = V.Nodos("aguh")
    k = q.rampa(q("LayerWeight", 1, Blend=.4), .05, .9, .25, .95)
    b = q.b.inputs
    b["Base Color"].default_value, b["Roughness"].default_value, b["Coat Weight"].default_value = (.12, .50, .95, 1), .05, 1.
    b["Emission Color"].default_value, b["Emission Strength"].default_value = (*AGUA, 1), .45
    return q.fin(q("MixShader", i0=k, i1=q("BsdfTransparent", Color=(.75, .9, 1.)), i2=q.b.outputs[0]), NC, DC)


# ---------- Hueso esponjoso ----------
NH, DH = (.16, .022, .012), .085


@lru_cache(1)
def _hueso():
    from scipy.ndimage import gaussian_filter
    cam = V.Camino([(0, 0, 0), (.7, 5, .4), (-.6, 10, -.3), (.5, 15, .5), (0, 21, 0), (.2, 28, .2)])
    d, lo = .105, v3(-6.5, -.5, -7.)
    G = SA.grilla(lo, v3(6.5, 24, 7.), d)
    w = G * np.array((1.55, 1.30, 1.05)) + .95 * np.stack([ruido(G * .055, i) for i in range(3)], -1) * 2.2
    g = np.sin(w[..., 0]) * np.cos(w[..., 1]) + np.sin(w[..., 1]) * np.cos(w[..., 2]) + np.sin(w[..., 2]) * np.cos(w[..., 0])
    D = np.abs(g + .15) - .34 + .16 * ruido(G * .08, 3)                      # placas y puentes, más largos en el sentido de la carga
    pts = cam.en(np.linspace(0, cam.L, 90))[0]
    tun = SA.campo(G, lo, d, [(pts[i], pts[i + 1], .86, .86) for i in range(89)], 0, 1.2)
    D = -SA.funde(-D / 1.4, tun, .35) if False else np.maximum(D / 1.4, -tun)
    P, ix = SA.malla_lisa(gaussian_filter(np.clip(D, -.5, .5), 1.4).astype("f4"), d, lo)
    return P, ix, cam


@lru_cache(1)
def _celulas():
    """Osteocitos pegados a la superficie y grasa de la médula en los huecos."""
    from scipy.spatial import cKDTree
    P, ix, cam = _hueso()
    rg = np.random.default_rng(3)
    pts = cam.en(np.linspace(0, cam.L, 200))[0]
    d = cKDTree(pts).query(P)[0]
    n = np.cross(P[ix[:, 1]] - P[ix[:, 0]], P[ix[:, 2]] - P[ix[:, 0]])
    N = np.zeros_like(P)
    for k in range(3):
        np.add.at(N, ix[:, k], n)
    N /= np.linalg.norm(N, axis=1, keepdims=True) + 1e-9
    can = np.where((d > 1.0) & (d < 2.3))[0]
    el, pu = [], []
    for i in rg.permutation(can):
        if all(np.linalg.norm(P[i] - p) > 1.15 for p in pu):
            pu.append(P[i]); el.append(i)
        if len(el) > 80:
            break
    t = cKDTree(P)
    gr = []
    for _ in range(9000):
        c = rg.uniform((-5, 1, -5), (5, 23, 5))
        r = t.query(c)[0]
        if r > .26 and cKDTree(pts).query(c)[0] > 1.1 + r * .8 and all(np.linalg.norm(c - a) > (r + s) * .86 for a, s in gr):
            gr.append((c, min(r * .95, .40)))
    return P[el], N[el], gr


def estrella():
    """Osteocito: cuerpo chato con prolongaciones."""
    rg = np.random.default_rng(9)
    p, _, i = esfera(24, 32)
    ps = [(p.reshape(-1, 3) * (.15, .11, .065), i)]
    for j in range(16):
        a = j * .3927 + rg.uniform(-.1, .1); L = rg.uniform(.30, .52)
        w = np.linspace(0, 1, 12)
        c = np.stack([(.10 + L * w) * math.cos(a) + .04 * np.sin(w * 5 + j), (.08 + L * w) * math.sin(a) + .04 * np.cos(w * 4 + j), .02 - .10 * w ** 2], 1)
        ps.append(cable(c, .017 * (1 - .75 * w), 7)[::2])
    return SA.junta(ps)


def esponjoso(b):
    E = V.E
    X.fondo(E, NH, 1.)
    P, ix, cam = _hueso()
    s = float(tramo(b, (24, .5), (28, 7.), (32, 16.5)))
    m = E.m("trabe", lambda: V.tejido("trabe", (.93, .80, .58), (.70, .48, .28), NH, DH, relieve=.16, sss=.5, radio=.3, rug=.36, mojado=.55, color=True, brillo=.10))
    fr = b % 1                                                              # cada pulso es una pisada: la carga baja por las vigas
    y = s - 2 + 15 * fr
    on = np.exp(-((P[:, 1] - y) / 1.3) ** 2) * (1 - fr) ** .6
    E.malla("trabe", P, ix, m, P * .8, 1 + on[:, None] * np.array((.35, .75, 1.9)) * .8)
    ep, en_, gr = _celulas()
    mg = E.m("gra", lambda: V.membrana("gra", (1., .66, .22), NH, DH, .45, .45))
    for i, (c, r) in enumerate(gr):
        if s - 1 < c[1] < s + 15:
            bola(E, f"gr{i}", c, r, mg)
    mo = E.m("ost", lambda: mat_osteo())
    for i, (c, n) in enumerate(zip(ep, en_)):
        if not s - .5 < c[1] < s + 14:
            continue
        l = uni(np.cross(n, (.2, 1., .3)))
        M = np.eye(4); M[:3, :3] = np.stack([l, np.cross(n, l), n], 1) * 1.15; M[:3, 3] = c + n * .03
        g = math.exp(-((c[1] - y) / 1.8) ** 2) * (1 - fr) ** .5
        E.copia(f"os{i}", ("osteo", estrella), M, mez((.03, .22, .34), (.35, 1.9, 2.6), g), mo)
    q = V.semillas(70, 13)
    for i in range(70):                                                    # sangre de la médula
        z = s + (q["z"][i] * 13 + .8 * b) % 13
        M = np.eye(4); M[:3, :3] = F.giros(q["e"][i:i + 1], np.array([q["f"][i] + b * q["v"][i]]))[0] * .13
        M[:3, 3] = cam.punto(np.array([z]), np.array([q["a"][i]]), np.array([.35 + .5 * q["r"][i]]))[0]
        if z > s + 1.1:
            E.copia(f"gl{i}", ("globulo", V._mglob), M, V.VIVA * 1.2, E.m("gh", lambda: V.mat_globulo("gh", NH, DH)))
    p, t, x, y_ = cam.en(np.array([s, s + 3.2]))
    g = .25 * math.sin((b - 24) * .6)
    E.camara(p[0], p[1], y_[0] * math.cos(g) + x[0] * math.sin(g), 80, 3., 14.)
    V.linterna(p[0], p[1], x[0], 120, (1., .92, .82), .5, .15)
    E.foco("fondo", cam.en(np.array([min(s + 9, 26)]))[0][0], 420, (1., .30, .18), 1.)
    E.foco("carga", cam.en(np.array([min(max(y, .1), 27.)]))[0][0], 170 * (1 - fr), (.45, .80, 1.), .6)


def mat_osteo():
    q = V.Nodos("ost")
    o = q("ObjectInfo", 1)
    b = q.b.inputs
    q.une(q.mix(.5, (.10, .45, .55), o), b["Base Color"]); q.une(o, b["Emission Color"])
    b["Emission Strength"].default_value, b["Roughness"].default_value, b["Coat Weight"].default_value = .9, .3, .8
    return q.fin(q.b.outputs[0], NH, DH)


# ---------- Pierna de cristal ----------
def cuadriceps(E, q, act):
    z = q["a"]
    h, r, e, nn = z["h"], z["r"], z["e"], z["nn"]
    f = uni(r - h); ar = uni((-f[2], 0, f[0]))                                # adelante del muslo
    lat = v3(0, 1, 0)
    m = E.m("cuad", lambda: V.tejido("cuad", (.74, .085, .06), (.42, .03, .025), dens=0, tipo="musculo", relieve=.22, sss=.35, radio=.03, mojado=.5, color=True))
    ten = E.m("ten", None)
    rot = r - nn * .043 - e * .004                                             # rótula
    ini = rot - f * .062 + ar * .004
    col = np.array((1., 1., 1.)) * (1 - act) + np.array((2.0, 1.5, 1.2)) * act
    for i, (a, w, R, pa, co) in enumerate(((h + f * .105 + ar * .042, ini, .0230, ar * .020, .50), (h + f * .11 - lat * .036 + ar * .012, ini - lat * .018 + f * .012, .0270, ar * .006 - lat * .016, .55), (h + f * .14 + lat * .030 + ar * .012, ini + lat * .019 + f * .030, .0250, ar * .004 + lat * .013, .66))):
        g, i2, u = BM.huso(a, w, R * (1 + .16 * act), pa * (1 + .25 * act), corre=co, n=110, m=48)
        E.malla(f"cua{i}", g, i2, m, u, np.ones((g.shape[0] * g.shape[1], 3)) * col * (1, .92, .96)[i])
    c = np.array([ini - f * .035, ini, rot - f * .010 + ar * .006, rot + e * .006 - nn * .003])
    E.malla("tencua", *cable(np.stack([np.interp(np.linspace(0, 3, 40), range(4), c[:, k]) for k in range(3)], 1), np.interp(np.linspace(0, 1, 40), [0, .3, .8, 1], [.0020, .0105, .0095, .0040]), 20)[::2], ten)
    a, w = h + f * .10 - ar * .050, r + e * .045 + nn * .022 - lat * .016
    g, i2, u = BM.huso(a, w, .0215 + .003 * (1 - act), -ar * .012, corre=.42, n=110, m=44)
    E.malla("isquio", g, i2, m, u, np.ones((g.shape[0] * g.shape[1], 3)) * (.66, .55, .55))
    # corte del muslo a la altura del short: músculo alrededor del hueso
    p = np.array([v for v in np.stack(np.meshgrid(np.linspace(0, 1, 30), np.linspace(0, 2 * np.pi, 91), indexing="ij"), -1).reshape(-1, 2)])
    c0 = (h + r) / 2 - f * .004
    y = p[:, :1] * .0800
    P = c0 + y * np.cos(p[:, 1:]) * lat + y * np.sin(p[:, 1:]) * ar + f * .006 * np.sqrt(np.clip(1 - p[:, :1] ** 6, 0, 1))
    borde = (p[:, 0] > .90)[:, None] | (np.abs(np.sin(p[:, 1:] * 2.5 + .6)) < .05 + .02 / (p[:, :1] + .1))
    E.malla("corte", P, tri(30, 91), E.m("cortem", lambda: V.tejido("cortem", (.62, .07, .055), (.42, .03, .03), dens=0, escala=60., relieve=.25, sss=.35, radio=.02, mojado=.6, color=True)), P, np.where(borde, np.array((1.45, 6., 5.)), np.array((1., 1., 1.))))
    # cartílago: la capa clara que cubre el fémur
    ps = [[(r - f * .024 + lat * y - nn * .006, r - f * .016 + lat * y + nn * .008, .0222, .0216)] for y in (-.017, .017)]
    E.malla("carti", *BM.huesos([sum(ps, [])]), E.m("cartc", lambda: V.liso("cartc", (.62, .82, .95), .2, coat=1., sss=.4)))


def cam_bio(b):
    if b < 42:
        z = (b - 32) / 10
        f = v3(.76, -.06, .93)
        return f + v3(-.25 + .50 * z, -1.78 + .25 * z, .22), f, (.05, 0, 1), 42
    z = (b - 42) / 11
    f = v3(.80, -.055, .98)                                                # la cámara va en el plano de la pierna: si la rodilla se mete, se nota
    return v3(1.86 - .10 * z, -.087, 2.12), f, (-.75, 0, .75), 40


def biomec(b):
    E = V.E
    q = pose(b)
    g = falla(b)
    c = X.Cristal(E, ("cue_piel_a", "cue_media_a"), ("aros_a",))
    SA.sala(c, 0, q, .15 if g > .5 else .85, 0., .7 * float(g > .5))
    X.luces(E)
    act = float(np.clip((estira(b + .25) - estira(b)) * 6, 0, 1)) + .45 * float(np.clip((estira(b) - estira(b + .25)) * 6, 0, 1))      # empuja, y también frena la vuelta
    BM.pierna(E, q)
    cuadriceps(E, q, min(1, act))
    r = q["a"]["r"]
    E.foco("detalle", r + v3(.1, -1.1, .55), 10, (1., .95, .88), .4, r, "AREA")
    if g > .05:                                                             # zona que se aprieta de más: afuera de la rodilla
        p = r - v3(0, .024, 0) - q["a"]["nn"] * .036
        bola(E, "zon", p, .055 + .006 * math.sin(b * math.pi * 2), E.m("zonr", lambda: X.halo("zonr", (1., .06, .03), 1.6)))
    o, f, up, fov = cam_bio(b)
    E.camara(o, f, up, fov, np.linalg.norm(r - o), 80)


def puntos(b):
    if 16 <= b < 24:
        return dict(cel=X.proyecta(*cam_car(b))(v3(1.75, 2.6, -.5)))
    if not 32 <= b < 53:
        return {}
    q = pose(b)
    pr = X.proyecta(*cam_bio(b))
    z = q["a"]
    f = uni(z["r"] - z["h"]); ar = uni((-f[2], 0, f[0]))
    rot = z["r"] - z["nn"] * .046
    return dict(k=round(q["k"], 3), falla=round(falla(b), 3), ang=round(q["ang"], 1), cad=pr(z["h"]), rod=pr(z["r"]), rot=pr(rot), tob=pr(z["t"]), pie=pr(z["bola"] + v3(0, 0, .03)), cua=pr(z["h"] + f * .27 + ar * .064), isq=pr(z["h"] + f * .22 - ar * .062),
                ten=pr(z["r"] + z["e"] * .035 - z["nn"] * .036), cart=pr(z["r"] - f * .012 + z["nn"] * .010))


def tomar(b):
    if b < 5: cuarto(b)
    elif b < 16: articulacion(b)
    elif b < 24: cartilago(b)
    elif b < 32: esponjoso(b)
    elif b < 53: biomec(b)
    else: cuarto(b)
    V.E.cierra()


if __name__ == "__main__":
    X.principal(globals())
