#!/usr/bin/env python3
"""039 Círculos de piernas en correas: por qué te cruje la cadera. Pipo hace círculos grandes y suena -> el tendón trepa un borde del hueso y salta -> la articulación en corte: otras veces es una burbuja -> cuerpo de cristal: círculo grande y pelvis que baila contra círculo chico y pelvis quieta.

Simplificado a propósito: el salto del tendón va en cámara lenta, los tamaños están agrandados y la burbuja se dibuja sola y grande.
"""
import math
from functools import lru_cache

import numpy as np

import cine3d as X
import viaje_021 as A1
import viaje_022 as A2
import viaje_023 as A3
import viaje_024 as A4
import viaje_025 as A5
import viaje_029 as A9
import viaje_036 as A16
from cine3d import BM, F, SA, V, bola, cable, esfera, mez, onda, ruido, sua, tramo, tri, uni, v3  # noqa: F401

NOMBRE, BPM, PULSOS = "viaje_039", 96, 64
CAPAS = 24
SA.COLOR.update(tela=(.34, .05, .14), media=(.20, .62, .60), ribete=(1., .78, .70), muro=(.52, .40, .30), cuero=(.045, .060, .075), cielo=(1., .92, .82))
LUZ = (1., .74, .30)


# ---------- Ejercicio ----------
def grande(b):
    """Tamaño del círculo: 1 es el error."""
    if b < 27:
        return 1.
    if b < 53:
        return float(1 - sua(b, 38., 2.6))
    return float(sua(b, 58.5, 4.))


def clac(b, ts=None):
    """Lo que queda del último chasquido."""
    if ts is None:
        ts = [3., 31., 35., 63.]
    t = [x for x in ts if x <= b]
    return math.exp(-(b - t[-1]) / .32) if t else 0.


def corre_tendon(b):
    """De 0 a 1 trepa el borde y vuelve de golpe en el pulso 3 de cada vuelta."""
    f = (b - 3.) % 4
    if f < 1.1:
        return .9 * math.exp(-f / .09) + .22 * math.exp(-f / .30) * math.sin(f * 21)
    return .9 * float(sua(f, 1.1, 2.7))


def pose(b, fa=None):
    g, w = grande(b), 2 * math.pi * (b if fa is None else fa) / 4
    al = .040 * g * (.5 + .5 * math.cos(w)) * (fa is None)
    y0 = .020 * g * math.sin(w) * (fa is None)
    x = .30 + .012 * math.cos(w)
    q = dict(cad=v3(x, y0, .755 + al), hom=v3(x - .50, 0, .765), g=g, carro=x + .02, correas=True, aire=.3 + .2 * math.cos(w), cola=al)
    q["lum"] = q["hom"] + v3(.38, .5 * y0, -.006 + .40 * al)
    q["med"] = q["hom"] + v3(.22, 0, .010)
    an, ab = math.radians(62 + (7 + 11 * g) * math.cos(w)), math.radians(3 + (11 + 19 * g) * (.5 + .5 * math.sin(w)))
    for n, y in (("a", -1), ("b", 1)):
        h = q["cad"] + v3(.02, y * .088, 0)
        u = v3(math.cos(an) * math.cos(ab), y * math.sin(ab), math.sin(an) * math.cos(ab))
        L = .828
        xx = (.43 ** 2 - .41 ** 2 + L * L) / (2 * L)
        nn = v3(-u[2], 0, u[0]) + v3(0, y * .25, 0); nn = uni(nn - u * (nn @ u))
        q[n] = X.pie(dict(h=h, r=h + u * xx + nn * math.sqrt(max(.43 ** 2 - xx * xx, 0)), t=h + L * u, k=.35), 54)
    q["bz"] = {}
    for s in (-1, 1):
        ho = q["hom"] + v3(.015, s * .165, .005)
        q["bz"][s] = X.brazo_libre(ho, ho + .247 * uni(v3(.93, s * .33, -.10)), v3(.98, -s * .02, -.06), s)
    return q


def ingle(q, n="a"):
    z = q[n]
    f = uni(z["r"] - z["h"])
    return z["h"] + v3(-.045, 0, .062) + f * .02


def cuarto(b):
    E = V.E
    q = pose(b)
    fin = b > 40
    c = clac(b)
    SA.sala(E, 0, q, .25 if b < 6 or b > 61 else .85, .05 * math.sin(b * math.pi / 8))
    E.mat["cielo"].node_tree.nodes["Principled BSDF"].inputs["Emission Strength"].default_value = 1.5
    A16.cintas(E, q); X.luces(E)
    if c > .02:
        bola(E, "cla", q["cad"] + v3(-.02, -.13, .05), .11 * c, E.m("clah", lambda: X.halo("clah", (1., .35, .10), 2.2)))
    o0, f0 = v3(2.15, -3.75, 1.95), v3(.23, 0, 1.06)
    if not fin:
        c = pose(0)["cad"] + v3(-.03, -.125, .035)                           # costado de la cadera
        z = float(sua(b, 2.8, 2.2)) ** 1.4
        o, f = mez(o0, c + v3(.03, -.17, .05), z), mez(f0, c, min(1, 1.5 * z))
    else:
        z = float(sua(b, 53, 11)); an = -.42 * (1 - z)
        w = o0 - f0
        o, f = f0 + v3(w[0] * math.cos(an) - w[1] * math.sin(an), w[0] * math.sin(an) + w[1] * math.cos(an), w[2] + .2 * math.sin(math.pi * z)), f0
    L = np.linalg.norm(f - o)
    E.camara(o, f, (0, 0, 1), 46, L, 60 if L > 1 else 130)


# ---------- El tendón salta el borde ----------
NT = (.060, .022, .020)
SALTOS = (8.5, 11.5, 14.5)


def lugar(b):
    """Dónde está el tendón de costado: trepa despacio, se traba y salta."""
    t0 = [t for t in SALTOS if t <= b]
    sig = [t for t in SALTOS if t > b]
    if t0 and b - t0[-1] < 1.0:
        f = b - t0[-1]
        return 1.75 + (-.32 - 1.75) * math.exp(-f / .055) + .50 * math.exp(-f / .26) * math.sin(f * 24)
    ini = t0[-1] + 1.0 if t0 else 4.
    fin = sig[0] if sig else 17.5
    k = (b - ini) / (fin - ini)
    a = 1.76 if t0 else -2.4
    if t0:                                                                 # vuelve por abajo del borde y trepa otra vez
        return float(tramo(k, (0, a), (.42, -2.3), (.80, -.62), (1., -.32)))
    return float(tramo(k, (0, a), (.72, -.66), (1., -.32)))


def hueso_z(x, y):
    p = np.stack(np.broadcast_arrays(x, y, 0. * x), -1)
    lom = 1.55 * np.exp(-np.abs((x - .10 * y) / .95) ** 2.4) * np.exp(-((y - .6) / 2.9) ** 2)
    return -.030 * x * x - .018 * (y - 1) ** 2 + lom + .07 * ruido(p * .30) + .025 * ruido(p * 1.1, 1)


CAB, RCAB = v3(.6, -4.6, -1.75), 3.1


def suelo_t(x, y):
    d = RCAB ** 2 - (x - CAB[0]) ** 2 - (y - CAB[1]) ** 2
    return np.maximum(hueso_z(x, y), np.where(d > 0, CAB[2] + np.sqrt(np.maximum(d, 0)) + .10, -9))


def tendon(b):
    from scipy.ndimage import gaussian_filter1d
    E = V.E
    X.fondo(E, NT, 1.4)
    x, y = np.meshgrid(np.linspace(-9, 9, 340), np.linspace(-9, 11, 360), indexing="ij")
    z = hueso_z(x, y)
    P = np.stack([x, y, z], -1).reshape(-1, 3)
    mh = E.m("hut", lambda: V.tejido("hut", (.95, .86, .70), (.74, .58, .42), NT, 0, vasos=.16, vaso=(.70, .22, .18), relieve=.20, sss=.5, radio=.5, rug=.40, mojado=.6, escala=.7))
    E.malla("hut", P, tri(340, 360), mh, P * .6)
    s, _, i2 = esfera(90, 130)
    s = s.reshape(-1, 3) * RCAB + CAB
    E.malla("cabt", s, i2, E.m("cart9", lambda: V.tejido("cart9", (.82, .88, .94), (.62, .72, .84), NT, 0, relieve=.05, sss=.75, radio=.6, rug=.16, mojado=1.)), s * .5)
    xc = lugar(b)
    w = np.linspace(0, 1, 260)
    yy = mez(-10., 12., w)
    ven = np.exp(-np.abs((yy - .4) / 4.6) ** 2.6)
    xx = .25 + .05 * yy + (xc - .25) * ven
    RA = .62
    zz = gaussian_filter1d(suelo_t(xx, yy), 9, mode="nearest")
    zz = np.maximum(zz, suelo_t(xx, yy) - .05) + RA * .86
    zz = gaussian_filter1d(zz, 4, mode="nearest")
    c = np.stack([xx, yy, zz], 1)
    mt = E.m("tet", lambda: V.tejido("tet", (.98, .93, .84), (.84, .70, .56), NT, 0, relieve=.16, sss=.5, radio=.25, rug=.24, mojado=1., color=True))
    ps, cs = [], []
    ta = np.gradient(c, axis=0); ta /= np.linalg.norm(ta, axis=1, keepdims=True)
    l = np.cross(ta, (0, 0, 1.)); l /= np.linalg.norm(l, axis=1, keepdims=True); u = np.cross(l, ta)
    mus = sua(yy, 5.2, 3.2)                                                # arriba se vuelve músculo
    ten = float(np.clip(1 - abs(xc + .32) / 1.2, 0, 1))
    for i in range(46):
        r0 = math.sqrt((i + .5) / 46); an = i * 2.39996 + .9 * w
        k = RA * (1 + 1.5 * mus) * r0
        q = c + (k * np.cos(an))[:, None] * l * 1.25 + (k * np.sin(an))[:, None] * u * .74
        ps.append(cable(q, (.098 + .012 * math.sin(i * 1.7)) * (1 + 1.5 * mus), 10)[::2])
        ba = mez(np.array((1., 1., 1.)) * (1 + .10 * math.sin(i * 2.1)), np.array((.78, .115, .085)), mus[:, None])
        cs.append(np.repeat(mez(ba, np.array((1.25, .34, .20)), (.80 * ten * np.exp(-((yy - .6) / 1.5) ** 2))[:, None]), 11, 0))      # donde roza se pone rojo
    P, ix = SA.junta(ps)
    E.malla("tet", P, ix, mt, P * .7, np.concatenate(cs))
    # otros músculos, borrosos, a los costados
    mm = E.m("mut", lambda: V.tejido("mut", (.66, .085, .065), (.36, .03, .028), NT, 0, tipo="musculo", relieve=.26, sss=.4, radio=.4, rug=.38, mojado=.6, escala=.6))
    for i, (x0, z0, r) in enumerate(((-7.2, .4, 2.3), (7.4, -.2, 2.4), (-10.5, 1.8, 2.6), (10.8, 1.6, 2.6))):
        yy2 = np.linspace(-12, 14, 120)
        q, _, t3 = cable(np.stack([x0 + .5 * np.sin(yy2 * .2 + i), yy2, z0 - .02 * yy2 ** 2 * .5], 1), r * (1 + .06 * np.sin(yy2 * .4 + i)), 60)
        an = np.linspace(0, 2 * np.pi, 61)
        E.malla(f"mut{i}", q.reshape(-1, 3), t3, mm, np.stack(np.broadcast_arrays(np.cos(an)[None] * 2, np.sin(an)[None] * 2, yy2[:, None] * .5), -1).reshape(-1, 3))
    # el golpe: aro de luz y chispas desde el borde
    cl = clac(b, list(SALTOS))
    i0 = int(np.argmin(np.abs(yy - .6)))
    bo = v3(.35, .6, float(hueso_z(np.array(.35), np.array(.6))) + .5)
    if cl > .01:
        f = b - max(t for t in SALTOS if t <= b)
        an = np.linspace(0, 2 * np.pi, 121)
        ma = E.m("arot", lambda: X.luz("arot", LUZ, 3.5))
        for j in range(3):
            R = .8 + (5.5 - 1.1 * j) * (1 - math.exp(-f / .5))
            E.malla(f"ar{j}", *cable(bo + np.stack([R * np.cos(an), R * np.sin(an), .5 + 0 * an], 1), .040 * cl ** .7 + 1e-5, 8)[::2], ma)
        bola(E, "gol", bo, 2.6 * cl, E.m("golh", lambda: X.halo("golh", (1., .55, .16), 1.6)))
    z = (b - 5) / 12
    an = mez(-.62, .30, z)
    d = float(tramo(b, (5, 11.5), (8, 9.4), (17, 8.8)))
    f = v3(.2, .9, .9)
    o = f + d * v3(math.sin(an) * .82, -math.cos(an) * .70, .62)
    E.camara(o, f, (0, 0, 1), 48, np.linalg.norm(c[i0] - o), 9.)
    E.foco("cam", o + v3(-2.5, 1, 3.), 1000, (1., .94, .86), 1.6)
    E.foco("contra", f + v3(-5, 7, 5.), 1300, (1., .50, .34), 1.8)
    E.foco("lado", f + v3(7, 1, 3.5), 650, (.60, .74, 1.), 1.6)


# ---------- La articulación en corte ----------
NC = (.030, .036, .070)
RB = 3.0


def separa(b):
    return .58 * float(sua(b, 18.6, 3.4)) * (1 - .25 * float(sua(b, 22.1, .3)))


def _liso(a, b, k):
    h = np.clip(.5 + .5 * (b - a) / k, 0, 1)
    return b * (1 - h) + a * h - k * h * (1 - h)


def relieve_corte(x, z, sep):
    """Corte plano de la cadera: cabeza del fémur con su cuello y el hueco de la pelvis. -> hondura, color"""
    p = np.stack([x, 0 * x, z], -1)
    zc = z + sep
    rr = np.hypot(x, zc)
    t = np.clip(((x - 1.2) * .74 + (zc + 1.4) * -.67) / 6.5, 0, 1)
    cuello = np.hypot(x - 1.2 - .74 * 6.5 * t, zc + 1.4 + .67 * 6.5 * t) - (1.72 + 1.2 * t ** 2)
    fem = _liso(rr - RB, cuello, .5)
    r1 = np.hypot(x, z)
    an = np.degrees(np.arctan2(z, x))
    techo = np.maximum((RB + .16) - r1, r1 - (6.3 + .35 * np.sin(np.radians(an) * 3)))
    lim = np.minimum(an - 8, 196 - np.where(an < -90, an + 360, an)) * np.pi / 180 * r1    # el hueco abraza la mitad de arriba
    pel = -_liso(-techo, lim, .35)
    n1, n2 = ruido(p * .9), ruido(p * 2.1, 1)
    pf, pp = np.stack([x, 0 * x, zc], -1), p
    def esp(pq, d):                                                        # hueso esponjoso: celditas entre tabiques
        a = np.minimum(np.abs(ruido(pq * .62, 2)), 1.5 * np.abs(ruido(pq * .95 + 7., 1)))      # tabiques cruzados
        return sua(a, .05, .11)
    fi = ruido(np.stack([x * .25 + z * .9, 0 * x, z * .2 - x * .1], -1) * 1.2, 1)
    C = np.array((.42, .075, .06)) * (1 + .35 * fi[..., None]) * np.ones(x.shape + (3,))      # músculo alrededor
    C = mez(C, np.array((.10, .34, .66)), (1 - sua(np.minimum(rr, r1) - RB, .55, .25))[..., None])      # líquido de la articulación
    Y = np.full(x.shape, 1.15) + .05 * n2
    for d, pq, cara in ((fem, pf, (1 - sua(rr, RB + .05, .25)) * sua(zc, -2.3, 1.1)), (pel, pp, r1 < RB + .75)):
        den = -d
        ho = esp(pq, d)
        ba = mez(np.array((.97, .86, .66)), np.array((.74, .22, .16)), (ho * sua(den, .62, .25))[..., None])
        car = cara * (1 - sua(den, .34, .07))
        ba = mez(ba, np.array((.72, .86, 1.)), car[..., None])
        k = sua(den, -.03, .05)
        C = mez(C, ba, k[..., None])
        y = .22 * ho * sua(den, .62, .25) + .12 * np.exp(-np.maximum(den, 0) / .07) - .05 * car
        Y = mez(Y, y, sua(den, -.10, .14))
    return Y, C


def corte(b):
    E = V.E
    X.fondo(E, NC, 1.5)
    sep = separa(b)
    x, z = np.meshgrid(np.linspace(-9.5, 9.5, 640), np.linspace(-13., 11., 800), indexing="ij")
    Y, C = relieve_corte(x, z, sep)
    P = np.stack([x, Y, z], -1).reshape(-1, 3)
    m = E.m("corc", lambda: V.tejido("corc", (1, 1, 1), (.84, .82, .82), NC, 0, relieve=.14, sss=.5, radio=.22, rug=.34, mojado=.8, color=True, escala=.8))
    E.malla("corc", P, tri(640, 800)[:, ::-1], m, P, C.reshape(-1, 3))
    # cápsula: dos labios que cierran el espacio
    ml = E.m("labc", lambda: V.tejido("labc", (.95, .62, .48), (.74, .30, .24), NC, 0, relieve=.2, sss=.5, radio=.3, rug=.3, mojado=.9))
    for j, (a0, x1, z1) in enumerate(((math.radians(6), 4.25, -1.55), (math.radians(194), 1.1, -3.95))):
        a = v3((RB + .5) * math.cos(a0), .25, (RB + .5) * math.sin(a0))
        w = np.linspace(0, 1, 60)[:, None]
        c = mez(a, v3(x1, .3, z1 - sep), w) + np.sin(np.pi * w) * v3((.45, -1.5)[j], 0, (.15, -1.5)[j])
        q_, _, i_ = cable(c, .03 + .30 * np.sin(np.pi * w[:, 0]) ** .45, 26)
        E.malla(f"labc{j}", q_.reshape(-1, 3), i_, ml, q_.reshape(-1, 3))
    # motitas del líquido
    s = V.semillas(150, 12)
    mo = E.m("moc", lambda: X.luz("moc", (.40, .80, 1.), 1.8))
    for i in range(150):
        an = math.radians(10 + 176 * ((s["z"][i] + .010 * b) % 1))
        r = RB + .08 + .5 * sep * (math.sin(an)) * (.4 + .6 * s["r"][i])
        bola(E, f"mo{i}", v3(r * math.cos(an), .40 + .3 * s["v"][i], r * math.sin(an) - .5 * sep), .016 + .016 * s["r"][i], mo)
    # la burbuja aparece de golpe donde las superficies se alejan
    T0 = 22.
    k = float(sua(b, T0, .16)) * (1 + .22 * math.exp(-(b - T0) / .25) * math.sin((b - T0) * 22) if b >= T0 else 1)
    mb = E.m("burb", A3.burbuja)
    if k > 0:
        p, _, i3 = esfera(50, 100)
        p = p.reshape(-1, 3)
        an = math.pi / 2 + p[:, 0] * .36 * k                               # se curva con la cabeza del hueso
        gr = (RB + .07 - .5 * sep) + p[:, 2] * (.13 + .5 * sep) * 1.05 * k
        E.malla("bur", np.stack([gr * np.cos(an), .30 + p[:, 1] * .42 * k, gr * np.sin(an)], 1), i3, mb)
        for i in range(26):
            a2 = math.pi / 2 + (1 if i % 2 else -1) * (.42 + .55 * ((i * .618) % 1))
            bola(E, f"bc{i}", v3((RB + .06 - .3 * sep) * math.cos(a2), .25 + .2 * s["v"][i], (RB + .06 - .3 * sep) * math.sin(a2) + .02 * math.sin(b * 2 + i)), (.05 + .09 * s["r"][i]) * k, mb)
        f = b - T0
        cl = math.exp(-f / .34)
        bola(E, "pop", v3(0, .1, RB), 2.6 * cl + 1e-4, E.m("poph", lambda: X.halo("poph", (.45, .85, 1.), 1.4)))
        a = np.linspace(0, 2 * np.pi, 121)
        for j in range(2):
            R = .7 + (4.2 - 1.2 * j) * (1 - math.exp(-f / .5))
            E.malla(f"po{j}", *cable(v3(0, -.5, RB) + np.stack([R * np.cos(a), 0 * a, R * np.sin(a)], 1), .034 * cl ** .7 + 1e-5, 8)[::2], E.m("pol", lambda: X.luz("pol", (.50, .88, 1.), 3.)))
    # flechas de fuerza no: el hueso baja y se ve
    zz = float(sua(b, 17, 8))
    f = mez(v3(.5, 0, .1), v3(.1, 0, 1.9), zz)
    d = mez(17.0, 10.2, zz)
    o = f + d * v3(mez(-.42, .22, (b - 17) / 10), -.95, .10)
    E.camara(o, f, (0, 0, 1), 46, d * .99, 11.)
    E.foco("clave", (-6, -8, 8.), 2000, (1., .94, .86), 2.2, (0, 0, 0), "AREA")
    E.foco("rell", (8, -8, -3.), 800, (.55, .72, 1.), 2.4, (0, 0, 0), "AREA")
    E.foco("adentro", v3(0, -1.2, RB + .2), 60, (.50, .85, 1.), .4)


# ---------- Cuerpo de cristal ----------
def psoas(E, q, b):
    """De la cintura, por delante de la pelvis, hasta el fémur: se corre y salta con el círculo grande."""
    T = A1.Tronco(q)
    for s, n in ((-1, "a"), (1, "b")):
        z = q[n]
        f = uni(z["r"] - z["h"])
        co = corre_tendon(b) * q["g"]
        borde = T(v3(T.L - .035, s * (.066 + .030 * co), .050 + .012 * math.sin(math.pi * min(1, co))))
        pts = [T(v3(.235, s * .026, -.040)), T(v3(.330, s * .040, -.012)), T(v3(T.L - .095, s * .060, .026)), borde, z["h"] + f * .040 + v3(-.012, -s * .022, .016), z["h"] + f * .098 + v3(0, -s * .020, -.004)]
        c, _ = A9.spl(pts, 200)
        w = np.linspace(0, 1, 200)
        R = np.interp(w, [0, .06, .30, .52, .64, .80, 1], [.004, .013, .0225, .0155, .0090, .0080, .0070])
        ten = sua(w, .50, .16)[:, None]
        C = mez(np.array((.80, .10, .07)), np.array((1., .90, .74)), ten)
        g, _, ix = cable(c, R, 30)
        E.malla(f"pso{n}", g.reshape(-1, 3), ix, E.m("psm", lambda: V.tejido("psm", (1, 1, 1), (.70, .62, .60), dens=0, relieve=.18, sss=.4, radio=.03, mojado=.6, color=True, escala=8.)), g.reshape(-1, 3) * 3, np.repeat(C, 31, 0))
        cl = clac(b) * q["g"]
        if cl > .02:
            bola(E, f"gp{n}", borde + v3(0, -.01, .01), .12 * cl, E.m("gph", lambda: X.halo("gph", (1., .22, .05), 2.4)))


def cam_bio(b):
    z = (b - 27) / 26
    f = v3(.47, -.10, 1.03)
    return f + v3(-.10 - .45 * z, -2.22 + .08 * z, 1.16), f, (0, 0, 1), 45


def biomec(b):
    E = V.E
    q = pose(b)
    g = q["g"]
    junto, SA.cuerpo = SA.cuerpo, A9.pierna_entera
    try:
        SA.sala(X.Cristal(E, ("cue_tela", "cue_piel_a", "cue_media_a", "brazo_i"), ("unas", "aros", "aros_a")), 0, q, mez(.88, .15, g), .05 * math.sin(b * math.pi / 8))
    finally:
        SA.cuerpo = junto
    E.mat["cielo"].node_tree.nodes["Principled BSDF"].inputs["Emission Strength"].default_value = .42
    BM.pierna(X.Cristal(E, (), ("rotuliano",)), q)
    A16.cintas(E, q); X.luces(E, .68)
    E.foco("detalle", (.6, -1.9, 1.6), 24, (1., .95, .90), .6, (.25, 0, .9), "AREA")
    A1.organos(b, q, 0, False, A2.esqueleto(q))
    psoas(E, q, b)
    A5.tapa(E, "tapab", q["b"])
    o, f, up, fov = cam_bio(b)
    E.camara(o, f, up, fov, np.linalg.norm(f - o), 80)


def puntos(b):
    if not 27 <= b < 53:
        return {}
    q = pose(b)
    pr = X.proyecta(*cam_bio(b))
    T = A1.Tronco(q)
    lim = lambda p: [max(-.5, min(1.5, v)) for v in p]
    vue = []
    for i in range(25):                                                    # recorrido del pie con el tamaño de círculo de ese momento
        w = 2 * math.pi * i / 24
        an, ab = math.radians(62 + (7 + 11 * q["g"]) * math.cos(w)), math.radians(3 + (11 + 19 * q["g"]) * (.5 + .5 * math.sin(w)))
        vue.append(lim(pr(v3(.32, -.088, .755) + .87 * v3(math.cos(an) * math.cos(ab), -math.sin(ab), math.sin(an) * math.cos(ab)))))
    return dict(g=round(q["g"], 3), al=round(q["cola"], 4), vue=vue, ten=pr(T(v3(T.L - .035, -.075, .058))), pa=pr(v3(.10, -.30, .655)), pb=pr(v3(.42, -.30, .655)), pel=pr(q["cad"] + v3(-.01, -.09, -.095)), cl=round(clac(b) * q["g"], 3))


def tomar(b):
    if b < 5: cuarto(b)
    elif b < 17: tendon(b)
    elif b < 27: corte(b)
    elif b < 53: biomec(b)
    else: cuarto(b)
    V.E.cierra()


if __name__ == "__main__":
    X.principal(globals())
