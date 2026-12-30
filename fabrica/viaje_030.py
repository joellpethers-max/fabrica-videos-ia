#!/usr/bin/env python3
"""030 Pierna en la correa con la punta estirada: por qué se acalambra la pantorrilla. Pipo -> fibras trabadas -> neurona con acelerador y freno -> sensor del tendón que se enciende al estirar -> la neurona se calma -> pierna de cristal.

Simplificado a propósito: es la explicación con más apoyo (control nervioso alterado por cansancio), no la única; los tamaños y colores no son reales.
"""
import math
from functools import lru_cache

import numpy as np

import cine3d as X
import viaje_021 as A1
import viaje_022 as A2
import viaje_024 as A4
import viaje_025 as A5
import viaje_026 as A6
import viaje_028 as A8
from cine3d import BM, F, SA, V, bola, cable, esfera, mez, onda, ruido, sua, tramo, tri, uni, v3  # noqa: F401

NOMBRE, BPM, PULSOS = "viaje_030", 90, 60
CAPAS = 20
SA.COLOR.update(tela=(.03, .12, .30), media=(.95, .72, .16), ribete=(1., .86, .40), muro=(.46, .30, .27), cuero=(.10, .05, .04), cielo=(1., .86, .72))
ORO, FRIO, ROJO = np.array((1., .62, .10)), np.array((.12, .62, 1.)), np.array((1., .14, .04))


# ---------- Ejercicio ----------
def punta(b):
    """0 pie en ángulo recto, 90 punta estirada del todo."""
    if b < 5:
        return float(tramo(b, (0, 24.), (.5, 24.), (1.6, 62.), (2.0, 76.), (5, 76.)))
    if b < 52:
        return float(tramo(b, (34, 40.), (35.6, 40.), (37.2, 74.), (42.2, 76.), (43.2, 70.), (46.6, 4.), (52, 2.)))
    return float(tramo(b, (52, 50.), (53., 50.), (55.2, 2.), (57.4, 2.), (59.4, 24.), (60, 24.)))


def calambre(b):
    """Cuánto está trabada la pantorrilla."""
    if b < 5:
        return float(sua(b, 1.7, .4))
    if b < 52:
        return float(sua(b, 37.0, .8) * (1 - sua(b, 43.8, 2.6)))
    return 0.


def pose(b):
    g = calambre(b)
    an = 70 + 1.5 * math.sin(b * .7) * (1 - g)
    q = dict(cad=v3(.34, 0, .755), hom=v3(-.16, 0, .765), correas=True, g=g, pu=punta(b), ang=an)
    q["a"] = X.pierna_aire(q["cad"] + v3(.02, -.085, 0), an, an - 3, .02, q["pu"])
    q["a"]["k"] = float(np.clip(.85 - q["pu"] / 85, .0, .85)) * (1 - g)
    q["b"] = X.pierna_aire(q["cad"] + v3(.02, .085, 0), 1, 1, .05, 22)
    if g > 0:                                                              # el pie tironea solo
        d = g * v3(.0022 * math.sin(b * 23), 0, .0016 * math.sin(b * 29 + 1))
        for k in ("bola", "ded"):
            q["a"][k] = q["a"][k] + d
    q["bz"] = {}
    for s in (-1, 1):
        ho = q["hom"] + v3(.015, s * .165, .005)
        q["bz"][s] = X.brazo_libre(ho, ho + .247 * uni(v3(.93, s * .33, -.06)), v3(.98, -s * .02, -.02), s)
    return q


def gemelo(q):
    z = q["a"]
    return z["r"] + z["e"] * .125 + z["nn"] * .045


def cuarto(b):
    E = V.E
    q = pose(b)
    fin = b > 30
    g = q["g"]
    SA.sala(E, 0, q, .85 if fin else .6 - .55 * g, .08 * math.sin(b * math.pi / 7.5), .75 * g)
    A8.cinta(E, q); X.luces(E)
    c = gemelo(q)
    o0, f0 = v3(2.30, -3.25, 1.80), v3(.24, 0, 1.06)
    if not fin:
        z = float(sua(b, 2.9, 1.9)) ** 1.5
        o0, f0 = o0 + v3(-.30, .50, -.05) * float(sua(b, .1, 2.6)), f0 + v3(-.10, 0, .02)
        o, f = mez(o0, c + v3(.19, -.17, -.02), z), mez(f0, c, min(1, 1.5 * z))
        la = .5 + .5 * math.sin(b * math.pi * 4)
        bola(E, "zon", c - q["a"]["nn"] * .012, (.080 + .012 * la) * g + .0005, E.m("zonr", lambda: X.halo("zonr", (1., .05, .02), .75)))
        o = o + .006 * g * v3(math.sin(b * 31), 0, math.sin(b * 27)) * (1 - z)
    else:
        z = float(sua(b, 52, 8)); an = -.38 * (1 - z)
        w = o0 - f0
        o, f = f0 + v3(w[0] * math.cos(an) - w[1] * math.sin(an), w[0] * math.sin(an) + w[1] * math.cos(an), w[2] + .2 * math.sin(math.pi * z)), f0
        f = f + v3(-.10, 0, .02) * float(sua(b, 53, 7))                    # termina mirando donde empieza: loop sin salto
    L = np.linalg.norm(f - o)
    E.camara(o, f, (0, 0, 1), 46, L, 60 if L > 1 else 130)


# ---------- Las fibras se traban ----------
NF, DF = (.080, .014, .012), .030


@lru_cache(1)
def _haz():
    """Un paquete de fibras: lugar de cada una (de costado, en profundidad, radio), cerca unas de otras."""
    rg = np.random.default_rng(30)
    r = [(0., 0., .47)]
    for an, n in ((1.0, 6), (1.98, 12), (2.95, 18)):
        for i in range(n):
            a = 2 * math.pi * i / n + an
            r.append((an * math.cos(a) + rg.uniform(-.05, .05), an * math.sin(a) + rg.uniform(-.05, .05), rg.uniform(.43, .48)))
    return r


def traba(b):
    return float(tramo(b, (5, .0), (6.6, .05), (8.2, 1.), (13, 1.)))


def rayo(L, fa, ancho):
    return np.exp(-(((L - fa) % 1 - .5) / ancho) ** 2)


def nudo(b):
    """El paquete se acorta y se hincha en el medio; las órdenes no paran de llegar."""
    E = V.E
    X.fondo(E, NF, 1.2)
    t = traba(b)
    vi = t * .018 * math.sin(b * 41)
    y = np.linspace(-13, 13, 380)
    s = y + 1.9 * t * np.tanh(y / 2.3) * -.55                                # el medio tira de las puntas hacia adentro
    pan = 1 + t * (.36 * np.exp(-(y / 2.4) ** 2) - .06)
    m = E.m("fibn", lambda: A4.enciende(V.tejido("fibn", (.62, .080, .058), (.34, .024, .022), NF, DF, tipo="musculo", relieve=.35, sss=.4, radio=.2, rug=.36, mojado=.8, escala=.5), 1.))
    a = np.linspace(0, 6.283, 41)
    fa = float(tramo(b, (5, 0.), (7, 1.2), (8.2, 3.4), (13, 14.)))
    ps, us, cs = [], [], []
    for i, (x, z, r) in enumerate(_haz()):
        c = np.stack([x * pan + .05 * np.sin(y * .4 + i) + vi, s, z * pan + .05 * np.cos(y * .35 + i)], 1)
        q, _, ix = cable(c, r * pan * (1 + .010 * np.sin(y * 2.2 + i)), 40)
        ps.append((q.reshape(-1, 3), ix))
        us.append(np.stack(np.broadcast_arrays(np.cos(a)[None] * .8 + i, np.sin(a)[None] * .8, y[:, None] * .60), -1).reshape(-1, 3))
        ol = rayo(np.abs(y) / 9. + .06 * (i % 5), fa * .5, .075) * np.exp(-(y / 7.) ** 2)
        g = (.10 * t * np.exp(-(y / 2.6) ** 2) + (.20 + .55 * t) * ol)[:, None] * ROJO * (1.15, 1.6, 1.4)
        cs.append(np.repeat(g, 41, 0))
    P, ix = SA.junta(ps)
    E.malla("fibn", P, ix, m, np.concatenate(us), np.concatenate(cs))
    # el nervio que trae las órdenes: se abre sobre las fibras de adelante
    ner = E.m("nn", lambda: A4.enciende(V.tejido("nn", (.98, .82, .40), (.86, .58, .18), NF, DF, relieve=.10, sss=.5, radio=.1, rug=.28, mojado=.9), 1.))
    ps, cs = [], []
    nu = v3(-1.4, 4.6, -5.1)
    w = np.linspace(0, 1, 120)[:, None]
    tr = (1 - w) ** 2 * v3(-4.6, 12.5, -5.6) + 2 * (1 - w) * w * v3(-2.0, 8.0, -5.8) + w ** 2 * nu
    q, _, ix = cable(tr, .17 * (1 - .2 * (np.abs(((w[:, 0] * 6) % 1) - .5) < .05)), 18)
    ps.append((q.reshape(-1, 3), ix)); cs.append(np.repeat((.05 + (.5 + 2.4 * t) * rayo(-w[:, 0] * .8, -fa, .10))[:, None] * ORO * 1.6, 19, 0))
    pl = E.m("placa", lambda: X.luz("placa", tuple(ORO), 2.6))
    hp = E.m("placah", lambda: X.halo("placah", (1., .45, .05), 1.2))
    de = [h for h in _haz() if math.hypot(h[0], h[1]) > 2.4 and h[1] < .9 * -abs(h[0]) + .4]
    for j, (x, z, r) in enumerate(sorted(de)):
        yy = (1.9, -.6, 1.2, -1.5, .5, 2.2, -.9)[j % 7]
        pp = float(np.interp(yy, s, pan))
        n = uni(v3(x, 0, z))
        fi = v3(x * pp + vi, yy, z * pp) + n * r * pp * 1.02
        c = (1 - w) ** 3 * nu + 3 * (1 - w) ** 2 * w * (nu + v3(.2, -1.6, -.2)) + 3 * (1 - w) * w ** 2 * (fi + n * 1.1 + v3(0, .9, 0)) + w ** 3 * fi
        q, _, ix = cable(c, np.interp(w[:, 0], [0, .85, 1], [.085, .048, .060]), 12)
        ps.append((q.reshape(-1, 3), ix)); cs.append(np.repeat((.05 + (.5 + 2.4 * t) * rayo(-w[:, 0] * .5 - .8, -fa, .08))[:, None] * ORO * 1.6, 13, 0))
        l = float(rayo(np.array(-1.3), -fa, .16))
        for k in range(5):
            d = v3(-n[2], 0, n[0]) * math.cos(k * 1.257) + v3(0, 1, 0) * math.sin(k * 1.257)
            bola(E, f"pl{j}_{k}", fi + d * .15 + n * .01, .062 + .03 * l * t, pl)
        bola(E, f"ph{j}", fi, .55 * t * (.35 + .65 * l) + .01, hp)
    P, ix = SA.junta(ps)
    E.malla("nn", P, ix, ner, P, np.concatenate(cs))
    z = float(sua(b, 5, 8)); an = -.75 + 1.05 * z; d = 15.5 - 5.6 * float(sua(b, 6.4, 5))
    f = v3(0, .6 - .4 * z, 0)
    o = f + v3(d * math.sin(an), -2.4 + 3.2 * z, -d * math.cos(an)) + .05 * t * v3(math.sin(b * 37), math.cos(b * 33), 0)
    E.camara(o, f, (.14 * math.sin(b * .5), 1, 0), 56, np.linalg.norm(f - o) - 3.4, 9.)
    V.linterna(o, f, (1, 0, 0), 1700, (1., .95, .90), 1.6, .7)
    E.foco("cantos", (7., 5.5, -4.), 1500, (.40, .62, 1.), 1.2)
    E.foco("fondo", (-7, -5, 1.), 1500, (1., .40, .22), 1.6)


# ---------- La neurona: acelerador y freno ----------
def freno(b):
    """El freno no llega al principio; llega cuando el tendón avisa."""
    return 0. if b < 22 else float(sua(b, 30.2, 2.4))


@lru_cache(1)
def _fases():
    x = np.arange(12, 36, .01)
    return x, np.concatenate([[0], np.cumsum([2.4 * (1 - .93 * freno(t)) for t in x[:-1]])]) * .01


def neurona(b):
    E = V.E
    X.fondo(E, (.012, .012, .050), 1.6)
    fr = freno(b)
    fa = float(np.interp(b, *_fases()))
    k = fa % 1
    f0 = (math.exp(-k * 3.2) * min(1, k / .06)) * (1 - .88 * fr)
    m = E.m("neu", lambda: A2.mat_neurona("neu"))
    rg = np.random.default_rng(12)
    L = [v3(0, 0, 0)]
    while len(L) < 22:
        c = v3(rg.uniform(-13, 13), rg.uniform(4, 20), rg.uniform(-7, 7))
        if all(np.linalg.norm(c - a) > 3.3 for a in L):
            L.append(c)
    base = mez(np.array((.18, .30, .95)) * .30, np.array((.08, .55, .85)) * .55, fr)
    for i, c in enumerate(L):
        f = f0 if i == 0 else .10 * max(0., math.sin(b * 1.3 + i * 2.1)) + (.35 * f0 if i % 4 == 1 else 0)
        g = rg.uniform(0, 6.28) if i else .7
        M = np.eye(4); M[:3, :3] = np.array(((math.cos(g), -math.sin(g), 0), (math.sin(g), math.cos(g), 0), (0, 0, 1))); M[:3, 3] = c
        E.copia(f"mo{i}", (f"motora{i % 5}", lambda i=i: A4.motora(i % 5)), M, mez(base, np.array((1., .22, .04)) * 3.0, f), m)
        if i == 0:
            M0 = M
    bola(E, "mh", (0, 0, 0), 1.0 + 1.7 * f0, E.m("halr", lambda: X.halo("halr", (1., .20, .04), 1.2)))
    if fr > .02:
        bola(E, "mf", (0, 0, 0), 2.1 * fr, E.m("half", lambda: X.halo("half", (.10, .55, 1.), .7)))
    ner = E.m("ent", lambda: A4.enciende(V.tejido("ent", (.90, .84, .70), (.60, .55, .50), (.012, .012, .05), .03, relieve=.10, sss=.5, radio=.1, rug=.28, mojado=.9), 1.))
    r2 = np.random.default_rng(5)
    ps, cs = [], []
    w = np.linspace(0, 1, 160)[:, None]
    for lado, col, on, nom in ((-1, ORO, 1 - .45 * fr, "o"), (1, FRIO, max(.0, fr if b > 22 else 0.), "f")):
        fa2 = fa if lado < 0 else b * 2.2
        A, B_, C_, D_ = v3(lado * 3.6, -1.0, 9.0), v3(lado * 3.4, -1.7, 4.6), v3(lado * 2.8, -1.9, 2.6), v3(lado * 1.40, -1.05, 1.15)
        tr = (1 - w) ** 3 * A + 3 * (1 - w) ** 2 * w * B_ + 3 * (1 - w) * w ** 2 * C_ + w ** 3 * D_
        llega = 1. if lado < 0 else float(np.clip((b - 29.) / 1.2, 0, 3))
        luz_ = lambda q_: ((.10 if lado < 0 else .05) + 3.0 * on * rayo(-q_ * 1.4, -fa2, .13) + (3. * rayo(-q_ * 1.4, -fa2, .13) * (q_ < llega) * (lado > 0) * (b > 29) * (1 - on)))[:, None] * col
        q, _, ix = cable(tr, .16 * (1 - .22 * (np.abs(((w[:, 0] * 7) % 1) - .5) < .04)), 18)
        ps.append((q.reshape(-1, 3), ix)); cs.append(np.repeat(luz_(w[:, 0]), 19, 0))
        bt = E.m("bot" + nom, lambda: X.luz("bot" + nom, tuple(col), 1.4))
        ap = E.m("bota", lambda: V.liso("bota", (.16, .22, .30), .4, coat=.6, sss=.2))
        for j in range(9):
            d = uni(v3(lado * .75, -.80, .50) + r2.normal(0, .50, 3))
            fi = d * .80
            s = np.linspace(0, 1, 40)[:, None]
            c = (1 - s) ** 2 * D_ + 2 * (1 - s) * s * (D_ * .55 + d * .95 + r2.normal(0, .14, 3)) + s ** 2 * fi
            q, _, ix = cable(c, .058 - .020 * s[:, 0], 10)
            ps.append((q.reshape(-1, 3), ix)); cs.append(np.repeat(luz_(1 + s[:, 0] * .3), 11, 0))
            bola(E, f"b{nom}{j}", fi, .090 + .040 * on, bt if on > .08 else ap)
            if on > .08:                                                   # suelta su mensaje sobre la neurona
                for h in range(4):
                    u = (b * 1.3 + h / 4 + j * .13) % 1
                    bola(E, f"m{nom}{j}_{h}", fi - d * .16 * u + v3(math.sin(h * 2 + j), math.cos(h * 3 + j), math.sin(h * 5 + j)) * .10 * u, .024 * math.sin(math.pi * u) * on, bt)
    P, ix = SA.junta(ps)
    E.malla("ent", P, ix, ner, P, np.concatenate(cs))
    ro = E.m("ord", lambda: X.luz("ord", (1., .20, .04), 6.))               # las órdenes bajan por el cable
    for h in range(8):
        n = math.floor(fa) - h
        t0 = float(np.interp(n, _fases()[1], _fases()[0])) if n >= 0 else -9
        u = (b - t0 - .05) / 1.1
        if n >= 0 and 0 < u < 1:
            for i in range(6):
                kk = max(0., u - .018 * i)
                bola(E, f"or{h}_{i}", M0[:3, :3] @ v3(.14 * math.sin(kk * 9), .14 * math.cos(kk * 7) - .14 + 1.2 * kk ** 2, -.5 - 12 * kk), .20 - .025 * i, ro)
    g = V.semillas(60, 41)
    ra = E.m("rayo", lambda: X.luz("rayo", (.75, .85, 1.), 3.))
    for i in range(60):
        bola(E, f"pv{i}", v3(12 * (g["r"][i] - .5), 10 * g["z"][i] - 1, 7 * g["v"][i]) + .3 * v3(math.sin(b * .4 + i), 0, math.cos(b * .3 + i)), .022, ra)
    if b < 22:
        z = (b - 13) / 8; an = -.45 + .75 * z; d = 9.0 - 1.4 * z
    else:
        z = (b - 29) / 5; an = .48 - .42 * z; d = 6.9 + .9 * z
    f = v3(0, 0, .55 - .25 * z)
    o = f + v3(d * math.sin(an), -d * math.cos(an), 1.5 - 1.0 * z)
    E.camara(o, f, (.08 * math.sin(b * .4), 0, 1), 58, np.linalg.norm(o) - .5, 12.)
    E.foco("cam", o + v3(1.5, 0, 2.), 420, (.80, .76, 1.), .6)
    E.foco("contra", f + v3(-4, 6, 3.), 900, tuple(mez((.90, .25, .60), (.20, .60, 1.), fr)), 1.2)
    E.foco("contra2", f + v3(5, 5, -2.5), 900, (.15, .50, 1.), 1.2)


# ---------- El sensor del tendón ----------
NT, DT = (.050, .022, .030), .018


def tira(b):
    """Tensión del tendón cuando se estira la pantorrilla."""
    return float(tramo(b, (21, 0.), (22.4, 0.), (25.4, 1.), (29, 1.)))


@lru_cache(1)
def _hebras():
    rg = np.random.default_rng(9)
    r = []
    for i in range(64):
        a, d = rg.uniform(0, 6.283), 1.75 * math.sqrt(rg.uniform(0, 1))
        r.append((d * math.cos(a), d * math.sin(a), rg.uniform(.10, .19), rg.uniform(0, 6.28), rg.uniform(.75, 1.25)))
    return r


@lru_cache(1)
def _fase_t():
    x = np.arange(20, 30, .01)
    return x, np.concatenate([[0], np.cumsum([.15 + 2.1 * tira(t) for t in x[:-1]])]) * .01


def tendon(b):
    """Hebras de colágeno trenzadas con las puntas de un nervio: al tensarse lo aprietan y el nervio dispara."""
    E = V.E
    X.fondo(E, NT, 1.2)
    t = tira(b); fa = float(np.interp(b, *_fase_t()))
    y = np.linspace(-12, 12, 420)
    fus = .50 + .62 * np.exp(-((y - .3) / 3.4) ** 2)
    am = .34 * (1 - .82 * t)
    junt = 1 - .24 * t
    mc = E.m("cole", lambda: V.tejido("cole", (1., .90, .76), (.88, .66, .52), NT, DT, brillo=.10, relieve=.18, sss=.5, radio=.12, rug=.32, mojado=.8, escala=.8))
    ps = []
    for i, (x, z, g, fz, v) in enumerate(_hebras()):
        c = np.stack([(x * fus + am * np.sin(y * 1.35 * v + fz)) * junt, y, (z * fus + am * .7 * np.cos(y * 1.35 * v + fz)) * junt], 1)
        ps.append(cable(c, g * (1 - .10 * t), 14)[::2])
    P, ix = SA.junta(ps)
    E.malla("cole", P, ix, mc, P * (1, .25, 1))
    # arriba siguen las fibras del músculo
    mf = E.m("fibt", lambda: V.tejido("fibt", (.62, .085, .060), (.34, .024, .022), NT, DT, tipo="musculo", relieve=.30, sss=.4, radio=.2, rug=.38, mojado=.8, escala=.5))
    a = np.linspace(0, 6.283, 41); yy = np.linspace(2.6, 14, 140)
    ps, us = [], []
    for i in range(9):
        an = i * 2.4; d = 1.05 * math.sqrt(i / 3.2)
        r = .60 * np.clip((yy - 2.6) / 1.6, 0, 1) ** .5 + .01
        c = np.stack([d * math.cos(an) * (.45 + .55 * np.clip((yy - 2.6) / 3, 0, 1)), yy + .5 * t * 0 + .3 * math.sin(i * 1.7), d * math.sin(an) * (.45 + .55 * np.clip((yy - 2.6) / 3, 0, 1))], 1)
        q, _, ix = cable(c, r, 40)
        ps.append((q.reshape(-1, 3), ix)); us.append(np.stack(np.broadcast_arrays(np.cos(a)[None] * .8 + i, np.sin(a)[None] * .8, yy[:, None] * .6), -1).reshape(-1, 3))
    E.malla("fibt", *SA.junta(ps), mf, np.concatenate(us))
    # cápsula
    ca = np.linspace(-7.5, 5.0, 160)
    R = (2.05 * (.50 + .62 * np.exp(-((ca - .3) / 3.4) ** 2)) + .16) * (1 - .20 * t)
    aa = np.linspace(0, 2 * np.pi, 81)
    P = np.stack(np.broadcast_arrays(R[:, None] * np.cos(aa), ca[:, None], R[:, None] * np.sin(aa)), -1)
    E.malla("capt", P.reshape(-1, 3), tri(160, 81), E.m("capt", lambda: A6.membr("capt", (.55, .82, 1.), .30, .10, .01, .30)))
    # el nervio: tronco que entra de costado y ramas que se meten entre las hebras
    ner = E.m("ib", lambda: A4.enciende(V.tejido("ib", (.55, .82, .98), (.26, .50, .80), NT, DT, relieve=.10, sss=.5, radio=.1, rug=.28, mojado=.9), 1.))
    nu = v3(1.30, .9, -1.75) * v3(1 - .12 * t, 1, 1 - .12 * t)
    w = np.linspace(0, 1, 150)[:, None]
    tr = (1 - w) ** 3 * nu + 3 * (1 - w) ** 2 * w * (nu + v3(1.0, .9, -.5)) + 3 * (1 - w) * w ** 2 * v3(3.0, 4.6, -1.4) + w ** 3 * v3(3.2, 13., -.4)
    ps, cs = [], []
    luz_ = lambda q_: (.05 + (.25 + 3.2 * t) * rayo(q_, fa, .11) + .30 * t)[:, None] * FRIO
    q, _, ix = cable(tr, np.interp(w[:, 0], [0, .1, 1], [.08, .16, .17]) * (1 - .2 * (np.abs(((w[:, 0] * 8) % 1) - .5) < .05)), 18)
    ps.append((q.reshape(-1, 3), ix)); cs.append(np.repeat(luz_(1 + w[:, 0] * 1.1), 19, 0))
    rg = np.random.default_rng(2)
    pu = E.m("puib", lambda: X.luz("puib", tuple(FRIO), 4.))
    hb = E.m("puibh", lambda: X.halo("puibh", (.10, .55, 1.), 1.0))
    for j in range(13):
        a0 = -math.pi / 2 + rg.uniform(-1.25, 1.25); y1 = (-3.6 + .55 * j)
        s = np.linspace(0, 1, 70)[:, None]
        rr = .98 * junt * (.50 + .62 * math.exp(-((y1 - .3) / 3.4) ** 2)) * 1.75
        p1 = v3(rr * .95 * math.cos(a0), mez(nu[1], y1, .6), rr * 1.0 * math.sin(a0) - .22)
        fi = v3(rr * .62 * math.cos(a0 + .7 * (-1) ** j), y1, rr * .80 * math.sin(a0 + .3 * (-1) ** j) - .12)
        c = (1 - s) ** 2 * nu + 2 * (1 - s) * s * p1 + s ** 2 * fi
        c = c + np.concatenate([.07 * np.sin(s * 14 + j), 0 * s, .05 * np.cos(s * 12 + j)], 1) * np.sin(np.pi * s)
        q, _, ix = cable(c, .060 - .022 * s[:, 0], 11)
        ps.append((q.reshape(-1, 3), ix)); cs.append(np.repeat(luz_(1 - s[:, 0] * .5), 12, 0))
        l = float(rayo(np.array(.5), fa, .16))
        bola(E, f"pi{j}", fi, .070 * (1 + .5 * t * l), pu if t > .1 else ner)
        bola(E, f"ph{j}", fi, .42 * t * (.4 + .6 * l) + .001, hb)
    P, ix = SA.junta(ps)
    E.malla("ib", P, ix, ner, P, np.concatenate(cs))
    z = float(sua(b, 21, 8)); an = .62 - .85 * z; d = 9.6 - 2.3 * float(sua(b, 21.5, 4))
    f = v3(.25, .5 + .5 * z, 0)
    o = f + v3(d * math.sin(an), 2.2 - 2.6 * z, -d * math.cos(an))
    E.camara(o, f, (.12 * math.sin(b * .5), 1, 0), 56, np.linalg.norm(f - o) - 1.5, 9.)
    V.linterna(o, f, (1, 0, 0), 1250, (1., .94, .86), 1.8, .9)
    E.foco("cantos", (5.5, 5.5, -2.), 800, (.35, .65, 1.), 1.)
    E.foco("fondo", (-6, 3, 4.), 1100, (1., .50, .30), 2.2)


# ---------- Pierna de cristal ----------
def cam_bio(b):
    z = (b - 34) / 18
    f = v3(.52, -.05, 1.36)
    return f + v3(.62 - .66 * z, -1.62, .08), f, (0, 0, 1), 46


class Tenso:
    """La pantorrilla se enciende y se hincha mientras está trabada; al estirarla se aclara."""
    def __init__(self, E, g, cal):
        self.E, self.g, self.c = E, g, cal

    def __getattr__(self, k):
        return getattr(self.E, k)

    def malla(self, k, P, ix, m, U=None, C=None):
        if k in ("gemelo0", "gemelo1", "soleo"):
            m = self.E.m("gemE", lambda: A4.enciende(V.tejido("gemE", (.74, .085, .06), (.42, .03, .025), dens=0, tipo="musculo", relieve=.22, sss=.35, radio=.03, mojado=.5), 1.))
            n = np.asarray(P).reshape(-1, 3).shape[0]
            C = np.tile(np.array((1., .09, .02)) * (.04 + .95 * self.g) + np.array((0, .30, .26)) * .8 * self.c, (n, 1))
        return self.E.malla(k, P, ix, m, U, C)


def nervio(q):
    """Del tendón de Aquiles, por detrás de la pierna, hasta la médula."""
    from scipy.interpolate import CubicSpline
    z = q["a"]
    f = uni(z["r"] - z["h"]); at = v3(f[2], 0, -f[0])
    T = A1.Tronco(q)
    p = np.array([z["t"] - z["e"] * .070 + z["nn"] * .036, z["r"] + z["e"] * .22 + z["nn"] * .022, z["r"] + z["e"] * .06 + z["nn"] * .030, z["r"] - f * .06 + at * .034, z["h"] + f * .16 + at * .030, z["h"] + v3(-.010, .025, -.030), T(v3(T.L - .06, -.012, -.055)), T(v3(T.L * .60, 0, -.066))])
    u = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))])
    return CubicSpline(u, p)(np.linspace(0, u[-1], 220))


def biomec(b):
    E = V.E
    q = pose(b); q["aire"] = .4
    g = q["g"]
    cal = float(sua(b, 45.6, 1.8))
    SA.sala(X.Cristal(E, ("cue_tela", "cue_piel_a", "cue_media_a", "brazo_i"), ("unas", "aros_a")), 0, q, mez(.8, .05, g), 0., .6 * g)
    A8.cinta(E, q); X.luces(E)
    E.foco("detalle", (1.0, -1.5, 1.7), 16, (1., .95, .90), .5, (.50, 0, 1.4), "AREA")
    A1.organos(0, q, 0, False, A2.esqueleto(q))
    BM.pierna(Tenso(E, g * (.80 + .20 * math.sin(b * 19)), cal), q)
    A8.isquios(E, dict(q, ang=66), (.02, .004, .002))
    A5.tapa(E, "tapab", q["b"])
    c = gemelo(q)
    if g > .03:
        bola(E, "zon", c - q["a"]["nn"] * .014, .095 * g * (.85 + .15 * math.sin(b * 12)), E.m("zonr", lambda: X.halo("zonr", (1., .05, .02), .50)))
    n = nervio(q)
    E.malla("nerv", *cable(n, .0042, 12)[::2], E.m("nerv", lambda: V.liso("nerv", (.95, .80, .38), .35, coat=.6, brillo=.12)))
    on = float(sua(b, 44.4, 1.))
    if on > .02:                                                           # el aviso del tendón sube hasta la médula
        lz, ha = E.m("avf", lambda: X.luz("avf", tuple(FRIO), 7.)), E.m("avh", lambda: X.halo("avh", (.10, .55, 1.), 1.6))
        bola(E, "ten0", n[0], .050 * on * (.8 + .2 * math.sin(b * 9)), ha)
        for i in range(7):
            u = (b * .55 + i / 7) % 1
            p = n[int(u * 219)]
            bola(E, f"av{i}", p, .0085 * on, lz); bola(E, f"ah{i}", p, .026 * on, ha)
    o, f, up, fov = cam_bio(b)
    E.camara(o, f, up, fov, np.linalg.norm(f - o), 80)


def puntos(b):
    if not 34 <= b < 52:
        return {}
    q = pose(b)
    pr = X.proyecta(*cam_bio(b))
    z = q["a"]
    return dict(g=round(q["g"], 3), pu=round(90 + q["pu"], 1), rod=pr(z["r"]), tob=pr(z["t"]), pie=pr(z["ded"]), gem=pr(gemelo(q)), ten=pr(nervio(q)[0]), med=pr(nervio(q)[-1]))


def tomar(b):
    if b < 5: cuarto(b)
    elif b < 13: nudo(b)
    elif b < 21: neurona(b)
    elif b < 29: tendon(b)
    elif b < 34: neurona(b)
    elif b < 52: biomec(b)
    else: cuarto(b)
    V.E.cierra()


if __name__ == "__main__":
    X.principal(globals())
