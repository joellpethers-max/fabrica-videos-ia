#!/usr/bin/env python3
"""027 Tríceps en correas: por qué duele dos días después. Brazo -> sarcómeros que se rompen al frenar -> células que limpian -> nervio sensible y reparación -> brazo de cristal.

Simplificado a propósito: colores y tamaños no son reales, los días pasan en segundos y hay muchas más células. El mecanismo exacto del dolor todavía se estudia.
"""
import math
from functools import lru_cache

import numpy as np

import cine3d as X
import viaje_021 as A1
import viaje_022 as A2
import viaje_024 as A4
import viaje_025 as A5
from cine3d import BM, F, SA, V, bola, cable, esfera, mez, onda, ruido, sua, tramo, tri, uni, v3  # noqa: F401

NOMBRE, BPM, PULSOS = "viaje_027", 102, 68
CAPAS = 20                                                                 # varios vidrios uno detrás del otro
SA.COLOR.update(tela=(.20, .23, .27), media=(.86, .30, .14), ribete=(1., .46, .20), muro=(.40, .46, .56), cuero=(.30, .10, .07), cielo=(1., .90, .80))
FUEGO = (1., .30, .04)


# ---------- Ejercicio ----------
def ext(b):
    """0 codo doblado, 1 brazo largo. Empujar es rápido; la vuelta se frena despacio."""
    if b < 30:
        return float(tramo(b, (0, 1.), (4.2, .10), (6, 0.)))
    if b < 58:
        return float(tramo(b, (38, .0), (39.4, .0), (41, 1.), (41.8, 1.), (45.4, 0.), (45.8, 0.), (47.1, 1.), (47.6, 1.), (48.2, .02), (48.6, .16), (49, .0), (49.8, 0.), (51.2, 1.), (52, 1.), (56.4, 0.), (58, 0.)))
    return float(tramo(b, (58, 0.), (59.4, 1.), (60.2, 1.), (63.4, 0.), (64, 0.), (65.6, 1.), (68, 1.)))


def suelta(b):
    """El error: deja que los resortes le devuelvan el brazo de golpe."""
    return float(sua(b, 47.4, .4) * (1 - sua(b, 50.0, .8)))


def pose(b):
    k, g = ext(b), suelta(b)
    x = .365 - .05 * k + .012 * g * math.sin(b * 14)
    q = dict(cad=v3(x, 0, .755), hom=v3(x - .50, 0, .765), correas=True, k=k, g=g)
    for n, s in (("a", -1), ("b", 1)):
        q[n] = X.pierna_aire(q["cad"] + v3(.02, s * .085, 0), 88, 3, .03, 45)
    a = mez(math.radians(112), math.radians(3), k)
    q["bz"] = {}
    for s in (-1, 1):
        ho = q["hom"] + v3(.015, s * .165, .005 + .020 * g)
        co = ho + .247 * uni(v3(.97, s * .20, -.06 + .10 * g))
        q["bz"][s] = X.brazo_libre(ho, co, v3(math.cos(a), s * .03, math.sin(a)), s)
    q["codo"] = 180 - math.degrees(math.acos(float(np.clip(uni(q["bz"][-1][1] - q["bz"][-1][0]) @ uni(q["bz"][-1][2] - q["bz"][-1][1]), -1, 1))))
    return q


def cuarto(b):
    E = V.E
    q = pose(b)
    fin = b > 30
    SA.sala(E, 0, q, (.85 if fin else .12), .08 * math.sin(b * math.pi / 8.5), 0.)
    X.correas(E, q); X.luces(E)
    ho, co = q["bz"][-1][:2]
    g = mez(ho, co, .62) + v3(0, -.030, -.012)
    o0, f0 = v3(1.75, -2.65, 1.75), v3(.12, 0, .90)
    if not fin:
        z = .45 * float(sua(b, .2, 2.4)) + .55 * float(sua(b, 2.8, 2.2)) ** 1.5
        o, f = mez(o0, g + v3(.03, -.17, .05), z), mez(f0, g, min(1, 1.5 * z))
        k = float(sua(b, .6, .8))                                        # la zona que duele
        bola(E, "zon", g + v3(0, .02, 0), .055 * k * (1 + .12 * math.sin(b * math.pi * 2)), E.m("zonr", lambda: X.halo("zonr", (1., .06, .03), 1.6)))
    else:
        z = float(sua(b, 58, 10)); an = .42 * (1 - z)
        w = o0 - f0
        o, f = f0 + v3(w[0] * math.cos(an) - w[1] * math.sin(an), w[0] * math.sin(an) + w[1] * math.cos(an), w[2] + .22 * math.sin(math.pi * z)), f0
    L = np.linalg.norm(f - o)
    E.camara(o, f, (0, 0, 1), 44, L, 60 if L > 1 else 130)


# ---------- Sarcómeros ----------
NS, DS = (.055, .010, .012), .055


def _hex(n, d):
    return [(d * (i + .5 * (j % 2)), d * .866 * j) for j in range(-n, n + 1) for i in range(-n, n + 1) if math.hypot(d * (i + .5 * (j % 2)), d * .866 * j) < d * n * .98]


def _gruesos():
    """Filamentos gruesos con sus cabezas: el paquete rojo del medio de cada sarcómero. Largo 1,6."""
    ps = []
    p, _, i3 = esfera(6, 8)
    p = p.reshape(-1, 3)
    for j, (x, z) in enumerate(_hex(3, .185)):
        w = np.linspace(-.80, .80, 9)
        ps.append(cable(np.stack([x + 0 * w, w, z + 0 * w], 1), .042 * np.interp(np.abs(w), [0, .7, .8], [1, 1, .25]), 9)[::2])
        for i in range(30):
            y = -.74 + 1.48 * i / 29
            if abs(y) > .12:
                a = i * 2.1 + j
                ps.append((p * (.022, .034, .022) + (x + .062 * math.cos(a), y, z + .062 * math.sin(a)), i3))
    w = np.linspace(0, 2 * np.pi, 40)                                       # línea M: cose los filamentos por el centro
    ps += [cable(np.stack([r * np.cos(w), 0 * w, r * np.sin(w)], 1), .014, 6)[::2] for r in (.18, .36, .50)]
    return SA.junta(ps)


def _disco(roto):
    """Disco Z con los filamentos finos a los dos lados. Roto: en zigzag y con los finos despeinados."""
    rg = np.random.default_rng(27 + roto)
    ps = []
    for j, (x, z) in enumerate(_hex(5, .112)):
        dy = roto * (.16 * math.sin(x * 9 + 1) + .10 * math.sin(z * 11) + rg.uniform(-.06, .06))
        for s in (-1, 1):
            w = np.linspace(0, 1.0 * (1 - .45 * roto * (rg.random() < .5)), 10)
            d = roto * rg.normal(0, .17, 2)
            c = np.stack([x + d[0] * w ** 1.6, dy + s * w, z + d[1] * w ** 1.6], 1)
            ps.append(cable(c, .021, 7)[::2])
        for x2, z2 in _hex(5, .112):                                       # la malla del disco
            if .05 < math.hypot(x2 - x, z2 - z) < .12 and (x2, z2) > (x, z) and not (roto and rg.random() < .45):
                d2 = roto * (.16 * math.sin(x2 * 9 + 1) + .10 * math.sin(z2 * 11))
                ps.append(cable(np.array([(x, dy, z), ((x + x2) / 2, (dy + d2) / 2, (z + z2) / 2), (x2, d2, z2)]), .026, 6)[::2])
    return SA.junta(ps)


@lru_cache(1)
def _fibrillas():
    rg = np.random.default_rng(5)
    r = []
    for i in range(4):                                                      # capas: la primera es la que mira la cámara
        for j in range(-4, 5):
            r.append((1.25 * i + rg.uniform(-.06, .06), 1.40 * (j + .5 * (i % 2)) + rg.uniform(-.05, .05), rg.uniform(-.09, .09), rg.uniform(0, 6.28)))
    return r


def largo(b):
    """Largo del sarcómero: cada frenada lo estira mientras tira."""
    return 2.30 + .62 * float(sum(sua(b, t, 1.9) * (1 - sua(b, t + 2.1, .9)) for t in (5.2, 8.2))) + float(tramo(b, (10.8, 0.), (13.4, .78), (17, .62)))


CRAC = 11.


def roturas():
    """(fibrilla, sarcómero, cuándo) de los que ceden: pocos, los más débiles."""
    rg = np.random.default_rng(12)
    return {(int(rg.integers(9)) + 9 * (i % 3 == 2), int(rg.integers(2, 9))): CRAC + .15 + 3.4 * max(i - 3, 0) / 24 for i in range(28)} | {(4, 4): CRAC + .1, (4, 6): CRAC + 1.6, (3, 5): CRAC + .6, (5, 5): CRAC + 2.4}


def sarcomeros(b):
    E = V.E
    X.fondo(E, NS, 1.3)
    m = E.m("sar", lambda: V.mat_globulo("sar", NS, DS))
    L = largo(b)
    s = float(tramo(b, (5, 4.), (11, 8.6), (17, 12.2)))
    ro = roturas()
    vib = .018 * math.sin(b * 47) * float(sum(onda(b, t + 1.2, .4, t + 2., .5) for t in (5.2, 8.2)) + onda(b, 10.9, .1, 11.5, .8) * 2)
    y0 = 9.                                                                 # el estirón se reparte alrededor de este punto
    ra, ha = E.m("fue", lambda: X.luz("fue", FUEGO, 6.)), E.m("fueh", lambda: X.halo("fueh", FUEGO, 1.3))
    n = 0
    luces = []
    for i, (x, z, d, g) in enumerate(_fibrillas()):
        c, s_ = math.cos(g), math.sin(g)
        G = np.array(((c, 0, s_), (0, 1, 0), (-s_, 0, c)))
        for k in range(-1, 11):
            y = y0 + (k - 4 + d) * L + vib * math.sin(i)
            if not s - 9 < y < s + 9:
                continue
            t = ro.get((i, k))
            f = 0. if t is None else float(sua(b, t, .35))
            M = np.eye(4); M[:3, :3] = G; M[:3, 3] = (x, y, z)
            if f < .5:
                E.copia(f"z{i}_{k}", ("disco", lambda: _disco(0)), M, (1.0, .47, .09), m)
            else:
                M[:3, :3] = G * (.9 + .15 * f)
                E.copia(f"zr{i}_{k}", ("discor", lambda: _disco(1)), M, mez((1., .56, .13), (1., .26, .06), .7), m)
                p = v3(x, y, z)
                h = f * math.exp(-(b - t) * .55)
                bola(E, f"hr{i}_{k}", p, .5 + .55 * h, ha)
                luces.append((h / (1 + .5 * abs(y - s)), p))
                rg = np.random.default_rng(i * 50 + k)
                for j in range(9):                                          # pedacitos que quedan sueltos
                    v = uni(rg.standard_normal(3)); r = .45 + .55 * (1 - math.exp(-(b - t) * 1.2)) * rg.uniform(.5, 1.6)
                    bola(E, f"pz{i}_{k}_{j}", p + v * r, rg.uniform(.022, .050), ra if j < 3 else m, (1., .5, .15))
            M = np.eye(4); M[:3, :3] = G; M[:3, 3] = (x + (.10 * f * math.sin(b * 3 + i)), y + L / 2 + .16 * f, z)
            E.copia(f"g{i}_{k}", ("gruesos", _gruesos), M, (.74, .045, .075), m)
            n += 1
    for j, (h, p) in enumerate(sorted(luces, key=lambda q: -q[0])[:3]):
        E.foco(f"rot{j}", p + v3(-1.0, .2, 0), 150 * h, (1., .45, .15), .3)
    q = V.semillas(90, 6)
    ca = E.m("calcio", lambda: X.luz("calcio", (.25, .80, 1.), 2.6))
    for i in range(90):
        bola(E, f"ca{i}", v3(-1.0 - 2.2 * q["r"][i], s - 6 + (q["z"][i] * 12 + .3 * b) % 12, 3.6 * q["v"][i]), .020, ca)
    gol = float(onda(b, CRAC, .08, CRAC + .1, 1.2))
    z = float(sua(b, 5, 5.5)); w = float(sua(b, 14.8, 2.2))
    o = v3(-9.5 + 4.6 * z - .5 * w, s - 2.2 + 1.6 * z, -2.6 + 1.7 * z + .25 * math.sin(b * .5)) + .06 * gol * v3(math.sin(b * 60), 0, math.cos(b * 51))
    f = v3(.2, s + .1, .25 * math.sin(b * .4))
    E.camara(o, f, (.0, 1, .34 - .30 * z), 56, np.linalg.norm(f - o) - .5, 12.)
    V.linterna(o, f, (0, 0, 1), 1250 - 550 * z, (1., .95, .90), 1.4, .5)
    E.foco("fondo", (6.5, s + 2, 2.), 1500, (1., .42, .22), 1.6)
    E.foco("cantos", (-2.2, s + 6, 5.), 700, (.55, .62, 1.), 1.)


# ---------- Un día después: la limpieza ----------
NL, DL = (.070, .022, .020), .050


def fibras(E, s, hinch, cura, haz, her, largo_=22.):
    """Fibras del músculo por fuera, con heridas abiertas (cura 0) o cerradas (1)."""
    y = np.linspace(s - 3, s + largo_, 420)
    m = E.m("fibd", lambda: V.tejido("fibd", (.60, .085, .060), (.32, .024, .022), NL, DL, tipo="musculo", relieve=.30, sss=.4, radio=.25, rug=.36, mojado=.8, escala=.5, color=True))
    ps, us, cs = [], [], []
    a = np.linspace(0, 6.283, 61)
    for i, (x, z, r) in enumerate(haz):
        c = np.stack([x + .14 * np.sin(y * .22 + i), y, z + .14 * np.cos(y * .19 + i)], 1)
        q, N, ix = cable(c, r * (1 + .05 * hinch), 60)
        C = np.ones(q.shape)
        for hx, hy, hz, t in her:
            d = np.linalg.norm((q - v3(hx, hy, hz)) * (1, .62, 1), axis=-1) + .16 * ruido(q * .33) + .09 * ruido(q * .9, 1)
            w = np.clip(1 - sua(d, .50 * t, .45), 0, 1) * (1 - cura)
            q = q - N * (w * .36)[..., None]
            bor = np.exp(-((d - .72 * t) / .14) ** 2) * (1 - cura)
            C = C * (1 - .55 * w[..., None]) + bor[..., None] * np.array((.9, 1.3, .8)) * .45
        ps.append((q.reshape(-1, 3), ix)); cs.append(C.reshape(-1, 3))
        us.append(np.stack(np.broadcast_arrays(np.cos(a)[None] * .9 + i, np.sin(a)[None] * .9, y[:, None] * .55), -1).reshape(-1, 3))
    P, ix = SA.junta(ps)
    E.malla("fibd", P, ix, m, np.concatenate(us), np.concatenate(cs))


@lru_cache(1)
def _ameba():
    p, _, ix = esfera(90, 120)
    return p.reshape(-1, 3).astype(float), ix


def ameba(E, k, c, r, b, dir_, m, mn, sem=0, chata=1.):
    """Célula de defensa: se estira hacia donde va, con pliegues y patitas que cambian."""
    p, ix = _ameba()
    d = uni(dir_)
    t = p @ d
    f = ruido(p * .115 + sem * .37 + v3(0, .022 * b, .016 * b)); h = ruido(p * .30 + sem * .11 + v3(.02 * b, 0, .025 * b), 1)
    pa = np.clip(f, 0, 1) ** 1.4 * (1.0 + .9 * np.clip(t, 0, 1))
    q = p * (r * (.86 + .75 * pa + .055 * h))[:, None] + d * (.32 * r * t * np.abs(t))[:, None]
    q[:, 2] *= chata
    E.malla(k, c + q, ix, m, p * 1.4)
    n = p * r * (.44, .40, .36); n = n * (1 + .18 * ruido(p * .3 + sem))[:, None] - d * r * .22
    E.malla(k + "n", c + n, ix, mn, p)


def celula(nombre, col, lum=.22, cuerpo=.34):
    q = V.Nodos(nombre)
    k = q.rampa(q("LayerWeight", 1, Blend=.38), .05, .95, cuerpo, .97)
    n = q.ruido(q("Attribute", 1, _attribute_name="u"), 3.4, 3.)
    b = q.b.inputs
    q.une(q.mix(q.rampa(n, .35, .7), col, tuple(min(1, c * 1.3 + .1) for c in col)), b["Base Color"])
    q.une(q("Bump", Strength=.35, Distance=.05, Height=n), b["Normal"])
    b["Roughness"].default_value, b["Coat Weight"].default_value = .24, 1.
    b["Subsurface Weight"].default_value, b["Subsurface Scale"].default_value = .5, .2
    b["Emission Color"].default_value, b["Emission Strength"].default_value = (*col, 1), lum
    return q.fin(q("MixShader", i0=k, i1=q("BsdfTransparent", Color=(.92, .96, 1.)), i2=q.b.outputs[0]), NL, DL)


PISO = [(1.86 * i, -1.0, .93) for i in range(-4, 5)] + [(1.86 * i + .93, -2.55, .93) for i in range(-5, 5)]
HER2 = ((0., 5.0, -.05, 1.), (-1.86, 8.2, -.05, .9), (1.86, 7.4, -.05, .9), (0., 10.6, -.05, 1.))


def limpieza(b):
    E = V.E
    X.fondo(E, NL, 1.2)
    fibras(E, .5, float(sua(b, 17, 8)), .0, PISO, HER2)
    mm, mk = E.m("mac", lambda: celula("mac", (.34, .60, 1.), .20, .55)), E.m("macn", lambda: V.tejido("macn", (.36, .14, .66), (.18, .05, .42), NL, DL, relieve=.25, sss=.5, radio=.2, mojado=.5, brillo=.12))
    y = np.linspace(-3, 22, 220)                                            # el capilar por donde llegan
    c = np.stack([-3.0 + .30 * np.sin(y * .6), y, .10 + .10 * np.sin(y * .9)], 1)
    E.malla("capl", *cable(c, .42 + .03 * np.sin(y * 1.1), 34)[::2], E.m("capl", lambda: V.membrana("capl", (.80, .20, .16), NL, DL, .45, .60)))
    q = V.semillas(80, 5)
    mg = E.m("gl", lambda: V.mat_globulo("gl", NL, DL))
    for i in range(80):
        n = int((q["z"][i] * 219 + 9 * b) % 219)
        M = np.eye(4); M[:3, :3] = F.giros(q["e"][i:i + 1], np.array([q["f"][i] + b]))[0] * .19
        M[:3, 3] = c[n] + .18 * v3(math.cos(q["a"][i]), 0, math.sin(q["a"][i])) * q["r"][i]
        E.copia(f"gl{i}", ("globulo", V._mglob), M, V.VIVA * 1.2, mg)
    comida = []                                                             # salen del capilar y se arrastran hasta cada herida
    for i in range(8):
        h = HER2[(0, 1, 2, 0, 1, 2, 3, 0)[i]]
        t0 = (16.2, 17., 17.4, 18.6, 20., 20.6, 21., 22.4)[i]
        z = float(sua(b, t0, 5.2))
        a = v3(-2.9, h[1] - 1.6 + .5 * (i % 3), .55)
        fin = v3(h[0] + (-.42, .1, -.1, .45, .30, .35, 0, -.05)[i], h[1] + (-.55, .4, -.4, .35, -.5, .6, 0, 1.0)[i], .26)
        p = mez(a, fin, z) + v3(.05 * math.sin(b * .9 + i), .05 * math.cos(b * .8 + i), .28 * math.sin(math.pi * z))
        k = float(sua(b, t0 - .4, 1.4))
        if k > .02:
            ameba(E, f"am{i}", p, (.50, .58, .55, .46, .50, .46, .5, .44)[i] * (.3 + .7 * k), b, (fin - a) * (1 - z) + v3(.6 * math.sin(b * .35 + i), .6 * math.cos(b * .3 + 2 * i), -.1), mm, mk, i, .72)
            comida.append((p, z))
    ra, mo = E.m("res", lambda: X.luz("res", FUEGO, 2.6)), E.m("resm", lambda: V.mat_globulo("resm", NL, DL))
    g = V.semillas(190, 40)
    for i in range(190):                                                    # restos: las células los van tragando
        h = HER2[i % 4]
        p = v3(h[0] + 1.1 * (g["r"][i] - .6), h[1] + 1.35 * g["v"][i], -.12 + .75 * g["z"][i] ** 2) + .05 * v3(math.sin(b + i), math.cos(b * .8 + i), math.sin(b * 1.2 + 2 * i))
        w = float(sua(b, 20.5 + 7.5 * g["f"][i] / 6.28, 1.5))
        if comida:
            j = min(range(len(comida)), key=lambda j: np.linalg.norm(comida[j][0] - p))
            p = mez(p, comida[j][0] + .22 * v3(math.sin(i), math.cos(i), math.sin(2 * i)), .97 * w)
        bola(E, f"re{i}", p, (.030 + .050 * abs(g["v"][i])) * (1 - .5 * w), ra if i % 3 == 0 else mo, (.95, .42, .14))
    aviso = E.m("avi", lambda: X.luz("avi", (1., .78, .25), 3.))           # señales químicas que las llaman
    g = V.semillas(170, 41)
    for i in range(170):
        h = HER2[i % 4]
        f = (g["z"][i] + .16 * b) % 1
        d = uni(v3(-.9 + .8 * math.cos(g["a"][i]), 1.6 * g["v"][i], .7 + .5 * math.sin(g["a"][i])))
        bola(E, f"av{i}", v3(h[0], h[1], 0) + d * (.2 + 2.4 * f), .020 * math.sin(math.pi * f), aviso)
    z = float(sua(b, 17, 11))
    f = mez(v3(-1.3, 5.6, .1), v3(-.3, 6.0, -.1), z)
    an = .50 - .75 * z
    d = 6.6 - 1.9 * z
    o = f + v3(d * math.sin(an), -d * math.cos(an), d * .60)
    E.camara(o, f, (.10 * math.sin(b * .4), 0, 1), 54, np.linalg.norm(f - o) - .4, 12.)
    V.linterna(o, f, (1, 0, 0), 560, (1., .95, .90), 1.4, .5)
    E.foco("fondo", (3, 15, 4.), 1500, (.50, .55, 1.), 1.6)
    E.foco("azul", (-3.5, 8, 3.), 420, (.55, .75, 1.), .8)


# ---------- Dos días después: el nervio sensible y la reparación ----------
@lru_cache(1)
def _terminal():
    """Terminaciones del nervio del dolor: un cable que se abre en hilos finos sobre las fibras. Devuelve curvas (puntos, grosor, nivel)."""
    rg = np.random.default_rng(77)
    r = []

    def rama(p, d, L, g, n):
        c = [p]
        for i in range(18):
            d = uni(d + rg.standard_normal(3) * (.13, .13, .05) + v3(-.05 * c[-1][0], 0, -.10 * (c[-1][2] - .16)))
            c.append(c[-1] + d * L / 18)
        c = np.array(c)
        r.append((c, g, n))
        if n:
            for s in (-1, 1):
                rama(c[-1], uni(d + s * v3(rg.uniform(.45, .85), 0, rg.uniform(-.1, .1)) + rg.standard_normal(3) * .15), L * rg.uniform(.58, .72), g * .66, n - 1)
    rama(v3(1.5, 12.2, 1.9), v3(-.22, -1, -.42), 3.2, .15, 4)
    return r


def dolor(b):
    E = V.E
    X.fondo(E, NL, 1.2)
    cu = float(sua(b, 34.2, 4.0))
    s = .5
    fibras(E, s, 1 - .5 * cu, cu, PISO, HER2)
    pul = float(max(onda(b, t, .10, t + .16, .75) for t in (29.6, 30.6, 31.6, 32.6, 33.6))) * (1 - .8 * float(sua(b, 34.6, 1.)))
    mn = E.m("noc", lambda: V.tejido("noc", (.98, .84, .46), (.84, .56, .20), NL, DL, relieve=.10, sss=.5, radio=.1, rug=.28, mojado=.8, color=True, brillo=.14))
    ps, cs = [], []
    ra, ha = E.m("fue", lambda: X.luz("fue", (1., .12, .05), 7.)), E.m("fueh2", lambda: X.halo("fueh2", (1., .10, .04), 1.5))
    for i, (c, g, n) in enumerate(_terminal()):
        c = c + .035 * np.stack([np.sin(c[:, 1] * 1.3 + b), 0 * c[:, 0], np.cos(c[:, 1] * 1.1 + b)], 1)
        q, _, ix = cable(c, g * np.linspace(1, .70, 19), 12)
        ps.append((q.reshape(-1, 3), ix))
        cs.append(np.tile(np.array((1., 1., 1.)) + pul * np.array((3.2, -.55, -.6)), (19 * 13, 1)))
        if n == 0:
            bola(E, f"bt{i}", c[-1], .055 + .035 * pul, ra if pul > .3 else E.m("nocb", lambda: V.tejido("nocb", (.98, .84, .46), (.84, .56, .20), NL, DL, relieve=.10, sss=.5, radio=.1, rug=.28, mojado=.8, brillo=.14)))
        for h in range(2):                                                 # la señal sube hacia el cable grueso
            f = 1 - ((b * 1.0 - n * .16 + .5 * h) % 1)
            if pul > .02 or cu < .1:
                bola(E, f"sn{i}_{h}", c[int(f * 18)], (.030 + .055 * (n == 4) + .012 * n) * (.35 + .65 * pul), ra)
    P, ix = SA.junta(ps)
    E.malla("nocis", P, ix, mn, P, np.concatenate(cs))
    for i, (c, g, n) in enumerate(_terminal()):
        if n == 0 and pul > .05:
            bola(E, f"nh{i}", c[-1], .30 * pul, ha)
    # sustancias que lo vuelven sensible
    mo = E.m("ngf", lambda: X.luz("ngf", (1., .55, .10), 3.))
    fin = np.array([c[-1] for c, _, n in _terminal() if n == 0])
    g = V.semillas(240, 50)
    for i in range(240):
        t = fin[i % len(fin)]
        f = (g["z"][i] + .20 * b) % 1
        d = uni(v3(math.cos(g["a"][i]), 1.3 * g["v"][i], math.sin(g["a"][i])))
        bola(E, f"ng{i}", t + d * (.10 + 1.25 * (1 - f)), .024 * math.sin(math.pi * f) * (1 - .75 * cu), mo)
    # células satélite: se acomodan sobre la herida y se funden con la fibra
    ms, mk = E.m("sat", lambda: celula("sat", (.35, .95, .72), .30)), E.m("satn", lambda: V.tejido("satn", (.16, .50, .46), (.06, .28, .30), NL, DL, relieve=.2, sss=.5, radio=.2, mojado=.5, brillo=.22))
    p, ix = _ameba()
    rg = np.random.default_rng(3)
    for i in range(26):
        h = HER2[(0, 1, 2, 3, 0)[i % 5]]; u1, u2, u3 = rg.uniform(-1, 1, 3)
        z = float(sua(b, 33.6 + .10 * i, 2.2)); w = float(sua(b, 36.2 + .10 * i, 2.))
        x_ = .48 * u1
        dest = v3(h[0] + x_, h[1] + .95 * u2, -.06 - .42 * x_ ** 2 - .10 * w)
        c = mez(dest + v3(.8 * math.sin(i * 2.), -1.4, 1.2), dest, z)
        k = float(sua(b, 33.2 + .10 * i, .8))
        if k < .02:
            continue
        esc = np.array((.19, .52 + .25 * w, .13 * (1 - .5 * w))) * k
        if w < .97:
            E.malla(f"sa{i}", c + p * esc * (1 + .05 * ruido(p * .16 + i))[:, None], ix, ms, p)
        bola_ = p * np.array((.095, .17, .070)) * k
        E.malla(f"san{i}", c + bola_, ix, mk, p)
    w = float(sua(b, 33.6, 2.6))
    f = mez(v3(-.25, 8.3, .25), v3(-.1, 6.2, -.4), w)
    an = -.55 + .08 * (b - 29)
    o = f + mez(v3(6.8 * math.sin(an), -6.8 * math.cos(an), 4.6), v3(5.0 * math.sin(an), -5.2 * math.cos(an), 3.4), float(sua(b, 29, 8)))
    E.camara(o, f, (.10 * math.sin(b * .3), 0, 1), 54, np.linalg.norm(f - o) - .3, 13.)
    V.linterna(o, f, (1, 0, 0), 620, (1., .95, .90), 1.4, .5)
    E.foco("fondo", (3, 15, 4.), 1500, tuple(mez((1., .42, .25), (.35, 1., .75), cu)), 1.6)
    E.foco("nerv", (0, 7.4, 1.6), 260 * pul, (1., .20, .10), .5)


# ---------- Brazo de cristal ----------
def cam_bio(b):
    z = (b - 39) / 19
    f = v3(.085, -.10, .895)
    return f + v3(.34 - .50 * z, -1.42, .20), f, (0, 0, 1), 42


def triceps(E, q, on, col):
    """Las tres cabezas del tríceps, de la escápula y el húmero al codo."""
    ho, co, mu, u, _ = q["bz"][-1]
    f = uni(co - ho); nn = uni(np.cross(v3(0, 1, 0), f)); nn = nn * (-1 if nn[2] > 0 else 1)
    lat = np.cross(f, nn)
    m = E.m("trib", lambda: A4.enciende(V.tejido("trib", (.74, .085, .06), (.42, .03, .025), dens=0, tipo="musculo", relieve=.22, sss=.35, radio=.03, mojado=.5), 1.))
    ten = E.m("ten2", lambda: V.tejido("ten2", (.93, .86, .74), (.78, .66, .52), dens=0, relieve=.12, sss=.4, radio=.02, escala=8., mojado=.6))
    fin = co - f * .058 + nn * .017
    k = q["k"]
    for i, (a, l, R, pa, c0) in enumerate(((ho - f * .012 + nn * .018, .000, .0190, .020, .50), (ho + f * .030 + nn * .012, -.016, .0165, .015, .46), (ho + f * .085 + nn * .008, .015, .0140, .012, .52))):
        g, i2, w = BM.huso(a + lat * l * .5, fin + lat * l * .35, R * (1 + .20 * k), nn * pa * (1 + .15 * k) + lat * l * .8, corre=c0, n=110, m=48)
        E.malla(f"trib{i}", g, i2, m, w, np.tile(np.array(col) * on, (g.shape[0] * g.shape[1], 1)))
    c = np.array([fin - f * .03, fin + f * .015, co + nn * .018, co + u * .020 + nn * .013])
    E.malla("tentri", *cable(np.stack([np.interp(np.linspace(0, 3, 40), range(4), c[:, i]) for i in range(3)], 1), np.interp(np.linspace(0, 1, 40), [0, .3, .8, 1], [.0010, .0072, .0062, .0030]), 18)[::2], ten)
    e = -nn                                                                 # bíceps, del otro lado, apagado
    g, i2, w = BM.huso(ho + f * .02 + e * .018, co + u * .030 + e * .006, .0165 * (1.10 - .15 * k), e * .016, corre=.52, n=100, m=44)
    E.malla("bice", g, i2, m, w, np.zeros((g.shape[0] * g.shape[1], 3)))


def biomec(b):
    E = V.E
    q = pose(b); q["aire"] = .3
    g = q["g"]
    vel = (ext(b + .12) - ext(b - .12)) / .24
    on = float(np.clip(vel * 1.4, 0, .55) + np.clip(-vel * 3.6, 0, 1.) * (1 - .9 * g) + .12)
    SA.sala(X.Cristal(E, ("cue_tela", "brazo_i"), ("unas", "aros")), 0, q, .15 if g > .4 else .85, 0.)
    X.correas(E, q, (-1, 1)); X.luces(E)
    E.foco("detalle", (.1, -1.3, 1.5), 13, (1., .95, .90), .5, (.05, 0, .85), "AREA")
    A1.organos(0, q, 0, False, A2.esqueleto(q))
    triceps(E, q, on, (1.0, .30, .04))
    for n in "ab":
        A5.tapa(E, "tapa" + n, q[n])
    if g > .05:
        co = q["bz"][-1][1]
        bola(E, "zon", co, .060 * g, E.m("zonr", lambda: X.halo("zonr", (1., .06, .03), 1.6)))
    o, f, up, fov = cam_bio(b)
    E.camara(o, f, up, fov, np.linalg.norm(f - o), 80)


def puntos(b):
    if not 39 <= b < 58:
        return {}
    q = pose(b)
    pr = X.proyecta(*cam_bio(b))
    ho, co, mu, u, _ = q["bz"][-1]
    f = uni(co - ho)
    return dict(k=round(q["k"], 3), g=round(q["g"], 3), ang=round(q["codo"], 1), hom=pr(ho), codo=pr(co), mano=pr(mu), tri=pr(mez(ho, co, .45) - v3(0, .02, .034)), v=round(ext(b + .1) - ext(b - .1), 3))


def tomar(b):
    if b < 5: cuarto(b)
    elif b < 17: sarcomeros(b)
    elif b < 29: limpieza(b)
    elif b < 39: dolor(b)
    elif b < 58: biomec(b)
    else: cuarto(b)
    V.E.cierra()


if __name__ == "__main__":
    X.principal(globals())
