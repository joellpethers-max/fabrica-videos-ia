#!/usr/bin/env python3
"""041 Rodillas al pecho en cuatro apoyos: el músculo que se prende antes de que te muevas. Pipo mueve el carro -> la cintura en corte: el transverso, un cinturón alrededor de todo -> la carrera de las órdenes: primero llega al cinturón, después a la pierna -> cuerpo de cristal: espalda que se hunde contra tronco quieto -> Pipo.

Simplificado a propósito: la diferencia de tiempo está en cámara lenta (en la realidad son centésimas de segundo), cada orden es una sola chispa y los nervios son pocos.
"""
import math
from functools import lru_cache

import numpy as np

import cine3d as X
import viaje_021 as A1
import viaje_022 as A2
import viaje_025 as A5
import viaje_035 as A15
import viaje_037 as A17
from cine3d import BM, F, SA, V, bola, cable, esfera, mez, onda, ruido, sua, tramo, tri, uni, v3  # noqa: F401

NOMBRE, BPM, PULSOS = "viaje_041", 84, 56
CAPAS = 24
SA.COLOR.update(tela=(.03, .07, .32), media=(.96, .36, .26), ribete=(.98, .90, .74), muro=(.52, .47, .38), cuero=(.05, .05, .06), cielo=(1., .95, .88))
CINTO, PIERNA = (.02, .95, .50), (1., .40, .03)


def enciende(m):
    """El músculo prendido cambia de color: el rojo se apaga a medida que entra la luz."""
    n, l = m.node_tree.nodes, m.node_tree.links
    b = n["Principled BSDF"]
    at = n.new("ShaderNodeAttribute"); at.attribute_name = "c"
    bw = n.new("ShaderNodeRGBToBW"); l.new(at.outputs[0], bw.inputs[0])
    k = n.new("ShaderNodeMapRange"); k.inputs[1].default_value, k.inputs[2].default_value, k.inputs[4].default_value = .02, .40, .94
    l.new(bw.outputs[0], k.inputs[0])
    x = n.new("ShaderNodeMix"); x.data_type = "RGBA"
    viejo = b.inputs["Base Color"].links[0].from_socket
    l.new(k.outputs[0], x.inputs[0]); l.new(viejo, x.inputs[6]); l.new(at.outputs[0], x.inputs[7])
    l.new(x.outputs[2], b.inputs["Base Color"])
    l.new(at.outputs[0], b.inputs["Emission Color"]); b.inputs["Emission Strength"].default_value = .55
    return m


# ---------- Ejercicio ----------
def atras(b):
    """0 con las rodillas cerca del pecho, 1 con el carro lejos."""
    f = b % 4
    return float(sua(f, .7, 1.35) * (1 - sua(f, 2.35, 1.45)))


def olvida(b):
    """El error: el tronco no se prepara y la espalda se hunde."""
    return float(sua(b, 26, .01) * (1 - sua(b, 36.2, .8)))


def prende(b):
    """Luz del cinturón: se enciende un rato antes de cada movimiento."""
    f = b % 4
    return float(max(sua(f, .05, .35) * (1 - sua(f, 3.5, .45)), .18)) * (1 - olvida(b))


def pose(b):
    k, h = atras(b), olvida(b)
    g = h * (.25 + .75 * k)
    x = mez(.66, .42, k)
    ro = v3(x, 0, .712)
    H = .575 + .012 * k                                                    # la cadera casi no se mueve: se mueven las piernas
    cad = v3(H, 0, .712 + math.sqrt(.43 ** 2 - (H - x) ** 2) - .012 * g)
    W = v3(1.268, 0, 1.062)
    hom = cad + .50 * uni(v3(.975 - H + .012 * k, 0, 1.352 - cad[2]))
    fi = math.asin((hom - cad)[2] / .5)
    R = np.array(((-math.cos(fi), 0, math.sin(fi)), (0, 1, 0), (-math.sin(fi), 0, -math.cos(fi))))
    u, n = R @ v3(1, 0, 0), R @ v3(0, 0, 1)                                # n apunta a la panza (abajo)
    q = dict(hom=hom, cad=cad, gira=R, alza=math.pi - fi - .30, k=k, g=g, fi=fi, aire=.35 + .25 * k, carro=x + .24)
    q["med"] = hom + .215 * u - n * (.012 - .022 * g)
    q["lum"] = hom + .380 * u + n * (.075 * g - .006)
    for m, y in (("a", -1), ("b", 1)):
        r = ro + v3(0, y * .088, 0)
        q[m] = X.pie(dict(h=cad + R @ v3(.02, y * .080, -.004), r=r, t=r + v3(-.408, -y * .006, -.014), k=.2), 84)
    q["bz"] = {}
    for s in (-1, 1):
        ho = hom + R @ v3(.015, s * .165, .005)
        w = v3(W[0], s * .185, W[2])
        d = w - ho; L = min(np.linalg.norm(d), .462); d = uni(d)
        a = (.247 ** 2 - .2185 ** 2 + L * L) / (2 * L)
        p = v3(0, s * .8, -.6); p = uni(p - d * (p @ d))
        co = ho + d * a + p * math.sqrt(max(.247 ** 2 - a * a, 0))
        f = uni(v3(.86, -s * .05, -.50))
        q["bz"][s] = (ho, co, w, f, uni(v3(f[2], 0, -f[0])))
    return q


def cintura(q):
    return A1.Tronco(q)(v3(.335, -.112, .010))


def cuarto(b):
    E = V.E
    q = pose(b)
    fin = b > 40
    SA.sala(E, 0, q, .8, .05 * math.sin(b * math.pi / 8))
    E.mat["cielo"].node_tree.nodes["Principled BSDF"].inputs["Emission Strength"].default_value = 1.5
    X.luces(E)
    c = cintura(q)
    o0, f0 = v3(2.20, -3.35, 1.95), v3(.60, 0, 1.00)
    if not fin:
        z = float(sua(b, 2.3, 2.7)) ** 1.4
        o, f = mez(o0, c + v3(.02, -.16, .02), z), mez(f0, c, min(1, 1.5 * z))
    else:
        z = float(sua(b, 46, 10)); an = -.40 * (1 - z)
        w = o0 - f0
        o, f = f0 + v3(w[0] * math.cos(an) - w[1] * math.sin(an), w[0] * math.sin(an) + w[1] * math.cos(an), w[2] + .2 * math.sin(math.pi * z)), f0
    L = np.linalg.norm(f - o)
    E.camara(o, f, (0, 0, 1), 46, L, 60 if L > 1 else 130)


# ---------- La cintura en corte (la panza abajo, como en el ejercicio) ----------
NC = (.030, .032, .050)
SA_, SC = 6.0, 4.5
DT = 1.78                                                                  # hondura a la que corre el transverso


def honda(x, z):
    r = ((np.abs(x) / SA_) ** 2.3 + (np.abs(z) / SC) ** 2.3) ** (1 / 2.3) + 1e-6
    return (1 - r) * np.hypot(x, z) / r


@lru_cache(1)
def _corte():
    x, z = np.meshgrid(np.linspace(-6.5, 6.5, 680), np.linspace(-5., 5., 540), indexing="ij")
    p = np.stack([x, 0 * x, z], -1)
    n1, n2, n3 = ruido(p * .8), ruido(p * 2.4, 1), ruido(p * 5., 2)
    d = honda(x, z) + .05 * n1
    ax = np.abs(x)
    el = lambda cx, cz, a, c, t=0.: (lambda u, w: (1 - np.sqrt((u / a) ** 2 + (w / c) ** 2)) * min(a, c))((ax - cx) * math.cos(t) + (z - cz) * math.sin(t), -(ax - cx) * math.sin(t) + (z - cz) * math.cos(t))
    col = lambda *c: np.ones(x.shape + (3,)) * np.array(c)
    fib = np.abs(ruido(p * (3.2, 1, 3.2), 1))
    carne = lambda c: np.array(c) * (.80 + .9 * np.clip(fib, 0, .5))[..., None]
    C, Y = col(.96, .62, .42), np.full(x.shape, .0)
    d0 = honda(x, z)                                                       # sin irregularidad: la piel y la grasa terminan parejas

    def pon(m, c, y):
        nonlocal C, Y
        k = sua(m, -.02, .05)
        C = mez(C, c, k[..., None]); Y = mez(Y, y, k)
    pon(d0 - .20, np.array((1., .80, .40)) * (1 + .16 * n2)[..., None], (-.05 - .07 * np.abs(n2)) * sua(d0, .2, .15))      # grasa
    pon(d - .66, col(.96, .88, .76), .03 + 0 * x)                           # fascia clara entre capas
    # adentro: cavidad con el intestino
    cav = d - DT - .22
    lado = np.minimum(ax - 1.75, 2.0 - z)                                   # pared de los costados
    for a, c, t in ((.70, 1.02, (.86, .16, .11)), (1.09, 1.50, (.72, .10, .085)), (1.57, DT + .22, (.92, .24, .15))):
        m = np.minimum(np.minimum(d - a, c - d), lado)
        pon(m, carne(t), -.05 - .12 * np.sqrt(np.clip(m, 0, .2) / .2))
    m = np.minimum(np.minimum(np.minimum(d - .74, 1.44 - d), 1.62 - ax), np.minimum(ax - .10, -z))
    pon(m, carne((.84, .13, .10)), -.06 - .14 * np.sqrt(np.clip(m, 0, .3) / .3))      # recto
    pon(np.minimum(cav, 9), col(.42, .10, .09), .38 + 0 * x)
    rg = np.random.default_rng(4)
    for i, (cx, cz, r) in enumerate(((-2.9, -.2, .78), (-1.35, -1.35, .72), (.15, -1.75, .66), (1.6, -1.3, .74), (2.95, -.15, .80), (-.35, -.35, .62), (1.05, .0, .55), (-1.9, .25, .50), (3.05, -1.35, .42), (-2.75, -1.45, .46), (2.1, .55, .40))):
        q = r - np.hypot((x - cx) * (1 + .15 * math.sin(i * 2)), (z - cz)) + .06 * n1
        pon(np.minimum(q, cav), np.array((.96, .58, .50)) * (1 + .12 * n2)[..., None], .30 - .34 * np.sqrt(np.clip(q / r, 0, 1)))
        pon(np.minimum(q - .20, cav), np.array((.62, .30, .20)) * (1 + .3 * n3)[..., None], .16 + .05 * n3)      # hueco con pliegues
    at = np.minimum(d - .80, 9)                                             # atrás: músculos de la espalda
    for cx, cz, a, c, t, co in ((1.70, 2.72, 1.42, .92, -.10, (.80, .12, .09)), (3.05, 1.75, .78, .95, -.35, (.72, .10, .08)), (1.72, 1.25, .82, .78, 0., (.84, .15, .11)), (.72, 2.62, .52, .70, .35, (.90, .22, .14))):
        m = np.minimum(el(cx, cz, a, c, t), at)
        pon(m + .07, col(.95, .86, .74), .02 + 0 * x)
        pon(m, carne(co), -.06 - .18 * np.sqrt(np.clip(m / min(a, c), 0, 1)))
    hueso = np.array((.97, .88, .70)) * (1 - .25 * np.clip(-n3 * 2, 0, 1))[..., None]
    por = .05 * np.abs(n3)
    cu = np.minimum(1 - np.sqrt((x / 1.32) ** 2 + ((z - 1.02) / .98) ** 2), .5)
    pon(cu, mez(hueso, np.array((.74, .30, .22)) * np.ones(3), (sua(cu, .10, .05) * sua(np.abs(n3), .0, .25) * .7)[..., None]), -.16 + 2.2 * por * sua(cu, .1, .05))
    arco = np.maximum.reduce([.26 - np.abs(np.hypot(x, z - 2.28) - .62), np.minimum(.20 - .05 * np.abs(z - 3.1) - ax, np.minimum(z - 2.7, 3.72 - z)), .17 - np.abs(z - 2.05 - .18 * (ax - .7)) - .3 * np.clip(ax - 1.75, 0, 9) - 9 * np.clip(.6 - ax, 0, 1)])
    pon(arco, hueso, -.22 + por)
    ca = .44 - np.hypot(x, z - 2.28)
    pon(ca, col(.30, .22, .20), .18 + 0 * x)
    pon(ca - .14, col(.99, .90, .62), -.04 + 0 * x)
    for cx, c in ((-.42, (.84, .10, .08)), (.52, (.25, .14, .45))):           # aorta y cava
        m = .33 - np.hypot(x - cx, z + .22)
        pon(m, col(*c), -.08 + 0 * x); pon(m - .09, col(c[0] * .35, c[1] * .3, c[2] * .35), .10 + 0 * x)
    r = 1 - d / np.maximum(np.hypot(x, z) / np.maximum(1 - d / 99, .1), 1e-6)
    return x, z, Y, C, d


def anillo(n=420):
    """Recorrido del transverso alrededor de la cintura, del costado de la columna a la línea del medio de la panza."""
    a = np.linspace(0, 2 * np.pi, n)
    r = np.linspace(.2, 7, 900)
    P = []
    for t in a:
        x, z = r * math.cos(t), r * math.sin(t)
        P.append(np.interp(0, (honda(x, z) - DT)[::-1], r[::-1]))
    P = np.array(P)
    return a, P


@lru_cache(1)
def _anillo():
    return anillo()


def motas(E, b, _):
    """Polvo de luz desenfocado detrás, para que el fondo no quede plano."""
    s = V.semillas(70, 61)
    for i in range(70):
        p = v3(13 * s["v"][i], 9 + 6 * s["r"][i], -13 + 26 * ((s["z"][i] + .006 * b) % 1))
        bola(E, f"mf{i}", p, .05 + .09 * s["r"][i], E.m("mof", lambda: X.luz("mof", (.40, .62, 1.), .9)))


def aprieta(b):
    return float(sua(b, 9.0, .8)) * (1 - .55 * float(sua(b, 11.4, .9) * (1 - sua(b, 12.8, .7))))


def corte(b):
    E = V.E
    X.fondo(E, NC, 1.4)
    x, z, Y, C, d = _corte()
    ac = aprieta(b)
    s = 1 - .050 * ac * np.exp(-((d - DT) / 1.5) ** 2) * sua(-z, -2.6, 1.6)   # al apretar, la pared se mete un poco
    r = ((np.abs(x) / SA_) ** 2.3 + (np.abs(z) / SC) ** 2.3) ** (1 / 2.3) + 1e-6
    rb = 1 + .13 * r / np.hypot(x, z)                                      # borde parejo: lo que sobra se apoya en el contorno
    cort = r < rb + .06
    s = s * np.where(r > rb, rb / r, 1)
    li = honda(x, z)
    bd = sua(-li, -.01, .12)                                                # la piel da la vuelta hacia atrás, sin borde dentado
    P = np.stack([x * s, Y * (1 - bd) + 1.6 * bd, z * s], -1).reshape(-1, 3)
    C = mez(C, np.array((.95, .52, .28)), sua(-li, -.10, .06)[..., None])
    ix = tri(680, 540)[:, ::-1]
    ix = ix[cort.reshape(-1)[ix].all(1)]
    apa = 1 - .45 * ac * (1 - np.exp(-((d - DT) / .35) ** 2))               # el resto se oscurece para mirar el cinturón
    E.malla("corc", P, ix, E.m("corc", lambda: V.tejido("corc", (1, 1, 1), (.84, .82, .82), NC, 0, relieve=.14, sss=.45, radio=.14, rug=.32, mojado=.9, color=True, escala=1.2)), P, (C * apa[..., None]).reshape(-1, 3))
    # cuerpo detrás del corte
    a, R = _anillo()
    w = np.linspace(0, 1, 50)
    bo = ((np.cos(a)[:, None] * SA_, np.sin(a)[:, None] * SC))
    e = (np.abs(np.cos(a)) ** 2.3 + np.abs(np.sin(a)) ** 2.3) ** (-1 / 2.3)
    Q = np.stack(np.broadcast_arrays((np.cos(a) * e * SA_)[:, None] * (1 - .03 * w), .02 + 7 * w, (np.sin(a) * e * SC)[:, None] * (1 - .03 * w)), -1).reshape(-1, 3)
    E.malla("atr", Q, tri(len(a), 50), E.m("atr", lambda: V.tejido("atr", (.95, .46, .20), (.84, .34, .14), NC, 0, relieve=.10, sss=.5, radio=.3, rug=.45, mojado=.2)), Q)
    motas(E, b, NC)
    # el transverso sale del corte como un cinturón ancho, con sus fibras acostadas
    sale = float(sua(b, 6.6, 2.0))
    ps, cs = [], []
    sb = 1 - .050 * ac * sua(-np.sin(a) * R, -2.6, 1.6)
    N = 24
    ten = np.maximum(np.exp(-((a - np.pi * 1.5) / .30) ** 2), np.exp(-((a - np.pi * .5) / .62) ** 2))[:, None]      # tendón plano adelante y atrás
    ola = (b * 1.6) % 1
    for i in range(N):
        yy = -.04 - 2.5 * sale * (i + .5) / N
        c = np.stack([np.cos(a) * R * sb, yy + .02 * np.sin(a * 9 + i), np.sin(a) * R * sb], 1)
        c[-1] = c[0]
        ps.append(cable(c, (.150 - .07 * ten[:, 0]) * (1 + .22 * ac) * (.35 + .65 * sale), 12)[::2])
        br = (.10 + .62 * ac + .22 * ac * np.sin(a * 6 - b * 5 + i * .7)[:, None] * .5) * (1 - .6 * ten) * sale
        cs.append(np.repeat(np.clip(br, 0, 2) * np.array(CINTO), 13, 0))
    Pc, ic = SA.junta(ps)
    E.malla("cin", Pc, ic, E.m("cin", lambda: enciende(V.tejido("cin", (.80, .11, .08), (.48, .04, .035), NC, 0, tipo="musculo", relieve=.2, sss=.4, radio=.15, rug=.3, mojado=.8, escala=.7))), Pc * .6, np.concatenate(cs))
    zc = (b - 5) / 11
    f = mez(v3(.6, 0, -.8), v3(0, -.5, .0), float(sua(b, 5, 4)))
    dd = float(tramo(b, (5, 9.5), (8.5, 15.), (16, 13.6)))
    an = mez(-.62, .46, zc)
    o = f + dd * v3(math.sin(an), -math.cos(an) * .92, mez(.34, .14, zc))
    E.camara(o, f, (0, 0, 1), 50, dd - .5, 11.)
    E.foco("clave", (-7, -11, 8.), 2600, (1., .94, .86), 2.6, (0, 0, 0), "AREA")
    E.foco("rell", (9, -9, -4.), 1000, (.55, .74, 1.), 2.6, (0, 0, 0), "AREA")
    E.foco("dentro", (0, -3.5, 0.), 160 * ac, CINTO, 1.)


# ---------- La carrera de las órdenes ----------
NR = (.014, .020, .050)
ESC = 40.
CICLOS = (16.4, 19.6, 22.8)


def mundo(p):
    """(a lo largo, de lado, hacia la panza) -> espacio: cabeza arriba, la cámara mira desde la espalda."""
    p = np.asarray(p, float) - v3(.36, 0, 0)
    return np.stack([p[..., 1], p[..., 2], -p[..., 0]], -1) * ESC


def voltea(r):
    P, ix = r
    return mundo(P), ix[:, ::-1]


NIV = [.150 + .037 * i for i in range(9)]                                  # vértebras
ZC = -.060


@lru_cache(1)
def _vertebras():
    B = []
    for u in NIV:
        g = lambda x, y, z: v3(u + x, y, ZC + z)
        B.append([(g(-.0095, 0, 0), g(.0095, 0, 0), .0205, .0205)])
        B.append([(g(0, s * .013, -.014), g(.002, s * .014, -.032), .0055, .0060) for s in (-1, 1)] + [(g(.002, s * .014, -.032), g(.006, 0, -.044), .0062, .0060) for s in (-1, 1)] + [(g(.006, 0, -.044), g(.014, 0, -.070), .0062, .0056)]
                 + [(g(0, s * .014, -.030), g(-.003, s * .042, -.034), .0060, .0042) for s in (-1, 1)] + [(g(-.015, s * .015, -.034), g(.016, s * .013, -.036), .0052, .0052) for s in (-1, 1)])
    return voltea(BM.huesos(B))


@lru_cache(1)
def _pelvis():
    L = .500
    H = lambda x, y, z: v3(L + x, y, z)
    p = [(H(-.030, 0, -.070), H(.040, 0, -.085), .030, .016)]
    for s in (-1, 1):
        p += [(H(.005, s * .016, -.068), H(-.035, s * .050, -.058), .022, .018), (H(-.035, s * .050, -.058), H(-.060, s * .095, -.018), .017, .014), (H(-.060, s * .095, -.018), H(-.040, s * .105, .028), .014, .011), (H(-.040, s * .105, .028), H(.012, s * .078, .008), .013, .019),
              (H(.012, s * .078, .008), H(.040, s * .012, .046), .013, .012), (H(.012, s * .078, .008), H(.055, s * .050, -.040), .015, .015), (H(.055, s * .050, -.040), H(.042, s * .012, .042), .010, .010)]
    B = [p]
    for s in (-1, 1):
        c = H(.018, s * .088, .004)
        B.append([(c, c + v3(0, s * .001, 0), .019, .019), (c, c + v3(.030, s * .034, 0), .011, .015), (c + v3(.030, s * .034, 0), c + v3(.22, s * .030, 0), .0145, .0125)])
    return voltea(BM.huesos(B))


def _sua(p, n=240):
    from scipy.interpolate import CubicSpline
    p = np.array(p, float)
    u = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))])
    return mundo(CubicSpline(u, p)(np.linspace(0, u[-1], n)))


@lru_cache(1)
def _vias():
    """Médula, nervio que va al cinturón y nervio que va al muslo."""
    med = lambda u: v3(u, 0, ZC - .027)
    sube = [med(u) for u in np.linspace(.02, .235, 8)]
    baja = [med(u) for u in np.linspace(.02, .385, 12)]
    r = {}
    for s in (-1, 1):
        r["c", s] = _sua(sube + [v3(.250, s * .016, ZC - .018), v3(.262, s * .050, ZC - .008), v3(.285, s * .094, -.030), v3(.305, s * .112, .012), v3(.318, s * .098, .046)])
        r["p", s] = _sua(baja + [v3(.402, s * .016, ZC - .016), v3(.420, s * .044, ZC + .010), v3(.468, s * .066, .004), v3(.520, s * .078, .040), v3(.580, s * .092, .046), v3(.650, s * .102, .044)])
    return r


def carrera(b):
    E = V.E
    X.fondo(E, NR, 1.5)
    t0 = max([t for t in CICLOS if t <= b] or [CICLOS[0]])
    f = b - t0 if b >= CICLOS[0] else -1.
    fc, fp = float(np.clip(f / 1.0, 0, 1)), float(np.clip((f - .55) / 1.35, 0, 1))
    fin = float(1 - sua(f, 2.75, .4))
    oc, op = float(sua(f, .92, .35)) * fin, float(sua(f, 1.80, .35)) * fin
    hu = E.m("hue", lambda: A15.vidrio(V.tejido("hue", (.94, .88, .76), (.74, .64, .52), NR, 0, relieve=.14, sss=.4, radio=.5, rug=.40, mojado=.5, escala=.6), .42))
    hp = E.m("huep", lambda: V.tejido("huep", (.90, .82, .68), (.70, .58, .44), NR, 0, relieve=.14, sss=.4, radio=.5, rug=.42, mojado=.4, escala=.6))
    P, ix = _vertebras(); E.malla("ver", P, ix, hu, P * .3)
    P, ix = _pelvis(); E.malla("pel", P, ix, hp, P * .3)
    md = E.m("dis", lambda: V.tejido("dis", (.44, .66, .90), (.26, .44, .74), NR, 0, relieve=.1, sss=.6, radio=.4, mojado=.8, rug=.25))
    for i in range(8):
        M = np.eye(4); M[:3, :3] = np.diag((.0190, .0190, .0068)) * ESC; M[:3, 3] = mundo(v3((NIV[i] + NIV[i + 1]) / 2, 0, ZC))
        E.copia(f"di{i}", ("bola", V._mbola), M, (1, 1, 1), md)
    motas(E, b, NR)
    # médula y raíces
    mn = E.m("nerv", lambda: V.tejido("nerv", (.98, .86, .52), (.84, .64, .30), NR, 0, relieve=.10, sss=.5, radio=.2, rug=.3, mojado=.9, brillo=.10))
    u = np.linspace(.02, .47, 120)
    E.malla("med", *cable(mundo(np.stack([u, 0 * u, 0 * u + ZC - .027], 1)), np.interp(u, [.02, .36, .47], [.27, .25, .07]), 20)[::2], mn)
    ps = []
    for i, n in enumerate(NIV):
        for s in (-1, 1):
            ps.append(cable(_sua([v3(n + .004, 0, ZC - .027), v3(n + .016, s * .014, ZC - .019), v3(n + .024, s * .034, ZC - .010), v3(n + .040, s * .060, ZC + .004)], 50), np.linspace(.085, .03, 50), 10)[::2])
    E.malla("rai", *SA.junta(ps), mn)
    vi = _vias()
    for (k, s), c in vi.items():
        j = 130 if k == "c" else 165
        E.malla(f"v{k}{s}", *cable(c[j:], np.linspace(.13, .07, 240 - j), 14)[::2], mn)
    # el cinturón: fibras acostadas que salen de la espalda y abrazan la panza
    a = np.linspace(-1, 1, 150)                                            # de un lado de la columna, por adelante, al otro
    th = a * 2.98
    ps, cs, us = [], [], []
    ap = 1 - .05 * oc
    for i in range(22):
        uu = .215 + .0098 * i
        anch = .116 + .008 * math.cos(i / 21 * np.pi * 2)
        c = np.stack([uu + .004 * np.sin(th * 5 + i), anch * np.sin(th) * ap, .004 + .082 * np.cos(th) * ap], 1)
        g = mundo(c)
        q, _, t3 = cable(g, .205 * (1 + .22 * oc) * (1 - .72 * np.exp(-((1 - np.abs(a)) / .13) ** 2)), 12)
        ps.append((q.reshape(-1, 3), t3))
        ll = np.exp(-((np.abs(a) - 1 + 1.3 * float(sua(f, .9, .7))) / .22) ** 2) * (f > .9) * (f < 1.8)
        cs.append(np.repeat((.04 + .60 * oc * (1 + .15 * np.sin(b * 6 + i)) + .5 * ll)[:, None] * np.array(CINTO), 13, 0))
        us.append(q.reshape(-1, 3) * .4)
    Pc, ic = SA.junta(ps)
    mm = lambda: enciende(V.tejido("mus4", (.76, .095, .07), (.44, .035, .03), NR, 0, tipo="musculo", relieve=.22, sss=.4, radio=.3, rug=.34, mojado=.7, escala=.8))
    E.malla("cin", Pc, ic, E.m("mus4", mm), np.concatenate(us), np.concatenate(cs))
    for s in (-1, 1):                                                      # muslo
        for j, (y0, z0, r, zz) in enumerate(((.104, .030, .0270, .030), (.128, .004, .0240, .010), (.080, .012, .0230, .020))):
            h, i2, uh = BM.huso(v3(.525, s * (y0 - .008), z0), v3(.76, s * (y0 + .002), zz), r * (1 + .15 * op), v3(0, s * .010, .010), corre=.5, n=110, m=50)
            P = mundo(h.reshape(-1, 3))
            E.malla(f"mu{s}{j}", P, i2[:, ::-1], E.m("mus4", mm), uh * (1, 1, 3), np.tile((.03 + .62 * op) * np.array(PIERNA), (len(P), 1)))
    # las dos órdenes
    for k, fr, co, on in (("c", fc, CINTO, oc), ("p", fp, PIERNA, op)):
        for s in (-1, 1):
            c = vi[k, s]
            i = int(fr * 239)
            if 2 < i:
                i0 = max(0, i - 46)
                w = np.linspace(0, 1, max(3, i - i0))
                E.malla(f"es{k}{s}", *cable(c[i0:i0 + len(w)], (.05 + .19 * w) * max(.001, 1 - on), 10)[::2], E.m("es" + k, lambda: X.luz("es" + k, co, 4.5)))
            viva = 0 < fr < 1
            bola(E, f"or{k}{s}", c[i], .34 * viva + 1e-4, E.m("or" + k, lambda: X.luz("or" + k, tuple(mez(np.array(co), np.ones(3), .4)), 8.)))
            bola(E, f"oh{k}{s}", c[i], 1.5 * viva + 1e-4, E.m("oh" + k, lambda: X.halo("oh" + k, co, 1.5)))
    z = (b - 16) / 10
    an = mez(-.72, .50, z)
    fo = v3(0, .4, mez(.9, -2.6, float(sua(b, 16, 5))))
    d = mez(20., 29., float(sua(b, 16, 5)))
    o = fo + d * v3(math.sin(an), -math.cos(an), mez(.26, .12, z))
    E.camara(o, fo, (0, 0, 1), 47, d - 2, 11.)
    E.foco("clave", (-9, -12, 10.), 2700, (1., .94, .88), 2.6, (0, 0, 0), "AREA")
    E.foco("rell", (11, -9, -4.), 1000, (.50, .66, 1.), 2.6, (0, 0, 0), "AREA")
    E.foco("contra", (2, 13, 7.), 2400, (.70, .55, 1.), 2.4, (0, 0, 0), "AREA")


# ---------- Cuerpo de cristal ----------
def faja(E, q, b):
    T = A1.Tronco(q)
    on = prende(b)
    th = np.linspace(-2.75, 2.75, 90)
    ps, cs = [], []
    for i in range(20):
        u = .235 + .0105 * i
        c = T(np.stack([u + 0 * th, (.100 - .003 * on) * np.sin(th), -.002 + (.074 - .004 * on) * np.cos(th)], 1))
        ps.append(cable(c, .0056 * (1 + .15 * on) * (1 - .5 * np.exp(-((2.75 - np.abs(th)) / .3) ** 2)), 10)[::2])
        cs.append(np.repeat((.03 + .62 * on * (1 + .2 * np.sin(th * 4 - b * 5 + i * .5)))[:, None] * np.array(CINTO), 11, 0))
    P, ix = SA.junta(ps)
    E.malla("faja", P, ix, E.m("fajam", lambda: enciende(V.tejido("fajam", (.74, .085, .06), (.42, .03, .025), dens=0, tipo="musculo", relieve=.2, sss=.35, radio=.03, mojado=.5, escala=8.))), P * 3, np.concatenate(cs))
    return T


def cam_bio(b):
    z = (b - 26) / 20
    f = v3(.66, -.02, 1.06)
    return f + v3(.62 - .90 * z, -2.78, .34 - .14 * z), f, (0, 0, 1), 44


def biomec(b):
    E = V.E
    q = pose(b)
    g = q["g"]
    SA.sala(A2.Todo(E, A2.GAFA + ("cue_tela", "brazo_i"), ("unas", "aros")), 0, q, .25 if olvida(b) > .5 else .85, 0.)
    X.luces(E, .62)
    E.mat["cielo"].node_tree.nodes["Principled BSDF"].inputs["Emission Strength"].default_value = .42
    E.foco("detalle", (.5, -2.0, 1.5), 24, (1., .95, .90), .6, (.7, 0, 1.1), "AREA")
    A1.organos(b, q, 0, False, A17.esqueleto(q))
    for n in "ab":
        A5.tapa(E, "tapa" + n, q[n])
    T = faja(E, q, b)
    if g > .02:
        bola(E, "zon", T(v3(.385, -.02, -.055)), .10 * g, E.m("zonr", lambda: X.halo("zonr", (1., .05, .02), 1.5)))
    o, f, up, fov = cam_bio(b)
    E.camara(o, f, up, fov, np.linalg.norm(f - o), 80)


def puntos(b):
    if not 26 <= b < 46:
        return {}
    q = pose(b)
    pr = X.proyecta(*cam_bio(b))
    T = A1.Tronco(q)
    return dict(g=round(q["g"], 3), k=round(q["k"], 3), on=round(prende(b), 3), esp=[pr(T(v3(u, 0, -.098))) for u in np.linspace(.03, T.L - .02, 9)], lum=pr(T(v3(.385, 0, -.10))), cin=pr(T(v3(.34, -.09, .03))), rod=pr(q["a"]["r"] + v3(0, 0, -.01)))


def tomar(b):
    if b < 5: cuarto(b)
    elif b < 16: corte(b)
    elif b < 26: carrera(b)
    elif b < 46: biomec(b)
    else: cuarto(b)
    V.E.cierra()


if __name__ == "__main__":
    X.principal(globals())
