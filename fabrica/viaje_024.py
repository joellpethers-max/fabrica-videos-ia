#!/usr/bin/env python3
"""024 Sostener la pierna a mitad de camino: por qué tiembla. Muslo -> fibras del músculo por equipos -> neuronas motoras en la médula -> filamentos -> pierna de cristal.

Simplificado a propósito: los equipos (unidades motoras) se pintan de colores para distinguirlos y son muchos más; el temblor se agranda para que se vea.
"""
import math
from functools import lru_cache

import numpy as np

import cine3d as X
import viaje_022 as A2
import viaje_023 as A3
from cine3d import BM, F, SA, V, bola, cable, esfera, mez, onda, ruido, sua, tramo, tri, uni, v3  # noqa: F401

NOMBRE, BPM, PULSOS = "viaje_024", 108, 72
SA.COLOR.update(tela=(.02, .16, .17), media=(.92, .60, .10), ribete=(1., .72, .20), muro=(.50, .36, .30), cuero=(.05, .06, .09), cielo=(1., .86, .70))
EQ = np.array(((.10, .55, 1.), (1., .50, .06), (.20, .95, .38), (.95, .22, .75)))      # un color por equipo


# ---------- Ejercicio ----------
def largo(b):
    """0 rodilla doblada, 1 pierna casi estirada, más de 1 trabada."""
    if b < 44:
        return .40
    if b < 56:
        return float(tramo(b, (44, .40), (45.6, 1.17), (49.4, 1.17), (51.2, .58), (56, .58)))
    if b < 58:
        return .58
    return float(tramo(b, (58, .58), (59.6, .97), (61.6, .10), (63.4, .97), (65.6, .10), (67.4, .97), (69.4, .40), (72, .40)))


def tiembla(b):
    """Cuánto tiembla: crece mientras sostiene, desaparece si traba la rodilla o si descansa."""
    if b < 44:
        return .55 + .45 * float(sua(b, 0, 3))
    if b < 58:
        return float(tramo(b, (44, 1.), (45.4, .0), (49.6, 0.), (51.4, .55), (56, .35), (58, .1)))
    return float(sua(b, 69.6, 2.2)) * .55


def vibra(b, k=0):
    """Ida y vuelta de 8 a 11 veces por segundo, irregular como el temblor real."""
    t = b * 60 / BPM
    return .62 * math.sin(2 * math.pi * 8.3 * t + k) + .38 * math.sin(2 * math.pi * 10.9 * t + 2.1 * k + .7) * (.6 + .4 * math.sin(3.1 * t + k))


A3.estira, A3.falla = largo, lambda b: 0.


def pose(b):
    q = A3.pose(b)
    t, z = tiembla(b), q["a"]
    z["r"] = z["r"] + t * v3(.0015 * vibra(b, 2), .0052 * vibra(b), .0040 * vibra(b, 1))
    e = uni(z["t"] - z["r"]); z["e"], z["nn"] = e, uni((e[2], 0, -e[0]))
    q["b"]["ded"] = q["b"]["ded"] + t * v3(0, .002 * vibra(b, 3), .002 * vibra(b, 4))
    q["ang"] = math.degrees(math.acos(uni(z["h"] - z["r"]) @ uni(z["t"] - z["r"])))
    return q


def cuarto(b):
    E = V.E
    q = pose(b)
    fin = b > 40
    SA.sala(E, 0, q, .85 if fin else .30, .08 * math.sin(b * math.pi / 9), .55 * (1 - float(fin)))
    X.luces(E)
    a = q["a"]
    g = a["h"] * .45 + a["r"] * .55 + v3(0, 0, .03)
    o0, f0 = v3(2.50, -2.95, 1.90), v3(.44, 0, .84)
    if not fin:
        z = .45 * float(sua(b, 0, 2.2)) + .55 * float(sua(b, 2.6, 2.4)) ** 1.5
        o, f = mez(o0, g + v3(.05, -.20, .09), z), mez(f0, g, min(1, z * 1.5))
    else:
        z = float(sua(b, 56, 15.6)); an = -.22 * (1 - z)
        w = o0 - f0
        o, f = f0 + v3(w[0] * math.cos(an) - w[1] * math.sin(an), w[0] * math.sin(an) + w[1] * math.cos(an), w[2] + .25 * math.sin(math.pi * z)), f0
    L = np.linalg.norm(f - o)
    E.camara(o, f, (0, 0, 1), 44, L, 60 if L > 1 else 130)


def enciende(m, fuerza=1.):
    """El color de cada punto se vuelve luz propia, sin teñir el tejido."""
    t = m.node_tree
    a = t.nodes.new("ShaderNodeAttribute"); a.attribute_name = "c"
    b = t.nodes["Principled BSDF"].inputs
    t.links.new(a.outputs["Color"], b["Emission Color"]); b["Emission Strength"].default_value = fuerza
    return m


# ---------- Adentro del músculo ----------
NM, DM = (.060, .008, .010), .050


def disparo(b, u, n0):
    """Fuerza de un equipo. Antes de n0 se turnan de a uno; después entran todos, desparejos."""
    k = float(sua(b, n0, 2.))
    f = lambda t, p, fa: math.exp(-(((t + fa) % p) / p) * 3.4) * min(1, ((t + fa) % p) / (.10 * p))
    solo = f(b, 2.4, .6 * u) * 1.15 if ((b + .6 * u) % 2.4) < .9 else f(b, 2.4, .6 * u) * .5
    todos = f(b, (.62, .71, .55, .79)[u], .17 * u)
    return (1 - k) * solo + k * todos, k


@lru_cache(1)
def _haz():
    """Lugares de las fibras (de costado, hacia arriba, radio, equipo): cerca una de otra y con un pasillo para la cámara."""
    rg = np.random.default_rng(24)
    r = []
    for i in range(-7, 8):
        for j in range(-6, 7):
            x, z = 1.62 * (i + .5 * (j % 2)) + rg.uniform(-.14, .14), 1.42 * j + rg.uniform(-.14, .14)
            if math.hypot(x, z) > 1.75 and math.hypot(x, z) < 6.6:
                r.append((x, z, rg.uniform(.60, .69), int(rg.integers(4))))
    return r


def lejos(x, z, y):
    """Las fibras no son caños rectos: serpentean apenas, todas parecido."""
    return x + .16 * np.sin(y * .21 + z * .25), z + .16 * np.cos(y * .17 + x * .25)


def fibras(b):
    E = V.E
    X.fondo(E, NM, 1.)
    s = float(tramo(b, (5, 0.), (8.5, 7.), (17, 21.)))
    y = np.linspace(s - 3, s + 27, 360)
    d = [disparo(b, u, 11.) for u in range(4)]
    k = d[0][1]
    sac = k * v3(.05 * vibra(b), 0, .06 * vibra(b, 1))
    m = E.m("fib", lambda: enciende(V.tejido("fib", (.52, .055, .045), (.26, .015, .02), NM, DM, tipo="musculo", relieve=.35, sss=.35, radio=.2, rug=.36, mojado=.7, escala=.55), .9))
    ps, us, cs = [], [], []
    for i, (x, z, r, u) in enumerate(_haz()):
        f, _ = d[u]
        cx, cz = lejos(x, z, y)
        c = np.stack([cx, y, cz], 1) + sac * (.6 + .4 * math.sin(i))
        q, N, ix = cable(c, r * (1 + .055 * f) * (1 + .012 * np.sin(y * 1.7 + i)), 30)
        a = np.linspace(0, 6.283, 31)
        ps.append((q.reshape(-1, 3), ix))
        us.append(np.stack(np.broadcast_arrays(np.cos(a)[None] * .9 + i, np.sin(a)[None] * .9, y[:, None] * .55), -1).reshape(-1, 3))
        ola = np.exp(-((y - (s + 26 - 30 * (((b * (1.0 if k < .5 else 1.45)) + .25 * u + .07 * i) % 1))) / 2.6) ** 2)      # la orden corre a lo largo de la fibra
        g = (.35 * f + 1.5 * f * ola)[:, None]
        cs.append(np.repeat((.012 + .75 * g) * EQ[u], 31, 0))
    P, ix = SA.junta(ps)
    E.malla("fibras", P, ix, m, np.concatenate(us), np.concatenate(cs))
    # nervio: un cable por equipo que se reparte entre varias fibras del mismo color
    mn = E.m("nerm", lambda: V.tejido("nerm", (.96, .84, .50), (.80, .58, .26), NM, DM, relieve=.12, sss=.5, radio=.1, rug=.3, mojado=.8, color=True, brillo=.10))
    pn, cn = [], []
    bb = np.linspace(5, 17, 200)
    ss = np.array([float(tramo(x, (5, 0.), (8.5, 7.), (17, 21.))) for x in bb])
    for u in range(4):
        y0 = 9.5 + 3.2 * u
        cer = sorted([h for h in _haz() if h[3] == u and math.hypot(h[0], h[1]) < 4.2], key=lambda h: math.hypot(h[0], h[1]))[:5]
        an = .8 + 1.57 * u
        t0 = v3(.80 * math.cos(an), y0 + 9, .80 * math.sin(an))
        for x, z, r, _ in cer:
            w = np.linspace(0, 1, 50)[:, None]
            xx, zz = lejos(x, z, y0)
            fin = v3(xx, y0, zz); fin = fin - r * .96 * uni(v3(xx, 0, zz))
            p1, p2 = t0 + v3(0, -4.5, 0), fin * v3(.75, 1, .75) + v3(0, 1.6, 0)
            c = (1 - w) ** 3 * t0 + 3 * (1 - w) ** 2 * w * p1 + 3 * (1 - w) * w ** 2 * p2 + w ** 3 * fin + sac * .6
            r_ = np.interp(w[:, 0], [0, .5, .92, 1], [.060, .050, .034, .075])
            ox, oz = -.62 + .15 * np.sin(bb * .5), .55 + .10 * np.cos(bb * .4)                      # por dónde pasa la cámara a esa altura
            dx, dz = c[:, 0] - np.interp(c[:, 1], ss, ox), c[:, 2] - np.interp(c[:, 1], ss, oz)
            h = np.hypot(dx, dz)
            e = (np.sqrt(h ** 2 + .62 ** 2) - h) / np.maximum(h, .02) * np.clip((22.5 - c[:, 1]) / 1.5, 0, 1)
            c = c + np.stack([dx * e, dx * 0, dz * e], 1)                                          # ningún nervio atraviesa la lente
            q, _, ix = cable(c, r_, 12)
            pn.append((q.reshape(-1, 3), ix))
            ch = np.exp(-((w[:, 0] - ((b * 1.2 + .25 * u) % 1) * 1.2) / .07) ** 2) * min(1., d[u][0] * 1.6 + .25)
            cn.append(np.repeat(1 + ch[:, None] * EQ[u] * 9, 13, 0))
    P, ix = SA.junta(pn)
    E.malla("nervitos", P, ix, mn, P, np.concatenate(cn))
    # capilares con glóbulos entre las fibras
    mv = E.m("capi", lambda: V.membrana("capi", (.80, .20, .16), NM, DM, .5, .55))
    q = V.semillas(60, 5)
    for j in range(5):
        an = .5 + 1.2566 * j
        cx, cz = (1.45 + .12 * np.sin(y * .8 + j)) * math.cos(an), (1.45 + .12 * np.cos(y * .7 + j)) * math.sin(an)
        c = np.stack([cx, y, cz], 1) + sac * .5
        E.malla(f"capi{j}", *cable(c, .105, 16)[::2], mv)
        for i in range(12):
            z = (q["z"][12 * j + i] * 29 + 1.6 * b) % 29
            n = int(z / 30 * 359)
            M = np.eye(4); M[:3, :3] = F.giros(q["e"][12 * j + i:12 * j + i + 1], np.array([q["f"][i] + b]))[0] * .078; M[:3, 3] = c[n]
            E.copia(f"gb{j}_{i}", ("globulo", V._mglob), M, V.VIVA * 1.3, E.m("gm", lambda: V.mat_globulo("gm", NM, DM)))
    o = v3(-.62 + .15 * math.sin(b * .5), s, .55 + .10 * math.cos(b * .4)) + sac * .8
    f = v3(1.05 + .30 * math.sin(b * .35), s + 4.2, -.55 + .20 * math.sin(b * .5))
    E.camara(o, f, (.30 * math.sin(b * .22), 0, 1), 76, 5., 14.)
    V.linterna(o, f, (1, 0, 0), 130, (1., .93, .86), .5, .2)
    E.foco("fondo", (0, s + 20, .5), 650, (1., .42, .26), 1.)
    j = int(np.argmax([q_[0] for q_ in d]))
    E.foco("eq", (0, s + 7, 0), 200 * d[j][0], tuple(EQ[j]), .5)


# ---------- Médula: las neuronas que mandan a cada equipo ----------
@lru_cache(8)
def motora(sem):
    """Neurona motora: cuerpo grande con muchas ramas alrededor y un cable que sale hacia el músculo."""
    rg = np.random.default_rng(sem + 100)
    ps = []

    def rama(p, d, L, r, n):
        c = [p]
        for i in range(14):
            d = uni(d + rg.standard_normal(3) * .15)
            c.append(c[-1] + d * L / 14)
        c = np.array(c)
        ps.append(cable(c, r * np.linspace(1, .55 if n else .10, 15), 8 if r < .05 else 14)[::2])
        if n:
            for _ in range(2):
                rama(c[-1], uni(d + rg.standard_normal(3) * .60), L * rg.uniform(.65, .85), r * .58, n - 1)
    p, _, i = esfera(46, 60)
    x = p.reshape(-1, 3).astype(float)
    ej = [uni(rg.standard_normal(3)) for _ in range(7)]
    bulto = sum(np.exp(-((1 - x @ e) / .16) ** 1.0) for e in ej)
    ps.append((x * (.62 * (1 + .42 * np.clip(bulto, 0, 1.2) + .04 * ruido(x * .5)))[:, None], i[:, ::-1]))
    for e in ej:
        rama(e * .62, e, 1.75, .17, 3)
    w = np.linspace(0, 1, 120)
    c = np.stack([.14 * np.sin(w * 9), .14 * np.cos(w * 7) - .14 + 1.2 * w ** 2, -.5 - 12 * w], 1)
    ps.append(cable(c, np.interp(w, [0, .03, .08, 1], [.20, .11, .085, .08]), 14)[::2])
    return SA.junta(ps)


def medula(b):
    E = V.E
    X.fondo(E, (.012, .012, .050), 1.6)
    m = E.m("neu", lambda: A2.mat_neurona("neu"))
    rg = np.random.default_rng(8)
    L = [(v3(-2.7, 0, .7), 0), (v3(2.3, 1.2, -1.1), 1), (v3(-.3, 4.6, 2.6), 2), (v3(-2.9, 5.6, -2.4), 3)]
    while len(L) < 30:
        c = v3(rg.uniform(-13, 13), rg.uniform(3, 21), rg.uniform(-6, 6))
        if all(np.linalg.norm(c - a) > 3.1 for a, _ in L):
            L.append((c, int(rg.integers(4))))
    n0 = 21.5
    for i, (c, u) in enumerate(L):
        f, k = disparo(b + (.0 if i < 4 else .13 * (i % 3)), u, n0)
        g = rg.uniform(0, 6.28) if i > 3 else .9 * i
        M = np.eye(4); M[:3, :3] = np.array(((math.cos(g), -math.sin(g), 0), (math.sin(g), math.cos(g), 0), (0, 0, 1))) * (1 if i < 4 else .9); M[:3, 3] = c
        E.copia(f"mo{i}", (f"motora{i % 5}", lambda i=i: motora(i % 5)), M, EQ[u] * (.22 + 2.6 * f), m)
        if i < 9 and f > .05:
            bola(E, f"mh{i}", c, 1.0 + 1.3 * f, E.m(f"hal{u}", lambda: X.halo(f"hal{u}", tuple(EQ[u]), 1.1)))
        if i < 12:                                                       # la orden baja por el cable
            for h in range(2):
                w = (b * .8 + .5 * h + .21 * i) % 1
                p = v3(.14 * math.sin(w * 9), .14 * math.cos(w * 7) - .14 + 1.2 * w ** 2, -.5 - 12 * w)
                p = M[:3, :3] @ p + c
                bola(E, f"mc{i}_{h}", p, .15 * min(1, w * 8), E.m(f"luz{u}", lambda: X.luz(f"luz{u}", tuple(EQ[u]), 6.)))
    q = V.semillas(70, 41)
    ra = E.m("rayo", lambda: X.luz("rayo", (.75, .85, 1.), 4.))
    for i in range(70):                                                   # órdenes que llegan desde el cerebro
        c, _ = L[i % 12]
        f = (q["z"][i] + .55 * b) % 1
        a = q["a"][i]
        p = c + (.6 + (1 - f) * 2.6) * uni((math.cos(a), math.sin(a), .8 * q["v"][i] + .4))
        bola(E, f"ll{i}", p, .040 * math.sin(math.pi * f) * (.4 + .6 * float(sua(b, n0, 2) + (i % 3 == 0))), ra)
    z = (b - 17) / 10
    an = -.50 + .85 * z
    f = v3(-.2, 1.6, .2 - .3 * z)
    k = float(sua(b, n0, 2.))
    o = f + v3(9.6 * math.sin(an), -9.4 * math.cos(an), 1.2 - 1.4 * z) * (1 - .20 * z) + .06 * k * v3(vibra(b), 0, vibra(b, 1))
    E.camara(o, f, (.12 * math.sin(b * .4), 0, 1), 58, np.linalg.norm(L[0][0] - o), 14.)
    E.foco("cam", o + v3(1.5, 0, 2.), 420, (.80, .76, 1.), .6)
    E.foco("contra", f + v3(-4, 6, 3.), 1000, (.85, .30, .95), 1.2)
    E.foco("contra2", f + v3(5, 5, -2.5), 800, (.15, .50, 1.), 1.2)


# ---------- Pierna de cristal ----------
class Equipos:
    """Pinta el cuádriceps por equipos: cada uno se enciende cuando le toca."""
    def __init__(self, E, b, act):
        self.E, self.b, self.a = E, b, act

    def __getattr__(self, k):
        return getattr(self.E, k)

    def malla(self, k, P, ix, m, U=None, C=None):
        if k.startswith("cua"):
            U = np.asarray(U).reshape(-1, 3)
            an = np.arctan2(U[:, 1], U[:, 0]) + int(k[3])
            w = (an / (2 * np.pi) * 18) % 1
            u = (np.floor(an / (2 * np.pi) * 18).astype(int) * 7 + int(k[3])) % 4
            f = np.array([disparo(self.b, j, -9)[0] for j in range(4)])[u] * self.a * np.clip(1.3 - np.abs(w - .5) * 1.6, .25, 1)
            m = self.E.m("cuadE", lambda: enciende(V.tejido("cuadE", (.74, .085, .06), (.42, .03, .025), dens=0, tipo="musculo", relieve=.22, sss=.35, radio=.03, mojado=.5), 1.))
            C = (f * 1.5 * np.clip(np.sin(w * np.pi) * 1.6, 0, 1))[:, None] * EQ[u]
        return self.E.malla(k, P, ix, m, U, C)


def cam_bio(b):
    if b < 44:
        z = (b - 34) / 10
        f = v3(.80, -.06, 1.13)
        return f + v3(-.12 + .34 * z, -1.22 + .10 * z, .26), f, (.05, 0, 1), 42
    z = (b - 44) / 12
    f = v3(.80 - .10 * float(sua(b, 44, 1.6) * (1 - sua(b, 49.4, 1.8))), -.06, 1.09)
    return f + v3(.22 - .22 * z, -1.42 + .10 * z, .24), f, (.0, 0, 1), 42


def biomec(b):
    E = V.E
    q = pose(b)
    t = 1 - float(sua(b, 44.6, 1.) * (1 - sua(b, 49.6, 1.2)))
    c = X.Cristal(E, ("cue_piel_a", "cue_media_a"), ("aros_a",))
    SA.sala(c, 0, q, .15 if 45 < b < 50 else .8, 0., .5 * float(sua(b, 51, 1.) * (1 - sua(b, 53.5, 1.))))
    X.luces(E)
    BM.pierna(E, q)
    A3.cuadriceps(Equipos(E, b, .30 + .70 * tiembla(b) if t > .3 else .10), q, .55 * t)
    z = q["a"]
    r = z["r"]
    if t < .9:                                                            # rodilla trabada: la carga queda en la articulación
        bola(E, "zon", r + z["nn"] * .004, .046 * (1 - t) + .001, E.m("zonr", lambda: X.halo("zonr", (1., .06, .03), 1.6)))
    E.foco("detalle", r + v3(-.05, -1.1, .55), 10, (1., .95, .88), .4, r, "AREA")
    o, f, up, fov = cam_bio(b)
    E.camara(o, f, up, fov, np.linalg.norm(r - o), 80)


def puntos(b):
    if not 34 <= b < 56:
        return {}
    q = pose(b)
    pr = X.proyecta(*cam_bio(b))
    z = q["a"]
    f = uni(z["r"] - z["h"]); ar = uni((-f[2], 0, f[0]))
    return dict(ang=round(q["ang"], 1), cad=pr(z["h"]), rod=pr(z["r"]), tob=pr(z["t"]), cua=pr(z["h"] + f * .27 + ar * .064), rot=pr(z["r"] - z["nn"] * .046), gem=pr(z["r"] + z["e"] * .12 + z["nn"] * .040))


def tomar(b):
    if b < 5: cuarto(b)
    elif b < 17: fibras(b)
    elif b < 27: medula(b)
    elif b < 34: A2.filamentos(50 + (b - 27) * 8 / 7)
    elif b < 56: biomec(b)
    else: cuarto(b)
    V.E.cierra()


if __name__ == "__main__":
    X.principal(globals())
