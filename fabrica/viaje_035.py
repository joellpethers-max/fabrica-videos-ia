#!/usr/bin/env python3
"""035 El cien: por qué te duele el cuello cuando hacés abdominales. Pipo -> el cuello por dentro sosteniendo la cabeza -> cuerpo de cristal: el recto abdominal sube el pecho -> error y corrección -> Pipo.

Simplificado a propósito: se dibujan los músculos principales del cuello (hay más) y el color marca cuánto trabaja cada uno, no una medición.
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
import viaje_029 as A9
from cine3d import BM, F, SA, V, bola, cable, esfera, mez, onda, ruido, sua, tramo, tri, uni, v3  # noqa: F401

NOMBRE, BPM, PULSOS = "viaje_035", 102, 68
CAPAS = 20
SA.COLOR.update(tela=(.24, .06, .30), media=(.55, .85, .72), ribete=(1., .72, .30), muro=(.52, .42, .26), cuero=(.05, .05, .07), cielo=(1., .90, .70))
ROJO, VERDE = np.array((1., .07, .02)), np.array((.10, .95, .35))


# ---------- Ejercicio ----------
def mal(b):
    """1: solo sube la cabeza. 0: el abdomen sube el pecho y la cabeza acompaña."""
    if b < 34:
        return float(1 - sua(b, 24.5, 5.)) if b > 20 else 1.
    if b < 56:
        return float(sua(b, 34.4, 1.0) * (1 - sua(b, 42.4, 1.8)))
    return float(sua(b, 56.5, 9.5))


def pose(b):
    g = mal(b)
    bom = math.sin(b * math.pi * 2)                                       # los brazos bombean, uno por pulso
    res = math.sin(b * math.pi / 4)
    cad = v3(.365, 0, .755)
    q = dict(cad=cad, correas=True, g=g, k=1 - g, aire=.5 + .3 * res)
    q["hom"] = v3(-.100 + .012 * (1 - g), 0, mez(.880, .800, g) + .003 * bom * (1 - g))
    q["med"] = v3(.085, 0, mez(.796, .768, g) + .003 * res)
    q["lum"] = v3(.245, 0, .753)
    q["alza"] = mez(.60, .92, g) + .012 * bom * g + g * .020 * math.sin(b * 9)
    for n, s in (("a", -1), ("b", 1)):
        q[n] = X.pierna_aire(cad + v3(.02, s * .088, 0), 44, 41, .015, 64)
    q["bz"] = {}
    for s in (-1, 1):
        ho = q["hom"] + v3(.015, s * .165, .005)
        a = math.radians(mez(-5, 4, g) + 7.5 * bom)
        d = v3(math.cos(a), s * .11, math.sin(a))
        q["bz"][s] = X.brazo_libre(ho, ho + .247 * uni(d), uni(d * (1, .3, 1)), s)
    return q


def cuarto(b):
    E = V.E
    q = pose(b)
    fin = b > 40
    g = q["g"]
    SA.sala(E, 0, q, mez(.88, .12, g), .05 * math.sin(b * math.pi / 8.5) * 0, 0.)
    X.correas(E, q); X.luces(E)
    ce, M, t = X.marco_cabeza(q)
    c = mez(ce, q["hom"], .50) + v3(.01, 0, .02)
    la = .5 + .5 * math.sin(b * math.pi * 2)
    bola(E, "zon", c + v3(.0, -.085, .0), (.075 + .012 * la) * g + .0005, E.m("zonr", lambda: X.halo("zonr", (1., .05, .02), 1.3)))
    o0, f0 = v3(2.15, -3.05, 1.85), v3(.30, 0, .96)
    if not fin:
        z = float(sua(b, 2.6, 3.2)) ** 1.4
        o, f = mez(o0 + v3(-.12, .22, -.04) * float(sua(b, 0, 2.8)), c + v3(.10, -.40, .20), z), mez(f0, c, min(1, 1.4 * z))
    else:
        z = float(sua(b, 56, 12)); an = -.36 * (1 - z)
        w = o0 - f0
        o, f = f0 + v3(w[0] * math.cos(an) - w[1] * math.sin(an), w[0] * math.sin(an) + w[1] * math.cos(an), w[2] + .2 * math.sin(math.pi * z)), f0
    L = np.linalg.norm(f - o)
    E.camara(o, f, (0, 0, 1), 44, L, 60 if L > 1 else 130)


# ---------- El cuello por dentro ----------
NQ, DQ = (.055, .028, .040), .012
ESC = 40.                                                                  # el cuello se arma en metros y se agranda


def carga(b):
    """Cuánto trabajan los dos cordones de adelante: crece porque lo hacen solos."""
    return float(tramo(b, (6, .15), (10, .35), (16, .85), (20, 1.), (24, 1.)))


@lru_cache(1)
def _eje():
    """Curva del cuello doblado hacia adelante: x adelante, z hacia la cabeza."""
    a = np.radians(np.interp(np.arange(9), [0, 3, 8], [100, 84, 52]))
    p = [v3(-.012, 0, -.012)]
    for x in a:
        p.append(p[-1] + .0182 * v3(math.cos(x), 0, math.sin(x)))
    return np.array(p), a


@lru_cache(1)
def _huesos_cuello():
    p, a = _eje()
    B, D = [], []
    for i in range(8):                                                     # C7 abajo ... C1, y la base de T1
        c, t = (p[i] + p[i + 1]) / 2, v3(math.cos(a[i]), 0, math.sin(a[i]))
        n = v3(t[2], 0, -t[0]); y = v3(0, 1, 0)                             # n: hacia adelante
        k = 1.12 - .035 * i
        h = .0052
        if i < 7:
            cu = [(c - y * .0055 * k - t * h, c + y * .0055 * k - t * h, .0078 * k, .0078 * k), (c - y * .0055 * k + t * h, c + y * .0055 * k + t * h, .0074 * k, .0074 * k), (c - t * h, c + t * h, .0088 * k, .0084 * k)]
        else:
            cu = [(c - y * .012, c + y * .012, .0062, .0062), (c - y * .012 - n * .002, c - y * .010 - n * .020, .0052, .0045), (c + y * .012 - n * .002, c + y * .010 - n * .020, .0052, .0045)]
        for s in (-1, 1):
            cu += [(c + s * y * .009 * k - n * .003, c + s * y * .0215 * k - n * .004 - t * .002, .0040, .0036), (c + s * y * .010 * k - n * .008, c + s * y * .011 * k - n * .017, .0044, .0052), (c + s * y * .011 * k - n * .017, c - n * .026 - t * .003, .0042, .0036)]
        L = (.030, .022, .017, .016, .016, .020, .010, .0)[i]
        if L:
            cu += [(c - n * .025 - t * .003, c - n * (.025 + L) - t * .009, .0040, .0036)]
        B.append(cu)
        if i < 7:
            q = p[i + 1]
            D.append([(q - y * .0055 * k + n * .0005, q + y * .0055 * k + n * .0005, .0074 * k, .0074 * k)])
    return BM.huesos(B), BM.huesos(D)


@lru_cache(1)
def _craneo():
    """Base del cráneo y mandíbula, sin cara: solo lo que hace falta para ver dónde se prenden los músculos."""
    p, a = _eje()
    t = v3(math.cos(a[8]), 0, math.sin(a[8])); n = v3(t[2], 0, -t[0])
    o = p[-1]
    g = lambda x, y, z: o + n * x + v3(0, y, 0) + t * z
    s, _, ix = esfera(120, 160)
    P = s.reshape(-1, 3) * (.090, .072, .072)
    P = P * (1 + .015 * ruido(P * 14))[:, None]
    P[:, 2] = np.where(P[:, 2] < -.045, -.045 + (P[:, 2] + .045) * .35, P[:, 2])
    C = o + n * -.010 + t * .062
    Q = C + P[:, :1] * n + P[:, 1:2] * v3(0, 1, 0) + P[:, 2:] * t
    B = []
    for y in (-1, 1):
        B.append([(g(-.012, y * .050, .018), g(-.004, y * .049, -.006), .0125, .0070)])      # mastoides
        B.append([(g(.030, y * .052, .030), g(.034, y * .047, -.010), .0085, .0085), (g(.034, y * .047, -.010), g(.075, y * .024, -.022), .0085, .0080), (g(.075, y * .024, -.022), g(.088, 0, -.024), .0080, .0092)])
        B.append([(g(.034, y * .044, -.002), g(.076, y * .022, -.012), .0062, .0060), (g(.076, y * .022, -.012), g(.087, 0, -.013), .0060, .0070)])
    return Q, ix, BM.huesos(B), g


def vidrio(m, k):
    """Vuelve transparente un tejido (k: 0 entero, 1 casi vidrio), dejando un poco de borde."""
    t = m.node_tree
    sal = next(n for n in t.nodes if n.type == "OUTPUT_MATERIAL")
    de = sal.inputs["Surface"].links[0].from_socket
    lw, ma, tr, mi = (t.nodes.new(x) for x in ("ShaderNodeLayerWeight", "ShaderNodeMapRange", "ShaderNodeBsdfTransparent", "ShaderNodeMixShader"))
    lw.inputs["Blend"].default_value = .30
    for n, x in (("From Min", .2), ("From Max", .95), ("To Min", 1 - .94 * k), ("To Max", 1 - .45 * k)):
        ma.inputs[n].default_value = x
    t.links.new(lw.outputs["Facing"], ma.inputs["Value"])
    t.links.new(ma.outputs[0], mi.inputs[0]); t.links.new(tr.outputs[0], mi.inputs[1]); t.links.new(de, mi.inputs[2])
    t.links.new(mi.outputs[0], sal.inputs["Surface"])
    return m


def cuello(b):
    E = V.E
    k = carga(b)
    X.fondo(E, tuple(mez(np.array((.10, .11, .20)), np.array((.24, .07, .07)), k)), 1.2)
    vib = .0004 * k * np.array((math.sin(b * 41), math.cos(b * 37), 0.))
    G = lambda P: (np.asarray(P, float).reshape(-1, 3) + vib) * ESC
    (Ph, ih), (Pd, id_) = _huesos_cuello()
    hu = E.m("hue", lambda: V.tejido("hue", (.94, .86, .70), (.74, .60, .42), NQ, 0, relieve=.14, sss=.4, radio=.5, rug=.42, mojado=.4, escala=.6))
    E.malla("verc", G(Ph), ih, hu)
    E.malla("disc", G(Pd), id_, E.m("disc", lambda: V.tejido("disc", (.52, .78, .95), (.30, .54, .80), NQ, 0, relieve=.1, sss=.6, radio=.4, mojado=.8, rug=.25)))
    Q, ix, (Pm, im), g = _craneo()
    E.malla("cran", G(Q), ix, E.m("cran", lambda: X.cristal("cran", (1., .86, .66), .70)))
    E.malla("mand", G(Pm), im, hu)
    mu = E.m("mus", lambda: A4.enciende(V.tejido("mus", (.72, .085, .065), (.40, .03, .028), NQ, 0, tipo="musculo", relieve=.24, sss=.4, radio=.4, rug=.36, mojado=.7, escala=.8), 1.))
    te = E.m("tenq", lambda: V.tejido("tenq", (.96, .90, .80), (.80, .70, .58), NQ, 0, relieve=.14, sss=.4, radio=.3, rug=.3, mojado=.7))

    def musc(nom, a, z, r, pa, col, corre=.48, tendon=.12):
        a, z = np.asarray(a, float), np.asarray(z, float)
        h, ix_, u = BM.huso(a, z, r, np.asarray(pa, float), corre=corre, n=130, m=56)
        E.malla(nom, G(h), ix_, mu, u * (1, 1, 2.2), np.tile(col, (h.shape[0] * h.shape[1], 1)))
        d = uni(z - a); L = np.linalg.norm(z - a)
        for j, (o, s) in enumerate(((a, 1), (z, -1))):
            w = np.linspace(0, 1, 24)[:, None]
            E.malla(f"{nom}t{j}", G(cable(o - s * d * .003 + s * d * L * tendon * w, r * np.interp(w[:, 0], [0, .5, 1], [.42, .34, .10]), 16)[0]), cable(o + d * w, .1, 16)[2], te)
    pul = .75 + .25 * math.sin(b * math.pi * 2)
    est = lambda y, x=.034, z=-.030: v3(x, y, z)
    for s in (-1, 1):
        musc(f"ecm{s}", g(-.006, s * .051, .000), est(s * .011), .0092 * (1 + .22 * k), v3(.004, s * .007, 0), ROJO * k * pul * .50, .5)      # esternocleidomastoideo
        musc(f"ecc{s}", g(-.012, s * .050, .004), v3(.026, s * .046, -.026), .0062 * (1 + .18 * k), v3(-.002, s * .008, 0), ROJO * k * pul * .42, .45)
        p, a = _eje()
        for j, (i0, i1, y0, y1) in enumerate(((0, 4, .007, .0085), (3, 8, .0085, .006))):                                                    # flexores profundos, pegados a las vértebras
            f = lambda i: v3(math.sin(a[i]), 0, -math.cos(a[i]))
            musc(f"pro{s}{j}", p[i0] + f(i0) * .0115 + v3(0, s * y0, 0), p[i1] + f(min(i1, 8)) * .0105 + v3(0, s * y1, 0), .0036, f((i0 + i1) // 2) * .0025, VERDE * float(sua(b, 17.2, 1.6)) * (.50 + .20 * pul), .5, .16)
        for j in range(2):                                                                                                                  # escalenos
            musc(f"esc{s}{j}", p[5 - j] + v3(-.002, s * .021, 0), v3(.004 - .016 * j, s * (.050 + .008 * j), -.030), .0050, v3(0, s * .003, 0), ROJO * .12 * k, .5)
        musc(f"tra{s}", g(-.066, s * .018, .012), v3(-.030, s * .082, -.022), .0095, v3(-.006, s * .012, 0), ROJO * .10 * k, .5)
        w = np.linspace(0, 1, 60)[:, None]                                                                                                  # clavícula
        c = mez(v3(.034, s * .014, -.034), v3(-.006, s * .125, -.026), w) + v3(.012, 0, 0) * np.sin(w * np.pi * 2)
        q_, _, i_ = cable(c, .0062 + .0018 * np.cos(w[:, 0] * 2 * np.pi), 24)
        E.malla(f"clav{s}", G(q_), i_, hu)
        w2 = np.linspace(0, 1, 90)                                                                                                          # arteria y vena
        c = np.stack([np.interp(w2, [0, .5, 1], [.014, .020, .012]), s * np.interp(w2, [0, .5, 1], [.020, .024, .034]), np.interp(w2, [0, 1], [-.050, .110])], 1)
        q_, _, i_ = cable(c, .0032 * (1 + .10 * math.sin(b * math.pi * 2)), 18)
        E.malla(f"car{s}", G(q_), i_, E.m("arq", lambda: V.liso("arq", (.70, .03, .025), .25, coat=.8, sss=.3)))
        q_, _, i_ = cable(c + v3(-.003, s * .008, 0), .0042, 18)
        E.malla(f"yug{s}", G(q_), i_, E.m("veq", lambda: V.liso("veq", (.14, .06, .30), .25, coat=.8, sss=.3)))
    P, i2 = BM.huesos([[(v3(.036, -.012, -.040), v3(.036, .012, -.040), .0090, .0090), (v3(.036, 0, -.040), v3(.044, 0, -.080), .0115, .0100)]])
    E.malla("este", G(P), i2, hu)
    vi = int(round(20 * float(sua(b, 16.4, 1.6))))                          # se aclara para mostrar los músculos profundos que están detrás
    w = np.linspace(0, 1, 240)                                                                                                              # tráquea con sus anillos
    c = np.stack([np.interp(w, [0, .5, 1], [.018, .028, .040]), 0 * w, np.interp(w, [0, 1], [-.055, .098])], 1)
    q_, _, i_ = cable(c, (.0080 + .0005 * np.sin(w * 2 * np.pi * 24) * (w < .60)) * (1 - .25 * sua(w, .74, .10)), 40)
    E.malla("traq", G(q_), i_, E.m(f"traqm{vi}", lambda: vidrio(V.tejido(f"traqm{vi}", (.86, .70, .66), (.66, .44, .42), NQ, 0, relieve=.1, sss=.5, radio=.4, rug=.3, mojado=.8), vi / 20) if vi else V.tejido("traqm0", (.86, .70, .66), (.66, .44, .42), NQ, 0, relieve=.1, sss=.5, radio=.4, rug=.3, mojado=.8)))
    j = lambda x, y, z: v3(x, y, z)                                         # laringe: el escudo de adelante, el anillo de abajo y el hueso hioides
    P, i2 = BM.huesos([[(j(.034, s * .0125, .046), j(.044, s * .0010, .049), .0042, .0046) for s in (-1, 1)] + [(j(.032, s * .0130, .038), j(.040, s * .0010, .038), .0040, .0042) for s in (-1, 1)] + [(j(.030, s * .0130, .036), j(.031, s * .0130, .060), .0030, .0026) for s in (-1, 1)],
                       [(j(.030, s * .0110, .028), j(.0375, 0, .029), .0034, .0036) for s in (-1, 1)],
                       [(j(.026, s * .0200, .073), j(.044, s * .0090, .070), .0026, .0032) for s in (-1, 1)] + [(j(.044, -.0090, .070), j(.044, .0090, .070), .0036, .0036)]])
    E.malla("lari", G(P), i2, E.m(f"lari{vi}", lambda: vidrio(V.tejido(f"lari{vi}", (.72, .84, .90), (.50, .62, .70), NQ, 0, relieve=.08, sss=.6, radio=.4, rug=.28, mojado=.8), vi / 20) if vi else V.tejido("lari0", (.72, .84, .90), (.50, .62, .70), NQ, 0, relieve=.08, sss=.6, radio=.4, rug=.28, mojado=.8)))
    # chispas de cansancio en los cordones
    s_ = V.semillas(150, 5)
    mc = E.m("chq", lambda: X.luz("chq", (1., .30, .06), 4.))
    for i in range(150):
        s = 1 if i % 2 else -1
        f = (s_["z"][i] + .22 * b) % 1
        a, z = g(-.006, s * .051, .0), est(s * .011)
        u = (i * .618) % 1
        pt = mez(a, z, u) + v3(.004, s * .007, 0) * math.sin(math.pi * u) + uni(v3(1.2 * s_["r"][i], s * (.6 + s_["r"][i]), .5 * s_["v"][i])) * (.010 + .018 * f)
        bola(E, f"cq{i}", pt * ESC, .030 * math.sin(math.pi * f) * float(sua(k, .5, .4)), mc)
    # peso de la cabeza: flecha de luz que cae con la gravedad (hacia la espalda, porque está acostado)
    z = float(sua(b, 6, 18))
    an = mez(-.95, .55, z)                                                 # del costado al frente
    f = v3(.016, 0, mez(.036, .034, z)) * ESC
    d = mez(14.0, 11.6, z)
    o = f + d * v3(math.cos(an) * .98, math.sin(an), mez(.10, -.06, z))
    E.camara(o, f, (0, 0, 1), 46, np.linalg.norm(f - o) - 1.6, 11.)
    E.foco("clave", f + v3(7.5, -6.5, 6.), 1500, (1., .93, .86), 2.2, f, "AREA")
    E.foco("rell", f + v3(6, 8, -1.), 560, (.60, .72, 1.), 2.6, f, "AREA")
    E.foco("contra", f + v3(-8, 3, 6.), 1700, tuple(mez((.55, .70, 1.), (1., .40, .28), k)), 2.0, f, "AREA")
    E.foco("abajo", f + v3(3, -1, -7.), 420, (1., .60, .45), 2.0, f, "AREA")


# ---------- Cuerpo de cristal ----------
def recto(E, T, on, b):
    """Recto abdominal: dos bandas con tres cortes de tendón, del pubis a las costillas."""
    m = E.m("rec", lambda: V.tejido("rec", (.74, .085, .06), (.42, .03, .025), dens=0, tipo="musculo", relieve=.22, sss=.35, radio=.03, mojado=.5, color=True))
    n, k = 200, 40
    w = np.linspace(0, 1, n)
    u = mez(.125, T.L + .015, w)
    ten = sum(np.exp(-((w - c) / .014) ** 2) for c in (.20, .38, .56)) + np.exp(-(w / .04) ** 2) + np.exp(-((1 - w) / .07) ** 2)
    ps, cs = [], []
    a = np.linspace(0, 2 * np.pi, k + 1)
    for s in (-1, 1):
        an = np.interp(w, [0, .4, .8, 1], [.034, .032, .024, .012])
        gr = (.0065 + .0050 * on) * (1 - .55 * np.clip(ten, 0, 1))
        c = np.stack([u, s * (an + .004), np.interp(w, [0, .25, .6, 1], [.082, .086, .084, .052]) - .004 * on * np.sin(np.pi * w)], 1)
        P = c[:, None] + np.stack([0 * a, np.cos(a), 0 * a], -1)[None] * an[:, None, None] + np.stack([0 * a, 0 * a, np.sign(np.sin(a)) * np.abs(np.sin(a)) ** .6], -1)[None] * gr[:, None, None]
        ps.append((T(P.reshape(-1, 3)), tri(n, k + 1)))
        te = np.clip(ten, 0, 1)[:, None, None]
        cs.append((mez(np.array((1., 1., 1.)), np.array((1.3, 7.5, 9.)), te) * np.ones((n, k + 1, 1))).reshape(-1, 3))
    P, ix = SA.junta(ps)
    C = np.concatenate(cs) * (1 + .35 * on)
    E.malla("recto", P, ix, m, P * 6, C)
    if on > .02:                                                           # se enciende al trabajar
        for j, w0 in enumerate((.12, .30, .48, .72)):
            bola(E, f"rh{j}", T(v3(mez(.125, T.L, w0), 0, .088)), .052 * on * (.85 + .15 * math.sin(b * 6.28 + j)), E.m("rh", lambda: X.halo("rh", (.14, 1., .40), .55)))


def cuello_chico(E, q, T, g, on, b):
    """Vértebras y cordones del cuello dentro del cuerpo de cristal."""
    ce, M, t = X.marco_cabeza(q)
    h = lambda *x: ce + t * (M @ v3(*x))
    dn = uni(T(v3(-.045, 0, -.030)) - ce); lat = v3(0, 1, 0)                  # la cara mira a cámara: el cuello se ubica por el cuerpo
    at = uni(T(v3(-.03, 0, -.08)) - T(v3(-.03, 0, .06)))
    hueso = E.m("hueso2", None); m = E.m("glum", lambda: A4.enciende(V.tejido("glum", (.74, .085, .06), (.42, .03, .025), dens=0, tipo="musculo", relieve=.22, sss=.35, radio=.03, mojado=.5), 1.))
    from scipy.interpolate import CubicSpline
    pt = np.array([T(v3(-.030, 0, -.068)), T(v3(-.062, 0, -.060)), ce + t * (.90 * dn + .24 * at), ce + t * (.52 * dn + .26 * at)])
    c = CubicSpline(np.arange(4), pt)(np.linspace(.5, 3, 8))
    B, D = [], []
    for i in range(7):
        a, z = c[i], c[i + 1]
        d = z - a
        B.append([(a + d * .18, a + d * .72, .0120, .0116), (mez(a, z, .5), mez(a, z, .4) - uni(np.cross(v3(0, 1, 0), d)) * -.030, .0048, .0040), (mez(a, z, .5) - v3(0, .020, 0), mez(a, z, .5) + v3(0, .020, 0), .0042, .0042)])
    E.malla("cerv", *BM.huesos(B), hueso)
    pu = .75 + .25 * math.sin(b * 6.28)
    for s in (-1, 1):
        a, z = ce + t * (.66 * dn + s * .60 * lat + .12 * at), T(v3(-.004, s * .014, .072))
        p, i2, u = BM.huso(a, z, .0115 * (1 + .30 * g), v3(0, s * .006, 0), corre=.5, n=90, m=40)
        E.malla(f"ecb{s}", p, i2, m, u, np.tile(ROJO * (.03 + .7 * g * pu), (p.shape[0] * p.shape[1], 1)))
        a, z = c[7] + v3(0, s * .008, 0), c[1] + v3(0, s * .009, 0)
        n = uni(np.cross(c[7] - c[0], v3(0, 1, 0)))
        if n @ at > 0:
            n = -n
        p, i2, u = BM.huso(a + n * .014, z + n * .014, .0060, n * .003, corre=.5, n=80, m=30)
        E.malla(f"prb{s}", p, i2, m, u, np.tile(VERDE * (.02 + .9 * on), (p.shape[0] * p.shape[1], 1)))
    if g > .02:
        bola(E, "zon", mez(ce, q["hom"], .55) + v3(.02, 0, .03), .080 * g * (.9 + .1 * pu), E.m("zonr", lambda: X.halo("zonr", (1., .05, .02), 1.0)))


def cam_bio(b):
    if b < 34:                                                            # desde arriba y adelante: se ve el recto subir el pecho
        z = (b - 24) / 10
        f = v3(.05, -.01, .89)
        return f + v3(.62 - .22 * z, -1.42 + .10 * z, 1.12 - .20 * z), f, (-.35, 0, 1), 46
    z = (b - 34) / 22
    f = v3(.09, -.03, .98)
    return f + v3(-.10 + .34 * z, -2.2, .16), f, (0, 0, 1), 44


def biomec(b):
    E = V.E
    q = pose(b)
    g = q["g"]; on = (1 - g) * (.80 + .20 * math.sin(b * 6.28))
    tur = ("banda", "casco", "rodete")
    junto, SA.cuerpo = SA.cuerpo, A9.pierna_entera
    k = X.Cristal(X.Cristal(E, tur, (), "vrosa"), ("cue_tela", "cue_piel_a", "brazo_i", "cabeza", "oreja0", "oreja1"), ("unas", "aros"))
    E.m("vrosa", lambda: X.cristal("vrosa", (1., .22, .42), .50))
    try:
        SA.sala(k, 0, q, mez(.88, .1, g), 0., .5 * g)
    finally:
        SA.cuerpo = junto
    X.correas(E, q); X.luces(E)
    E.foco("detalle", (.2, -1.7, 1.7), 20, (1., .95, .90), .6, (.1, 0, .9), "AREA")
    T = A1.organos(0, q, 0, False, A2.esqueleto(q)[:-2])
    A2.cerebro(E, q, b, 0)
    BM.pierna(E, q)
    A3.cuadriceps(X.Cristal(E, (), ("corte", "tencua")), q, .45)
    A5.tapa(E, "tapab", q["b"])
    recto(E, T, on, b)
    cuello_chico(E, q, T, g, on, b)
    o, f, up, fov = cam_bio(b)
    E.camara(o, f, up, fov, np.linalg.norm(f - o), 80)


def puntos(b):
    if not 24 <= b < 56:
        return {}
    q = pose(b)
    pr = X.proyecta(*cam_bio(b))
    T = A1.Tronco(q)
    ce, M, t = X.marco_cabeza(q)
    return dict(g=round(q["g"], 3), cab=pr(ce), cue=pr(mez(ce, q["hom"], .55) + v3(.02, -.03, .03)), rec=pr(T(v3(.24, -.03, .09))), cos=pr(T(v3(.12, 0, .08))), pub=pr(T(v3(T.L + .01, 0, .05))), men=pr(ce + t * (M @ v3(0, -.85, .55))), hom=pr(q["hom"]), pec=pr(T(v3(.03, 0, .09))))


def tomar(b):
    if b < 6: cuarto(b)
    elif b < 24: cuello(b)
    elif b < 56: biomec(b)
    else: cuarto(b)
    V.E.cierra()


if __name__ == "__main__":
    X.principal(globals())
