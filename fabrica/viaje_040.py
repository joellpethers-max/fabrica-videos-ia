#!/usr/bin/env python3
"""040 Saltos en la tabla: por qué transpirás tanto. Pipo salta y suda -> viaje por dentro del tubito del sudor: el ovillo que lo fabrica, el tramo que recupera la sal y el poro -> la piel de cerca: cada gota se evapora y se lleva el calor -> piernas de cristal desde arriba: rodillas que se cierran contra rodillas en línea -> Pipo.

Simplificado a propósito: las sales son bolitas doradas, el calor se pinta naranja y los tamaños están agrandados.
"""
import math
from functools import lru_cache

import numpy as np

import cine3d as X
import viaje_021 as A1
import viaje_022 as A2
import viaje_023 as A3
import viaje_025 as A5
import viaje_034 as A14
from cine3d import BM, F, SA, V, bola, cable, esfera, mez, onda, ruido, sua, tramo, tri, uni, v3  # noqa: F401

NOMBRE, BPM, PULSOS = "viaje_040", 108, 72
CAPAS = 20
SA.COLOR.update(tela=(.03, .22, .30), media=(.96, .62, .16), ribete=(1., .86, .50), muro=(.20, .36, .46), cuero=(.05, .055, .07), cielo=(.86, .95, 1.))
AGUA, SAL, CALOR = (.34, .80, 1.), (1., .66, .14), (1., .34, .05)
TAB = A14.TABLA


# ---------- Ejercicio ----------
def cierra(b):
    """El error: al caer las rodillas se van para adentro."""
    return float(sua(b, 31.0, .8) * (1 - sua(b, 43.0, .9)))


def pose(b):
    q = A14.pose(b % 4)
    g, k = cierra(b), q["k"]
    q["g"] = g
    for n, s in (("a", -1), ("b", 1)):
        z = q[n]
        yr = mez(.118 + .012 * k, mez(.105, .050, k), g)
        dt = s * .122 - z["t"][1]
        for c in ("t", "tal", "bola", "ded"):
            z[c] = z[c] + v3(0, dt, 0)
        z["r"] = np.array((z["r"][0], s * yr, z["r"][2]))
        z["e"] = uni(z["t"] - z["r"])
    return q


def frente(q):
    ce, M, t = X.marco_cabeza(q, 0)
    n = uni(v3(-.66, .16, .73))
    return ce + t * (M @ n), M @ n


def sala(E, b, q, animo, giro):
    junto, A14.rojo = A14.rojo, lambda _: .30
    try:
        A14.sala(E, b, q, animo, giro, 0.)
    finally:
        A14.rojo = junto


def cuarto(b):
    E = V.E
    q = pose(b)
    fin = b > 40
    sala(E, b, q, .25 if not fin else .85, .06 * math.sin(b * math.pi / 8))
    E.mat["cielo"].node_tree.nodes["Principled BSDF"].inputs["Emission Strength"].default_value = 1.5
    X.luces(E)
    E.m("gotc", vidrio_agua)
    A14.gotas(E, b, q, 1.)
    s = V.semillas(40, 9)                                                  # gotitas que saltan con cada caída
    f4 = (b % 4)
    ce, M, t = X.marco_cabeza(q, 0)
    m = E.m("gtu2", vidrio_agua)
    for i in range(40):
        u = f4 - .1 * s["r"][i]
        if 0 < u < 1.5:
            d = uni(v3(-.3 + .9 * s["v"][i], math.sin(s["a"][i]), .9))
            p = ce + d * t * 1.02 + d * .30 * u * (.5 + s["r"][i]) - v3(0, 0, .34 * u * u)
            bola(E, f"sg{i}", p, .0042 * (.5 + s["r"][i]) * float(1 - sua(u, .9, .6)), m)
    o0, f0 = v3(1.66, -3.62, 2.08), v3(.33, 0, .90)
    if not fin:
        z = float(sua(b, 2.4, 3.4)) ** 1.4
        c, n = frente(q)
        o, f = mez(o0, c + n * .035 + v3(.004, -.004, 0), z), mez(f0, c, min(1, 1.5 * z))
    else:
        z = float(sua(b, 58, 14)); an = -.36 * (1 - z)
        w = o0 - f0
        o, f = f0 + v3(w[0] * math.cos(an) - w[1] * math.sin(an), w[0] * math.sin(an) + w[1] * math.cos(an), w[2] + .2 * math.sin(math.pi * z)), f0
    L = np.linalg.norm(f - o)
    E.camara(o, f, (0, 0, 1), 45, L, 60 if L > 1 else 130)


# ---------- Por dentro del tubito ----------
NG, DG = (.110, .055, .095), .070


@lru_cache(1)
def ruta():
    """Ovillo, tramo recto, tirabuzón y poro."""
    a = np.linspace(0, 2 * np.pi * 1.55, 24)
    ov = np.stack([5.2 * np.cos(a) + .8 * np.cos(2.3 * a), 5.2 * np.sin(a), 1.5 * a + .8 * np.sin(1.7 * a)], 1)
    p, d = ov[-1], uni(ov[-1] - ov[-2])
    sub = np.linspace(0, 1, 16)[1:, None]
    rec = p + d * 7 * sub * (1 - .5 * sub) + v3(0, 0, 24) * sub ** 1.5
    w = np.linspace(0, 1, 20)[1:]
    tir = rec[-1] + np.stack([1.5 * (np.cos(w * 2 * np.pi * 1.6) - 1) * w ** .3, 1.5 * np.sin(w * 2 * np.pi * 1.6), 17 * w], 1)
    return V.Camino(np.concatenate([ov[:-1], ov[-1:], rec, tir]))


def marcas():
    c = ruta()
    return c.L * .46, c.L * .76                                            # dónde termina el ovillo y dónde empieza el tirabuzón


def celdas(S, A, u0, v0):
    """Bultos de células en filas intercaladas: alto de cada punto."""
    i = np.floor(S / u0)
    n = 11
    a = A / (2 * np.pi) * n + .5 * (i % 2)
    x, y = (S / u0) % 1 - .5, a % 1 - .5
    return np.clip(1 - (2 * np.abs(x)) ** 2.6, 0, 1) ** .55 * np.clip(1 - (2 * np.abs(y)) ** 2.6, 0, 1) ** .55, i, np.floor(a) % n


def tubito(b):
    E = V.E
    cam = ruta()
    s1, s2 = marcas()
    X.fondo(E, NG, 1.)
    s0 = float(tramo(b, (6, 1.2), (13, s1 - 1.), (16.5, s2 - 2), (20, cam.L - 3.2)))
    S_ = np.arange(max(0, s0 - 2.0), min(cam.L, s0 + 40), .05)

    def radio(S, A):
        h, _, _ = celdas(S, A, 1.15, 0)
        k = 1 - sua(S, s1 - 1.5, 3.)                                       # en el ovillo las células son gordas; en el conducto, chatas
        R = mez(1.18, 1.42, k) - h * mez(.07, .24, k) + .05 * ruido(np.stack([np.cos(A) * 1.4, np.sin(A) * 1.4, S * .5], -1))
        return R
    P, _, U, ix = V.tubo(cam, S_, radio, 210)
    A = np.linspace(0, 2 * np.pi, 211)
    SS, AA = np.meshgrid(S_, A, indexing="ij")
    h, i_, j_ = celdas(SS, AA, 1.15, 0)
    k = (1 - sua(SS, s1 - 1.5, 3.))[..., None]
    az = np.sin(i_ * 12.9898 + j_ * 78.233) * 43758.5453; az = (az - np.floor(az))[..., None]
    base = mez(mez(np.array((.98, .62, .52)), np.array((.92, .50, .56)), az), mez(np.array((.46, .66, .92)), np.array((.60, .52, .90)), az), k)
    C = base * (.34 + .66 * np.clip(h * 1.5, 0, 1))[..., None]
    sal = np.clip((SS - (cam.L - 3.5)) / 3.5, 0, 1)[..., None]
    C = mez(C, np.array((1., .74, .56)), sal)
    E.malla("tub", P.reshape(-1, 3), ix[:, ::-1], E.m("tub", lambda: V.tejido("tub", (.96, .92, .92), (.70, .58, .62), NG, DG, relieve=.16, sss=.6, radio=.30, rug=.50, mojado=.20, color=True)), U.reshape(-1, 3), C.reshape(-1, 3))
    # gotas que brotan de las células del ovillo y se sueltan hacia la corriente
    q = V.semillas(260, 21)
    mg = E.m("gtu", vidrio_agua)
    for i in range(150):
        s = (i * .618034 % 1) * s1
        if not s0 + .5 < s < s0 + 15:
            continue
        f = (q["z"][i] + .30 * b) % 1
        a = q["a"][i]
        R = float(radio(np.array(s), np.array(a)))
        r = mez(R - .02, .55, float(sua(f, .45, .55)))
        bola(E, f"gt{i}", cam.punto(s + 1.6 * max(0, f - .45), a, r), (.05 + .11 * q["r"][i]) * float(sua(f, 0, .4)) * float(1 - sua(f, .86, .14)), mg)
    # corriente de agua: motas celestes que avanzan
    mo = E.m("mot", lambda: X.luz("mot", AGUA, 2.6))
    for i in range(210):
        s = s0 + .8 + (q["z"][i] * 19 + 3.4 * (b - 6) * (.7 + .6 * q["r"][i]) - s0) % 19
        if s > cam.L - .3:
            continue
        r = .95 * math.sqrt(q["r"][i])
        bola(E, f"mt{i}", cam.punto(s, q["a"][i] + .15 * b * q["v"][i], r), .014 + .016 * abs(q["v"][i]), mo)
    # sal: bolitas doradas que en el conducto se meten de nuevo en la pared
    ms, mh = E.m("sad", lambda: V.liso("sad", SAL, .25, metal=.3, coat=1., brillo=.9)), E.m("sah", lambda: X.halo("sah", SAL, .7))
    for i in range(170):
        s = s0 + .9 + (q["z"][i] * 23 + 2.2 * (b - 6) - s0 + 3.7 * i) % 17
        if s > cam.L - .5:
            continue
        ab = float(sua(s, s1 + .5 + 9 * q["r"][i] * .9, 2.4))              # cada una se absorbe en otro punto
        if i % 4 == 0:
            ab = 0.                                                        # parte de la sal sale igual: por eso es salado
        a = q["f"][i]
        R = float(radio(np.array(s), np.array(a)))
        p = cam.punto(s, a, mez(.75 * math.sqrt(q["r"][i]), R + .10, ab))
        bola(E, f"sl{i}", p, .060 * (1 - .6 * ab), ms)
        bola(E, f"sh{i}", p, .17 * float(onda(ab, .15, .3, .75, .25)) + 1e-4, mh)
    P0, T0, A0, B0 = cam.en(np.array([s0, s0 + 2.6, s0 + 7.]))
    o = P0[0] + .22 * math.sin(b * .9) * A0[0] + .22 * math.cos(b * .7) * B0[0]
    f = P0[1]
    bola(E, "sol", cam.en(np.array([cam.L]))[0][0] + v3(0, 0, 3.), 3.4, E.m("solh", lambda: X.luz("solh", (1., .90, .74), 3.)))
    fin = cam.en(np.array([cam.L - .05, cam.L]))
    bola(E, "sol2", fin[0][1] + 31. * fin[1][1], 30., E.m("solh", None))      # que no se vea el vacío al costado de la luz
    E.camara(o, f, A0[0], 82, 2.8, 7.)
    V.linterna(o, f, A0[0], 130, (1., .95, .90), .5, .2)
    E.foco("adel", P0[2] if s0 + 7 < cam.L else cam.en(np.array([cam.L]))[0][0], 70, mez(np.array((.45, .72, 1.)), np.array((1., .70, .50)), float(sua(b, 12, 4))), .5)


def vidrio_agua():
    q = V.Nodos("agua")
    k = q.rampa(q("LayerWeight", 1, Blend=.35), .15, 1., .10, .80)
    b = q.b.inputs
    b["Base Color"].default_value, b["Roughness"].default_value, b["Coat Weight"].default_value = (.55, .84, 1., 1), .05, 1.
    b["Emission Color"].default_value, b["Emission Strength"].default_value = (.40, .78, 1., 1), .30
    return q.fin(q("MixShader", i0=k, i1=q("BsdfTransparent", Color=(.74, .92, 1.)), i2=q.b.outputs[0]), (0, 0, 0), 0)


# ---------- La piel de cerca ----------
NP = (.16, .10, .09)
LX, LY = 9., 15.


@lru_cache(1)
def _piel():
    from scipy.ndimage import gaussian_filter
    from scipy.spatial import cKDTree
    rg = np.random.default_rng(8)
    x, y = np.meshgrid(np.linspace(-LX, LX, 620), np.linspace(-7, LY, 760), indexing="ij")
    c = np.stack(np.meshgrid(np.arange(-LX - 1, LX + 2, .92), np.arange(-8, LY + 2, .92), indexing="ij"), -1).reshape(-1, 2)
    c = c + rg.uniform(-.36, .36, c.shape)
    p = np.stack([x, y], -1).reshape(-1, 2)
    p3 = np.stack([p[:, 0], p[:, 1], 0 * p[:, 0]], -1)
    p = p + .16 * np.stack([ruido(p3 * .9), ruido(p3 * .9, 1)], -1)
    d, i = cKDTree(c).query(p, k=2)
    e = (d[:, 1] - d[:, 0]).reshape(x.shape)
    sur = np.exp(-(e / .17) ** 1.5)                                        # surcos entre las placas de la piel
    lo = ruido(np.stack([x, y, 0 * x], -1) * .17)
    z = .34 * lo - .075 * sur + .008 * ruido(np.stack([x, y, 0 * x], -1) * 1.1, 1)
    # poros: en el centro de algunas placas
    cand = c[(np.abs(c[:, 0]) < LX - 1) & (c[:, 1] > -4.6) & (c[:, 1] < LY - 2)]
    po = [np.array((.0, .2))]
    for q in cand[rg.permutation(len(cand))]:
        if all(np.hypot(*(q - w)) > 2.5 for w in po):
            po.append(q)
    for w in po:
        r = np.hypot(x - w[0], y - w[1])
        z = z - .16 * np.exp(-(r / .15) ** 2) + .05 * np.exp(-((r - .32) / .13) ** 2)
    z = gaussian_filter(z, 1.6)
    al = [float(z[np.argmin(np.abs(x[:, 0] - w[0])), np.argmin(np.abs(y[0] - w[1]))]) for w in po]
    return x, y, z, sur, lo, np.array(po), np.array(al) + .14


def piel(b):
    E = V.E
    frio = float(sua(b, 23.5, 5.))
    X.fondo(E, tuple(mez(np.array((.30, .11, .06)), np.array((.13, .22, .32)), frio)), 1.1)
    x, y, z, sur, lo, po, al = _piel()
    P = np.stack([x, y, z], -1).reshape(-1, 3)
    R0 = np.full(x.shape, 9.)
    for w in po:
        R0 = np.minimum(R0, np.hypot(x - w[0], y - w[1]))
    # el frescor nace en cada gota y se extiende
    fr = sua(frio * 2.6 - R0, -.35, .8)[..., None]
    cal = mez(np.array((.95, .28, .12)), np.array((.90, .46, .26)), np.clip(.5 + lo, 0, 1)[..., None])
    C = mez(cal, np.array((.93, .56, .38)) * (1 + .12 * lo[..., None]), fr) * (1 - .38 * sur[..., None])
    E.malla("pie4", P, tri(620, 760), E.m("pie4", lambda: V.tejido("pie4", (1, 1, 1), (.82, .78, .76), NP, 0, relieve=.12, sss=.6, radio=.35, rug=.46, mojado=.30, color=True, escala=1.1)), P, C.reshape(-1, 3))
    # pelitos finos
    def pelos():
        rg = np.random.default_rng(5); ps = []
        for i in range(46):
            a = v3(rg.uniform(-7, 7), rg.uniform(-3, 13), 0)
            if np.min(np.hypot(*(po - a[:2]).T)) < 1.1:
                continue
            w = np.linspace(0, 1, 40)[:, None]; L = rg.uniform(1.8, 3.4)
            an = .7 + rg.uniform(-.35, .35)
            ps.append(cable(a + v3(0, 0, -.1) + w * v3(math.cos(an), math.sin(an), .95) * L * .7 + w ** 2 * v3(math.cos(an) * .9, math.sin(an) * .9, -.55) * L * .7, .045 * (1 - .9 * w[:, 0]), 10)[::2])
        return SA.junta(ps)
    E.copia("pelos", ("pelos", pelos), np.eye(4), (.35, .16, .07), E.m("pelo", lambda: V.liso("pelo", (.35, .16, .07), .35, coat=.5)))
    mg = E.m("gtu", vidrio_agua)
    q = V.semillas(500, 33)
    mc, mv = E.m("cal4", lambda: X.luz("cal4", CALOR, 4.)), E.m("vap4", lambda: X.luz("vap4", (.70, .92, 1.), 2.6))
    mh = E.m("vah4", lambda: X.halo("vah4", (.55, .85, 1.), .16))
    for i, (w, zz) in enumerate(zip(po, al)):
        t0 = 20.2 if i == 0 else 20.6 + 3.4 * ((i * .618) % 1)
        R = (.92 if i == 0 else .42 + .36 * ((i * .37) % 1)) * float(sua(b, t0, 2.2)) * (1 - .45 * float(sua(b, t0 + 3.6, 6.)))
        if R < .01:
            continue
        M = np.eye(4); M[:3, :3] = np.diag((R, R, R * (.66 + .02 * math.sin(b * 5 + i)))); M[:3, 3] = (w[0], w[1], zz - .10 + R * .50)
        E.copia(f"gr{i}", ("bola", V._mbola), M, (1, 1, 1), mg)
        ev = float(sua(b, t0 + 1.4, 1.4))
        for j in range(20):                                                # el calor entra a la gota desde abajo y se va con el vapor
            f = ((j * .618) % 1 + .22 * b) % 1
            a = j * 2.4 + i
            r1 = R * 1.9 * (1 - f) + .1
            n = (i * 20 + j) % 500
            bola(E, f"c4{i}_{j}", v3(w[0] + r1 * math.cos(a), w[1] + r1 * math.sin(a), zz - .12 + .10 * math.sin(3 * f)), .040 * math.sin(math.pi * f) * ev * (1 - .6 * frio), mc)
            g = (f + .37) % 1
            p = v3(w[0] + (R * .5 + 1.1 * g) * math.sin(a * 1.7) * (.4 + .6 * q["r"][n]) + .22 * math.sin(1.4 * b + j + 4 * g), w[1] + (.3 + .8 * g) * math.cos(a * 1.3), zz + R * .7 + 4.6 * g)
            bola(E, f"v4{i}_{j}", p, .034 * math.sin(math.pi * g) * ev, mv)
            if j < 7:
                bola(E, f"h4{i}_{j}", p + v3(.1, 0, .2), (.35 + .75 * g) * math.sin(math.pi * g) * ev + 1e-4, mh)
    zc = float(sua(b, 20, 10))
    f = mez(v3(0, .2, .45), v3(.1, 2.3, .9), zc)
    an = mez(-.55, .30, (b - 20) / 10)
    d = mez(4.6, 9.2, zc)
    o = f + d * v3(math.sin(an) * .9, -math.cos(an) * .9, mez(.42, .50, zc))
    E.camara(o, f, (0, 0, 1), 50, np.linalg.norm(v3(0, .2, .45) - o), 7.)
    E.foco("sol", (-6, 13, 7.), 2600, tuple(mez((1., .62, .34), (1., .90, .78), frio)), 2.2, (0, 2, 0), "AREA")
    E.foco("clave", (6, -7, 7.), 800, (.86, .93, 1.), 2.4, (0, 1, 0), "AREA")


# ---------- Piernas de cristal desde arriba ----------
class Otra:
    """Dibuja la pierna del otro lado con las mismas piezas, como en un espejo."""
    def __init__(self, E): self.E = E
    def __getattr__(self, k): return getattr(self.E, k)
    def malla(self, k, P, ix, m, U=None, C=None):
        return self.E.malla(k + "_z", np.asarray(P).reshape(-1, 3) * (1, -1, 1), np.asarray(ix)[:, ::-1], m, U, C)


def cam_bio(b):
    z = (b - 30) / 28
    f = v3(.78, 0, .86)
    return f + v3(.62 - .30 * z, -.34 + .22 * z, 2.10), f, (-1, 0, .25), 42


def biomec(b):
    E = V.E
    q = pose(b); q["aire"] = .4
    g, k = q["g"], q["k"]
    f4 = b % 4
    imp = math.exp(-f4 / .32) * (1 if f4 < 1.9 else 0)
    fre = onda(f4, .0, .5, 1.3, .6)
    sala(A2.Todo(E, A2.GAFA + ("cue_tela", "cue_piel", "cue_media", "cue_piel_a", "cue_media_a", "brazo_i"), ("unas", "aros", "aros_a")), b, q, mez(.85, .1, g), 0.)
    E.mat["cielo"].node_tree.nodes["Principled BSDF"].inputs["Emission Strength"].default_value = .5
    X.luces(E, .62)
    E.foco("detalle", (.9, -1.1, 2.3), 30, (1., .95, .90), .7, (.75, 0, .9), "AREA")
    A1.organos(0, q, 0, False, A2.esqueleto(q)[:-2])
    for D in (E, Otra(E)):
        BM.pierna(D, q)
        A3.cuadriceps(X.Cristal(D, (), ("corte", "tencua")), q, .25 + .75 * fre)
    if g > .02:
        ro = E.m("zonr", lambda: X.halo("zonr", (1., .05, .02), 1.5))
        for n in "ab":
            bola(E, "zon" + n, q[n]["r"] + v3(0, 0, .02), .105 * g * k * (.75 + .35 * imp) + 1e-4, ro)
    o, f, up, fov = cam_bio(b)
    E.camara(o, f, up, fov, np.linalg.norm(f - o), 80)


def puntos(b):
    if not 30 <= b < 58:
        return {}
    q = pose(b)
    pr = X.proyecta(*cam_bio(b))
    r = dict(g=round(q["g"], 3), k=round(q["k"], 3), vu=round(q["vu"], 3))
    for n in "ab":
        z = q[n]
        r["c" + n], r["r" + n], r["t" + n] = pr(z["h"]), pr(z["r"] + v3(0, 0, .03)), pr(z["bola"])
    return r


def tomar(b):
    b += .032 * float(np.clip((b - 71.7) / .24, 0, 1))                    # el bucle corta en plena caída: los últimos cuadros se adelantan un poco para enlazar
    if b < 6: cuarto(b)
    elif b < 20: tubito(b)
    elif b < 30: piel(b)
    elif b < 58: biomec(b)
    else: cuarto(b)
    V.E.cierra()


if __name__ == "__main__":
    X.principal(globals())
