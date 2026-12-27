#!/usr/bin/env python3
"""028 Estirar isquios con la correa en el pie: por qué llegás más lejos en segundos. Muslo -> huso muscular (sensor) -> reflejo en la médula -> el sensor se calma -> pierna de cristal.

Simplificado a propósito: el huso es mucho más chico y hay miles; los ángulos son de ejemplo. La ganancia rápida viene sobre todo de tolerar más el estiramiento, no de un músculo más largo.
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
from cine3d import BM, F, SA, V, bola, cable, esfera, mez, onda, ruido, sua, tramo, tri, uni, v3  # noqa: F401

NOMBRE, BPM, PULSOS = "viaje_028", 84, 56
CAPAS = 20                                                                 # varios vidrios uno detrás del otro
SA.COLOR.update(tela=(.16, .10, .34), media=(.20, .75, .62), ribete=(.55, 1., .85), muro=(.58, .48, .42), cuero=(.06, .15, .17), cielo=(1., .84, .70))
AMA = (1., .62, .10)


# ---------- Ejercicio ----------
def alza(b):
    """Ángulo de la pierna con el piso, en grados."""
    if b < 28:
        return float(tramo(b, (0, 60.), (1.4, 66.), (2.2, 65.), (3., 66.5), (5, 66.)))
    if b < 47:
        return float(tramo(b, (28, 64.), (29.8, 66.), (30, 66.), (30.5, 73.), (31, 64.), (31.5, 74.), (32, 64.), (32.5, 73.), (33, 65.), (34.5, 64.), (36, 66.), (38, 66.), (40, 70.), (41.2, 70.), (43.2, 74.), (44.2, 74.), (46, 78.), (47, 78.)))
    return float(tramo(b, (47, 66.), (50.5, 78.), (52.4, 78.), (55.4, 60.), (56, 60.)))


def rebota(b):
    """El error: rebotes rápidos."""
    return float(sua(b, 29.9, .4) * (1 - sua(b, 33., .9)))


def pose(b):
    q = dict(cad=v3(.34, 0, .755), hom=v3(-.16, 0, .765), correas=True, ang=alza(b), g=rebota(b))
    q["a"] = X.pierna_aire(q["cad"] + v3(.02, -.085, 0), q["ang"], q["ang"] - 2.5, .02, 8)
    q["b"] = X.pierna_aire(q["cad"] + v3(.02, .085, 0), 1, 1, .05, 22)
    if b < 5:                                                              # se queda trabada: tironea sin avanzar
        q["a"]["bola"] = q["a"]["bola"] + .002 * v3(math.sin(b * 31), 0, 0) * float(sua(b, 1.2, .5))
    q["bz"] = {}
    for s in (-1, 1):
        ho = q["hom"] + v3(.015, s * .165, .005)
        co = ho + .247 * uni(v3(.93, s * .33, -.06))
        q["bz"][s] = X.brazo_libre(ho, co, v3(.98, -s * .02, -.02), s)
    return q


def cinta(E, q):
    """Correa: de la polea a la planta del pie, con un lazo que lo abraza."""
    z = q["a"]
    p = uni(z["ded"] - z["bola"]); lat = v3(0, 1, 0); n = uni(np.cross(p, lat))
    n = n * (1 if n @ z["e"] > 0 else -1)                                    # hacia afuera de la planta
    c = mez(z["bola"], z["t"], .16) + n * .003
    w = np.linspace(0, 2 * np.pi, 60)
    x, y = .057 * np.cos(w), .0375 * np.sin(w)
    P = c + x[:, None] * lat + y[:, None] * n
    T = np.gradient(P, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True)
    N = np.cross(T, p)
    g = np.linspace(0, 2 * np.pi, 13)
    k = P[:, None] + (.017 * np.cos(g))[None, :, None] * p + (.0032 * np.sin(g))[None, :, None] * N[:, None]
    E.malla("lazo", k.reshape(-1, 3), tri(60, 13), E.m("lazo", lambda: V.liso("lazo", (.86, .30, .16), .8, tela=.6, relieve=.3, escala=400.)))
    a, b_ = c + n * .040, v3(-1.56, -.36, .94)
    t = np.linspace(0, 1, 60)[:, None]
    E.malla("sogas", *cable(a + (b_ - a) * t + v3(0, 0, -.012) * np.sin(np.pi * t), .0052, 12)[::2], E.m("soga", lambda: V.liso("soga", (.62, .56, .44), .85, tela=.4, relieve=.5, escala=420.)))


def cuarto(b):
    E = V.E
    q = pose(b)
    fin = b > 28
    SA.sala(E, 0, q, .85 if fin else .20, .08 * math.sin(b * math.pi / 7))
    cinta(E, q); X.luces(E)
    z_ = q["a"]
    f_ = uni(z_["r"] - z_["h"]); at = v3(f_[2], 0, -f_[0])
    g = z_["h"] + f_ * .30 + at * .062 + v3(0, -.02, 0)
    o0, f0 = v3(2.55, -3.25, 1.75), v3(.22, 0, 1.03)
    if not fin:
        z = .42 * float(sua(b, .2, 2.2)) + .58 * float(sua(b, 2.5, 2.)) ** 1.5
        o, f = mez(o0, g + v3(.17, -.12, -.01), z), mez(f0, g, min(1, 1.5 * z))
        bola(E, "zon", g - at * .010, .075 * float(sua(b, .8, .8)) * (1 + .10 * math.sin(b * math.pi * 2)), E.m("zonr", lambda: X.halo("zonr", (1., .10, .03), 1.4)))
    else:
        z = float(sua(b, 47, 9)); an = -.40 * (1 - z)
        w = o0 - f0
        o, f = f0 + v3(w[0] * math.cos(an) - w[1] * math.sin(an), w[0] * math.sin(an) + w[1] * math.cos(an), w[2] + .25 * math.sin(math.pi * z)), f0
    L = np.linalg.norm(f - o)
    E.camara(o, f, (0, 0, 1), 46, L, 60 if L > 1 else 130)


# ---------- El sensor: huso muscular ----------
NH, DH = (.075, .016, .016), .034


def estira(b):
    """Cuánto se alargó el músculo: tirón, vuelta, y después una subida lenta que se sostiene."""
    if b < 20:
        return 1 + float(tramo(b, (5, .0), (6.6, .0), (7.4, .22), (8.6, .20), (9.4, .04), (10., .04), (10.7, .24), (13, .24)))
    return 1 + float(tramo(b, (20, .20), (22, .20), (24.4, .28), (25.4, .28), (28, .34)))


def ritmo(b):
    """Disparos por pulso del sensor: muchos cuando el estirón es rápido, menos si se sostiene."""
    v = max(0., (estira(b + .1) - estira(b - .1)) / .2)
    cal = 1 - .72 * float(sua(b, 20.5, 5.)) if b >= 20 else 1.
    return (.45 + 12. * min(v, .32) + 3.2 * (estira(b) - 1)) * cal


@lru_cache(1)
def _fase():
    x = np.arange(4, 30, .01)
    return x, np.concatenate([[0], np.cumsum([ritmo(t) for t in x[:-1]])]) * .01


def fase(b):
    return float(np.interp(b, *_fase()))


INTRA = [(0, 0, .115, 1), (.29, .12, .100, 1), (-.27, .16, .078, 0), (.10, -.30, .078, 0), (-.20, -.22, .074, 0)]     # de costado, profundidad, radio, con bolsa


def rcap(y):
    """Radio de la cápsula: huso panzón en el medio y fino en las puntas."""
    return .22 + .74 * np.exp(-(np.abs(y) / 3.1) ** 2.6)


def huso(b):
    E = V.E
    X.fondo(E, NH, 1.2)
    st = estira(b); cal = float(sua(b, 20.5, 5.)) if b >= 20 else 0.
    ola = float(min(1., ritmo(b) / 3.4))
    # fibras comunes alrededor
    m = E.m("fibh", lambda: V.tejido("fibh", (.60, .085, .060), (.32, .024, .022), NH, DH, tipo="musculo", relieve=.30, sss=.4, radio=.25, rug=.38, mojado=.8, escala=.5, color=True))
    y = np.linspace(-13, 13, 300); a = np.linspace(0, 6.283, 49)
    ps, us, cs = [], [], []
    for i, (x, z, r) in enumerate([(-2.25, 1.7, 1.02), (2.35, 1.3, 1.05), (.1, 2.9, 1.1), (-4.3, 2.9, 1.1), (4.4, 2.7, 1.05), (-2.2, 4.4, 1.1), (2.3, 4.5, 1.1), (-6.4, 3.9, 1.1), (6.5, 3.8, 1.1), (0, 5.8, 1.1), (-4.4, 5.6, 1.1), (4.5, 5.6, 1.1)]):
        c = np.stack([x + .12 * np.sin(y * .25 + i), y, z + .10 * np.cos(y * .2 + i)], 1)
        q, _, ix = cable(c, r / math.sqrt(st), 48)
        ps.append((q.reshape(-1, 3), ix)); cs.append(np.ones((q.shape[0] * 49, 3)))
        us.append(np.stack(np.broadcast_arrays(np.cos(a)[None] * .9 + i, np.sin(a)[None] * .9, y[:, None] / st * .62), -1).reshape(-1, 3))
    P, ix = SA.junta(ps)
    E.malla("fibh", P, ix, m, np.concatenate(us), np.concatenate(cs))
    # tejido que las envuelve: hebras onduladas que se enderezan al estirar
    mc = E.m("cola", lambda: V.tejido("cola", (.92, .84, .76), (.72, .58, .52), NH, DH, relieve=.15, sss=.5, radio=.1, rug=.35, mojado=.7))
    rg = np.random.default_rng(6)
    ps = []
    for i in range(46):
        x0 = rg.uniform(-5, 5); z0 = 1.35 + .10 * abs(x0) + rg.uniform(-.25, .35) - .75 * math.exp(-((abs(x0) - 2.3) / .8) ** 2) + .55 * math.exp(-(x0 / .9) ** 2)
        am = .26 * max(.12, 1 - (st - 1) / .30)
        w = np.linspace(-13, 13, 320)
        ps.append(cable(np.stack([x0 + am * np.sin(w / st * 3.1 + i), w, z0 + .4 * am * np.cos(w / st * 3.1 + i)], 1), rg.uniform(.018, .034), 7)[::2])
    E.malla("cola", *SA.junta(ps), mc)
    # cápsula
    yy = np.linspace(-9, 9, 200)
    R = rcap(yy / st) / st ** .4
    aa = np.linspace(0, 2 * np.pi, 81)
    P = np.stack(np.broadcast_arrays(R[:, None] * np.cos(aa) * (1 + .02 * np.sin(yy[:, None] * 5)), yy[:, None], R[:, None] * np.sin(aa)), -1)
    E.malla("caps", P.reshape(-1, 3), tri(200, 81), E.m("caps", lambda: A6.membr("caps", (.45, .75, 1.), .60, .30, .05, .10)))
    # fibras finas de adentro
    mi = E.m("intra", lambda: V.tejido("intra", (.86, .20, .22), (.50, .05, .08), NH, DH, tipo="musculo", relieve=.25, sss=.5, radio=.15, rug=.34, mojado=.8, escala=.25, color=True))
    mn = E.m("nuc", lambda: V.tejido("nuc", (.34, .16, .62), (.18, .06, .40), NH, DH, relieve=.2, sss=.5, radio=.1, mojado=.6, brillo=.15))
    ner = E.m("ia", lambda: A4.enciende(V.tejido("ia", (.98, .80, .36), (.86, .56, .16), NH, DH, relieve=.10, sss=.5, radio=.1, rug=.28, mojado=.9), 1.))
    fa = fase(b)
    nudo = v3(.62, .9 * st, -.72)
    nc, ncol = [], []
    for j, (x, z, r, bolsa) in enumerate(INTRA):
        k = .30 + .70 * rcap(yy / st) / .96
        c = np.stack([x * k, yy, z * k], 1)
        rr = r * (1 + (1.0 if bolsa else .35) * np.exp(-(yy / st / .95) ** 2)) / st ** .4
        q, _, ix = cable(c, rr, 24)
        ag = np.linspace(0, 6.283, 25)
        E.malla(f"in{j}", q.reshape(-1, 3), ix, mi, np.stack(np.broadcast_arrays(np.cos(ag)[None] * .5 + j, np.sin(ag)[None] * .5, yy[:, None] / st * .6), -1).reshape(-1, 3), np.repeat(np.clip(.45 + .55 * np.abs(yy / st) / 1.6, 0, 1)[:, None] * np.ones(3), 25, 0) * (1.7, 1.2, 1.2))
        for h in range(7 if bolsa else 5):
            u = (h - (3 if bolsa else 2)) * .19 * st
            bola(E, f"nu{j}_{h}", (x + .9 * r * math.sin(h * 2.3) * bolsa, u, z - .7 * r), r * .62, mn)
        # espiral del nervio: se abre cuando la fibra se alarga
        w = np.linspace(-1, 1, 260)
        vu = 6.5 if bolsa else 5
        yv = w * 1.05 * st
        rv = np.interp(yv, yy, rr) + .030
        an = 2 * np.pi * vu * (w + 1) / 2 + j
        kk = np.interp(yv, yy, k)
        e = np.stack([x * kk + rv * np.cos(an), yv, z * kk + rv * np.sin(an)], 1)
        s = np.linspace(0, 1, 60)[:, None]
        sal = (1 - s) ** 2 * e[-1] + 2 * (1 - s) * s * (e[-1] * .4 + nudo * .6 + v3(0, .35, -.1)) + s ** 2 * nudo
        e = np.concatenate([e, sal[1:]])
        q, _, ix = cable(e, .032 if bolsa else .026, 9)
        nc.append((q.reshape(-1, 3), ix))
        L = np.linspace(0, 1, len(e))
        pul = np.exp(-(((fa * 1.0 - L * .55 + .5) % 1 - .5) / .075) ** 2)
        ncol.append(np.repeat((pul * (.5 + 1.9 * ola) + .10 + .35 * ola)[:, None] * np.array(AMA) * 1.7, 10, 0))
    w = np.linspace(0, 1, 140)[:, None]
    tr = (1 - w) ** 3 * nudo + 3 * (1 - w) ** 2 * w * (nudo + v3(.8, .8, -.5)) + 3 * (1 - w) * w ** 2 * v3(1.9, 4.2, -.7) + w ** 3 * v3(1.9, 11., .2)
    q, _, ix = cable(tr, np.interp(w[:, 0], [0, .08, 1], [.06, .125, .14]) * (1 - .22 * (np.abs(((w[:, 0] * 9) % 1) - .5) < .05)), 18)
    nc.append((q.reshape(-1, 3), ix))
    pul = np.exp(-(((fa - .55 - w[:, 0] * 1.6 + .5) % 1 - .5) / .11) ** 2)
    ncol.append(np.repeat((pul * (.4 + 2.2 * ola) + .06)[:, None] * np.array(AMA) * 1.7, 19, 0))
    P, ix = SA.junta(nc)
    E.malla("ia", P, ix, ner, P, np.concatenate(ncol))
    ha = E.m("iah", lambda: X.halo("iah", (1., .50, .06), 1.0))
    bola(E, "iah", (0, 0, -.1), 1.25 * (.25 + .75 * ola * (1 - .6 * cal)), ha)
    if b < 20:
        z = float(sua(b, 5, 7))
        an, d = -.55 + .75 * z, 11.5 - 5.6 * z
        f = v3(.10, .2 * z, 0)
    else:
        z = float(sua(b, 20, 8))
        an, d = .55 - .75 * z, 5.6 + 2.8 * z
        f = v3(.15, .3, 0)
    o = f + v3(d * math.sin(an), -.9 + .8 * z, -d * math.cos(an))
    o = o + .015 * ola * v3(math.sin(b * 40), math.cos(b * 37), 0)
    E.camara(o, f, (.10 * math.sin(b * .5), 1, 0), 56, np.linalg.norm(f - o) - .3, 9.)
    V.linterna(o, f, (1, 0, 0), 620, (1., .95, .90), 1.3, .5)
    E.foco("cantos", (4.5, 5.5, -1.), 700, (.45, .65, 1.), 1.)
    E.foco("fondo", (-4, -6, -2.), 500, (1., .45, .25) if b < 20 else tuple(mez((1., .45, .25), (.25, .85, 1.), cal)), 1.2)


# ---------- La médula: el reflejo ----------
GOLPES = (13.6, 14.6, 15.6, 16.6, 17.6, 18.6)


def llega(b, t):
    return onda(b, t, .12, t + .16, .7)


def reflejo(b):
    E = V.E
    X.fondo(E, (.012, .012, .050), 1.6)
    m = E.m("neu", lambda: A2.mat_neurona("neu"))
    rg = np.random.default_rng(18)
    L = [v3(0, 0, 0)]
    while len(L) < 24:
        c = v3(rg.uniform(-13, 13), rg.uniform(3.5, 20), rg.uniform(-7, 7))
        if all(np.linalg.norm(c - a) > 3.3 for a in L):
            L.append(c)
    f0 = max(llega(b, t + .45) for t in GOLPES)
    ROJ = np.array((1., .26, .05))
    for i, c in enumerate(L):
        f = f0 if i == 0 else .10 * max(0., math.sin(b * 1.3 + i * 2.1)) + (.45 * f0 if i % 4 == 1 else 0)
        g = rg.uniform(0, 6.28) if i else .7
        M = np.eye(4); M[:3, :3] = np.array(((math.cos(g), -math.sin(g), 0), (math.sin(g), math.cos(g), 0), (0, 0, 1))); M[:3, 3] = c
        E.copia(f"mo{i}", (f"motora{i % 5}", lambda i=i: A4.motora(i % 5)), M, mez(np.array((.18, .30, .95)) * .30, ROJ * 2.8, f), m)
        if i == 0:
            M0 = M
    bola(E, "mh", (0, 0, 0), 1.0 + 1.5 * f0, E.m("halr", lambda: X.halo("halr", (1., .22, .04), 1.1 )))
    # el cable del sensor llega y se reparte sobre la neurona
    ner = E.m("ia2", lambda: A4.enciende(V.tejido("ia2", (.98, .80, .36), (.86, .56, .16), (.012, .012, .05), .03, relieve=.10, sss=.5, radio=.1, rug=.28, mojado=.9), 1.))
    w = np.linspace(0, 1, 160)[:, None]
    A, B_, C_, D_ = v3(-3.4, -1.0, 9.0), v3(-3.2, -1.6, 4.6), v3(-2.6, -1.8, 2.6), v3(-1.35, -1.05, 1.25)
    tr = (1 - w) ** 3 * A + 3 * (1 - w) ** 2 * w * B_ + 3 * (1 - w) * w ** 2 * C_ + w ** 3 * D_
    ps, cs = [], []

    def luzca(L_, t0, n):
        p = sum(np.exp(-((L_ - (b - t - t0) / .45) / .10) ** 2) for t in GOLPES)
        return np.repeat((p * 3.2 + .10)[:, None] * np.array(AMA), n, 0)
    q, _, ix = cable(tr, .15 * (1 - .22 * (np.abs(((w[:, 0] * 7) % 1) - .5) < .04)), 18)
    ps.append((q.reshape(-1, 3), ix)); cs.append(luzca(w[:, 0], 0, 19))
    r2 = np.random.default_rng(3)
    bt = E.m("botia", lambda: X.luz("botia", AMA, 1.3))
    for j in range(9):
        d = uni(v3(-.75, -.75, .55) + r2.normal(0, .55, 3))
        fin = d * .80
        s = np.linspace(0, 1, 40)[:, None]
        c = (1 - s) ** 2 * D_ + 2 * (1 - s) * s * (D_ * .55 + d * .95 + r2.normal(0, .14, 3)) + s ** 2 * fin
        q, _, ix = cable(c, .055 - .020 * s[:, 0], 10)
        ps.append((q.reshape(-1, 3), ix)); cs.append(luzca(s[:, 0] * .5, .40, 11))
        bola(E, f"bo{j}", fin, .085 + .045 * f0, bt)
    P, ix = SA.junta(ps)
    E.malla("ia2", P, ix, ner, P, np.concatenate(cs))
    # la orden de frenar sale por el cable de la neurona
    ro = E.m("ord", lambda: X.luz("ord", (1., .20, .04), 6.))
    for h, t in enumerate(GOLPES):
        u = (b - t - .75) / 1.1
        if 0 < u < 1:
            for i in range(6):
                k = max(0., u - .018 * i)
                p = v3(.14 * math.sin(k * 9), .14 * math.cos(k * 7) - .14 + 1.2 * k ** 2, -.5 - 12 * k)
                bola(E, f"or{h}_{i}", M0[:3, :3] @ p, (.20 - .025 * i), ro)
    g = V.semillas(60, 41)
    ra = E.m("rayo", lambda: X.luz("rayo", (.75, .85, 1.), 3.))
    for i in range(60):
        bola(E, f"pv{i}", v3(12 * (g["r"][i] - .5), 10 * g["z"][i] - 1, 7 * g["v"][i]) + .3 * v3(math.sin(b * .4 + i), 0, math.cos(b * .3 + i)), .022, ra)
    z = (b - 13) / 7
    an = -.62 + .62 * z
    f = v3(-.35 + .3 * z, 0, .55 - 1.5 * float(sua(b, 15.6, 3.6)))
    o = f + v3(8.2 * math.sin(an), -8.2 * math.cos(an), 1.7 - 1.2 * z) * (1 - .12 * z)
    E.camara(o, f, (.10 * math.sin(b * .4), 0, 1), 58, np.linalg.norm(o) - .4, 12.)
    E.foco("cam", o + v3(1.5, 0, 2.), 420, (.80, .76, 1.), .6)
    E.foco("contra", f + v3(-4, 6, 3.), 900, (.85, .30, .95), 1.2)
    E.foco("contra2", f + v3(5, 5, -2.5), 900, (.15, .50, 1.), 1.2)


# ---------- Pierna de cristal ----------
def cam_bio(b):
    z = (b - 28) / 19
    f = v3(.47, -.05, 1.12)
    return f + v3(.50 - .50 * z, -1.72, .12), f, (0, 0, 1), 44


def isquios(E, q, col):
    """Los tres isquios: del hueso de sentarse, por detrás del muslo, hasta debajo de la rodilla."""
    z = q["a"]
    h, r, e = z["h"], z["r"], z["e"]
    f = uni(r - h); at = v3(f[2], 0, -f[0]); lat = v3(0, 1, 0)
    ini = h + v3(-.012, .022, -.062)
    m = E.m("isqb", lambda: A4.enciende(V.tejido("isqb", (.74, .085, .06), (.42, .03, .025), dens=0, tipo="musculo", relieve=.22, sss=.35, radio=.03, mojado=.5), 1.))
    ten = E.m("ten", None)
    st = (q["ang"] - 60) / 18
    for i, (y0, y1, R, pa, co, baja) in enumerate(((-.010, -.024, .0220, .026, .46, .050), (.006, .018, .0190, .030, .42, .062), (.014, .022, .0200, .014, .56, .040))):
        a, w = ini + lat * y0 + f * .01, r + e * baja + at * (.016 if i < 2 else .012) + lat * y1
        g, i2, u = BM.huso(a, w, R * (1.22 - .16 * st), at * pa + lat * (y1 * .7), corre=co, n=120, m=48)
        E.malla(f"isq{i}", g, i2, m, u, np.tile(np.asarray(col, float) * (1, .85, .75)[i], (g.shape[0] * g.shape[1], 1)))
        ps = [cable(mez(w, w + e * .022 - at * .004, 0.) + np.linspace(-.045, .012, 20)[:, None] * uni(w - a - at * pa), np.linspace(.0052, .0040, 20), 14)[::2]]
        E.malla(f"tisq{i}", *SA.junta(ps), ten)


def biomec(b):
    E = V.E
    q = pose(b); q["aire"] = .4
    g = q["g"]
    vel = max(0., (alza(b + .1) - alza(b - .1)) / .2)
    fre = float(np.clip(vel / 14, 0, 1)) * g
    SA.sala(X.Cristal(E, ("cue_tela", "cue_piel_a", "cue_media_a", "brazo_i"), ("unas", "aros_a")), 0, q, .15 if g > .4 else .85, 0.)
    cinta(E, q); X.luces(E)
    E.foco("detalle", (.9, -1.5, 1.5), 15, (1., .95, .90), .5, (.42, 0, 1.0), "AREA")
    A1.organos(0, q, 0, False, A2.esqueleto(q))
    BM.pierna(E, q)
    c = np.array((1., .10, .02)) * (.10 + .95 * max(fre, .45 * g)) + np.array((.0, .42, .30)) * .42 * float(sua(b, 36, 2.) * (1 - g))
    isquios(E, q, c)
    A5.tapa(E, "tapab", q["b"])
    if g > .05:
        z = q["a"]
        f = uni(z["r"] - z["h"]); at = v3(f[2], 0, -f[0])
        bola(E, "zon", z["h"] + f * .22 + at * .055, .085 * g * (.7 + .3 * fre), E.m("zonr", lambda: X.halo("zonr", (1., .06, .03), 1.4)))
    o, f, up, fov = cam_bio(b)
    E.camara(o, f, up, fov, np.linalg.norm(f - o), 80)


def puntos(b):
    if not 28 <= b < 47:
        return {}
    q = pose(b)
    pr = X.proyecta(*cam_bio(b))
    z = q["a"]
    f = uni(z["r"] - z["h"]); at = v3(f[2], 0, -f[0])
    return dict(ang=round(q["ang"], 1), g=round(q["g"], 3), cad=pr(z["h"]), rod=pr(z["r"]), tob=pr(z["t"]), pie=pr(z["bola"]), isq=pr(z["h"] + f * .22 + at * .062), hor=pr(z["h"] + v3(.43, 0, 0)), sen=pr(z["h"] + v3(-.012, 0, -.062)))


def tomar(b):
    if b < 5: cuarto(b)
    elif b < 13: huso(b)
    elif b < 20: reflejo(b)
    elif b < 28: huso(b)
    elif b < 47: biomec(b)
    else: cuarto(b)
    V.E.cierra()


if __name__ == "__main__":
    X.principal(globals())
