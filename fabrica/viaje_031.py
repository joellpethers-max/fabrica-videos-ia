#!/usr/bin/env python3
"""031 Puente sostenido en el reformer: por qué quema el músculo. Pipo -> los vasos se aprietan entre las fibras -> adentro de la fibra se juntan residuos -> los sensores del nervio avisan -> la pausa lo lava -> cuerpo de cristal.

Simplificado a propósito: se dibujan pocas moléculas y muy grandes; el ardor lo da la mezcla (protones, lactato y ATP), no una sola.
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

NOMBRE, BPM, PULSOS = "viaje_031", 108, 72
CAPAS = 20
SA.COLOR.update(tela=(.42, .05, .03), media=(.10, .13, .20), ribete=(1., .58, .16), muro=(.30, .36, .30), cuero=(.05, .07, .10), cielo=(1., .82, .62))
FUEGO, AMBAR, AZUL, ROSA = (1., .22, .03), (1., .62, .10), (.25, .65, 1.), (1., .25, .60)


# ---------- Ejercicio ----------
def alto(b):
    """0 cadera apoyada, 1 puente arriba."""
    if b < 5:
        return .97 + .05 * math.sin(b * math.pi * 2) * float(sua(b, .2, 1.))      # pulsitos arriba: lo que quema
    if b < 61:
        return float(tramo(b, (41, 1.), (52.6, 1.), (54.6, .0), (56.4, .0), (58.6, 1.), (61, 1.)))
    return float(tramo(b, (61, 1.), (63.2, 0.), (65.6, 0.), (68.2, .97), (72, .97)))


def arquea(b):
    """El error: sube con la espalda y saca las costillas."""
    return float(sua(b, 43.4, .9) * (1 - sua(b, 48.2, 1.2)))


def arde(b):
    if b < 41:
        return float(sua(b, .3, 2.6))
    return float(tramo(b, (41, .35), (43, .5), (52, 1.), (53.6, 1.), (56.6, .10), (61, .2), (72, .2)))


def pose(b):
    k, g = alto(b), arquea(b)
    th = math.asin(.045 + .40 * k)
    d = v3(math.cos(th), 0, math.sin(th)); n = v3(-math.sin(th), 0, math.cos(th))
    hom = v3(.06, 0, .765)
    cad = hom + .50 * d + n * .0
    q = dict(cad=cad, hom=hom, carro=.56, k=k, g=g, ang=66, gira=np.stack([d, v3(0, 1, 0), n], 1), ar=arde(b))
    q["med"] = hom + .22 * d + n * (.010 - .012 * k + .040 * g)
    q["lum"] = hom + .38 * d + n * (-.002 + .052 * g)
    for m, y in (("a", -1), ("b", 1)):
        bo = SA.BARRA + (-.030, y * .085, .030)
        an = math.radians(mez(214, 220, k))
        dd = v3(math.cos(an), 0, math.sin(an))
        t = bo + .150 * dd + (-.03, 0, 0)
        h = cad + v3(.02, y * .088, 0)
        r = SA.rodilla(h, t)
        e = uni(t - r); nn = uni((e[2], 0, -e[0]))
        q[m] = dict(h=h, r=r, t=t, bola=bo, ded=bo + (.028, 0, .058), tal=t + .040 * nn + .030 * dd, e=e, nn=nn, k=.35)
    q["bz"] = {}
    for s in (-1, 1):
        ho = hom + v3(.015, s * .165, .005)
        q["bz"][s] = X.brazo_libre(ho, ho + .247 * uni(v3(.93, s * .33, -.10)), v3(.98, -s * .02, -.06), s)
    return q


def gluteo(q):
    return q["cad"] + q["gira"] @ v3(-.010, -.085, -.085)


def cuarto(b):
    E = V.E
    q = pose(b)
    fin = b > 40
    ar = q["ar"]
    SA.sala(E, 0, q, .85 if fin else .7 - .6 * ar, .08 * math.sin(b * math.pi / 9), (0 if fin else .55 * ar))
    X.luces(E)
    E.foco("bajo", (.6, -1.9, .75), 16, (1., .80, .62), .7, (.6, 0, .9), "AREA")
    c = mez(gluteo(q), mez(q["a"]["h"], q["a"]["r"], .35) + v3(.03, 0, -.03), .6)
    o0, f0 = v3(1.42, -4.35, 1.62), v3(.51, 0, .97)
    la = .5 + .5 * math.sin(b * math.pi * 2)
    if not fin:
        z = float(sua(b, 2.6, 2.3)) ** 1.5
        o0 = o0 + v3(-.25, .45, -.10) * float(sua(b, 0, 2.6))
        o, f = mez(o0, c + v3(.05, -.26, -.03), z), mez(f0, c, min(1, 1.5 * z))
        bola(E, "zon", v3(c[0], -.335, c[2]), (.095 + .012 * la) * ar + .0005, E.m("zonr", lambda: X.halo("zonr", (1., .16, .02), .85)))
        ch = E.m("chis", lambda: X.luz("chis", (1., .32, .05), 5.))        # chispas finas que suben de la zona
        g = V.semillas(26, 3)
        for i in range(26):
            u = (g["z"][i] + .55 * b) % 1
            p = c + v3(.10 * (g["r"][i] - .5) + .012 * math.sin(b * 3 + i), -.135, -.03 + .16 * u)
            bola(E, f"ch{i}", p, .0016 * ar * math.sin(math.pi * u), ch)
    else:
        z = float(sua(b, 61, 11)); an = -.30 * (1 - z)
        w = o0 - f0
        o, f = f0 + v3(w[0] * math.cos(an) - w[1] * math.sin(an), w[0] * math.sin(an) + w[1] * math.cos(an), w[2] + .2 * math.sin(math.pi * z)), f0
    L = np.linalg.norm(f - o)
    E.camara(o, f, (0, 0, 1), 46, L, 60 if L > 1 else 130)


# ---------- Los vasos entre las fibras ----------
NV, DV = (.080, .016, .014), .030


def aprieta(b):
    """Contracción: se queda apretado en la primera visita; en la segunda suelta."""
    if b < 30:
        return float(tramo(b, (5, .0), (6.2, .0), (8.4, 1.), (14, 1.)))
    return float(tramo(b, (33, 1.), (34.2, 1.), (35.8, 0.), (41, 0.)))


@lru_cache(1)
def _avance():
    x = np.arange(4, 42, .01)
    v = [(1 - aprieta(t)) ** 1.6 * (3.4 if t < 30 else 6.5) for t in x[:-1]]
    return x, np.concatenate([[0], np.cumsum(v)]) * .01


def eje(j, y):
    """Por dónde va cada capilar: serpentea entre las fibras."""
    return ((.0, -.70, .12), (-3.15, .35, .14), (3.20, .45, .13))[j][0] + .16 * np.sin(y * .55 + 2 * j), ((.0, -.70), (-3.15, .35), (3.20, .45))[j][1] + .12 * np.cos(y * .5 + j)


def vasos(b):
    E = V.E
    X.fondo(E, NV, 1.2)
    k = aprieta(b); lava = b > 30
    y = np.linspace(-12, 12, 340); a = np.linspace(0, 6.283, 49)
    vi = .010 * k * math.sin(b * 37)
    m = E.m("fibv", lambda: A4.enciende(V.tejido("fibv", (.62, .080, .058), (.34, .024, .022), NV, DV, tipo="musculo", relieve=.32, sss=.4, radio=.2, rug=.36, mojado=.8, escala=.5), 1.))
    ps, us, cs = [], [], []
    for i, (x, z, r) in enumerate(((-1.62, .20, 1.12), (1.62, .25, 1.12), (0, 1.35, 1.05), (-4.75, .9, 1.15), (4.8, 1.0, 1.15), (-3.0, 2.3, 1.1), (3.0, 2.4, 1.1), (0, 3.4, 1.1), (-6.8, 2.4, 1.2), (6.8, 2.5, 1.2))):
        q, _, ix = cable(np.stack([x + vi + .06 * np.sin(y * .3 + i), y, z + .05 * np.cos(y * .3 + i)], 1), r * (1 + .20 * k + .008 * np.sin(y * 2 + i)), 48)
        ps.append((q.reshape(-1, 3), ix))
        us.append(np.stack(np.broadcast_arrays(np.cos(a)[None] * .9 + i, np.sin(a)[None] * .9, y[:, None] * (.62 + .10 * k)), -1).reshape(-1, 3))
        cs.append(np.tile(np.array(FUEGO) * .11 * k, (q.shape[0] * 49, 1)))
    P, ix = SA.junta(ps)
    E.malla("fibv", P, ix, m, np.concatenate(us), np.concatenate(cs))
    mc = E.m("capv", lambda: A6.membr("capv", (1., .42, .34), .70, .24, .10, .20))
    mg = E.m("glv", lambda: V.mat_globulo("glv", NV, DV))
    av = float(np.interp(b, *_avance()))
    g = V.semillas(120, 8)
    for j in range(3):
        cx, cz = eje(j, y)
        R = (.50, .40, .40)[j] * (1 - .62 * k * (.80 + .20 * np.sin(y * .9 + j)))
        q, _, ix = cable(np.stack([cx, y, cz], 1), R, 36)
        E.malla(f"capv{j}", q, ix, mc)
        for i in range(17 if j == 0 else 12):
            n = 40 * j + i
            L = 24.
            yy = -12 + ((i + .5 * g["z"][n]) / (17 if j == 0 else 12) * L + av * (1. if j != 1 else -1.)) % L
            x_, z_ = eje(j, yy)
            rr = float(np.interp(yy, y, R))
            M = np.eye(4); M[:3, :3] = F.giros(g["e"][n:n + 1], np.array([g["f"][n] + av * .5]))[0] * .30
            es = min(1., rr / .33)                                            # se afina para pasar
            M[:3, :3] = np.diag([es, 1 + .35 * (1 - es), es]) @ M[:3, :3]
            M[:3, 3] = (x_, yy, z_)
            E.copia(f"gv{j}_{i}", ("globulo", V._mglob), M, V.VIVA * mez(1.35, .55, k * (0 if lava else 1)), mg)
    # residuos entre las fibras: se juntan si no hay corriente; cuando vuelve, entran al capilar y se van
    h = V.semillas(260, 21)
    mm = [E.m(f"re{t}", lambda t=t: X.luz(f"re{t}", (FUEGO, AMBAR, ROSA)[t], 3.)) for t in range(3)]
    for i in range(260):
        yy = 9.5 * h["v"][i]
        sg = 1 if i % 2 else -1
        x0 = sg * (.62 + .22 * h["r"][i] + .15 * k); z0 = -.55 - .55 * h["z"][i]
        if lava:
            u = float(sua(b, 35. + 2.8 * h["r"][i], 1.3))
            y2 = yy + max(0., av - float(np.interp(35.6 + 2.8 * h["r"][i], *_avance()))) * u
            cx, cz = eje(0, y2)
            p = mez(v3(x0, yy, z0), v3(cx + .22 * math.sin(i), y2, cz + .22 * math.cos(i)), u)
            on = 1.
        else:
            on = float(sua(b, 8.2 + 4.8 * ((i * .618) % 1), .8))
            p = v3(x0 + sg * .35 * (1 - on), yy, z0 + .5 * (1 - on))
        if abs(p[1]) < 11 and on > .01:
            bola(E, f"rs{i}", p + .03 * v3(math.sin(b * 1.7 + i), math.cos(b * 1.3 + i), 0), (.036 + .022 * h["r"][i]) * on, mm[i % 3])
    if lava:
        z = (b - 33) / 8; an, d = .40 - .55 * z, 9.4 + .8 * z; f = v3(0, .3 + .6 * z, .0)
    else:
        z = float(sua(b, 5, 9)); an, d = -.55 + .70 * z, 12.2 - 4.6 * float(sua(b, 5.5, 6)); f = v3(0, .2, -.1)
    o = f + v3(d * math.sin(an), -1.4 + 1.6 * z, -d * math.cos(an))
    E.camara(o, f, (.12 * math.sin(b * .4), 1, 0), 54, np.linalg.norm(f - o) - .7, 9.)
    V.linterna(o, f, (1, 0, 0), 1050, (1., .95, .90), 1.5, .6)
    E.foco("cantos", (5.5, 6, -3.5), 900, tuple(mez((.45, .65, 1.), (1., .45, .15), k)), 1.)
    E.foco("fondo", (-5, -6, -2.5), 800, (1., .42, .24), 1.4)


# ---------- Adentro de la fibra ----------
NI, DI = (.020, .040, .075), .055


def acum(b):
    """Cuánto residuo hay adentro de la fibra."""
    return float(tramo(b, (14, .04), (16, .10), (22.5, 1.), (26, 1.)))


@lru_cache(1)
def _mito():
    """Mitocondria: cápsula y, adentro, los pliegues donde usa el oxígeno. Largo 2 a lo largo de y."""
    p, _, ix = esfera(60, 80)
    x = p.reshape(-1, 3)
    t = np.clip(x[:, 2], -1, 1)
    fu = np.stack([x[:, 0] * .42, t * 1.0 + .0, x[:, 1] * .42], 1) * (1 + .05 * ruido(x * .7))[:, None]
    fu[:, 0] += .10 * np.sin(fu[:, 1] * 2.)
    ps = []
    for i in range(9):
        y0 = -.80 + .20 * i
        R = .36 * math.sqrt(max(.05, 1 - y0 ** 2))
        w = np.linspace(-1, 1, 40)
        sg = 1 if i % 2 else -1
        c = np.stack([sg * R * .16 + R * .80 * w + .10 * math.sin(y0 * 2.), y0 + .055 * np.sin(w * 7 + i), np.full(40, 0.)], 1)
        r1, r2 = .032, R * .62
        a = np.linspace(0, 6.283, 25)
        q = c[:, None] + np.stack(np.broadcast_arrays(0 * a[None], (r1 * np.cos(a))[None], (r2 * np.sin(a))[None] * np.sqrt(np.clip(1 - (w[:, None] * .95) ** 2, .02, 1))), -1)
        ps.append((q.reshape(-1, 3), tri(40, 25)))
    return fu, ix, *SA.junta(ps)


def sitio(i):
    rg = np.random.default_rng(i + 50)
    return rg.uniform(0, 6.28), rg.uniform(.8, 1.15), rg.uniform(.45, 1.25) * (-1) ** i


def camino(b):
    return float(tramo(b, (14, 0.), (25.5, 15.)))


def adentro(b):
    """Pasillo entre las cuerdas que se contraen: mitocondrias, y residuos que aparecen más rápido de lo que se van."""
    E = V.E
    k = acum(b)
    X.fondo(E, tuple(mez((.012, .050, .085), (.110, .030, .010), k)), 1.3)
    s = camino(b)
    y = np.linspace(s - 4, s + 26, 420); a = np.linspace(0, 6.283, 37)
    pul = .5 + .5 * math.sin(b * math.pi)
    m = E.m("mio", lambda: A4.enciende(V.tejido("mio", (.72, .16, .14), (.42, .05, .06), NI, DI, tipo="musculo", relieve=.35, sss=.4, radio=.2, rug=.36, mojado=.8, escala=.9), 1.))
    rg = np.random.default_rng(31)
    ps, us, cs = [], [], []
    for i in range(-6, 7):
        for j in range(-6, 7):
            x, z = 1.36 * (i + .5 * (j % 2)) + rg.uniform(-.1, .1), 1.20 * j + rg.uniform(-.1, .1)
            d = math.hypot(x, z)
            if not 2.05 < d < 6.2:
                continue
            c = np.stack([x + .14 * np.sin(y * .22 + z), y, z + .14 * np.cos(y * .2 + x)], 1)
            q, _, ix = cable(c, .55 * (1 + .05 * np.sin(y * 5.6) + .03 * pul), 36)
            ps.append((q.reshape(-1, 3), ix))
            us.append(np.stack(np.broadcast_arrays(np.cos(a)[None] * .8 + i, np.sin(a)[None] * .8 + j, y[:, None] * .42), -1).reshape(-1, 3))
            cs.append(np.tile(np.array(FUEGO) * (.02 + .10 * k), (q.shape[0] * 37, 1)))
    P, ix = SA.junta(ps)
    E.malla("mio", P, ix, m, np.concatenate(us), np.concatenate(cs))
    ma = E.m("mitoa", lambda: A6.membr("mitoa", (.35, 1., .66), .66, .30, .10, .16))
    col = mez(np.array((.30, 1.4, .75)), np.array((.55, .28, .08)), k)
    mi = E.m("mitob", lambda: A4.enciende(V.tejido("mitob", (.30, .85, .52), (.12, .50, .34), NI, DI, relieve=.15, sss=.5, radio=.1, rug=.3, mojado=.8), .7))
    fu, ixf, cr, ixc = _mito()
    ox = E.m("oxi", lambda: X.luz("oxi", AZUL, 3.5))
    for i in range(16):
        an, d, inc = sitio(i)
        an = i * 2.05 + an * .12
        c = v3(1.62 * d * math.cos(an), 2.6 + 1.75 * i, 1.62 * d * math.sin(an))
        if not s - 2 < c[1] < s + 24:
            continue
        e = .92 * (1 + .03 * math.sin(b * 2 + i))
        ci, si = math.cos(inc), math.sin(inc)
        g = np.array(((ci, -si, 0), (si, ci, 0), (0, 0, 1.)))
        gi = np.array(((math.cos(an), 0, -math.sin(an)), (0, 1, 0), (math.sin(an), 0, math.cos(an)))) @ g
        E.malla(f"mia{i}", c + (fu * e) @ gi.T, ixf, ma)
        E.malla(f"mib{i}", c + (cr * e) @ gi.T, ixc, mi, cr * 2, np.tile(col * (.7 + .3 * math.sin(b * 3 + i)), (len(cr), 1)))
        for h in range(5):                                                   # oxígeno que entra: cada vez menos
            u = (b * .5 + h / 5 + i * .3) % 1
            di = uni(v3(math.sin(h * 2.3 + i), .7 * math.cos(h * 1.7), math.cos(h * 2.9 + i)))
            bola(E, f"ox{i}_{h}", c + di * (1.35 * (1 - u) + .15), .050 * math.sin(math.pi * u) * (1 - .92 * k), ox)
    mm = [E.m(f"ri{t}", lambda t=t: X.luz(f"ri{t}", (FUEGO, AMBAR, ROSA)[t], 4.5)) for t in range(3)]
    h = V.semillas(620, 77)
    for i in range(620):
        q0 = (i * .618034) % 1
        on = float(np.clip((k - q0 * .97) / .06, 0, 1))
        if on < .01:
            continue
        yy = s + .9 + 17 * h["z"][i]
        r = .55 + 1.35 * math.sqrt(h["r"][i]); an = h["a"][i] + .12 * math.sin(b * .6 + i)
        bola(E, f"ri{i}", v3(r * math.cos(an), yy, r * math.sin(an)) + .10 * v3(math.sin(b * 1.9 + i), math.sin(b * 1.5 + 2 * i), math.cos(b * 1.7 + i)), (.030 + .034 * h["r"][(i * 7) % 620]) * on, mm[i % 3])
    o = v3(.22 * math.sin(b * .5), s, .18 * math.cos(b * .45)); f = v3(.30 * math.sin(b * .33), s + 5, .25 * math.cos(b * .4))
    E.camara(o, f, (.25 * math.sin(b * .2), 0, 1), 74, 4.2, 13.)
    V.linterna(o, f, (1, 0, 0), 150, (1., .95, .90), .5, .2)
    E.foco("fondo", (0, s + 19, 0), 900, tuple(mez((.20, .75, 1.), (1., .32, .06), k)), 1.2)
    E.foco("medio", (0, s + 7, .6), 160 * k + 30, tuple(mez((.35, .90, .80), (1., .35, .08), k)), .6)


# ---------- Los sensores del nervio ----------
NA, DA = (.085, .020, .012), .026


def alarma(b):
    return float(tramo(b, (25.5, .05), (27.2, .15), (29.4, 1.), (33, 1.)))


@lru_cache(1)
def _fase_a():
    x = np.arange(25, 34, .01)
    return x, np.concatenate([[0], np.cumsum([.3 + 1.9 * alarma(t) for t in x[:-1]])]) * .01


def sensores(b):
    """Puntas del nervio entre las fibras: cada una tiene receptores que se abren con la mezcla."""
    E = V.E
    X.fondo(E, NA, 1.2)
    k = alarma(b); fa = float(np.interp(b, *_fase_a()))
    A7.fibras(E, .5, .5 + .3 * k, 1., A7.PISO, ())
    mn = E.m("noc", lambda: A4.enciende(V.tejido("noc", (.98, .84, .46), (.84, .56, .20), NA, DA, relieve=.10, sss=.5, radio=.1, rug=.28, mojado=.8), 1.))
    ps, cs = [], []
    fin = []
    for i, (c, g, n) in enumerate(A7._terminal()):
        c = c + .035 * np.stack([np.sin(c[:, 1] * 1.3 + b), 0 * c[:, 0], np.cos(c[:, 1] * 1.1 + b)], 1)
        q, _, ix = cable(c, g * np.linspace(1, .72, 19), 14)
        ps.append((q.reshape(-1, 3), ix))
        L = (n + 1 - np.linspace(0, 1, 19)) * .32                             # de las puntas al cable grueso
        cs.append(np.repeat((.05 + (.3 + 3. * k) * np.exp(-(((L - fa) % 1 - .5) / .12) ** 2))[:, None] * np.array((1., .34, .05)), 15, 0))
        if n == 0:
            fin.append((c[-1], uni(c[-1] - c[-3])))
    P, ix = SA.junta(ps)
    E.malla("noc", P, ix, mn, P, np.concatenate(cs))
    pu, ha = E.m("rec", lambda: V.liso("rec", (.30, .62, .95), .3, coat=1., sss=.3, brillo=.25)), E.m("rech", lambda: X.halo("rech", (1., .30, .04), 1.1))
    pe = E.m("recp", lambda: X.luz("recp", (1., .45, .08), 5.))
    mm = [E.m(f"rn{t}", lambda t=t: X.luz(f"rn{t}", (FUEGO, AMBAR, ROSA)[t], 3.6)) for t in range(3)]
    for i, (c, d) in enumerate(fin):
        bola(E, f"pt{i}", c, .105, E.m("ptn", lambda: V.tejido("ptn", (.98, .84, .46), (.84, .56, .20), NA, DA, relieve=.10, sss=.5, radio=.1, rug=.28, mojado=.8, brillo=.1)))
        x = uni(np.cross(d, v3(.2, .3, 1))); y = np.cross(d, x)
        for j in range(6):                                                    # receptores: compuertas alrededor de la punta
            a = j * 1.047
            p = c + (x * math.cos(a) + y * math.sin(a)) * .105 + d * .02 * (-1) ** j
            on = float(sua(b, 27.0 + .25 * j + .07 * i, .5))
            bola(E, f"rc{i}_{j}", p, .036 + .010 * on, pe if on > .5 else pu)
        l = math.exp(-(((.0 - fa) % 1 - .5) / .16) ** 2)
        bola(E, f"rh{i}", c, .42 * k * (.45 + .55 * l) + .001, ha)
    g = V.semillas(330, 13)
    for i in range(330):
        c, d = fin[i % len(fin)]
        f = (g["z"][i] + .30 * b) % 1
        di = uni(v3(math.cos(g["a"][i]), 1.4 * g["v"][i], .8 * math.sin(g["a"][i]) + .35))
        on = float(np.clip((k + .12 - (i * .618) % 1) / .1, 0, 1))
        bola(E, f"rn{i}", c + di * (.13 + 1.5 * (1 - f)), (.022 + .016 * g["r"][i]) * math.sin(math.pi * f) ** .7 * on, mm[i % 3])
    z = float(sua(b, 25.5, 8))
    f = mez(v3(.60, 9.0, .35), v3(-.35, 9.2, .45), z)
    an = .60 - .80 * z; d = 5.6 - 1.3 * z
    o = f + v3(d * math.sin(an), -d * math.cos(an), d * .95) + .02 * k * v3(math.sin(b * 33), 0, math.cos(b * 29))
    E.camara(o, f, (.10 * math.sin(b * .4), 0, 1), 54, np.linalg.norm(f - o) - .3, 11.)
    V.linterna(o, f, (1, 0, 0), 600, (1., .95, .90), 1.4, .5)
    E.foco("fondo", (3, 15, 4.), 1600, tuple(mez((.40, .60, 1.), (1., .36, .10), k)), 1.6)
    E.foco("nerv", (0, 7.6, 1.8), 200 * k, (1., .35, .08), .6)


# ---------- Cuerpo de cristal ----------
def cam_bio(b):
    z = (b - 41) / 20
    f = v3(.62, -.03, 1.06)
    return f + v3(-.30 + .55 * z, -2.62, .10), f, (0, 0, 1), 46


def biomec(b):
    E = V.E
    q = pose(b); q["aire"] = .4 + .4 * math.sin(b * .9) * (b > 50)
    g, ar, k = q["g"], q["ar"], q["k"]
    on = k * (1 - .72 * g)
    junto, SA.cuerpo = SA.cuerpo, A9.pierna_entera
    try:
        SA.sala(X.Cristal(E, ("cue_tela", "cue_piel_a", "cue_media_a", "brazo_i"), ("unas", "aros", "aros_a")), 0, q, mez(.8, .15, max(g, .6 * ar * k)), 0., .4 * g)
    finally:
        SA.cuerpo = junto
    X.luces(E)
    E.foco("detalle", (.6, -1.9, 1.0), 20, (1., .95, .90), .6, (.55, 0, 1.0), "AREA")
    T = A1.organos(0, q, 0, False, A2.esqueleto(q))
    BM.pierna(E, q)
    A3.cuadriceps(X.Cristal(E, (), ("corte", "tencua", "isquio")), q, .30 * on)
    ca = np.array((1., .16, .02)) * (.08 + .85 * ar) * on
    A8.isquios(E, q, ca)
    R = q["gira"]
    m = E.m("glum", lambda: A4.enciende(V.tejido("glum", (.74, .085, .06), (.42, .03, .025), dens=0, tipo="musculo", relieve=.22, sss=.35, radio=.03, mojado=.5), 1.))
    z = q["a"]; d = uni(z["r"] - z["h"])
    for i, (a0, z0, r, pa) in enumerate(((v3(-.060, -.040, -.060), .150, .040, v3(-.004, -.012, -.030)), (v3(-.082, -.070, -.024), .120, .030, v3(-.010, -.026, -.016)))):
        h, i2, u = BM.huso(q["cad"] + R @ a0, z["h"] + d * z0 + v3(0, -.016, -.010), r * (1 + .14 * on), R @ pa, corre=.46, n=110, m=48)
        E.malla(f"glut{i}", h, i2, m, u, np.tile(ca, (h.shape[0] * h.shape[1], 1)))
    w = np.linspace(0, 1, 90)
    for sg in (-1, 1):                                                     # erectores: trabajan de más si arquea
        c = T(np.stack([mez(.02, T.L - .02, w), sg * (.026 + .006 * np.sin(np.pi * w)), -.098 - .004 * np.sin(np.pi * w)], -1))
        h, N, ix = cable(c, .0015 + .0125 * np.sin(np.pi * w ** .8) ** .6 * (1 + .2 * g), 30)
        an = np.linspace(0, 6.283, 31)
        U = np.stack(np.broadcast_arrays(np.cos(an)[None], np.sin(an)[None], w[:, None] * .9), -1)
        E.malla(f"erec{sg}", h.reshape(-1, 3), ix, m, U.reshape(-1, 3), np.tile(np.array((1., .07, .02)) * (.02 + .9 * g), (h.shape[0] * h.shape[1], 1)))
    if g > .03:
        bola(E, "zon", T(v3(T.L - .10, 0, -.055)), .070 * g, E.m("zonr", lambda: X.halo("zonr", (1., .05, .02), .8)))
    A5.tapa(E, "tapab", q["b"])
    # vasos del glúteo y el muslo: la sangre se frena mientras sostiene y vuelve a correr en la pausa
    from scipy.interpolate import CubicSpline
    f = d; at = v3(f[2], 0, -f[0])
    p = np.array([T(v3(T.L - .20, -.012, -.030)), T(v3(T.L - .06, -.030, -.030)), z["h"] + v3(-.010, .0, -.030), z["h"] + f * .16 + at * .040, z["r"] - f * .06 + at * .034, z["r"] + z["e"] * .10 + z["nn"] * .020, z["t"] - z["e"] * .06 + z["nn"] * .016])
    u = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))])
    c = CubicSpline(u, p)(np.linspace(0, u[-1], 220))
    E.malla("art", *cable(c, .0070 * (1 - .35 * on * np.exp(-((np.linspace(0, 1, 220) - .38) / .16) ** 2)), 16)[::2], E.m("art", lambda: A6.membr("art", (1., .10, .06), .70, .55, .22, .3)))
    gr = E.m("grs", lambda: X.luz("grs", (1., .16, .08), 5.))
    s = V.semillas(40, 4); av = float(np.interp(b, *_corre()))
    for i in range(40):
        n = int(((s["z"][i] + av) % 1) * 219)
        bola(E, f"gr{i}", c[n] + .003 * v3(math.sin(i), math.cos(i), 0), .0046, gr)
    o, f, up, fov = cam_bio(b)
    E.camara(o, f, up, fov, np.linalg.norm(f - o), 80)


@lru_cache(1)
def _corre():
    x = np.arange(40, 62, .01)
    return x, np.concatenate([[0], np.cumsum([.05 + .30 * (1 - alto(t)) for t in x[:-1]])]) * .01


def puntos(b):
    if not 41 <= b < 61:
        return {}
    q = pose(b)
    pr = X.proyecta(*cam_bio(b))
    T = A1.Tronco(q); z = q["a"]
    f = uni(z["r"] - z["h"]); at = v3(f[2], 0, -f[0])
    return dict(g=round(q["g"], 3), k=round(q["k"], 3), ar=round(q["ar"], 3), hom=pr(q["hom"]), cad=pr(z["h"]), rod=pr(z["r"]), glu=pr(q["cad"] + q["gira"] @ v3(-.045, -.09, -.075)), isq=pr(z["h"] + f * .22 + at * .062), lum=pr(T(v3(T.L - .10, 0, -.10))), pie=pr(z["tal"]))


def tomar(b):
    if b < 5: cuarto(b)
    elif b < 14: vasos(b)
    elif b < 25.5: adentro(b)
    elif b < 33: sensores(b)
    elif b < 41: vasos(b)
    elif b < 61: biomec(b)
    else: cuarto(b)
    V.E.cierra()


if __name__ == "__main__":
    X.principal(globals())
