#!/usr/bin/env python3
"""029 Enrollarse de pie (roll down): por qué te mareás si subís rápido. Pipo sube -> cuerpo de cristal con la sangre -> sensor de presión de la arteria -> arteriola que aprieta -> cuerpo de cristal, rápido contra despacio.

Simplificado a propósito: se dibujan pocos vasos, la presión es una barra de ejemplo y los segundos van más rápido. No reemplaza una consulta: si pasa seguido o hay desmayo, hay que consultar.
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
from cine3d import BM, F, SA, V, bola, cable, esfera, mez, onda, ruido, sua, tramo, tri, uni, v3  # noqa: F401

NOMBRE, BPM, PULSOS = "viaje_029", 96, 64
CAPAS = 20                                                                 # varios vidrios uno detrás del otro
SA.COLOR.update(tela=(.30, .035, .055), media=(.92, .80, .60), ribete=(1., .82, .55), muro=(.24, .40, .42), cuero=(.10, .06, .05), cielo=(1., .88, .74))
AMA = (1., .66, .12)
LEJOS = 1.12                                                               # el reformer queda detrás, contra la ventana


# ---------- Ejercicio ----------
def sube(b):
    """0 colgado hacia adelante, 1 parado derecho."""
    if b < 5:
        return float(tramo(b, (0, 0.), (.9, 0.), (1.75, 1.), (5, 1.)))
    if b < 13:
        return float(tramo(b, (5, 0.), (6.4, 0.), (7.3, 1.), (13, 1.)))
    if b < 54:
        return float(tramo(b, (31, 0.), (32, 0.), (32.9, 1.), (37.6, 1.), (39.6, 0.), (40.4, 0.), (49, 1.), (54, 1.)))
    return float(tramo(b, (54, 0.), (60, 1.), (60.8, 1.), (63.4, 0.), (64, 0.)))


def presion(b):
    """Presión que le llega al cerebro: 1 es lo normal. Cae y vuelve en segundos."""
    if b < 5:
        return float(tramo(b, (0, 1.), (1.4, 1.), (3., .42), (5, .40)))
    if b < 13:
        return float(tramo(b, (5, 1.), (7., 1.), (9.6, .36), (13, .36)))
    if b < 31:
        return float(tramo(b, (13, 1.), (15.8, 1.), (17.8, .38), (24, .38), (29.5, .95), (31, 1.)))
    return float(tramo(b, (31, 1.), (32.6, 1.), (34.6, .38), (36.2, .42), (39.4, 1.), (41, 1.), (46, .90), (50, .97), (64, 1.)))


def aprieta(b):
    """Cuánto aprieta las piernas."""
    return float(sua(b, 40.4, 1.) * (1 - sua(b, 51, 2.)))


def pose(b):
    g = sube(b)
    ma = 1 - presion(b)                                                    # se tambalea cuando le falta presión
    s = lambda a, d=.62: float(sua(g, a, d))
    k1, k2, k3, k4 = s(0), s(.12), s(.24), s(.36)
    ba = ma * v3(.030 * math.sin(b * 1.9), 0, 0)
    cad = v3(-.085 * (1 - k1), 0, .912 - .008 * (1 - k1)) + .35 * ba
    di = lambda a: v3(-math.cos(math.radians(a)), 0, math.sin(math.radians(a)))
    a1, a2, a3, a4 = mez(127, 92, k1), mez(166, 91, k2), mez(196, 88, k3), mez(216, 80, k4)
    q = dict(cad=cad, carro=.40, ma=ma, g=g, k=g)
    q["lum"] = cad + .125 * di(a1) + v3(.012, 0, 0)
    q["med"] = q["lum"] + .182 * di(a2)
    q["hom"] = q["med"] + .200 * di(a3) + ba
    t = math.radians(a3 - 0)
    q["gira"] = np.array(((math.cos(t), 0, math.sin(t)), (0, 1, 0), (-math.sin(t), 0, math.cos(t))))
    q["alza"] = math.radians(a4 + 7 * ma * math.sin(b * 1.5) * g)
    for n, y in (("a", -1), ("b", 1)):
        h = cad + v3(.0, y * .080, .0)
        to = v3(.0, y * .092, .080)
        q[n] = X.pie(dict(h=h, r=SA.rodilla(h, to), t=to, k=.45), 0)
    q["bz"] = {}
    for w in (-1, 1):
        ho = q["hom"] + q["gira"] @ v3(.012, w * .162, .006)
        co = ho + .247 * uni(mez(v3(.10, w * .16, -.98), v3(-.05, w * .22, -.97), g) + ma * v3(.20, w * .25, 0) * g)
        q["bz"][w] = X.brazo_libre(ho, co, mez(v3(.02, 0, -1), v3(.20, -w * .04, -.97), g), w)
    return q


class Sala:
    """Corre el reformer hacia la ventana y vuelve de cristal lo que se pida."""
    def __init__(self, E, vidrio=(), fuera=(), rosa=()):
        self.E, self.v, self.f, self.r = E, vidrio, fuera, rosa

    def __getattr__(self, k):
        return getattr(self.E, k)

    def malla(self, k, P, ix, m, U=None, C=None):
        if k in self.f:
            return None
        if k in ("marco", "metal", "barra", "tapiz", "carro", "homb", "resor"):
            P = np.asarray(P, float).reshape(-1, 3) + v3(0, LEJOS, 0)
        if k in self.r:
            return self.E.malla("vid_" + k, P, ix, self.E.m("vrosa", lambda: X.cristal("vrosa", (1., .22, .42), .50)))
        if k in self.v:
            return self.E.malla("vid_" + k, P, ix, self.E.m("vidrio", lambda: X.cristal("vidrio")))
        return self.E.malla(k, P, ix, m, U, C)


def cuarto(b):
    E = V.E
    q = pose(b)
    fin = b > 40
    p = presion(b)
    SA.sala(Sala(E), 2.7 if (not fin and 3.0 < b < 3.5) else 0, q, .9 if fin else mez(.0, .6, max(0, (p - .5) * 2)), .10 * math.sin(b * math.pi / 8) * (1 if fin else 1 + 1.5 * q["ma"]), .5 * (1 - p) if not fin else 0.)
    X.luces(E)
    E.foco("cara", (2.0, -2.2, 1.8), 34, (1., .92, .84), .8, (.1, 0, 1.2), "AREA")
    o0, f0 = v3(1.75, -3.55, 1.45), v3(.10, 0, .98)
    if not fin:
        ma = q["ma"]
        z = .30 * float(sua(b, .9, 1.4)) + .70 * float(sua(b, 3.0, 2.)) ** 1.5
        c, M, t = X.marco_cabeza(q, 0)
        cu = mez(q["hom"], c, .42) + v3(.03, -.07, 0)
        o, f = mez(o0, cu + v3(.10, -.20, .02), z), mez(f0, cu, min(1, 1.5 * z))
        up = v3(.20 * ma * math.sin(b * 1.7), 0, 1)
        la = math.exp(-((fase(b * 1.3) % 1) / .25) ** 2)
        bola(E, 'zon', cu + v3(0, .03, 0), (.045 + .02 * la) * float(sua(b, 2.6, .8)), E.m('zonr', lambda: X.halo('zonr', (1., .06, .03), 1.6)))
    else:
        z = float(sua(b, 54, 10)); an = -.38 * (1 - z)
        w = o0 - f0
        o, f = f0 + v3(w[0] * math.cos(an) - w[1] * math.sin(an), w[0] * math.sin(an) + w[1] * math.cos(an), w[2] + .15 * math.sin(math.pi * z)), f0
        up = v3(0, 0, 1)
    L = np.linalg.norm(f - o)
    E.camara(o, f, up, 38, L, 60 if L > 1 else 130)


# ---------- Cuerpo de cristal con la sangre ----------
def spl(p, n=160):
    from scipy.interpolate import CubicSpline
    p = np.asarray(p, float)
    u = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))])
    return CubicSpline(u, p)(np.linspace(0, u[-1], n)), u[-1]


@lru_cache(1)
def _pulso():
    x = np.arange(0, 65, .01)
    r = [1.0 + 1.1 * max(0, min(1, (1 - presion(t)) * 1.6)) * (t > 6) for t in x]
    return x, np.concatenate([[0], np.cumsum(r[:-1])]) * .01


def fase(b):
    """Latidos acumulados: el corazón se acelera cuando baja la presión."""
    return float(np.interp(b, *_pulso()))


def pierna_entera(q, hacer=SA.cuerpo):
    """Con las piernas juntas los muslos se funden: la piel de la pierna opaca se calcula con la otra apartada, así no le falta la cara de adentro."""
    r = hacer(q)
    lejos = {k: v + v3(0, -.12, 0) if k in ("h", "r", "t", "tal", "bola", "ded") else v for k, v in q["a"].items()}
    otro = hacer(dict(q, a=lejos))
    r["piel"], r["media"] = otro["piel"], otro["media"]
    return r


def cuerpo(b, cam, bio=False):
    E = V.E
    q = pose(b); q["aire"] = .4
    p = presion(b); bajo = float(np.clip((1 - p) / .62, 0, 1)); ap = aprieta(b)
    tur = ("banda", "casco", "rodete")
    junto, SA.cuerpo = SA.cuerpo, pierna_entera
    try:
        SA.sala(Sala(E, ("cue_tela", "cue_piel_a", "cue_media_a", "brazo_i", "cabeza", "oreja0", "oreja1"), ("unas", "aros", "aros_a"), tur), 0, q, mez(.05, .8, max(0, (p - .5) * 2)), 0., .4 * bajo)
    finally:
        SA.cuerpo = junto
    X.luces(E)
    E.foco("detalle", (.8, -2.6, 1.5), 34, (1., .95, .90), .8, (.05, 0, 1.0), "AREA")

    class Tono:
        """El cerebro se apaga cuando le llega menos sangre."""
        def __getattr__(self, k): return getattr(E, k)

        def malla(self, k, P, ix, m, U=None, C=None):
            if k == "cerebro":
                C = np.asarray(C) * mez(np.array((1.15, .95, .95)), np.array((.34, .42, .62)), bajo)
            return E.malla(k, P, ix, m, U, C)
    w_, _ = A2.cerebro(Tono(), q, b, 0)
    fa = fase(b)
    T = A1.organos(0, q, 0, False, A5.esqueleto(q))
    BM.pierna(E, q)
    A5.tapa(E, "tapab", q["b"])
    if bio and ap > .02 or bio:
        A3.cuadriceps(X.Cristal(E, (), ("corte", "tencua")), q, .15 + .85 * ap)
    # corazón: late más rápido cuando baja la presión
    lat = math.exp(-((fa % 1) / .22) ** 2) + .5 * math.exp(-(((fa - .32) % 1) / .16) ** 2)
    s, _, i3 = esfera(50, 60)
    x = s.reshape(-1, 3) * (.046, .034, .031) * (1 + .13 * lat); x = x * (1 + .16 * np.clip(-x[:, :1] / .046, 0, 1)) + (.105, .012, .022)
    E.malla("coraz", T(x), i3, E.m("corz", lambda: V.tejido("corz", (.72, .06, .05), (.40, .02, .02), dens=0, escala=18., vasos=.4, vaso=(.75, .5, .2), relieve=.2, sss=.35, radio=.02, mojado=.8, brillo=.12)), x)
    bola(E, "corh", T(v3(.105, .012, .022)), .075 + .030 * lat, E.m("corh", lambda: X.halo("corh", (1., .10, .05), 1.0)))
    # vasos: carótida al cerebro, aorta y arteria a la pierna, vena de vuelta
    z = q["a"]; e, nn = z["e"], z["nn"]
    cor = T(v3(.085, .006, .010))
    fm = uni(z["r"] - z["h"]); at = v3(fm[2], 0, -fm[0])
    arr = [cor, T(v3(.040, -.004, -.006)), T(v3(-.010, -.030, -.010)), w_([.10, -1.10, -.30]), w_([.22, -.62, -.28]), w_([.20, -.10, -.10]), w_([.12, .30, .10])]
    aba = [cor, T(v3(.050, .004, -.022)), T(v3(.110, 0, -.046)), T(v3(.28, 0, -.042)), T(v3(T.L - .06, -.012, -.034)), z["h"] + v3(.030, .018, .035), z["h"] + fm * .16 - at * .022 + v3(0, .014, 0), z["r"] - fm * .05 + at * .034, z["r"] + e * .10 + nn * .020 + v3(0, .010, 0), z["t"] - e * .04 + nn * .016]
    ven = [p_ + v3(0, -.017, 0) + (at if i > 5 else 0) * .008 for i, p_ in enumerate(aba)]; ven[0] = T(v3(.110, -.018, .004))
    ro = E.m("arte", lambda: A6.membr("arte", (1., .10, .06), .70, .55, .22, .3))
    az = E.m("veno", lambda: A6.membr("veno", (.42, .10, .62), .75, .45, .26, .3))
    cA, LA = spl(arr); cB, LB = spl(aba, 260); cV, LV = spl(ven, 260)
    o = np.linspace(0, 1, 160); o2 = np.linspace(0, 1, 260)
    onda_ = lambda u: 1 + .16 * np.exp(-(((u * 1.5 - fa) % 1 - .5) / .13) ** 2)
    E.malla("carot", *cable(cA, .0118 * (1 - .50 * bajo) * onda_(o), 18)[::2], ro)
    E.malla("aorta", *cable(cB, np.interp(o2, [0, .5, 1], [.0115, .0100, .0075]) * onda_(o2), 18)[::2], ro)
    hin = 1 + np.clip((o2 - .42) / .25, 0, 1) * (1.25 * bajo * (1 - .75 * ap))
    E.malla("venap", *cable(cV, np.interp(o2, [0, .5, 1], [.0110, .0115, .0095]) * hin * (1 + .05 * np.sin(o2 * 90)), 18)[::2], az)
    gR, gA = E.m("sr", lambda: X.luz("sr", (1., .10, .05), 5.)), E.m("sa", lambda: X.luz("sa", (.70, .16, .95), 4.))
    g = V.semillas(200, 9)
    for i in range(46):                                                    # glóbulos hacia el cerebro: menos y más chicos si falta presión
        u = (g["z"][i] + .34 * fa) % 1
        r = .0066 * float(np.clip((p - .30 - .55 * g["r"][i] * .8) * 5, 0, 1)) * min(1, (1 - u) * 8)
        bola(E, f"ga{i}", cA[int(u * 159)] + .004 * v3(math.sin(i), math.cos(i * 2.), math.sin(i * 3.)), r, gR)
    for i in range(60):
        u = (g["z"][i + 46] + .20 * fa) % 1
        bola(E, f"gb{i}", cB[int(u * 259)] + .003 * v3(math.sin(i), math.cos(i * 2.), 0), .0042, gR)
    for i in range(94):                                                    # vena: la sangre se junta abajo
        lib = (g["z"][i + 106] - .22 * fa * (1 + 1.4 * ap)) % 1
        jun = .52 + .47 * ((g["z"][i + 106] * 7.3) % 1)
        u = mez(lib, jun, bajo * (1 - ap) * .96)
        n = int(np.clip(u, 0, 1) * 259)
        bola(E, f"gv{i}", cV[n] + .0068 * hin[n] * v3(math.sin(i * 1.7), math.cos(i * 2.3), math.sin(i * 3.1)), .0050 * (1 + .55 * bajo), gA)
    ox, fx, up, fov = cam(b)
    E.camara(ox, fx, up, fov, np.linalg.norm(fx - ox), 80)


def cam_sangre(b):
    z = float(sua(b, 5, 8)); k = onda(b, 7.7, 1.1, 10.4, 1.4)               # se acerca a las piernas y vuelve a la cabeza
    f = mez(v3(.22, 0, 1.14), v3(.03, 0, .66), k)
    an = -.32 + .50 * z
    d = 3.70 - 1.60 * k
    return f + v3(d * math.sin(an), -d * math.cos(an), .10), f, (0, 0, 1), 40


def cam_bio(b):
    z = (b - 31) / 23
    f = v3(.22, 0, 1.14)
    an = .34 - .50 * z
    d = 3.70
    return f + v3(d * math.sin(an), -d * math.cos(an), .10), f, (0, 0, 1), 40


# ---------- El sensor de presión en la pared de la arteria ----------
NB, DB = (.070, .014, .014), .036


def globulos(E, k, b, av, R, n, sem, col, y0=-9., y1=9., x=0., tam=.20):
    q = V.semillas(n, sem)
    m = E.m("gl" + k, lambda: V.mat_globulo("gl" + k, NB, DB))
    L = y1 - y0
    for i in range(n):
        r = math.sqrt(q["r"][i]) * (R - tam)
        yy = y0 + (q["z"][i] * L + av * (1.25 - .5 * (r / R) ** 2)) % L
        M = np.eye(4); M[:3, :3] = F.giros(q["e"][i:i + 1], np.array([q["f"][i] + b * 1.3]))[0] * tam
        M[:3, 3] = (x + r * math.cos(q["a"][i]), yy, r * math.sin(q["a"][i]))
        E.copia(f"{k}{i}", ("globulo", V._mglob), M, col, m)


@lru_cache(1)
def _red():
    """Terminaciones del nervio que abrazan la arteria: (ángulo, altura, grosor, distancia al tronco del nervio)."""
    rg = np.random.default_rng(14)
    r = []

    def rama(a, y, da, dy, L, g, n, d0):
        w = np.linspace(0, 1, 50)
        A, Y = a + da * w + .10 * np.sin(w * 7 + n), y + dy * w + .12 * np.sin(w * 6 + a)
        r.append((A, Y, g * (1 - .35 * w), d0 + w * L))
        if n:
            for s in (-1, 1):
                rama(A[-1], Y[-1], s * rg.uniform(.35, .75), rg.uniform(-.9, .9), L * .8, g * .66, n - 1, d0 + L)
    for a, y, da, dy in ((-1.5, 2.6, -.75, -1.1), (-1.5, 2.6, .8, -1.2), (-1.5, 2.6, -.5, -2.5), (-1.5, 2.6, .5, -2.7)):
        rama(a, y, da, dy, .3, .060, 3, 0)
    return r


@lru_cache(1)
def _avance():
    x = np.arange(12, 32, .01)
    return x, np.concatenate([[0], np.cumsum([1.5 + 3.4 * presion(t) for t in x[:-1]])]) * .01


def latido(b):
    f = fase(b) % 1
    return math.exp(-((f - .16) / .10) ** 2) + .30 * math.exp(-((f - .42) / .12) ** 2)


def sensor(b):
    E = V.E
    X.fondo(E, NB, 1.2)
    p = presion(b); la = latido(b)
    R0 = 1.38 * (.80 + .20 * p) * (1 + .115 * p * la)
    y = np.linspace(-10, 10, 200); a = np.linspace(0, 2 * np.pi, 121)
    R = R0 * (1 + .07 * np.exp(-((y - .6) / 2.2) ** 2))
    P = np.stack(np.broadcast_arrays(R[:, None] * np.cos(a), y[:, None], R[:, None] * np.sin(a)), -1)
    E.malla("pared", P.reshape(-1, 3), tri(200, 121), E.m("pared", lambda: A6.membr("pared", (1., .34, .24), .82, .22, .10, .22)))
    globulos(E, "gs", b, float(np.interp(b, *_avance())), R0, 120, 31, V.VIVA * 1.25)
    di = float(np.clip((p - .36) / .64, 0, 1))                              # cuánto dispara el nervio: sigue a la presión
    ner = E.m("baro", lambda: A4.enciende(V.tejido("baro", (.98, .80, .36), (.86, .56, .16), NB, DB, relieve=.10, sss=.5, radio=.1, rug=.28, mojado=.9), 1.))
    ps, cs = [], []
    fa = fase(b)

    def luz_(d):
        t = np.exp(-(((d * .55 - fa + .60) % 1 - .5) / .13) ** 2)            # el pulso sale de las puntas hacia el nervio
        return (.06 + (.35 + 2.6 * t) * di)
    pu = E.m("pun", lambda: X.luz("pun", AMA, 4.))
    for i, (A, Y, g, d) in enumerate(_red()):
        r = np.interp(Y, y, R) + .028
        q, _, ix = cable(np.stack([r * np.cos(A), Y, r * np.sin(A)], 1), g, 10)
        ps.append((q.reshape(-1, 3), ix)); cs.append(np.repeat(luz_(1.8 - d)[:, None] * np.array(AMA) * 1.5, 11, 0))
        if d[0] > .7 and di > .04:
            bola(E, f"pu{i}", (r[-1] * math.cos(A[-1]), Y[-1], r[-1] * math.sin(A[-1])), .050 * di * (.6 + .7 * la), pu)
    w = np.linspace(0, 1, 120)[:, None]
    A0 = v3((R0 + .06) * math.cos(-1.5), 2.6, (R0 + .06) * math.sin(-1.5))
    c = (1 - w) ** 3 * A0 + 3 * (1 - w) ** 2 * w * (A0 + v3(.1, 1.0, -.25)) + 3 * (1 - w) * w ** 2 * v3(1.5, 5.0, -2.2) + w ** 3 * v3(2.3, 10., -1.6)
    q, _, ix = cable(c, .135 * (1 - .22 * (np.abs(((w[:, 0] * 8) % 1) - .5) < .05)), 18)
    ps.append((q.reshape(-1, 3), ix)); cs.append(np.repeat(luz_(1.8 + w[:, 0] * 2.)[:, None] * np.array(AMA) * 1.5, 19, 0))
    P, ix = SA.junta(ps)
    E.malla("baro", P, ix, ner, P, np.concatenate(cs))
    # tejido alrededor
    m = E.m("alre", lambda: V.tejido("alre", (.62, .12, .10), (.34, .03, .03), NB, DB, tipo="musculo", relieve=.3, sss=.4, radio=.2, rug=.4, mojado=.7, escala=.6))
    qs, us = [], []
    for i, (x, z, r) in enumerate(((-3.6, 2.4, 1.3), (3.7, 2.6, 1.35), (-1.2, 4.0, 1.4), (1.7, 4.2, 1.4), (-5.6, 4.2, 1.4), (5.8, 4.3, 1.4))):
        g_, _, ix = cable(np.stack([x + .2 * np.sin(y * .25 + i), y, z + .1 * np.cos(y * .3 + i)], 1), np.full(200, r), 48)
        an = np.linspace(0, 6.283, 49)
        qs.append((g_.reshape(-1, 3), ix)); us.append(np.stack(np.broadcast_arrays(np.cos(an)[None] + i, np.sin(an)[None], y[:, None] * .5), -1).reshape(-1, 3))
    P, ix = SA.junta(qs)
    E.malla("alre", P, ix, m, np.concatenate(us))
    bola(E, "bah", (0, .8, -R0), 1.3 * di * (.4 + .6 * la) + .01, E.m("bah", lambda: X.halo("bah", (1., .55, .08), .8)))
    z = float(sua(b, 13, 9)); an = -.60 + .85 * z; d = 8.8 - 2.6 * z
    f = v3(.05, .9, -.2)
    o = f + v3(d * math.sin(an), -1.2 + 1.2 * z, -d * math.cos(an))
    E.camara(o, f, (.12 * math.sin(b * .5), 1, 0), 56, np.linalg.norm(f - o) - 1.2, 10.)
    V.linterna(o, f, (1, 0, 0), 700 * (.55 + .45 * p), (1., .95, .90), 1.3, .5)
    E.foco("cantos", (4.5, 5.5, -1.5), 700, (.45, .65, 1.), 1.)
    E.foco("fondo", (-4, -6, -2.), 520, (1., .45, .25), 1.2)


# ---------- La arteriola aprieta ----------
def cierre(b):
    return float(sua(b, 24.4, 3.4))


def arteriola(b):
    E = V.E
    X.fondo(E, NB, 1.2)
    k = cierre(b)
    onda_ = lambda y: .05 * k * np.sin(y * 1.1 - b * 1.6)
    Rf = lambda y: 1.20 * (1 - .40 * k) + onda_(np.asarray(y, float))
    y = np.linspace(-10, 10, 220); a = np.linspace(0, 2 * np.pi, 97)
    P = np.stack(np.broadcast_arrays(Rf(y)[:, None] * np.cos(a), y[:, None], Rf(y)[:, None] * np.sin(a)), -1)
    E.malla("tubo", P.reshape(-1, 3), tri(220, 97), E.m("tubo", lambda: A6.membr("tubo", (1., .40, .30), .75, .20, .12, .22)))
    av = float(tramo(b, (22, 0.), (24.4, 3.), (28, 16.), (31, 32.)))
    globulos(E, "gt", b, av, 1.20 * (1 - .40 * k) * .95, 95, 33, V.VIVA * 1.25, tam=.185)
    # células de músculo liso: husos enrollados alrededor, dejan huecos para ver la sangre
    m = E.m("liso", lambda: A4.enciende(V.tejido("liso", (.86, .26, .24), (.55, .08, .09), NB, DB, tipo="musculo", relieve=.25, sss=.5, radio=.15, rug=.34, mojado=.8, escala=.22), 1.))
    mn = E.m("nuli", lambda: V.tejido("nuli", (.36, .16, .60), (.18, .06, .38), NB, DB, relieve=.2, sss=.5, radio=.1, mojado=.6, brillo=.12))
    ps, us, cs = [], [], []
    for i in range(34):
        y0 = -8.2 + .50 * i
        a0 = i * 2.4
        L = 4.3
        on = float(sua(b, 24.2 + .05 * abs(i - 17), 1.6))
        w = np.linspace(0, 1, 90)
        A = a0 + L * w
        Y = y0 + .20 * np.sin(A + i) + .16 * (w - .5)
        g = (.030 + .150 * np.sin(np.pi * w) ** .8) * (1 + .22 * on)
        r = Rf(Y) + .06 + g * .8
        q, _, ix = cable(np.stack([r * np.cos(A), Y, r * np.sin(A)], 1), g, 18)
        an = np.linspace(0, 6.283, 19)
        ps.append((q.reshape(-1, 3), ix)); us.append(np.stack(np.broadcast_arrays(np.cos(an)[None] * .4 + i, np.sin(an)[None] * .4, w[:, None] * 2.), -1).reshape(-1, 3))
        cs.append(np.tile(on * (.30 + .16 * math.sin(b * 3 + i)) * np.array((1., .26, .06)), (90 * 19, 1)))
        c = np.array((r[45] * math.cos(A[45]), Y[45], r[45] * math.sin(A[45])))
        M = np.eye(4); t = v3(-math.sin(A[45]), 0, math.cos(A[45])); n = v3(math.cos(A[45]), 0, math.sin(A[45]))
        M[:3, 0], M[:3, 1], M[:3, 2] = t * .24, v3(0, .095, 0), n * .095
        M[:3, 3] = c + n * .10
        E.copia(f"nl{i}", ("bola", V._mbola), M, (1, 1, 1), mn)
    P, ix = SA.junta(ps)
    E.malla("lisas", P, ix, m, np.concatenate(us), np.concatenate(cs))
    # nervio con botones: suelta la orden de apretar
    ner = E.m("simp", lambda: A4.enciende(V.tejido("simp", (.62, .84, .98), (.30, .52, .78), NB, DB, relieve=.10, sss=.5, radio=.1, rug=.28, mojado=.9), 1.))
    w = np.linspace(0, 1, 260)
    yy = 9 - 18 * w
    A = -2.15 + .55 * np.sin(yy * .55)
    r = Rf(yy) + .62
    c = np.stack([r * np.cos(A), yy, r * np.sin(A)], 1)
    q, _, ix = cable(c, .040 + .055 * np.exp(-((((w * 15) % 1) - .5) / .16) ** 2), 14)
    pul = np.exp(-(((w * 2.2 - (b - 22) * .75) % 1 - .5) / .06) ** 2) * float(sua(b, 22.4, .8))
    E.malla("simp", q, ix, ner, q.reshape(-1, 3), np.repeat((.06 + 3. * pul)[:, None] * np.array((.25, .75, 1.)), 15, 0))
    qx = V.semillas(260, 61)
    mo = E.m("nora", lambda: X.luz("nora", (.35, .85, 1.), 4.))
    for i in range(260):
        j = i % 15
        s = (j + .5) / 15
        n = int(s * 259)
        f = (qx["z"][i] + .55 * b) % 1
        ce = c[n]; ha = v3(-ce[0], 0, -ce[2]); ha = ha / np.linalg.norm(ha)
        d = uni(ha + v3(math.cos(qx["a"][i]) * .8, 1.3 * qx["v"][i], math.sin(qx["a"][i]) * .8))
        bola(E, f"no{i}", ce + d * (.08 + .55 * f), .024 * math.sin(math.pi * f) * float(sua(b, 23.2, .8)), mo)
    z = float(sua(b, 22, 9)); an = -.75 + .62 * z; d = 7.2 - .5 * math.sin(math.pi * z)
    f = v3(0, -.6 + 1.6 * z, -.1)
    o = f + v3(d * math.sin(an), -1.5 + 2.2 * z, -d * math.cos(an))
    E.camara(o, f, (.10 * math.sin(b * .5), 1, 0), 56, np.linalg.norm(f - o) - 1.3, 10.)
    V.linterna(o, f, (1, 0, 0), 640, (1., .95, .90), 1.3, .5)
    E.foco("cantos", (4.5, 5.5, -1.5), 700, (.35, .70, 1.), 1.)
    E.foco("fondo", (-4, -6, 2.), 700, (1., .40, .22), 1.2)


def puntos(b):
    if not (5 <= b < 13 or 31 <= b < 54):
        return {}
    q = pose(b)
    pr = X.proyecta(*(cam_sangre(b) if b < 13 else cam_bio(b)))
    T = A1.Tronco(q)
    c, M, t = X.marco_cabeza(q)
    z = q["a"]
    return dict(p=round(presion(b), 3), g=round(q["g"], 3), ap=round(aprieta(b), 3), cer=pr(c + t * (M @ v3(.1, .5, 0))), cor=pr(T(v3(.105, .0, .02))), pan=pr(mez(z["r"], z["t"], .38) + z["nn"] * .03), cua=pr(mez(z["h"], z["r"], .55) + v3(.05, 0, 0)), lum=pr(T(v3(.30, 0, -.07))), hom=pr(q["hom"]), cad=pr(q["cad"]))


def tomar(b):
    if b < 5: cuarto(b)
    elif b < 13: cuerpo(b, cam_sangre)
    elif b < 22: sensor(b)
    elif b < 31: arteriola(b)
    elif b < 54: cuerpo(b, cam_bio, True)
    else: cuarto(b)
    V.E.cierra()


if __name__ == "__main__":
    X.principal(globals())
