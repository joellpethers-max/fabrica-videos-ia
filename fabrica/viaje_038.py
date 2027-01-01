#!/usr/bin/env python3
"""038 Empuje de brazos sentado en la caja: por qué un lado es más fuerte. Pipo empuja torcido -> los cables del cerebro se cruzan -> dos músculos: en uno se encienden muchas fibras y en el otro pocas -> cuerpo de cristal: juntos el fuerte tapa al débil; de a uno, no; y el otro lado también gana algo.

Simplificado a propósito: se dibujan pocas fibras y pocos cables, los colores no son reales y la mejora de semanas va en segundos. Una parte chica de los cables baja sin cruzarse y no se muestra.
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
import viaje_029 as A9
import viaje_035 as A15
from cine3d import BM, F, SA, V, bola, cable, esfera, mez, onda, ruido, sua, tramo, tri, uni, v3  # noqa: F401

NOMBRE, BPM, PULSOS = "viaje_038", 102, 68
CAPAS = 26
SA.COLOR.update(tela=(.10, .09, .32), media=(.98, .78, .22), ribete=(1., .80, .30), muro=(.30, .40, .52), cuero=(.05, .07, .13), cielo=(1., .90, .80))
FU, DE = np.array((1., .52, .06)), np.array((.10, .60, 1.))                 # fuerte naranja, débil celeste
TAPA = .930
S_F, S_D = -1, 1                                                           # de qué lado está cada brazo: el derecho, el fuerte


# ---------- Ejercicio ----------
def ciclo(b):
    f = b % 4
    return float(sua(f, .2, 1.5) * (1 - sua(f, 2.1, 1.7)))


def juntos(b):
    return b < 36 or b >= 64


def fuerza(b, s):
    """Cuánto estira cada brazo."""
    if juntos(b):
        if s == S_F:
            return ciclo(b)
        return .62 * ciclo(b - .18 * math.sin(math.pi * (b % 4) / 4))
    turno = S_D if b < 48 or 52 <= b < 56 or 60 <= b < 64 else S_F
    return ciclo(b) * (s == turno)


def tuerce(b):
    return ciclo(b) * (1. if 28 <= b < 36 else .75) if juntos(b) else 0.


def pose(b):
    kf, kd, g = fuerza(b, S_F), fuerza(b, S_D), tuerce(b)
    dx = -.045 * max(kf, kd)
    cad = v3(.475 + dx, 0, TAPA + .104)
    hom = cad + v3(.016, .042 * g, .502 - .006 * g)
    q = dict(cad=cad, hom=hom, carro=.43 + dx, correas=True, g=g, kf=kf, kd=kd, gira=A5.GIRA, alza=math.radians(84), dx=dx)
    q["lum"] = cad + v3(.016, .004 * g, .124)
    q["med"] = cad + v3(.004, .020 * g, .302)
    for n, y in (("a", -1), ("b", 1)):
        h = cad + v3(.02, y * .082, -.004)
        r = h + v3(.428, y * .016, -.012)
        q[n] = X.pie(dict(h=h, r=r, t=r + .41 * uni(v3(.05, 0, -1)), k=.4), 30)
    q["bz"] = {}
    for s in (-1, 1):
        k = kf if s == S_F else kd
        te = .004 * math.sin(b * 27) * k * (s == S_D) * juntos(b)
        ho = hom + v3(.012 + .020 * k, s * .160, -.014 - s * .030 * g)
        co = ho + .247 * uni(mez(v3(-.20, s * .50, -.84), v3(.97, s * .14, -.10), k))
        q["bz"][s] = X.brazo_libre(ho, co, mez(v3(.97, s * .02, .16), v3(.99, -s * .02, .02), k) + v3(0, te * 3, te * 4), s)
    return q


def caja(E, q):
    d = q["dx"]
    E.malla("cajam", *SA.cajab((.12 + d, -.29, .652), (.554 + d, .29, .894), .012), E.m("madera", None))
    E.malla("cajat", *SA.cajab((.11 + d, -.30, .886), (.560 + d, .30, TAPA), .020, 7), E.m("cuero", None))


def ventana(E, k):
    E.mat["cielo"].node_tree.nodes["Principled BSDF"].inputs["Emission Strength"].default_value = k


def cuarto(b):
    E = V.E
    q = pose(b)
    fin = b > 40
    SA.sala(E, 0, q, .2 if juntos(b) else .9, .06 * math.sin(b * math.pi / 8.5))
    ventana(E, 1.5)
    caja(E, q); X.correas(E, q); X.luces(E)
    E.foco("cara", (2.0, -2.0, 2.3), 30, (1., .92, .84), .7, (.5, 0, 1.6), "AREA")
    ce, M, t = X.marco_cabeza(q)
    o0, f0 = v3(3.05, -2.65, 1.95), v3(.52, 0, 1.28)
    if not fin:
        z = float(sua(b, 2.8, 3.2)) ** 1.5
        cu = ce + v3(.085, -.085, .125)                                      # entra por el turbante
        o, f = mez(o0, cu + v3(.09, -.09, .07), z), mez(f0, cu, min(1, 1.5 * z))
    else:
        z = float(sua(b, 54, 12)); an = -.55 * (1 - z)
        w = o0 - f0
        o, f = f0 + v3(w[0] * math.cos(an) - w[1] * math.sin(an), w[0] * math.sin(an) + w[1] * math.cos(an), w[2] + .2 * math.sin(math.pi * z)), f0
    L = np.linalg.norm(f - o)
    E.camara(o, f, (0, 0, 1), 42, L, 60 if L > 1 else 130)


# ---------- Los cables que se cruzan ----------
NB = (.012, .014, .045)


@lru_cache(2)
def _haces():
    """Cables de cada mitad del cerebro: bajan, se cruzan en el bulbo y siguen por el lado contrario. (x de costado, y adelante=-, z arriba)"""
    from scipy.interpolate import CubicSpline
    rg = np.random.default_rng(38)
    r = {}
    for lado in (-1, 1):
        L = []
        for i in range(46):
            j = rg.standard_normal(8)
            a = lado * (.20 + .46 * (i + .5) / 46)
            p = np.array([(a, -.05 + .04 * j[0], .67 - 1.1 * max(abs(a) - .34, 0) ** 1.4 + .01 * j[1]), (a * .80, .0 + .03 * j[2], .46), (lado * (.17 + .07 * abs(a)) + .012 * j[3], .03 + .02 * j[4], .12), (lado * (.085 + .03 * j[5] * .4), .12 + .018 * j[6], -.25), (lado * (.060 + .018 * j[3] * .5), .22 + .018 * j[7], -.62), (-lado * .012 * (1 + j[0] * .3), .27 + .02 * j[1], -.90 - .05 * j[2]), (-lado * (.070 + .016 * j[5] * .5), .29 + .018 * j[6], -1.20), (-lado * (.075 + .016 * j[5] * .5), .30 + .018 * j[7], -1.9), (-lado * (.075 + .016 * j[5] * .5), .30 + .018 * j[7], -2.8)])
            p = p * (1, 1, 1)
            c = CubicSpline(np.arange(9), p)(np.linspace(0, 8, 220))
            L.append((c, rg.uniform(0, 1), rg.uniform(0, 1)))
        r[lado] = L
    return r


def cruce(b):
    E = V.E
    X.fondo(E, NB, 1.5)
    p, ix, C = A2._cerebro()
    P = np.stack([p[:, 0], -p[:, 2] + .0, p[:, 1]], 1)                      # cara hacia la cámara (y negativa)
    ni = round(float(sua(b, 7.0, 2.2)) * 40)                                # sólido al llegar; después se vuelve vidrio y deja ver los cables
    ms = E.m(f"seso8_{ni}", lambda: A15.vidrio(V.tejido(f"seso8_{ni}", (.92, .50, .46), (.62, .20, .20), dens=0, escala=3., vasos=.5, vaso=(.50, .03, .04), relieve=.10, sss=.5, radio=.05, mojado=.8, rug=.3, color=True, brillo=.06), .82 * ni / 40))
    E.malla("seso", P, ix[:, ::-1], ms, P * 2, C)
    s, _, i2 = esfera(60, 80)
    x = s.reshape(-1, 3) * (.42, .26, .22); x = x * (1 + .035 * np.sin(x[:, 2:3] * 90)) + (0, .46, -.22)
    E.malla("cere", x, i2, ms, x * 2)
    mn = E.m("neuf", lambda: A2.mat_neurona("neuf"))                       # al fondo, otras neuronas desenfocadas
    rg = np.random.default_rng(5)
    for i in range(16):
        M = np.eye(4); an = rg.uniform(0, 6.28); M[:3, :3] = np.array(((math.cos(an), -math.sin(an), 0), (math.sin(an), math.cos(an), 0), (0, 0, 1))) * .26
        M[:3, 3] = (rg.uniform(-2.2, 2.2), rg.uniform(2.0, 4.4), rg.uniform(-3., 1.3))
        la = .5 + .5 * math.sin(b * 1.3 + i * 1.7)
        E.copia(f"nf{i}", (f"neu{i % 4}", lambda i=i: A2.neurona(i % 4)), M, np.array((.10, .16, .55)) * (.7 + la), mn)
    w = np.linspace(0, 1, 90)
    c = np.stack([0 * w, np.interp(w, [0, .25, .5, 1], [.10, .22, .29, .30]), .05 - 2.9 * w], 1)
    E.malla("bulbo", *cable(c, np.interp(w, [0, .12, .24, .36, .48, 1], [.13, .19, .15, .16, .125, .115]), 50)[::2], E.m("tubov", lambda: A6.membr("tubov", (1., .62, .50), .55, .06, .2, .25)), c[:, None].repeat(51, 1).reshape(-1, 3))
    m = E.m("cab", lambda: A4.enciende(V.tejido("cab", (.30, .24, .30), (.16, .12, .20), dens=0, relieve=.08, sss=.3, radio=.01, rug=.35, mojado=.7), 2.2))
    u = np.linspace(0, 1, 220)
    for lado in (-1, 1):                                                   # lado de la cabeza en pantalla; el de la izquierda manda al de la derecha
        col, fr, nom = (FU, .9, "f") if lado == 1 else (DE, .34, "d")
        ps, cs = [], []
        for i, (c, fa, az) in enumerate(_haces()[lado]):
            on = float(az < fr)
            ola = sum(np.exp(-((u - ((b - 6) * .30 + fa * .5 - .6 * j) % 1.6) / .035) ** 2) for j in range(2))
            g = on * (.16 + 1.5 * ola) * float(sua(b, 6.5, 1.5)) + .015
            ps.append(cable(c, .0068 * (1.15 if on else .8), 8)[::2])
            cs.append(np.repeat(g[:, None] * col, 9, 0))
        Q, ix3 = SA.junta(ps)
        E.malla("haz" + nom, Q, ix3, m, Q * 3, np.concatenate(cs))
        ce = v3(lado * .45, -.08, .60)
        la = .6 + .4 * math.sin(b * math.pi) ** 2
        bola(E, "cor" + nom, ce, (.34 if nom == "f" else .20) * la * float(sua(b, 6.2, 1.2)), E.m("corh" + nom, lambda: X.halo("corh" + nom, tuple(col), 1.25)))
    k = float(sua(b, 10.5, 1.5) * (1 - sua(b, 15.6, 1.2)))                  # el cruce
    bola(E, "crh", v3(0, .25, -.90), .17 * k + 1e-4, E.m("crh", lambda: X.halo("crh", (1., .90, .75), .45)))
    z = (b - 6) / 11
    zc = float(tramo(b, (6, .30), (9, .18), (12.5, -.82), (15, -.90), (17, -1.12)))
    d = float(tramo(b, (6, 3.9), (9, 3.6), (12.5, 1.75), (15, 1.7), (17, 1.5)))
    an = -.50 + .75 * z
    f = v3(0, .12, zc)
    o = f + d * v3(math.sin(an), -math.cos(an), .22 - .20 * z)
    E.camara(o, f, (0, 0, 1), 46, d, 6.)
    E.foco("cam", o + v3(.8, 0, 1.2), 60, (1., .93, .90), .6)
    E.foco("contra", (-1.8, 2., 1.6), 110, (.70, .40, 1.), .8)
    E.foco("contra2", (2., 1.6, -1.), 80, (.20, .50, 1.), .8)


# ---------- Dos músculos ----------
NM = (.045, .012, .016)


@lru_cache(1)
def _fib():
    rg = np.random.default_rng(3)
    r = []
    for i in range(-5, 6):
        for j in range(-5, 6):
            x, z = .60 * (i + .5 * (j % 2)) + rg.uniform(-.03, .03), .52 * j + rg.uniform(-.03, .03)
            if math.hypot(x, z) < 1.62:
                r.append((x, z, rg.uniform(.262, .290), rg.uniform(0, 1), int(rg.integers(5))))
    az = np.argsort(np.argsort([h[3] for h in r])) / len(r)
    return [(x, z, R, float(a), e) for (x, z, R, _, e), a in zip(r, az)]


def encendidas(b, cual):
    if cual == "f":
        return .84
    return float(tramo(b, (17, .30), (23, .30), (27.4, .66), (28, .68)))


def musculos2(b):
    E = V.E
    X.fondo(E, NM, 1.3)
    pul = ciclo(b - 17 + .2)
    y = np.linspace(0, 1, 190)
    mf = E.m("fib8", lambda: A4.enciende(V.tejido("fib8", (.52, .070, .055), (.28, .020, .022), dens=0, tipo="musculo", relieve=.28, sss=.35, radio=.12, rug=.38, mojado=.6, escala=.8), 1.15))
    me = E.m("fas8", lambda: A6.membr("fas8", (1., .72, .62), .50, .05, .2, .2))
    a = np.linspace(0, 2 * np.pi, 31)
    for nom, z0, col in (("f", 2.10, FU), ("d", -2.10, DE)):
        en = encendidas(b, nom)
        act = pul * en
        ps, us, cs = [], [], []
        gr = 1 + .16 * act
        for i, (x, z, R, az, e) in enumerate(_fib()):
            on = float(sua(en - az, -.01, .05)) * pul * (.75 + .25 * math.sin(b * 5 + e * 1.3))
            xx = 2.5 - .30 * act - 9.5 * y
            pa = 1 + (gr - 1) * np.exp(-((y - .32) / .22) ** 2)
            c = np.stack([xx, -x * pa + .04 * np.sin(y * 9 + i), z0 + z * pa + .04 * np.cos(y * 8 + i)], 1)
            r = R * pa * np.minimum(1, np.sqrt(np.clip(1 - (1 - np.clip(y / .012, 0, 1)) ** 2, 1e-5, 1)))          # punta redondeada: la cara del corte
            q, _, ix = cable(c, r, 30)
            ps.append((q.reshape(-1, 3), ix))
            us.append(np.stack(np.broadcast_arrays(np.cos(a)[None] * .5 + i, np.sin(a)[None] * .5, y[:, None] * 5.), -1).reshape(-1, 3))
            ola = np.exp(-((y - (b * .9 + .2 * e) % 1.2) / .07) ** 2)
            cs.append(np.repeat((.010 + on * (.42 + .8 * ola))[:, None] * col, 31, 0))
        P, ix = SA.junta(ps)
        E.malla("fi" + nom, P, ix, mf, np.concatenate(us), np.concatenate(cs))
        xx = 2.15 - .30 * act - 9.1 * y
        pa = 1 + (gr - 1) * np.exp(-((y - .30) / .22) ** 2)
        c = np.stack([xx, 0 * y, z0 + 0 * y], 1)
        q, _, ix = cable(c, 1.93 * pa, 90)
        E.malla("fa" + nom, q.reshape(-1, 3), ix, me, q.reshape(-1, 3))
        E.malla("bo" + nom, *cable(np.stack([np.full(121, xx[0]), 1.93 * np.cos(np.linspace(0, 2 * np.pi, 121)), z0 + 1.93 * np.sin(np.linspace(0, 2 * np.pi, 121))], 1), .050, 12)[::2], E.m("bor8", lambda: V.tejido("bor8", (.96, .74, .62), (.74, .44, .36), dens=0, relieve=.2, sss=.5, radio=.1)))
        # nervio que entra por el costado y se reparte
        w = np.linspace(0, 1, 110)[:, None]
        sg = 1 if nom == "f" else -1
        rg = np.random.default_rng(4 if nom == "f" else 5)
        ps, cs = [], []
        for i in range(9):
            p0, p1, p2, p3 = v3(-3.2, -3.6, z0 + 1.9), v3(-1.6, -3.1, z0 + 1.35), v3(-.9 + .25 * i, -2.5, z0 + .6 * math.sin(i)), v3(-1.9 + .42 * i, -1.88, z0 + .85 * math.sin(i * 1.9))
            c = (1 - w) ** 3 * p0 + 3 * (1 - w) ** 2 * w * p1 + 3 * (1 - w) * w ** 2 * p2 + w ** 3 * p3
            q, _, t3 = cable(c, np.interp(w[:, 0], [0, .5, .9, 1], [.050, .045, .034, .075]), 12)
            ps.append((q.reshape(-1, 3), t3))
            on = float(i / 9 < en)
            g = on * np.exp(-((w[:, 0] - ((b * .8 + .13 * i) % 1) * 1.15) / .05) ** 2)
            cs.append(np.repeat((.03 + 1.9 * g)[:, None] * mez(col, np.array((1., 1., 1.)), .15), 13, 0))
        P, ix = SA.junta(ps)
        E.malla("ne" + nom, P, ix, E.m("ner8", lambda: A4.enciende(V.tejido("ner8", (.96, .84, .50), (.80, .58, .26), dens=0, relieve=.12, sss=.5, radio=.05, rug=.3, mojado=.8), 2.)), P, np.concatenate(cs))
        E.foco("l" + nom, (3.6, -2.6, z0), 120 * act, tuple(mez(col, np.ones(3), .25)), .8)
    z = (b - 17) / 11
    f = v3(.55, 0, .0)
    o = f + v3(7.6 - 1.6 * z, -8.6 + .5 * z, 1.7 - 1.5 * z)
    E.camara(o, f, (0, 0, 1), 47, np.linalg.norm(v3(1.8, -1, 0) - o), 9.)
    E.foco("cam", o + v3(-2., 0, 3.), 900, (1., .94, .88), 1.6)
    E.foco("contra", (-2, 4.5, 4.5), 700, (.55, .60, 1.), 1.5)
    E.foco("contra2", (5., 3., -4.5), 500, (1., .45, .35), 1.5)


# ---------- Cuerpo de cristal ----------
def espejo(q):
    """La misma pose vista en un espejo: sirve para dibujar el otro brazo con las mismas piezas."""
    m = v3(1, -1, 1)
    r = dict(q)
    for k in ("hom", "cad", "lum", "med"):
        r[k] = q[k] * m
    ho, co, mu, u, n = (np.asarray(x, float) * m for x in q["bz"][1])
    r["bz"] = {-1: (ho, co, mu, u, n)}
    return r


def esqueleto(q):
    """Los dos brazos, con sus clavículas y omóplatos."""
    B = []
    for s in (-1, 1):
        z = q if s < 0 else espejo(q)
        m = v3(1, 1 if s < 0 else -1, 1)
        b = A2.esqueleto(z)[:-2]
        T = A1.Tronco(z)
        ho = z["bz"][-1][0]
        g = lambda *x: T(v3(*x) + v3(-.030, 0, 0))
        b.append([(g(-.012, -.012, .068), g(-.020, -.075, .058), .0085, .0072), (g(-.020, -.075, .058), ho + v3(.030, .018, .020), .0072, .0088)])
        a, b_, c_ = ho + v3(-.022, .030, .004), g(.115, -.092, -.070), g(-.012, -.060, -.072)
        b.append([(a, b_, .0100, .0062), (b_, c_, .0062, .0058), (c_, a, .0058, .0080), (mez(a, b_, .5), mez(c_, b_, .5), .0070, .0055), (a, ho + v3(.004, .012, .028), .0080, .0072)])
        B += [[(p * m, r * m, x, y) for p, r, x, y in h] for h in b]
    return B


def otro(b):
    """Lo que gana el brazo que descansa."""
    return float(sua(b, 44.2, 1.5) * (1 - sua(b, 47.6, .5)))


def carne(E, q, b):
    T = A1.Tronco(q)
    m = E.m("mus8", lambda: A4.enciende(V.tejido("mus8", (.74, .085, .06), (.42, .03, .025), dens=0, tipo="musculo", relieve=.22, sss=.35, radio=.03, mojado=.5), 1.))
    for s in (-1, 1):
        ho, co, mu, u, n = q["bz"][s]
        k = q["kf"] if s == S_F else q["kd"]
        col = FU if s == S_F else DE
        on = (.05 + .75 * k) * (1. if s == S_F or not juntos(b) else .55) + .30 * otro(b) * (s == S_F)
        f = uni(co - ho)
        nn = uni(np.cross(v3(0, 1, 0), f) + 1e-5 * v3(0, 0, 1)); nn = nn * (-1 if nn[2] > 0 else 1)
        L = s * v3(0, 1, 0)
        pie = [(ho - f * .010 + nn * .010, co + nn * .016, .0200, nn * .022, .46), (ho + f * .030 - nn * .008, co + u * .030 - nn * .006, .0170, -nn * .017, .55),
               (ho + v3(-.006, -s * .024, .030), ho + f * .130 + L * .006, .0235, L * .020 + v3(.006, 0, .012), .42)]
        for j, y in enumerate((.035, .075, .115)):                         # pectoral en tres haces
            pie.append((T(v3(y, s * .014, .088)), ho + f * (.062 + .008 * j) - nn * .006 - L * .012, .0165, T(v3(y, s * .06, .108)) - T(v3(y, s * .06, .094)), .45))
        for i, (a, z, r, pa, co_) in enumerate(pie):
            g, i2, w = BM.huso(a, z, r * (1 + .16 * k), pa, corre=co_, n=90, m=40)
            E.malla(f"mu{s}{i}", g, i2, m, w, np.tile(on * .62 * col * (1. if i != 1 else .25), (g.shape[0] * g.shape[1], 1)))
    return T


def via(q, s):
    """Del lado contrario del cerebro, cruza en el bulbo y sale hacia el brazo s: todo por dentro."""
    T = A1.Tronco(q)
    ce, M, t = X.marco_cabeza(q)
    h = lambda *x: ce + t * (M @ v3(*x))
    sx = -s * np.sign(M[1, 0])
    ho, co, mu, u, n = q["bz"][s]
    f = uni(co - ho)
    c, _ = A9.spl([h(sx * .42, .72, .08), h(sx * .20, .25, -.05), h(sx * .05, -.20, -.26), h(-sx * .03, -.70, -.38), T(v3(-.050, s * .007, -.062)), T(v3(-.030, s * .030, -.044)), T(v3(-.014, s * .085, -.012)), ho + f * .030 - v3(0, s * .012, 0), ho + f * .13 - v3(0, s * .012, 0), co + u * .012 - v3(0, s * .006, 0), co + u * .10, mu - u * .006], 320)
    return c


def cam_bio(b):
    z = (b - 28) / 26
    f = v3(.60, .02, 1.43)
    an = mez(.50, .98, z)                                                  # gira hacia el frente: se ven los dos brazos
    d = 2.45
    return f + v3(d * math.sin(an), -d * math.cos(an), .42 - .10 * z), f, (0, 0, 1), 42


def biomec(b):
    E = V.E
    q = pose(b); q["aire"] = .4
    SA.sala(A2.Todo(E, A2.GAFA + ("cue_tela", "brazo_i", "brazo_d"), ("unas", "aros")), 0, q, .2 if juntos(b) else .9, .0)
    ventana(E, .42)
    caja(E, q); X.correas(E, q); X.luces(E, .62)
    E.foco("detalle", (1.9, -1.8, 2.0), 30, (1., .95, .90), .7, (.5, 0, 1.4), "AREA")
    T = A1.organos(0, q, 0, False, esqueleto(q))
    A2.cerebro(E, q, b, 0.)
    carne(E, q, b)
    for n in "ab":
        A5.tapa(E, "tapa" + n, q[n])
    u = np.linspace(0, 1, 320)
    m = E.m("via8", lambda: A4.enciende(V.tejido("via8", (.50, .42, .26), (.34, .26, .14), dens=0, relieve=.08, sss=.3, radio=.01, rug=.35, mojado=.7), 2.))
    for s in (-1, 1):
        c = via(q, s)
        k = q["kf"] if s == S_F else q["kd"]
        col = FU if s == S_F else DE
        fu = k * (1. if s == S_F or not juntos(b) else .35) + .35 * otro(b) * (s == S_F)
        ola = np.exp(-(((u * 1.6 - b * .8) % 1 - .5) / .09) ** 2)
        g = .05 + fu * (.25 + 1.5 * ola)
        Q, _, ix = cable(c, np.interp(u, [0, .5, 1], [.0058, .0050, .0032]), 12)
        E.malla(f"via{s}", Q.reshape(-1, 3), ix, m, Q.reshape(-1, 3), np.repeat(g[:, None] * col, 13, 0))
        bola(E, f"vh{s}", c[0], .085 * fu + 1e-4, E.m(f"vh{s}", lambda: X.halo(f"vh{s}", tuple(col), 1.6)))
    o, f, up, fov = cam_bio(b)
    E.camara(o, f, up, fov, np.linalg.norm(f - o), 80)


def puntos(b):
    if not 28 <= b < 54:
        return {}
    q = pose(b)
    pr = X.proyecta(*cam_bio(b))
    T = A1.Tronco(q)
    f, d = q["bz"][S_F], q["bz"][S_D]
    return dict(g=round(q["g"], 3), kf=round(q["kf"], 3), kd=round(q["kd"], 3), o=round(otro(b), 3), mf=pr(f[2]), md=pr(d[2]), hf=pr(f[0] + v3(0, 0, .03)), hd=pr(d[0] + v3(0, 0, .03)), cad=pr(q["cad"]), cue=pr(T(v3(-.06, 0, 0))), sube=pr(q["cad"] + v3(0, 0, .58)), bf=pr(mez(f[0], f[1], .5)), bd=pr(mez(d[0], d[1], .5)))


def tomar(b):
    if b < 6: cuarto(b)
    elif b < 17: cruce(b)
    elif b < 28: musculos2(b)
    elif b < 54: biomec(b)
    else: cuarto(b)
    V.E.cierra()


if __name__ == "__main__":
    X.principal(globals())
