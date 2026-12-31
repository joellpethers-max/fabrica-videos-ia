#!/usr/bin/env python3
"""034 Saltos en la tabla: por qué te ponés rojo. Pipo salta -> el músculo calienta la sangre -> los vasitos de la piel se abren -> el sudor se evapora -> pierna de cristal: cómo se cae -> Pipo.

Simplificado a propósito: el calor se pinta naranja, el vapor celeste, y se dibujan pocos vasos y una sola glándula.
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
import viaje_026 as A6
import viaje_027 as A7
import viaje_028 as A8
import viaje_029 as A9
from cine3d import BM, F, SA, V, bola, cable, esfera, mez, onda, ruido, sua, tramo, tri, uni, v3  # noqa: F401

NOMBRE, BPM, PULSOS = "viaje_034", 120, 80
CAPAS = 20
SA.COLOR.update(tela=(.03, .10, .13), media=(.94, .90, .82), ribete=(1., .36, .16), muro=(.24, .40, .38), cuero=(.06, .07, .08), cielo=(.90, .95, 1.))
CALOR, AGUA = (1., .30, .04), (.30, .78, 1.)
TABLA = 1.300


# ---------- Ejercicio ----------
def falla(b):
    """El error: cae con las rodillas duras."""
    return float(sua(b, 47.0, .6) * (1 - sua(b, 55.2, .7)))


def rojo(b):
    """Cuánto rojo tiene la cara: crece saltando y se va al descansar."""
    if b < 40:
        return float(sua(b, .6, 6.2))
    return float(1 - sua(b, 67.5, 10.5)) if b > 60 else .9


def salto(b, g=0.):
    """Un salto cada 4 pulsos. -> (dónde está la cadera, cuánto vuela)"""
    f = b % 4
    lar, hon = .400, mez(.615, .455, g)
    if f < 1.95:
        x = lar + (hon - lar) * float(sua(f, 0., .95) * (1 - sua(f, 1.0, .95)))
        if f < .5:                                                        # llega con velocidad: frena al doblar
            x = lar + (hon - lar) * float(np.sin(np.pi / 2 * min(1, f / .95)) ** 1.25)
        elif f < .95:
            x = lar + (hon - lar) * float(np.sin(np.pi / 2 * f / .95) ** 1.25)
        return x, 0.
    u = (f - 1.95) / 2.05
    return lar - .235 * 4 * u * (1 - u), float(min(1, 5.5 * u, 5.5 * (1 - u)))


def pose(b):
    g = falla(b)
    x, vu = salto(b, g)
    q = dict(cad=v3(x, 0, .755), hom=v3(x - .50, 0, .765), g=g, vu=vu, k=float(np.clip((x - .40) / .215, 0, 1)), caja=True)
    vv = float(sua(vu, 0, 1))
    for m, y in (("a", -1), ("b", 1)):
        h = q["cad"] + v3(.02, y * .088, 0)
        pis = v3(TABLA - .078, y * .092, .950)
        lib = h + .832 * uni(v3(.970, y * .004, .200))
        t = mez(pis, lib, vv)
        r = SA.rodilla(h, t)
        a = math.degrees(math.atan2(t[2] - r[2], t[0] - r[0]))
        q[m] = X.pie(dict(h=h, r=r, t=t, k=.35), mez(a + 7, 66, vv))
    z = q["a"]
    q["ang"] = math.degrees(math.acos(np.clip(uni(z["h"] - z["r"]) @ uni(z["t"] - z["r"]), -1, 1)))
    q["bz"] = {}
    for s in (-1, 1):
        ho = q["hom"] + v3(.015, s * .165, .005)
        q["bz"][s] = X.brazo_libre(ho, ho + .247 * uni(v3(.93, s * .33, -.10)), v3(.98, -s * .02, -.06), s)
    return q


def tabla(E):
    E.malla("tablam", *SA.junta([SA.cajab((TABLA, -.33, .56), (TABLA + .030, .33, 1.32), .012), SA.cajab((TABLA + .030, -.26, .50), (TABLA + .062, -.20, 1.24), .010), SA.cajab((TABLA + .030, .20, .50), (TABLA + .062, .26, 1.24), .010)]), E.m("madera", None))
    E.malla("tablat", *SA.cajab((TABLA - .012, -.31, .60), (TABLA + .004, .31, 1.30), .006), E.m("cuero", None))


class Fuera:
    """La barra de los pies se saca para poner la tabla."""
    def __init__(self, E): self.E = E
    def __getattr__(self, k): return getattr(self.E, k)
    def malla(self, k, P, ix, m, U=None, C=None):
        return None if k == "barra" else self.E.malla(k, P, ix, m, U, C)


def sala(E, b, q, animo, giro, boca):
    """La sala, con la cara de Pipo del color que toca."""
    junto, piel, ro = SA.cabeza, SA.PIEL, rojo(b)

    def cab(*a, **k):
        SA.PIEL = np.asarray(mez(piel, np.array((.90, .045, .030)), .88 * ro))
        try:
            junto(*a, **k)
        finally:
            SA.PIEL = piel
    SA.cabeza = cab
    try:
        SA.sala(Fuera(E), 0, q, animo, giro, boca)
    finally:
        SA.cabeza = junto
    tabla(E)


def gotas(E, b, q, k):
    """Gotas de sudor sobre la frente y los cachetes."""
    if k < .01:
        return
    ce, M, t = X.marco_cabeza(q, 0)
    m = E.m("gotc", lambda: V.liso("gotc", (.70, .90, 1.), .04, coat=1., brillo=.25))
    for i, (x, y, r) in enumerate(((-.66, .16, .055), (.60, .30, .050), (-.72, -.16, .045), (.74, -.10, .055), (.05, .42, .040), (-.36, .40, .045), (.52, -.52, .040), (-.50, -.56, .045))):
        n = uni(v3(x, y, math.sqrt(max(.05, 1 - x * x - y * y))))
        bola(E, f"gc{i}", ce + t * (M @ (n * .995)), t * r * k * (1 + .12 * math.sin(b * .8 + i)), m)


def cuarto(b):
    E = V.E
    q = pose(b)
    fin = b > 40
    ro = rojo(b)
    des = float(sua(b, 68, 5)) if fin else 0.
    sala(E, b, q, .7 - .45 * ro if not fin else .7 + .15 * ro, .08 * math.sin(b * math.pi / 8), .8 * float(sua(ro, .3, .5)) * (.5 + .5 * math.sin(b * math.pi / 2)) if not fin else 0.)
    X.luces(E)
    gotas(E, b, q, ro ** 2)
    ce, M, t = X.marco_cabeza(q, 0)
    if ro > .02:
        s = V.semillas(60, 7)                                             # calor que sale de la cara
        m = E.m("cal", lambda: X.luz("cal", (1., .34, .08), 3.))
        for i in range(60):
            f = (s["z"][i] + .22 * b) % 1
            p = ce + t * v3(1.05 * math.cos(s["a"][i]) * s["r"][i] - .1, 1.05 * math.sin(s["a"][i]) * s["r"][i], .80 + 1.5 * f) + v3(.012 * math.sin(3 * b + i), 0, 0)
            bola(E, f"ca{i}", p, .0032 * math.sin(math.pi * f) * ro, m)
    o0, f0 = v3(2.35, -3.25, 1.95), v3(.44, 0, .86)
    if not fin:
        z = float(sua(b, 3.4, 3.6)) ** 1.4
        c = ce + v3(.02, -.03, .02)
        o, f = mez(o0 + v3(-.15, .25, -.05) * float(sua(b, 0, 3.4)), c + v3(.22, -.50, .52), z), mez(f0, c, min(1, 1.4 * z))
    else:
        z = float(sua(b, 66, 14)); an = -.34 * (1 - z)
        w = o0 - f0
        o, f = f0 + v3(w[0] * math.cos(an) - w[1] * math.sin(an), w[0] * math.sin(an) + w[1] * math.cos(an), w[2] + .2 * math.sin(math.pi * z)), f0
    L = np.linalg.norm(f - o)
    E.camara(o, f, (0, 0, 1), 44, L, 60 if L > 1 else 130)


# ---------- El músculo calienta la sangre ----------
NH, DH = A7.NL, A7.DL


def musculo(b):
    E = V.E
    X.fondo(E, NH, 1.2)
    tr = .5 + .5 * math.cos((b - 8) * math.pi)                             # aprieta y suelta
    k = float(sua(b, 8, 5))
    A7.fibras(E, .5, .3 + .6 * tr, 1., A7.PISO, ())
    y = np.linspace(-5, 26, 240)
    cx, cz = .35 * np.sin(y * .34) - .1, .70 + .10 * np.cos(y * .5)
    c = np.stack([cx, y, cz], 1)
    E.malla("capm", *cable(c, .46, 40)[::2], E.m("capm", lambda: A6.membr("capm", (1., .34, .24), .60, .25, .08, .16)))
    g = V.semillas(120, 41)
    mg = E.m("glm", lambda: V.mat_globulo("glm", NH, DH))
    hc = E.m("glh", lambda: X.halo("glh", (1., .36, .05), 1.1))
    for i in range(80):
        yy = -4 + (g["z"][i] * 29 + 2.1 * (b - 8)) % 29
        n = int((yy + 5) / 31 * 239)
        a, r = g["a"][i], .26 * g["r"][i]
        p = c[n] + v3(r * math.cos(a), 0, r * math.sin(a))
        cal = float(sua(yy, 3.5, 6.5)) * k                                 # sale más caliente de lo que entró
        M = np.eye(4); M[:3, :3] = F.giros(g["e"][i:i + 1], np.array([g["f"][i] + b]))[0] * .155; M[:3, 3] = p
        E.copia(f"gm{i}", ("globulo", V._mglob), M, mez(V.VIVA * 1.2, np.array((1.7, .42, .05)), cal), mg)
        if i < 44:
            bola(E, f"gh{i}", p, .30 * cal * (.8 + .2 * math.sin(3 * b + i)) + .001, hc)
    s = V.semillas(260, 43)                                                # calor: chispas que van de la fibra al vaso
    mc = E.m("chm", lambda: X.luz("chm", CALOR, 4.5))
    for i in range(260):
        f = (s["z"][i] + .30 * b) % 1
        y0 = 1 + 17 * ((i * .618) % 1)
        n = int((y0 + 5) / 31 * 239)
        x0 = 3.2 * s["v"][i]
        a = v3(x0, y0, -.10 - .06 * abs(x0))
        p = mez(a, c[n], float(sua(f, .1, .9))) + .10 * v3(math.sin(4 * b + i), math.cos(3 * b + 2 * i), 1.2 * math.sin(math.pi * f))
        bola(E, f"cm{i}", p, (.020 + .018 * s["r"][i]) * math.sin(math.pi * f) ** .7 * (.45 + .55 * tr) * k, mc)
    z = float(sua(b, 8, 10))
    f = v3(.15 - .3 * z, 7.2 + 2.6 * z, .30)
    an = .50 - .85 * z; d = 6.0 - .7 * z
    o = f + v3(d * math.sin(an), -d * math.cos(an), d * .72)
    E.camara(o, f, (.10 * math.sin(b * .4), 0, 1), 54, np.linalg.norm(f - o) - .2, 11.)
    V.linterna(o, f, (1, 0, 0), 560, (1., .93, .86), 1.4, .5)
    E.foco("fondo", (2, 17, 4.), 1500, tuple(mez((.45, .60, 1.), (1., .40, .10), k)), 1.6)
    for j in range(3):
        E.foco(f"brasa{j}", (-1.8 + 1.8 * j, 5.5 + 3.0 * j, .5), 95 * k * (.35 + .65 * tr), (1., .30, .05), .5)


# ---------- La piel en corte ----------
NS, DS = (.075, .030, .026), .024
PAP = np.arange(-5, 6) * 1.42                                              # dónde sube cada papila
GLA = 1.42 * 1.5                                                           # por dónde sube el conducto del sudor


def abre(b):
    """Cuánto se abren los vasos de la piel."""
    return float(sua(b, 21.0, 6.5))


def suda(b):
    return float(sua(b, 34.4, 4.5))


def cima(x, y):
    """Superficie de la piel: surcos finos y el hoyito del poro."""
    p = np.stack(np.broadcast_arrays(x, y, 0. * x), -1)
    return .13 * ruido(p * .10) + .07 * ruido(p * .34, 1) - .06 * np.exp(-(ruido(p * .16, 2) / .07) ** 2) - .20 * np.exp(-(((x - GLA) ** 2 + (y - .0) ** 2) / .05))


def junta_z(x):
    """Borde ondulado entre la capa de afuera y la de adentro."""
    return -1.42 + .52 * np.cos(2 * np.pi * x / 1.42)


@lru_cache(1)
def _corte():
    x = np.linspace(-8, 8, 520); w = np.linspace(0, 1, 420) ** 1.3
    X_, W = np.meshgrid(x, w, indexing="ij")
    top = cima(x, 0 * x)[:, None]
    Z = top - W * (9.5 + top)
    p = np.stack([X_, 0 * X_, Z], -1)
    zj = junta_z(X_)
    n1, n2 = ruido(p * .30), ruido(p * (.22, 1, .9), 1)
    epi = 1 - sua(-(Z - zj), -.05, .10)
    bas = np.exp(-((Z - zj - .06) / .10) ** 2)                              # fila de células de la base, más oscura
    cor = sua(Z - top, -.20, .10)                                           # capa de arriba, seca y clara
    fib = np.exp(-(ruido(p * (.30, 1, 1.1) + .3 * n1[..., None], 2) / .16) ** 2)
    C = mez(np.array((.90, .50, .40)), np.array((1.0, .72, .60)), fib[..., None])
    C = C * (1 + .10 * n2[..., None])
    gra = sua(-Z, 7.0, .8) * (1 - epi)
    C = mez(C, np.array((1., .76, .36)) * (1 + .12 * n1[..., None]), gra[..., None])
    C = mez(C, np.array((.94, .50, .34)) * (1 + .10 * n1[..., None]), epi[..., None])
    C = C * (1 - .50 * bas[..., None]); C = mez(C, np.array((1., .80, .66)), cor[..., None])
    Y = .10 * n1 * (1 - epi) + .05 * n2 + .05 * bas - .05 * fib * (1 - epi)
    P = np.stack([X_, Y, Z], -1)
    y = np.linspace(0, 11, 340)
    X2, Y2 = np.meshgrid(x, y, indexing="ij")
    T = np.stack([X2, Y2 + .05 * n2[:, :1] * np.exp(-Y2 * 3), cima(X2, Y2)], -1)
    return P.reshape(-1, 3), tri(520, 420), C.reshape(-1, 3), T.reshape(-1, 3), tri(520, 340), epi.reshape(-1)


@lru_cache(1)
def _vasos():
    """Asas de cada papila (sube la sangre, da la vuelta y baja) y las dos cañerías que las alimentan."""
    w = np.linspace(0, 1, 110)
    r = []
    for i, x0 in enumerate(PAP):
        an = np.pi * w
        z = -3.35 + (junta_z(x0) - .14 + 3.35) * np.clip(np.sin(an), 0, 1) ** .42 - .35 * w * (np.abs(w - .5) > .3)
        x = x0 - .235 * np.cos(an) * (1 + .4 * np.exp(-((np.abs(w - .5) - .18) / .1) ** 2)) + .06 * np.sin(z * 4 + i)
        r.append(np.stack([x, -.10 + .05 * np.sin(z * 3 + 2 * i), z], 1))
    x = np.linspace(-9, 9, 260)
    art = np.stack([x, -.12 + .06 * np.sin(x * 1.3), -3.45 + .13 * np.sin(x * .9)], 1)
    ven = np.stack([x, -.06 + .06 * np.cos(x * 1.1), -4.25 + .15 * np.sin(x * .8 + 1)], 1)
    return r, art, ven


@lru_cache(1)
def _glandula():
    """Ovillo que fabrica el sudor y su conducto hasta el poro."""
    w = np.linspace(0, 1, 420)
    a = w * 2 * np.pi * 6.2
    ov = np.stack([GLA + (.78 * np.cos(a) + .20 * np.cos(2.7 * a)), -.42 + .34 * np.sin(1.31 * a), -6.35 + (.52 * np.sin(a) + .28 * np.sin(.37 * a + 1))], 1)
    u = np.linspace(0, 1, 260)
    z = mez(ov[-1, 2], float(cima(np.array(GLA), np.array(0.))) + .02, u)
    esp = sua(z, -1.5, .3) * .085                                          # cerca de la superficie sube en tirabuzón
    k = sua(u, 0, .16)
    du = np.stack([mez(ov[-1, 0], GLA, k) + .12 * np.sin(z * 1.1) * k * (1 - sua(z, -1.8, .8)) + esp * np.cos(z * 13), mez(ov[-1, 1], -.10, k) + esp * np.sin(z * 13), z], 1)
    from scipy.ndimage import gaussian_filter1d
    c = gaussian_filter1d(np.concatenate([ov, du]), 3, axis=0, mode="nearest")
    return c


def cam_piel(b):
    if b < 34:
        z = float(sua(b, 18, 16))
        f = mez(v3(-.6, .2, -2.5), v3(.3, .3, -1.35), z)
        return f + mez(v3(-1.6, -8.6, 1.5), v3(1.2, -8.9, 3.0), z), f
    z = float(sua(b, 34, 11))
    f = mez(v3(GLA - .1, 0, -5.4), v3(GLA - .2, .5, .35), z)
    return f + mez(v3(-.9, -7.0, .9), v3(-1.9, -7.2, 2.9), z), f


def piel(b):
    E = V.E
    X.fondo(E, tuple(mez(np.array((.10, .12, .17)), np.array((.20, .085, .06)), abre(b))), 1.5)
    k, su = abre(b), suda(b)
    P, ix, C, T, ix2, epi = _corte()
    m = E.m("corp", lambda: V.tejido("corp", (1, 1, 1), (.80, .80, .80), NS, 0, relieve=.22, sss=.5, radio=.18, rug=.42, mojado=.5, color=True, escala=.5))
    ros = np.ones((len(P), 3))
    al = np.exp(-(np.clip(P[:, 2] + 1.6, None, 0) / 2.4) ** 2)[:, None]    # la capa de arriba deja ver el rojo de abajo
    ros = mez(ros * (.92, .98, 1.02), np.array((1.02, .52, .46)), k * al)
    E.malla("corp", P, ix, m, P, C * ros)
    ct = mez(np.array((.96, .66, .50)), np.array((.94, .22, .14)), k)
    v = ruido(T * .16, 1)[:, None]
    E.malla("supp", T, ix2, E.m("supp", lambda: V.tejido("supp", (1, 1, 1), (.84, .80, .78), NS, 0, relieve=.20, sss=.6, radio=.25, rug=.42, mojado=.35, color=True, escala=.7)), T, ct * (1 + .10 * v + .22 * k * np.exp(-(v / .3) ** 2) * (0.8, -.6, -.6)))
    asas, art, ven = _vasos()
    ma, mv = E.m("asap", lambda: A6.membr("asap", (1., .20, .14), .80, .30, .22, .16)), E.m("venp", lambda: A6.membr("venp", (.62, .10, .30), .80, .28, .22, .16))
    ra, rp = .085 + .115 * k, .17 + .15 * k
    lat = 1 + .05 * math.sin(b * math.pi)
    for i, c in enumerate(asas):
        E.malla(f"asp{i}", *cable(c, ra * lat * (1 + .06 * np.sin(np.arange(110) * .5 + i)), 18)[::2], ma)
    E.malla("artp", *cable(art, rp * lat, 24)[::2], ma)
    E.malla("vepp", *cable(ven, rp * 1.25, 24)[::2], mv)
    mg = E.m("gps", lambda: V.mat_globulo("gps", NS, DS))
    hc = E.m("gph", lambda: X.halo("gph", (1., .36, .06), .9))
    s = V.semillas(420, 51)
    av = float(np.interp(b, *_corre()))
    n = 0

    def glo(c, u, r, cal, tam):
        nonlocal n
        j = int(np.clip(u, 0, 1) * (len(c) - 1))
        p = c[j] + v3(r * math.cos(s["a"][n]), 0, r * math.sin(s["a"][n])) * s["r"][n]
        M = np.eye(4); M[:3, :3] = F.giros(s["e"][n:n + 1], np.array([s["f"][n] + b]))[0] * tam; M[:3, 3] = p
        E.copia(f"ps{n}", ("globulo", V._mglob), M, mez(V.VIVA * 1.25, np.array((1.7, .42, .06)), cal), mg)
        if n % 3 == 0:
            bola(E, f"ph{n}", p, .26 * cal * k + .001, hc)
        n += 1
    for i, c in enumerate(asas):
        for h in range(14):
            u = (h / 14 + av * .10 + .137 * i) % 1
            on = float(np.clip(k * 1.6 + .55 - ((h * 5) % 14) / 14, 0, 1))
            glo(c, u, max(ra - .085, 0), k * float(1 - sua(u, .35, .45)), .082 * (1 + .25 * k) * on + .0005)
    for h in range(46):
        glo(art, (s["z"][h] + av * .022) % 1, rp - .11, k * .9, .100)
    for h in range(46):
        glo(ven, (s["z"][h + 46] - av * .020) % 1, rp * 1.25 - .11, 0., .100)
    q = V.semillas(240, 57)                                                # el calor se va por arriba
    mc = E.m("chp", lambda: X.luz("chp", (1., .34, .06), 3.6))
    for i in range(240):
        f = (q["z"][i] + .115 * b) % 1
        x0 = 6.5 * q["v"][i]
        y0 = -.12 + 5.5 * ((i * .618) % 1) ** 2
        p = v3(x0 + .16 * math.sin(2.2 * b + i + 5 * f), y0, -1.0 + 4.6 * f)
        bola(E, f"cp{i}", p, (.020 + .020 * q["r"][i]) * math.sin(math.pi * f) ** .8 * k * (1 - .35 * su), mc)
    if b > 25:
        c = _glandula()
        L = len(c); i_ = np.arange(L)
        ll = 2.0 * (b - 34) / 2.
        m = E.m("glan", lambda: A6.membr("glan", (.40, .74, .98), .85, .22, .34, .14))
        g = np.interp(i_, [0, 400, 440, 620, L - 1], [.185, .175, .095, .085, .100])
        E.malla("glan", *cable(c, g, 20)[::2], m)
        ma2 = E.m("agu", lambda: X.luz("agu", AGUA, 2.6))
        for i in range(90):                                                # sudor que sube por el conducto
            u = (i / 90 + .060 * (b - 34)) % 1
            on = float(np.clip((su * 1.25 - u) / .12, 0, 1))
            bola(E, f"ag{i}", c[int(u * (L - 1))], float(np.interp(u * L, [0, 400, 450, L], [.105, .100, .062, .066])) * on, ma2)
        cu = E.m("gota", lambda: V.liso("gota", (.62, .86, 1.), .03, coat=1., brillo=.22))
        for i, (x, y, t0, R) in enumerate(((GLA, .02, 38.2, .40), (-1.1, 1.3, 36.8, .30), (3.9, 2.0, 37.4, .32), (-3.2, 2.6, 38.6, .34), (.6, 3.2, 38.0, .26), (2.3, 4.4, 39.2, .30), (-1.6, 4.8, 37.8, .28), (4.9, .9, 39.6, .24), (-4.4, .8, 39.0, .26))):
            z = R * float(sua(b, t0, 2.6)) * (1 - .30 * float(sua(b, t0 + 3.4, 3.6)))
            if z < .004:
                continue
            M = np.eye(4); M[:3, :3] = np.diag((z, z, z * .62)); M[:3, 3] = (x, y, float(cima(np.array(x), np.array(y))) + z * .22)
            E.copia(f"go{i}", ("bola", V._mbola), M, (1, 1, 1), cu)
            for j in range(16):                                            # se evapora y se lleva el calor
                f = ((j * .618) % 1 + .16 * b) % 1
                p = v3(x + (.25 + 1.9 * f) * math.sin(j * 2.4 + 1.3 * i) * (.5 + (j * .37) % 1) + .10 * math.sin(2 * b + j), y + .9 * math.cos(j * 1.7 + i) * f, .3 + (2.2 + 1.8 * ((j * .73) % 1)) * f)
                bola(E, f"va{i}_{j}", p, .032 * math.sin(math.pi * f) * float(sua(b, t0 + 1.6, 1.6)), E.m("vap", lambda: X.luz("vap", (.62, .90, 1.), 3.)))
    o, f = cam_piel(b)
    E.camara(o, f, (.05 * math.sin(b * .4), 0, 1), 46, np.linalg.norm(f - o) - .1, 9.)
    E.foco("clave", (-4.5, -7.5, 6.5), 1900, (1., .92, .84), 2.4, (0, 0, -1.5), "AREA")
    E.foco("rell", (6, -8, -2.), 700, tuple(mez((.55, .72, 1.), (1., .50, .30), k)), 2.4, (0, 0, -2.5), "AREA")
    E.foco("contra", (2, 9, 6.), 1500, (1., .62, .42), 2.0, (0, 1, 0), "AREA")


@lru_cache(1)
def _corre():
    x = np.arange(17, 50, .01)
    return x, np.concatenate([[0], np.cumsum([.8 + 2.6 * abre(t) for t in x[:-1]])]) * .01


# ---------- Cuerpo de cristal: la caída ----------
def cam_bio(b):
    z = (b - 46) / 20
    f = v3(.66, -.03, .98)
    return f + v3(-.42 + .70 * z, -2.70, .16), f, (0, 0, 1), 46


def biomec(b):
    E = V.E
    q = pose(b); q["aire"] = .4
    g, k = q["g"], q["k"]
    f4 = b % 4
    imp = math.exp(-f4 / .28) * (1 if f4 < 1.9 else 0)                     # el golpe al caer
    fre = onda(f4, .0, .5, 1.3, .6)                                        # el músculo frena la caída
    junto, SA.cuerpo = SA.cuerpo, A9.pierna_entera
    try:
        sala(X.Cristal(E, ("cue_tela", "cue_piel_a", "cue_media_a", "brazo_i"), ("unas", "aros", "aros_a")), b, q, mez(.85, .1, g), 0., 0.)
    finally:
        SA.cuerpo = junto
    X.luces(E)
    E.foco("detalle", (.7, -1.9, 1.1), 22, (1., .95, .90), .6, (.65, 0, .95), "AREA")
    A1.organos(0, q, 0, False, A2.esqueleto(q))
    BM.pierna(E, q)
    tra = (.25 + .75 * fre) * (1 - .65 * g)
    A3.cuadriceps(X.Cristal(E, (), ("corte", "tencua")), q, tra)
    A5.tapa(E, "tapab", q["b"])
    z = q["a"]
    if g > .02:
        ro = E.m("zonr", lambda: X.halo("zonr", (1., .05, .02), 1.5))
        for i, (p, r) in enumerate(((z["r"], .10), (z["t"], .07), (A1.Tronco(q)(v3(.40, 0, -.06)), .09))):
            bola(E, f"zon{i}", p, r * g * (.45 + .75 * imp), ro)
    ca = E.m("calb", lambda: X.halo("calb", (1., .42, .06), .8))
    fm = uni(z["r"] - z["h"]); ar = uni((-fm[2], 0, fm[0]))
    bola(E, "calm", mez(z["h"], z["r"], .55) + ar * .03, .085 * fre * (1 - g) + .0005, ca)
    m = E.m("chb", lambda: X.luz("chb", CALOR, 4.5))                       # el músculo que trabaja suelta calor
    s = V.semillas(70, 23)
    for i in range(70):
        f = (s["z"][i] + .30 * b) % 1
        p = mez(z["h"], z["r"], .25 + .65 * ((i * .618) % 1)) + ar * (.050 + .14 * f) + v3(0, .05 * s["v"][i], 0)
        bola(E, f"cb{i}", p, .0036 * math.sin(math.pi * f) * (1 - .8 * g), m)
    o, f, up, fov = cam_bio(b)
    d = .010 * g * imp * math.sin(b * 60)
    E.camara(o + v3(0, 0, d), f + v3(0, 0, d), up, fov, np.linalg.norm(f - o), 80)


def puntos(b):
    if not 46 <= b < 66:
        return {}
    q = pose(b)
    pr = X.proyecta(*cam_bio(b))
    z = q["a"]
    fm = uni(z["r"] - z["h"]); ar = uni((-fm[2], 0, fm[0]))
    return dict(g=round(q["g"], 3), k=round(q["k"], 3), vu=round(q["vu"], 3), ang=round(q["ang"], 1), cad=pr(z["h"]), rod=pr(z["r"]), tob=pr(z["t"]), cua=pr(mez(z["h"], z["r"], .5) + ar * .05), pan=pr(mez(z["r"], z["t"], .3) + z["nn"] * .04))


def tomar(b):
    b += .036 * float(np.clip((b - 79.733) / .2, 0, 1))                   # el bucle corta en plena caída: los tres últimos cuadros se adelantan un poco para enlazar
    if b < 8: cuarto(b)
    elif b < 18: musculo(b)
    elif b < 46: piel(b)
    elif b < 66: biomec(b)
    else: cuarto(b)
    V.E.cierra()


if __name__ == "__main__":
    X.principal(globals())
