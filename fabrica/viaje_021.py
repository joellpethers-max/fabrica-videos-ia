#!/usr/bin/env python3
"""021 Coordination: el viaje del aire. Boca -> laringe -> tráquea -> bronquios -> alvéolo -> sangre, y el diafragma por fuera.

Simplificado a propósito: el aire real no se ve (acá son puntos de luz) y se muestran pocas de las unas 23 divisiones de los bronquios.
"""
import math
from functools import lru_cache

import numpy as np

import cine3d as X
from cine3d import BM, F, SA, V, bola, cable, esfera, mez, onda, ruido, sua, tramo, tri, uni, v3

NOMBRE, BPM, PULSOS = "viaje_021", 90, 60
SA.COLOR.update(tela=(.015, .22, .20), media=(.93, .62, .16), ribete=(.95, .66, .20), muro=(.50, .44, .40), cuero=(.10, .085, .08), cielo=(.86, .92, 1.))
CEL = (.16, .62, 1.)


# ---------- Ejercicio ----------
def ciclo(b):
    """Cada 6 pulsos: suelta el aire mientras estira, abre y cierra las piernas; toma aire al volver. -> (estirado, abierto, aire en el pulmón)"""
    f = (b % 6)
    ext = float(sua(f, .1, 2.0) * (1 - sua(f, 3.7, 2.1)))
    abre = float(sua(f, 2.1, .7) * (1 - sua(f, 2.9, .7)))
    aire = float(1 - sua(f, .0, 3.3) + sua(f, 3.6, 2.3))
    return ext, abre, aire


def pose(b, falla=0.):
    ext, abre, aire = ciclo(b)
    x = .365 - .10 * ext
    q = dict(cad=v3(x, 0, .755), hom=v3(x - .465, 0, .85), alza=.55, correas=True, ext=ext, aire=aire)
    g = falla * float(sua(ext, .3, .6))                     # el error: la cintura se despega y las piernas caen
    q["med"], q["lum"] = v3(x - .29, 0, .784 + .018 * g + .004 * aire), v3(x - .12, 0, .751 + .052 * g)
    for n, s in (("a", -1), ("b", 1)):
        q[n] = X.pierna_aire(q["cad"] + v3(.02, s * .09, 0), mez(88, 38 - 20 * falla, ext), mez(4, 38 - 20 * falla, ext), .02 + .28 * abre, mez(50, 66, ext))
    q["bz"] = {}
    for s in (-1, 1):
        ho = q["hom"] + v3(.015, s * .165, .005)
        co = ho + .247 * uni(mez(v3(.95, s * .22, -.42), v3(.94, s * .26, -.24), ext))
        a = ext * math.pi / 2
        q["bz"][s] = X.brazo_libre(ho, co, v3(math.sin(a) + .1 * (1 - ext), s * .02, math.cos(a) + .02), s)
    return q


def boca_de(q):
    al = q["alza"]
    c = q["hom"] + v3(-.235 * math.cos(al) + .055 * math.sin(al), 0, .055 * math.cos(al) + .235 * math.sin(al))
    f = v3(.16, -.72, .67); f /= np.linalg.norm(f)
    up = v3(-1, -.05, .12); up = uni(up - f * (up @ f)); x = np.cross(up, f)
    c_, s_ = math.cos(al), math.sin(al)
    A = np.array(((c_, 0, s_), (0, 1, 0), (-s_, 0, c_)))
    return c + .165 * (A @ (-.42 * up + .90 * f)), A @ f


def motas(E, k, P, r, m):
    for i, (p, g) in enumerate(zip(P, np.broadcast_to(r, len(P)))):
        if g > 1e-4:
            bola(E, f"{k}{i}", p, float(g), m)


def m_aire(E, f=2.6):
    return E.m(f"aire{f}", lambda: X.luz(f"aire{f}", CEL, f))


def soplo(E, b, q, entra, k):
    """El aire como puntos de luz que entran (o salen) por la boca."""
    B, d = boca_de(q)
    s = V.semillas(90, 5)
    f = (s["z"] + .42 * b) % 1
    z = (1 - f) if entra else f
    L = .03 + .50 * z ** 1.2
    l1 = uni(np.cross(d, (0, 0, 1.))); l2 = np.cross(d, l1)
    an = s["a"] + 3.2 * z + .5 * b
    rr = (.018 + .20 * z ** 1.3) * s["r"]
    P = B + L[:, None] * d + (rr * np.cos(an))[:, None] * l1 + (rr * np.sin(an))[:, None] * l2 + (.05 * z ** 2)[:, None] * v3(0, 0, 1)
    motas(E, "sop", P, .0032 * k * np.sin(np.pi * np.clip(f, 0, 1)) ** .5 * s["k"], m_aire(E))


def cuarto(b, toma):
    E = V.E
    q = pose(b)
    boca = 1. if toma == "sopla" else .85 * float(sua(b, .6, .8) * (1 - sua(b, 10, 1))) if b < 5 else .9 * float(sua(b % 6, .0, .5) * (1 - sua(b % 6, 2.9, .5))) * float(1 - sua(b, 56.5, 1))
    SA.sala(E, 0, q, .85, .10 * math.sin(b * math.pi / 6), boca)
    X.correas(E, q); X.luces(E)
    B, d = boca_de(q)
    o0, f0 = v3(1.72, -2.45, 1.80), v3(.17, 0, .93)
    if toma == "entra":
        soplo(E, b, q, True, float(sua(b, .2, 1.)))
        z = float(sua(b, 1.6, 2.5)) ** 1.7
        o, f = mez(o0, B + d * .035, z), mez(f0, B - d * .1, min(1, z * 1.5 + .0))
        fov = 44 + 14 * z
    elif toma == "sopla":
        soplo(E, b, q, False, 1.3)
        z = float(sua(b, 28, 2.2))
        o, f, fov = B + d * (.62 + .1 * z) + v3(.16, -.05, .10), B + v3(.02, 0, .0), 42
    else:
        soplo(E, b, q, ciclo(b)[2] > .5 and (b % 6) > 3.4, .8 * float(1 - sua(b, 58.5, 1.)))
        z = float(sua(b, 50, 9.4))
        an = -.55 * (1 - z)
        r = o0 - f0
        o, f, fov = f0 + v3(r[0] * math.cos(an) - r[1] * math.sin(an), r[0] * math.sin(an) + r[1] * math.cos(an), r[2] + .25 * math.sin(math.pi * z)), f0, 44
    L = np.linalg.norm(f - o)
    E.camara(o, f, (0, 0, 1), fov, max(L, .05), 60 if L > 1 else 120)


# ---------- Laringe y tráquea ----------
NB, DB = (.085, .018, .016), .075


@lru_cache(1)
def cam_tra():
    return X.V.Camino([(0, 0, 0), (.5, 4, .3), (.1, 9, .1), (-.2, 16, 0), (.1, 24, .2), (0, 34, 0)])


GLO = 6.2


def r_tra(ab):
    def r(S, A):
        base = np.interp(S, [0, 2.5, 5, 5.7, 7.2, 9, 34], [1.9, 1.75, 1.35, 1.28, 1.22, 1.2, 1.2])
        an = sua(S, 8, .8) * (.5 - .5 * np.cos((S - 8) * 2 * np.pi / .92)) ** .8        # anillos de cartílago: abrazan tres cuartos, atrás no hay
        fr = sua(np.cos(A - 1.2), -.62, .35)
        fal = .34 * np.exp(-((S - 5.0) / .30) ** 2) * np.cos(A) ** 2                     # pliegues de arriba
        return base - .085 * an * fr - fal + .035 * ruido(np.stack([np.cos(A) * .3, np.sin(A) * .3, S * .09], -1)) - .06 * sua(S, 8, .8) * (1 - fr) * np.cos(6 * (A - 1.2 - np.pi)) ** 2
    return r


def cuerdas(cam, ab, t):
    """Dos cuerdas vocales: bandas claras que se juntan adelante y se separan atrás en V."""
    u, v = np.meshgrid(np.linspace(-1, 1, 90), np.linspace(0, 1, 50))
    sal = []
    for sg in (-1, 1):
        y = u * 1.32
        borde = (.035 + (.60 * ab) * (.5 + .5 * u) ** .9) * np.sqrt(np.clip(1 - (u * .98) ** 8, 0, 1)) + .012 * math.sin(t * 9) * (1 - ab)
        pared = np.sqrt(np.clip(1.40 ** 2 - y ** 2, .02, None)) + .05
        g = np.sin(np.pi * v) * .5 + .5
        x = pared + (borde - pared) * np.sin(np.pi * v) ** .55           # sale de la pared, llega al borde y vuelve por debajo
        s = GLO + (v - .5) * .62 * (1.25 - .5 * g)
        P, _, A, B = cam.en(s.ravel())
        Q = P + (sg * x).ravel()[:, None] * A + y.ravel()[:, None] * B
        sal.append((Q.reshape(50, 90, 3), tri(50, 90) if sg > 0 else tri(50, 90)[:, ::-1], np.stack([x * 1.5, y * .5, s], -1)))
    return sal


def corriente(E, cam, s, b, av, n, rmax, k, tam=.020, sem=3, largo=17.):
    q = V.semillas(n, sem)
    z = s + .7 + (q["z"] * largo + av * (1.2 - .4 * q["r"])) % largo
    an = q["a"] + .35 * z + .3 * b
    P = cam.punto(np.minimum(z, cam.L - .05), an, rmax * q["r"])
    lejos = 1 + .06 * (z - s)
    motas(E, k, P, tam * q["k"] * lejos * np.clip((z - s - .7) / .5, 0, 1) * (z < cam.L - .1), m_aire(E))


def heroe(E, c, b, r=.17, n=22):
    """La bocanada que seguimos: un enjambre apretado que gira."""
    q = V.semillas(n, 77)
    a, e = q["a"] + b * 2.2, np.arccos(q["v"])
    R = r * (.45 + .55 * q["r"]) * (1 + .10 * math.sin(b * 4))
    P = c + np.stack([R * np.sin(e) * np.cos(a), R * np.sin(e) * np.sin(a), R * np.cos(e)], 1)
    motas(E, "her", P, r * .085 * q["k"], m_aire(E, 4.5))
    bola(E, "herh", c, r * 2.3, E.m("halo", lambda: X.halo("halo", (.10, .50, 1.), .30)))


def traquea(b):
    E, cam = V.E, cam_tra()
    s = float(tramo(b, (4, .4), (5.6, 3.4), (6.4, 5.4), (7.2, 9.5), (9.2, 19.5)))
    ab = .10 + .90 * float(sua(b, 5.0, .7))
    r = r_tra(ab)
    P, _, U, ix = F.tubo(cam, np.linspace(max(s - 1.2, 0), min(s + 17, 33.9), 560), r, 260)
    a = np.linspace(0, 2 * np.pi, 261)
    S = np.linspace(max(s - 1.2, 0), min(s + 17, 33.9), 560)[:, None]
    an = sua(S, 8, .8) * (.5 - .5 * np.cos((S - 8) * 2 * np.pi / .92)) * sua(np.cos(a - 1.2), -.62, .35)[None]
    C = np.array((1, 1, 1.)) * (1 - an[..., None]) + np.array((1.10, 1.45, 1.42)) * an[..., None]
    m = E.m("via", lambda: V.tejido("via", (.80, .33, .26), (.58, .15, .12), NB, DB, vasos=.55, vaso=(.50, .03, .03), relieve=.20, sss=.5, radio=.35, rug=.36, mojado=.7, color=True))
    E.malla("tra", P, ix, m, U, C)
    if s < 8:
        mc = E.m("cuerdav", lambda: V.tejido("cuerdav", (.96, .86, .78), (.86, .62, .54), NB, DB, relieve=.12, sss=.6, radio=.3, rug=.25, mojado=1.))
        for i, (Q, i2, u) in enumerate(cuerdas(cam, ab, b)):
            E.malla(f"cv{i}", Q, i2, mc, u)
    corriente(E, cam, s, b, float(tramo(b, (4, 0), (5.2, 3), (7, 13), (9.2, 34))), 150, .85, "ct")
    p, t, x, y = cam.en(np.array([s, s + 3.]))
    heroe(E, cam.punto(np.array([s + 2.1]), np.array([.7 * b]), np.array([.10]))[0], b)
    E.camara(p[0], p[1], y[0] * math.cos(.08 * (b - 6)) + x[0] * math.sin(.08 * (b - 6)), 84, 2.4, 16.)
    V.linterna(p[0], p[1], x[0], 120, lado=.4, tam=.12)
    E.foco("fondo", cam.en(np.array([min(s + 9, 33)]))[0][0], 150, (1, .62, .5), .8)


# ---------- Árbol de bronquios ----------
@lru_cache(1)
def _arbol():
    """Tráquea que se divide varias veces. Devuelve la malla y el camino que seguimos por las ramas."""
    rg = np.random.default_rng(6)
    conos, ruta, eje = [], [v3(0, 0, 0)], []
    p, d, l, r = v3(0, 0, 0), v3(0, 1, 0), v3(1, 0, 0), 1.15
    largos = (9., 6.2, 5.2, 4.4, 3.8, 3.6)
    s = 0.
    for g, L in enumerate(largos):
        q = p + d * L
        r2 = r * .92
        eje.append((p, q, r, r2, s, g)); conos.append((p, q, r, r2))
        ruta += [p + d * L * w for w in ((.25, .5, .78) if g else (.3, .6, .85))]
        s += L
        if g == len(largos) - 1:
            break
        a1, a2 = (.42, .72) if g == 0 else (rg.uniform(.42, .56), rg.uniform(.62, .82))
        d1, d2 = uni(d * math.cos(a1) + l * math.sin(a1)), uni(d * math.cos(a2) - l * math.sin(a2))
        r1 = r2 * .80
        o = q + d2 * 5.5                                   # la otra rama: se ve su boca y se pierde en lo oscuro
        eje.append((q, o, r1 * .96, r1 * .8, s, g + 1)); conos.append((q, o, r1 * .96, r1 * .8))
        l3 = uni(np.cross(d2, rg.standard_normal(3)))
        for z in (-1, 1):
            w = uni(d2 * .8 + z * l3 * .6)
            eje.append((o, o + w * 3., r1 * .62, r1 * .55, s + 5.5, g + 2)); conos.append(eje[-1][:4])
        giro = rg.uniform(1.0, 1.9)
        n = np.cross(d1, l); n = uni(n)
        l = uni(np.cross(n, d1)) * math.cos(giro) + n * math.sin(giro)
        l = uni(l - d1 * (l @ d1))
        p, d, r = q, d1, r1
    P, ix = X.hueco(conos, .085, k=.22, margen=.5)
    m, dm, sv, gv, tv = np.zeros(len(P)), np.full(len(P), 9.), np.zeros(len(P)), np.zeros(len(P)), np.zeros((len(P), 3))
    for a, c, r0, r1, s0, g in eje:
        ab = c - a; L = np.linalg.norm(ab)
        t = np.clip((P - a) @ ab / L ** 2, 0, 1)
        x = P - a - t[:, None] * ab
        e = np.linalg.norm(x, axis=1); f = np.abs(e - (r0 + (r1 - r0) * t))
        z = f < dm
        dm[z], sv[z], gv[z], tv[z] = f[z], (s0 + t * L)[z], g, (x / (e[:, None] + 1e-9))[z]
    paso = .92 * .84 ** gv
    lim = np.exp(-(dm / .12) ** 2)                          # en la bifurcación no hay anillos
    an = (.5 - .5 * np.cos(sv / paso * 2 * np.pi)) * lim * np.clip(1.1 - .16 * gv, 0, 1)
    fr = sua(tv @ v3(.35, 0, .93), -.60, .35)
    P = P - tv * (.080 * .84 ** gv * an * fr)[:, None] + tv * (.03 * ruido(P * .16))[:, None]
    C = 1 + (an * fr)[:, None] * np.array((.10, .45, .42))
    from scipy.interpolate import CubicSpline  # noqa: F401
    q = np.array(ruta[1:])
    from scipy.ndimage import gaussian_filter1d
    u = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(q, axis=0), axis=1))])
    w = np.linspace(0, u[-1], 400)
    c = gaussian_filter1d(np.stack([np.interp(w, u, q[:, k]) for k in range(3)], 1), 9, axis=0, mode="nearest")
    return P, ix, C, V.Camino(c[::16])


def arbol(b):
    E = V.E
    P, ix, C, cam = _arbol()
    s = float(tramo(b, (9.2, .3), (10.6, 5.6), (11.6, 7.6), (13, 12.5), (15, 20.), (17, cam.L - 3.2)))
    resp = 1.
    m = E.m("bro", lambda: V.tejido("bro", (.80, .33, .26), (.58, .15, .12), NB, .085, vasos=.55, vaso=(.50, .03, .03), relieve=.20, sss=.5, radio=.35, rug=.36, mojado=.7, color=True))
    E.malla("arbol", P * resp, ix, m, P * .9, C)
    corriente(E, cam, s, b, float(tramo(b, (9, 0), (11, 9), (17, 60))), 130, .42, "ct", .017, largo=12.)
    p, t, x, y = cam.en(np.array([s, min(s + 2.6, cam.L - .02)]))
    heroe(E, cam.punto(np.array([min(s + 1.9, cam.L - .05)]), np.array([.7 * b]), np.array([.07]))[0], b, .14)
    g = .30 * math.sin((b - 9) * .55)
    E.camara(p[0], p[1], x[0] * math.cos(g) + y[0] * math.sin(g), 88, 2.0, 34.)
    V.linterna(p[0], p[1], x[0], 88 * float(np.interp(s, [0, 9, 15, 20, 25, 29], [1, .85, .60, .34, .20, .13])), lado=float(np.interp(s, [9, 15, 20, 25, 29], [.32, .28, .22, .16, .11])), tam=float(np.interp(s, [15, 29], [.1, .04])))
    E.foco("fondo", cam.en(np.array([min(s + 6, cam.L)]))[0][0], 75, (1, .66, .54), .6)


# ---------- Saco de aire ----------
@lru_cache(1)
def _saco():
    """Conducto rodeado de alvéolos: bolsillos redondos separados por tabiques muy finos."""
    rg = np.random.default_rng(4)
    cam = V.Camino([(0, 0, 0), (.3, 4, .2), (-.2, 8, .5), (.2, 12, .2), (0, 16.5, 0)])
    q = []
    for i in range(22000):
        s, a = rg.uniform(.2, 16.3), rg.uniform(0, 2 * np.pi)
        R = rg.uniform(.62, .82)
        c = cam.punto(np.array([s]), np.array([a]), np.array([1.28 + .25 * rg.random()]))[0]
        if all(np.linalg.norm(c - d) > .90 * (R + e) for d, e in q):
            q.append((c, R))
    fin = cam.en(np.array([cam.L]))
    for i in range(3000):                                  # el fondo del saco también son alvéolos
        v = uni(rg.standard_normal(3)); v = v * np.sign(v @ fin[1][0] + 1e-9)
        R = rg.uniform(.62, .8); c = fin[0][0] + v * 1.35
        if all(np.linalg.norm(c - d) > .90 * (R + e) for d, e in q):
            q.append((c, R))
    from scipy.ndimage import gaussian_filter
    d = .06
    lo = np.array([c for c, _ in q]).min(0) - 1.2
    G = SA.grilla(lo, np.array([c for c, _ in q]).max(0) + 1.2, d)
    D = np.full(G.shape[:3], 9., "f4")
    pts = cam.en(np.linspace(0, cam.L, 60))[0]
    eje = SA.campo(G, lo, d, [(pts[i], pts[i + 1], .74, .74) for i in range(59)], 0, .5)
    for c, R in q:                                         # cada bolsillo llega solo hasta la mitad del camino con su vecino: queda el tabique
        i0 = np.clip(((c - R - .2 - lo) / d).astype(int), 0, None); i1 = ((c + R + .2 - lo) / d).astype(int) + 1
        z = tuple(slice(a, b_) for a, b_ in zip(i0, i1))
        g = G[z]
        e = np.linalg.norm(g - c, axis=-1) - R
        for c2, R2 in q:
            L = np.linalg.norm(c2 - c)
            if 0 < L < R + R2 + .15:
                u = (c2 - c) / L
                m = (L * L + R * R - R2 * R2) / (2 * L)
                e = np.maximum(e, (g - c) @ u - m + .045)
        D[z] = np.minimum(D[z], e)
    D = SA.funde(D, eje, .10)
    P, ix = SA.malla_lisa(gaussian_filter(np.clip(D, -.6, .4), .9), d, lo)
    s = np.clip((P @ v3(0, 1, 0)), 0, cam.L)
    c = cam.en(s)[0]
    return P, ix[:, ::-1], c, cam


def saco(b):
    E = V.E
    P, ix, c, cam = _saco()
    s = float(tramo(b, (17, .3), (19, 5.0), (21, 9.8), (22.2, 11.9), (23, 12.7)))
    infl = 1 + .06 * float(sua(b, 17.5, 4.5))
    N, D = (.40, .19, .165), .06
    m = E.m("alv3", lambda: V.tejido("alv3", (.95, .52, .44), (.84, .36, .30), N, D, vaso=(.46, .015, .02), tipo="red", relieve=.45, sss=.8, radio=.45, fino=.04, rug=.30, brillo=.10))
    E.malla("saco", c + (P - c) * infl, ix, m, P * 1.25)
    corriente(E, cam, s, b, float(tramo(b, (17, 0), (23, 16))), 120, .60, "ct", .016, largo=10.)
    q = V.semillas(110, 15)                               # las que se meten en los bolsillos
    z = s + 1.2 + (q["z"] * 9 + .5 * b) % 9
    motas(E, "bol", cam.punto(np.minimum(z, 16.4), q["a"], .8 + .75 * ((q["f"] / 6.28 + .3 * b) % 1)), .013 * np.sin(np.pi * ((q["f"] / 6.28 + .3 * b) % 1)), m_aire(E))
    p, t, x, y = cam.en(np.array([s, min(s + 2.6, cam.L)]))
    w = float(sua(b, 21.4, 1.6))
    lado = cam.punto(np.array([s + 1.6]), np.array([.9]), np.array([1.6]))[0]
    f = mez(p[1], lado, .8 * w)
    ojo = mez(p[0], cam.punto(np.array([s + .6]), np.array([.9]), np.array([.65]))[0], w)
    heroe(E, mez(cam.punto(np.array([s + 2.1]), np.array([.7 * b]), np.array([.08]))[0], mez(ojo, lado, .55), w), b, .13)
    g = .12 * (b - 17)
    E.camara(ojo, f, x[0] * math.cos(g) + y[0] * math.sin(g), 86, 2.2, 14.)
    V.linterna(ojo, f, x[0], 42 * (1 - .55 * w), (1, .95, .9), lado=.3, tam=.2)
    E.foco("fondo", cam.en(np.array([min(s + 6, 16.)]))[0][0], 95, (1, .82, .70), .8)


# ---------- Tronco de cristal ----------
class Tronco:
    """Coordenadas del tronco: (a lo largo desde los hombros, de lado, hacia la panza) -> espacio."""
    def __init__(self, q):
        from scipy.interpolate import CubicSpline
        R = np.asarray(q.get("gira", np.eye(3)))         # con el tronco parado o sentado la pose da cómo gira
        p = np.array([q["hom"] + R @ v3(-.045, 0, .028), q["hom"] + R @ v3(.03, 0, 0), q.get("med", q["hom"] + v3(.22, 0, .010)), q.get("lum", q["cad"] + v3(-.12, 0, -.004)), q["cad"]])
        u = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]) - .075
        self.f, self.L = CubicSpline(u, p), u[-1]

    def __call__(self, x):
        x = np.asarray(x, float)
        c, t = self.f(x[..., 0]), self.f(x[..., 0], 1)
        t = t / np.linalg.norm(t, axis=-1, keepdims=True)
        n = np.stack([-t[..., 2], 0 * t[..., 0], t[..., 0]], -1)
        return c + x[..., 1:2] * v3(0, 1, 0) + x[..., 2:3] * n


def domo(aire):
    """Alto del diafragma en el centro: arriba al soltar el aire, abajo al tomarlo."""
    return .222 - .010 * aire, .092 - .058 * aire


def organos(b, q, falla=0., visceras=True, extra=()):
    E = V.E
    T, aire = Tronco(q), q["aire"]
    hueso = E.m("hueso2", lambda: V.tejido("hueso2", (.90, .80, .62), (.72, .58, .40), dens=0, relieve=.10, sss=.35, radio=.03, escala=9., mojado=.35))
    cart = E.m("cart", lambda: V.tejido("cart", (.80, .80, .74), (.66, .66, .60), dens=0, relieve=.08, sss=.4, radio=.03, escala=9., mojado=.5))
    ap = 1 + .045 * aire                                   # las costillas se abren al tomar aire
    ps, pc = [], []
    for i in range(10):
        u0 = -.020 + .0225 * i
        ay = (.066 + .058 * math.sin(min(1, (i + 1.2) / 7) * math.pi / 2)) * ap
        az = (.058 + .020 * math.sin(min(1, (i + 1) / 6) * math.pi / 2)) * ap
        baja = .030 + .0045 * i
        for s in (-1, 1):
            w = np.linspace(.10, 1, 70)
            an = np.pi * w
            x = np.stack([u0 + baja * np.sin(an / 2) ** 2 * (1 - .5 * np.clip(w - .75, 0, 1)), s * ay * np.sin(an) ** .85, -az * np.cos(an) * np.where(w < .5, 1, .98) - .004], -1)
            fin = 46 if i < 7 else 42 - 3 * (i - 7)
            ps.append(cable(T(x[:fin]), np.interp(np.arange(fin), [0, 3, fin - 1], [.0045, .0062, .0056]), 14)[::2])
            y = x[fin - 1:].copy()                         # cartílago: vuelve al esternón
            k = np.linspace(0, 1, len(y))[:, None]
            meta = v3(min(u0 + baja * .8, .135), s * .012, az * .97)
            y = y * (1 - k) + (meta * k + y * (1 - k)) * k if i < 7 else mez(y, np.stack([np.full(len(y), .150 + .004 * (i - 7)), s * np.linspace(abs(y[0, 1]), .018, len(y)), np.linspace(y[0, 2], az * .95, len(y))], -1), k)
            pc.append(cable(T(y), .0050, 12)[::2])
    E.malla("costillas", *SA.junta(ps), hueso); E.malla("cartilago", *SA.junta(pc), cart)
    g = lambda *x: T(np.array(x, float))
    B = [[(g(.0, 0, .072 * ap), g(.03, 0, .078 * ap), .012, .014), (g(.03, 0, .078 * ap), g(.125, 0, .080 * ap), .010, .012), (g(.125, 0, .080 * ap), g(.150, 0, .078 * ap), .008, .004)]]
    dis = []
    n = 16
    for i in range(n):
        u = -.045 + (T.L + .015) * i / (n - 1)
        k = .0105 + .0045 * i / n
        zz = -.070 + .010 * math.sin(np.pi * i / n)
        h = (T.L + .015) / (n - 1) * .30
        B.append([(g(u - h * .75, 0, zz), g(u + h * .75, 0, zz), k, k), (g(u, 0, zz - .012), g(u + .008, 0, zz - .034), .0052, .0042), (g(u, -.018, zz - .010), g(u, .018, zz - .010), .0044, .0044)])
        dis.append([(g(u + h * 1.55, 0, zz), g(u + h * 1.85, 0, zz), k * .92, k * .92)])
    Rp = np.asarray(q.get("gira", np.eye(3)))
    H = lambda x, y, z: q["cad"] + Rp @ v3(x, y, z)
    pel = []
    for s in (-1, 1):
        pel += [(H(.005, s * .016, -.068), H(-.035, s * .050, -.058), .022, .018), (H(-.035, s * .050, -.058), H(-.060, s * .095, -.018), .017, .014), (H(-.060, s * .095, -.018), H(-.040, s * .105, .028), .014, .011), (H(-.040, s * .105, .028), H(.012, s * .078, .008), .013, .019),
                (H(.012, s * .078, .008), H(.040, s * .012, .046), .013, .012), (H(.012, s * .078, .008), H(.055, s * .050, -.040), .015, .015), (H(.055, s * .050, -.040), H(.042, s * .012, .042), .010, .010)]
    B.append(pel)
    for n_ in "ab":
        z = q[n_]; s = -1 if n_ == "a" else 1
        d = uni(z["r"] - z["h"])
        c = H(.018, s * .082, .004)
        B.append([(c, c + v3(0, s * .001, 0), .019, .019), (c, c + d * .05 + v3(0, s * .020, 0), .011, .014), (c + d * .05 + v3(0, s * .020, 0), z["h"] + d * .24, .014, .0125)])
    E.malla("huesos2", *BM.huesos(B + list(extra)), hueso)
    E.malla("discos", *BM.huesos(dis), cart)
    if not visceras:
        return T
    # pulmones apoyados sobre el diafragma
    U0, alto = domo(aire)
    from scipy.ndimage import gaussian_filter
    ap2 = 1 + .06 * aire
    ps = []
    for s in (-1, 1):
        co = [(v3(-.020, s * .040, .0), v3(.05, s * .058, .0), .030, .044 * ap2), (v3(.05, s * .058, 0), v3(.20, s * .064, -.004), .044 * ap2, .056 * ap2), (v3(.05, s * .060, .014), v3(.17, s * .066, .016), .036 * ap2, .046 * ap2)]
        lo = v3(-.09, min(s * .15, 0) - .005, -.09); d = .0036
        G = SA.grilla(lo, lo + (.40, .16, .18), d)
        D = SA.campo(G, lo, d, co, .02, .05)
        rr = np.clip((G[..., 1] / .118) ** 2 + (G[..., 2] / .078) ** 2, 0, 1)
        D = np.maximum(D, G[..., 0] - (U0 - alto * np.sqrt(1 - rr) - .006))        # base hundida por el domo
        D = np.maximum(D, .013 - np.abs(G[..., 1]) + (.012 if s > 0 else 0) * np.exp(-((G[..., 0] - .11) / .05) ** 2))
        fis = np.abs(G[..., 0] - .10 - .55 * G[..., 2]) * .8                       # cisura entre los lóbulos
        D = np.maximum(D, .0035 - fis) if s < 0 else np.maximum(D, .003 - fis)
        P, ix = SA.malla_lisa(gaussian_filter(np.clip(D, -.03, .05), 1.2), d, lo)
        ps.append((P, ix))
    P, ix = SA.junta(ps)
    luzp = .10 + .55 * aire
    m = E.m("pulmon", lambda: V.tejido("pulmon", (.93, .50, .45), (.80, .32, .30), dens=0, escala=26., vasos=.35, relieve=.25, sss=.6, radio=.03, mojado=.5, rug=.42, brillo=.05))
    E.malla("pulmones", T(P), ix, m, P)
    # tráquea y bronquios principales
    c = [T(np.stack([np.linspace(-.075, .045, 60), 0 * np.linspace(0, 1, 60), np.full(60, -.020)], -1))]
    q2 = [cable(c[0], .0085 + .0009 * np.sin(np.arange(60) * 1.6), 18)[::2]]
    for s in (-1, 1):
        w = np.linspace(0, 1, 30)
        q2.append(cable(T(np.stack([.043 + .040 * w, s * .050 * w, -.020 + .012 * w], -1)), .0070 - .002 * w, 14)[::2])
    E.malla("traq", *SA.junta(q2), cart)
    # corazón
    p, _, i3 = esfera(40, 50)
    x = p.reshape(-1, 3) * (.040, .030, .027) * (1 + .03 * math.sin(b * math.pi * 2)) + (.105, .016, .030)
    E.malla("coraz", T(x), i3, E.m("corz", lambda: V.tejido("corz", (.55, .06, .05), (.32, .02, .02), dens=0, escala=18., vasos=.4, vaso=(.75, .5, .2), relieve=.2, sss=.35, radio=.02, mojado=.8)), x)
    # diafragma: centro claro (tendón) y fibras rojas hacia las costillas
    r, a = np.meshgrid(np.linspace(0, 1, 60), np.linspace(0, 2 * np.pi, 181), indexing="ij")
    z = np.stack([U0 - alto * np.sqrt(np.clip(1 - r ** 2.2, 0, 1)) + .030 * np.clip(-np.cos(a - np.pi / 2 - np.pi) * 0, 0, 1) + .035 * r ** 6 * (np.sin(a) < 0) * np.sin(a) ** 2, .121 * ap * r * np.cos(a), .077 * ap * r * np.sin(a)], -1)
    ten = (1 - sua(r + .06 * np.cos(3 * a), .34, .12))[..., None]
    f = (.5 + .5 * np.sin(a * 64 + 2 * ruido(np.stack([np.cos(a), np.sin(a), r], -1) * .4)))[..., None] * .35 + .75
    C = ten * np.array((1.9, 6.5, 6.)) * .85 + (1 - ten) * f * np.array((1., 1., 1.))
    E.malla("diafragma", T(z).reshape(-1, 3), tri(60, 181), E.m("diaf", lambda: V.tejido("diaf", (.62, .085, .06), (.45, .045, .035), dens=0, escala=8., relieve=.15, sss=.4, radio=.02, mojado=.6, color=True, brillo=.06)), z * 12, C)
    # transverso del abdomen: faja de fibras horizontales
    ap3 = float((1 - aire) * (1 - .8 * falla))
    r, a = np.meshgrid(np.linspace(0, 1, 90), np.linspace(-.97 * np.pi, .97 * np.pi, 240), indexing="ij")
    u = .205 + (T.L - .215) * r
    k = (1 - .10 * ap3 * np.sin(np.pi * r)) + .05 * aire * np.sin(np.pi * r)
    z = np.stack([u - .025 * np.cos(a) * (1 - r), (.128 - .012 * np.sin(np.pi * r)) * k * np.sin(a), (.083) * k * np.cos(a)], -1)
    f = .55 + .45 * np.sin(r * 150 + 1.5 * ruido(np.stack([a * .3, r, 0 * a], -1))) ** 2
    linea = 1 - sua(np.abs(a), .16, .10)                   # al frente es tendón, no músculo
    C = (f * (1 - linea))[..., None] * np.array((1., 1., 1.)) + linea[..., None] * np.array((1.5, 5., 4.6))
    ma = E.m("transv", lambda: faja("transv"))
    E.malla("transverso", T(z).reshape(-1, 3), tri(90, 240), ma, z * 10, C * (1 + .9 * ap3))
    return T


def faja(nombre, a=.16, z=.80):
    q = V.Nodos(nombre)
    c = q("Attribute", 0, _attribute_name="c")
    x = q.n.new("ShaderNodeMix"); x.data_type, x.blend_type = "RGBA", "MULTIPLY"; x.inputs[0].default_value = 1.
    q.une((.60, .085, .06), x.inputs[6]); q.une(c, x.inputs[7])
    q.une(x.outputs[2], q.b.inputs["Base Color"]); q.une(x.outputs[2], q.b.inputs["Emission Color"])
    q.b.inputs["Emission Strength"].default_value, q.b.inputs["Roughness"].default_value, q.b.inputs["Coat Weight"].default_value = .15, .4, .5
    k = q.rampa(q("LayerWeight", 1, Blend=.4), .2, 1., a, z)
    return q.fin(q("MixShader", i0=k, i1=q("BsdfTransparent", Color=(1, .95, .93)), i2=q.b.outputs[0]), (0, 0, 0), 0)


def cam_cuerpo(b):
    if b < 42:
        z = float(sua(b, 30, 12))
        f = v3(.02, -.01, .83)
        return f + v3(.02 + .22 * z, -1.02 - .12 * z, 1.02 - .16 * z), f, (-1., -.12 + .1 * z, .25), 38
    z = float(sua(b, 42, 8))
    f = v3(.13, 0, .88)
    return f + v3(.30 - .2 * z, -1.95, .40), f, (0, 0, 1), 42


def falla(b):
    return float(sua(b, 42.0, .3) * (1 - sua(b, 46, .6)))


def cuerpo(b):
    E = V.E
    k = falla(b)
    q = pose(b, k)
    c = X.Cristal(E, ("cue_tela", "brazo_i"), ("unas", "aros"))
    SA.sala(c, 0, q, .3 if 42 <= b < 46 else .8, 0., .9 * float(sua(b % 6, 0, .5) * (1 - sua(b % 6, 2.9, .5))) * (1 - k))
    X.correas(E, q, (1,) if b < 42 else (-1, 1)); X.luces(E)
    E.foco("detalle", (.1, -1.3, 1.7), 16, (1., .95, .90), .5, (.05, 0, .82), "AREA")
    T = organos(b, q, k)
    s = V.semillas(70, 9)                                   # aire que baja (o sube) por la tráquea y llena el pulmón
    f = (s["z"] + (.45 if b % 6 > 3.4 else -.45) * b) % 1
    y = np.where(f < .45, 0, np.sign(s["v"])) * np.clip((f - .45) / .55, 0, 1) * (.03 + .05 * s["r"])
    x = np.stack([-.075 + .30 * f - .05 * (f > .5) * s["r"], y, -.020 + .05 * s["v"] * np.clip(f - .4, 0, 1)], -1)
    motas(E, "cta", T(x), .0024 * np.sin(np.pi * f) ** .4, m_aire(E))
    o, fo, up, fov = cam_cuerpo(b)
    E.camara(o, fo, up, fov, np.linalg.norm(fo - o), 70)


def puntos(b):
    if not 30 <= b < 50:
        return {}
    k = falla(b)
    q = pose(b, k)
    T, (U0, alto) = Tronco(q), domo(q["aire"])
    pr = X.proyecta(*cam_cuerpo(b))
    g = lambda *x: pr(T(np.array(x, float)))
    return dict(aire=round(q["aire"], 3), ext=round(q["ext"], 3), falla=round(k, 3), pulmon=g(.10, -.09, .035), diaf=g(U0 - alto * .80, -.055, .03), trans=g(.34, -.09, .055), alto=g(U0 - alto, 0, 0), base=g(U0, 0, 0),
                lum=[g(u, 0, -.105) for u in np.linspace(.24, T.L - .02, 9)], piso=[pr(v3(q["cad"][0] - x, 0, .652)) for x in (.34, .0)], panza=g(.33, 0, .09))


def tomar(b):
    if b < 4: cuarto(b, "entra")
    elif b < 9.2: traquea(b)
    elif b < 17: arbol(b)
    elif b < 23: saco(b)
    elif b < 28: V.capilar(33.4 + (b - 23) * 1.0)
    elif b < 30: cuarto(b, "sopla")
    elif b < 50: cuerpo(b)
    else: cuarto(b, "")
    V.E.cierra()


if __name__ == "__main__":
    X.principal(globals())
