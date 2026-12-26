#!/usr/bin/env python3
"""022 Brazos en correas: el viaje de la orden. Corteza motora -> médula -> nervio con mielina -> unión con el músculo -> filamentos que tiran.

Simplificado a propósito: colores, chispas y distancias no son reales; en la médula la señal pasa a una segunda neurona.
"""
import math
from functools import lru_cache

import numpy as np

import cine3d as X
import viaje_021 as A1
from cine3d import BM, F, SA, V, bola, cable, esfera, mez, onda, ruido, sua, tramo, tri, uni, v3  # noqa: F401

NOMBRE, BPM, PULSOS = "viaje_022", 120, 80
SA.COLOR.update(tela=(.13, .035, .30), media=(.10, .50, .78), ribete=(.16, .62, .90), muro=(.34, .40, .52), cuero=(.10, .06, .13), cielo=(1., .90, .78))
ELE = (.12, .55, 1.)


# ---------- Ejercicio ----------
def baja(b):
    """0 brazos hacia el techo, 1 junto a la cadera."""
    if b < 58:
        return 0.
    f = (b - 58) % 4 if b < 66 else (b - 66) % 3.5 * 4 / 3.5 if b < 73 else (b - 73) % 3.5 * 4 / 3.5
    return float(sua(f, .0, 1.6) * (1 - sua(f, 2.2, 1.75)))


def sube(b):
    return float(sua(b, 66.2, .6) * (1 - sua(b, 69.5, .6)))


def pose(b):
    k, e = baja(b), sube(b)
    x = .365 - .12 * k
    q = dict(cad=v3(x, 0, .755), hom=v3(x - .50, 0, .765), correas=True, k=k)
    for n, s in (("a", -1), ("b", 1)):
        q[n] = X.pierna_aire(q["cad"] + v3(.02, s * .085, 0), 90, 3, .02, 45)
    a = mez(math.radians(93), math.radians(4), k)
    q["bz"] = {}
    for s in (-1, 1):
        ho = q["hom"] + v3(.015 - .055 * e, s * (.165 - .015 * e), .005 + .012 * e)
        u = lambda a: v3(math.cos(a), s * (.10 * k + .02), math.sin(a))
        q["bz"][s] = X.brazo_libre(ho, ho + .247 * uni(u(a - .05)), u(a + .05), s)
    q["a_brazo"] = a
    return q


# ---------- Cerebro ----------
@lru_cache(1)
def _cerebro():
    p, _, ix = esfera(230, 320)
    p = p.reshape(-1, 3).astype(float)
    n = ruido(p * .34 + .1) + .55 * ruido(p * .62, 1)
    sur = np.exp(-(n / .17) ** 2)                               # surcos: donde el ruido cruza por cero
    r = 1 - .115 * sur - .16 * np.exp(-(p[:, 0] / .07) ** 2) * sua(p[:, 1], -.5, .4)
    q = p * r[:, None] * (.74, .60, .84)
    q[:, 1] = np.where(q[:, 1] < -.12, -.12 + (q[:, 1] + .12) * .62, q[:, 1])
    C = np.array((1., 1., 1.)) * (1 - .55 * sur)[:, None]
    return q + (0, .24, -.06), ix, C


def cerebro(E, q, b, k, giro=0.):
    c, M, t = X.marco_cabeza(q, giro)
    w = lambda p: c + t * (np.asarray(p, float) @ M.T)
    p, ix, C = _cerebro()
    m = E.m("seso", lambda: V.tejido("seso", (.90, .52, .48), (.66, .26, .25), dens=0, escala=3., vasos=.5, vaso=(.50, .03, .04), relieve=.10, sss=.5, radio=.02, mojado=.8, rug=.3, color=True))
    E.malla("cerebro", w(p), ix, m, p * 2, C)
    s, _, i2 = esfera(60, 80)
    x = s.reshape(-1, 3) * (.42, .22, .26); x = x * (1 + .035 * np.sin(x[:, 1:2] * 90)) + (0, -.20, -.46)
    E.malla("cerebelo", w(x), i2, m, x * 2)
    a, _, i3 = cable(np.stack([np.zeros(30), np.linspace(-.05, -.95, 30), np.linspace(-.22, -.42, 30)], 1), np.linspace(.14, .075, 30), 24)
    E.malla("tronco", w(a), i3, m, a * 2)
    # la chispa nace en la franja motora, arriba y al costado
    ch = w(np.array([[.42, .72, .08]]))[0]
    if k > 0:
        bola(E, "chis", ch, .010 + .006 * k, E.m("rayo", lambda: X.luz("rayo", ELE, 7.)))
        bola(E, "chih", ch, .060 * k, E.m("rayoh", lambda: X.halo("rayoh", ELE, 1.5)))
    return w, ch


GAFA = ("cabeza", "oreja0", "oreja1")


def cuarto(b):
    E = V.E
    q = pose(b)
    vid = 1.95 < b < 7
    c = X.Cristal(E, GAFA + ("banda", "casco", "rodete"), ()) if vid else E
    if vid:                                                       # el turbante sigue puesto, también de cristal pero rosa
        class Dos(X.Cristal):
            def malla(self, k, P, ix, m, U=None, C=None):
                if k in ("banda", "casco", "rodete"):
                    return self.E.malla("vid_" + k, P, ix, self.E.m("vrosa", lambda: X.cristal("vrosa", (1., .22, .42), .55)))
                return super().malla(k, P, ix, m, U, C)
        c = Dos(E, GAFA)
    g = 0. if vid or b < 7 else .10 * math.sin((b - 73) * math.pi / 3.5)
    SA.sala(c, 0, q, .85 if b > 7 else .55, g)
    X.correas(E, q); X.luces(E)
    o0, f0 = v3(1.55, -2.45, 1.75), v3(.14, 0, .97)
    if b < 7:
        k = float(max(onda(b, 2.0, .3, 2.3, .8), onda(b, 3.0, .2, 3.2, .8), sua(b, 4.0, .5)))
        if vid:
            cerebro(E, q, b, k)
        cc, M, t = X.marco_cabeza(q)
        ch = cc + t * (M @ v3(.42, .72, .08))
        z = float(sua(b, .8, 2.4)) * .72 + .28 * float(sua(b, 4.2, 1.9)) ** 1.4
        o1 = cc + v3(.10, -.34, .56)
        o = mez(o0, o1, min(1, z / .72)) if z < .72 else mez(o1, ch + uni(o1 - ch) * .20, (z - .72) / .28)
        f = mez(f0, mez(cc, ch, float(sua(b, 3.4, 1.5))), min(1, z * 1.6))
        fov = 44
    else:
        z = float(sua(b, 73, 6.6)); an = .5 * (1 - z)
        r = o0 - f0
        o, f, fov = f0 + v3(r[0] * math.cos(an) - r[1] * math.sin(an), r[0] * math.sin(an) + r[1] * math.cos(an), r[2] + .3 * math.sin(math.pi * z)), f0, 44
    L = np.linalg.norm(f - o)
    E.camara(o, f, mez((0, 0, 1.), (-.9, -.15, .25), float(sua(b, .9, 2.2))) if b < 7 else (0, 0, 1), fov, L, 60 if L > 1 else 140)


# ---------- Corteza: bosque de neuronas ----------
NN, DN = (.010, .014, .055), .055


def mat_neurona(nombre):
    """Membrana azulada con borde luminoso; el color del objeto dice cuánto brilla."""
    q = V.Nodos(nombre)
    o = q("ObjectInfo", 1)
    p = q("TexCoord", 3)
    n = q.ruido(p, 5., 3.)
    fr = q("LayerWeight", 1, Blend=.42)
    c = q.mix(q.rampa(n, .3, .7), (.20, .22, .55), (.46, .36, .72))
    b = q.b.inputs
    q.une(c, b["Base Color"]); q.une(q("Bump", Strength=.35, Distance=.05, Height=n), b["Normal"])
    b["Roughness"].default_value, b["Subsurface Weight"].default_value, b["Subsurface Scale"].default_value = .38, .4, .2
    b["Subsurface Radius"].default_value = (.5, .5, 1.)
    b["Coat Weight"].default_value = .5
    q.une(q.mix(q.rampa(fr, .15, 1.), (.02, .03, .08), o), b["Emission Color"])
    b["Emission Strength"].default_value = 1.
    return q.fin(q.b.outputs[0], NN, DN)


@lru_cache(4)
def neurona(sem, lejos=True):
    """Neurona piramidal: cuerpo en gota, dendrita larga hacia arriba, dendritas abajo y un axón que baja."""
    rg = np.random.default_rng(sem)
    ps = []

    def rama(p, d, L, r, n, grav):
        k = 16
        c = [p]
        for i in range(k):
            d = uni(d + rg.standard_normal(3) * .16 + v3(0, 0, grav) * .06)
            c.append(c[-1] + d * L / k)
        c = np.array(c)
        ps.append(cable(c, r * np.linspace(1, .55 if n else .12, k + 1), 8 if r < .05 else 14)[::2])
        if n:
            for j in range(2 + (rg.random() < .35)):
                rama(c[-1] if j < 2 else c[k // 2], uni(d + rg.standard_normal(3) * .62), L * rg.uniform(.6, .85), r * .56, n - 1, grav)
    p, _, i = esfera(40, 50)
    x = p.reshape(-1, 3).astype(float)
    a = np.clip(1.05 - .62 * np.clip(x[:, 1:2], 0, 1) ** 1.3, .2, 2)
    s = np.stack([x[:, 0] * a[:, 0] * .52, x[:, 2] * a[:, 0] * .52, x[:, 1] * .80 + .12], 1)
    s = s * (1 + .05 * ruido(s * .5))[:, None]
    ps.append((s, i[:, ::-1]))
    rama(v3(0, 0, .75), v3(0, 0, 1), 3.6, .15, 3, 1.5)
    for j in range(5):
        t = j * 1.2566 + rg.uniform(-.3, .3)
        rama(.38 * v3(math.cos(t), math.sin(t), -.55), uni((math.cos(t), math.sin(t), -.35)), 1.7, .10, 3, -.2)
    for j in range(3):
        t = j * 2.1 + rg.uniform(0, 1)
        z = rg.uniform(1.4, 3.)
        rama(v3(0, 0, z), uni((math.cos(t), math.sin(t), .5)), 1.3, .055, 2, .3)
    w = np.linspace(0, 2.2, 130)
    c = np.stack([.10 * np.sin(w * 7), .10 * np.cos(w * 5) - .1, -.55 - 11 * w], 1)
    ps.append(cable(c, np.interp(w, [0, .04, .1, 1], [.17, .10, .075, .07]), 14)[::2])
    return SA.junta(ps)


def corteza(b):
    E = V.E
    X.fondo(E, (.010, .014, .055), 1.6)
    rg = np.random.default_rng(12)
    m = E.m("neu", lambda: mat_neurona("neu"))
    lugares = [v3(0, 0, 0)]
    while len(lugares) < 46:
        c = v3(rg.uniform(-13, 13), rg.uniform(-5, 20), rg.uniform(-3.5, 3.5))
        if all(np.linalg.norm((c - d)[:2]) > 2.1 for d in lugares) and not (c[1] < 3.2 and abs(c[0]) < 9 - max(c[1], 0)):
            lugares.append(c)
    for i, c in enumerate(lugares):
        g = rg.uniform(0, 6.28)
        if i == 0:
            g0 = g
        ph = rg.uniform(0, 4)
        d = float(sum(onda(b, t0 + ph, .10, t0 + ph + .12, .8) for t0 in (4, 8, 12))) if i else float(max(onda(b, 10, .15, 10.4, 7), .5 * onda(b, 8, .1, 8.15, .6)))
        M = np.eye(4); M[:3, :3] = np.array(((math.cos(g), -math.sin(g), 0), (math.sin(g), math.cos(g), 0), (0, 0, 1))) * (1 if i == 0 else rg.uniform(.8, 1.15)); M[:3, 3] = c
        col = mez((.10, .16, .55), (.35, 1.1, 2.6), min(1, d)) * (1 + 1.2 * d)
        E.copia(f"ne{i}", (f"neu{i % 4 if i else 9}", lambda i=i: neurona(i % 4 if i else 9)), M, col, m)
    # chispas que entran por las dendritas y la que baja por el axón
    ra = E.m("rayo", lambda: X.luz("rayo", ELE, 7.))
    q = V.semillas(60, 41)
    for i in range(60):
        f = (q["z"][i] + .35 * b) % 1
        L = lugares[1 + i % 30]
        a = q["a"][i]
        P = L + (1 - f) * 2.4 * v3(math.cos(a) * .8, math.sin(a) * .8, .9 * q["v"][i] + .3)
        bola(E, f"ch{i}", P, .035 * math.sin(math.pi * f), ra)
    for i in range(16):                                           # convergen en la protagonista antes de disparar
        f = float(np.clip((b - 6.4 - .2 * i) / 2., 0, 1))
        a = i * 2.4
        P = (1 - f) * v3(2.6 * math.cos(a), 2.6 * math.sin(a), 1.8 * math.sin(i * 1.7) + 1.2)
        if 0 < f < 1:
            bola(E, f"co{i}", P, .055, ra)
    z = -.4 - 10.4 * float(sua(b, 11.2, 6.4)) ** 1.25
    if b > 9.9:
        k = onda(b, 9.9, .3, 11.2, .5)
        c = v3(.10 * math.sin((-z - .55) / 11 * 7), .10 * math.cos((-z - .55) / 11 * 5) - .1, z) if z < -.55 else v3(0, 0, 0)
        c = v3(c[0] * math.cos(g0) - c[1] * math.sin(g0), c[0] * math.sin(g0) + c[1] * math.cos(g0), c[2])   # sigue justo por adentro del axón
        c = mez(c, v3(0, 0, .1), k)
        bola(E, "her", c, .16, ra)
        bola(E, "herh", c, .85 + 1.6 * k, E.m("rayoh", lambda: X.halo("rayoh", ELE, 1.5)))
        E.foco("cam2", c + v3(0, -.5, 0), 90 + 240 * k, (.35, .65, 1.), .3)
    if b > 11:                                                    # haz de axones que bajan juntos, con sus propias señales
        def haz():
            r = np.random.default_rng(77)
            ps, u = [], np.linspace(0, 1, 140)
            for i in range(120):
                a, d = r.uniform(0, 6.28), r.uniform(2.2, 9.)
                p = v3(d * math.cos(a), d * math.sin(a), 0)
                if p[1] < 1.2 and abs(p[0]) < 5:
                    p[1] = abs(p[1]) + 1.5
                ps.append(cable(np.stack([p[0] + .22 * np.sin(u * 14 + i), p[1] + .22 * np.cos(u * 11 + 2 * i), -2.6 - r.uniform(0, 1.5) - 32 * u], 1), r.uniform(.04, .085) * np.interp(u, [0, .03], [.1, 1]), 10)[::2])
            return SA.junta(ps)
        E.copia("haz", ("haz", haz), np.eye(4), (.13, .15, .55), m)
        for i in range(46):
            a, d = i * 2.4, 2.4 + 5.5 * ((i * .618) % 1)
            y = d * math.sin(a)
            bola(E, f"hz{i}", v3(d * math.cos(a), y if y > 1.2 else abs(y) + 1.5, -3.2 - (3.4 * b + i * 1.7) % 15), .05, ra)
    zc = float(tramo(b, (6, 3.4), (10, .9), (11.4, .1), (18, -9.6)))
    d = float(tramo(b, (6, 6.6), (10, 4.2), (18, 2.5)))
    an = -.5 + .10 * (b - 6)
    o, f = v3(d * math.sin(an), -d * math.cos(an), zc + .5 + .9 * float(sua(b, 11, 4))), v3(0, 0, zc - .2 - 1.2 * float(sua(b, 11, 3)))
    E.camara(o, f, (.10 * math.sin(b * .5), 0, 1), 58, np.linalg.norm(f - o), 14.)
    E.foco("cam", o + v3(1.5, 0, 2.), 420, (.75, .72, 1.), .6)
    E.foco("contra", f + v3(-3.5, 5, 2.5), 900, (.85, .30, .95), 1.2)
    E.foco("contra2", f + v3(4., 4, -2.), 650, (.15, .50, 1.), 1.2)


# ---------- Cuerpo de cristal: el camino ----------
def esqueleto(q):
    """Huesos del brazo cercano, clavícula y escápula, para sumar a los del tronco."""
    s = -1
    ho, co, mu, u, n = q["bz"][s]
    B = []
    f = uni(co - ho)
    l = uni(np.cross(f, u) + 1e-6 * v3(0, 1, 0)) if np.linalg.norm(np.cross(f, u)) > .02 else v3(0, 1, 0)
    e = uni(np.cross(v3(0, 1, 0), f))
    c = ho + v3(.012, .012, -.004)
    B.append([(c, c + f * .004, .0225, .0225), (c + f * .012, ho + f * .06, .0170, .0110), (ho + f * .06, co - f * .035, .0105, .0105), (co - f * .035 + v3(0, 0, 0), co - f * .006 + v3(0, .010, 0), .0110, .0125), (co - f * .035, co - f * .006 - v3(0, .010, 0), .0110, .0125)])
    for y, r1, r2 in ((.0095, .0105, .0068), (-.0095, .0085, .0095)):
        a, z = co + u * .014 + v3(0, y, 0), mu - u * .010 + v3(0, y * 1.2, 0)
        B.append([(a, a + u * .03, r1, r1 * .72), (a + u * .03, z - u * .03, r1 * .66, r2 * .75), (z - u * .03, z, r2 * .8, r2)])
    w = mu + u * .006
    B.append([(w + v3(0, y, 0), w + u * .014 + v3(0, y, 0), .0080, .0080) for y in (-.012, 0, .012)])
    lat = np.cross(n, u); lat = uni(lat)
    if lat[1] < 0:
        lat = -lat
    for i, y in enumerate((-.024, -.008, .008, .023)):
        a = w + u * .024 + lat * y * .8 + n * .002
        L = (.050, .055, .056, .052)[i]
        t = a + (u + lat * y * 6) * L
        B.append([(a, t, .0050, .0044)])
        B.append([(t + u * .007, t + u * .030 + lat * y * .12, .0044, .0036)])
        B.append([(t + u * .037 + lat * y * .14, t + u * .054 + lat * y * .2, .0036, .0029)])
    es = q["hom"]
    B.append([(es + v3(-.012, -.012, .068), es + v3(-.020, -.075, .058), .0085, .0072), (es + v3(-.020, -.075, .058), ho + v3(-.012, .014, .034), .0072, .0088)])             # clavícula
    d = ho - (es + v3(.015, -.165, .005))
    a, b_, c_ = ho + v3(.004, .036, -.022), es + v3(.115, -.092, -.070) + d * .6, es + v3(-.012, -.060, -.072) + d
    B.append([(a, b_, .0100, .0062), (b_, c_, .0062, .0058), (c_, a, .0058, .0080), (mez(a, b_, .5), mez(c_, b_, .5), .0070, .0055), (mez(a, c_, .5), mez(b_, c_, .3), .0060, .0050), (a, ho + v3(-.014, .010, .024), .0080, .0072)])
    return B


@lru_cache(1)
def _w():
    return np.linspace(0, 1, 90)


def nervios(q, w):
    """Recorridos por dentro del cuerpo: cerebro -> médula, y médula -> brazo."""
    from scipy.interpolate import CubicSpline
    T = A1.Tronco(q)
    ce, M, t = X.marco_cabeza(q)
    h = lambda *x: ce + t * (M @ v3(*x))
    med = [h(.42, .72, .08), h(.20, .30, -.05), h(.02, -.05, -.22), h(0, -.75, -.38), T(v3(-.055, 0, -.066)), T(v3(.02, 0, -.067)), T(v3(.12, 0, -.066)), T(v3(.26, 0, -.062)), T(v3(.36, 0, -.066))]
    ho, co, mu, u, n = q["bz"][-1]
    f = uni(co - ho); e = uni(np.cross(v3(0, 1, 0), f))
    br = [T(v3(-.035, -.004, -.064)), T(v3(-.035, -.050, -.030)), ho + v3(.0, .050, -.006), ho + f * .05 + v3(0, .018, 0) + e * .006, ho + f * .14 + v3(0, .010, 0) + e * .010, co + v3(0, .016, 0) + e * .008, co + u * .10 + v3(0, .004, 0) - n * .002, mu + u * .01]
    g = lambda p: CubicSpline(np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(np.array(p), axis=0), axis=1))]), np.array(p))
    a, c = g(med), g(br)
    return a(np.linspace(0, a.x[-1], 160)), c(np.linspace(0, c.x[-1], 160))


def tejer(E, q, avance, brillo=1.):
    """Nervios encendidos hasta donde llegó la señal."""
    a, c = nervios(q, None)
    m0, m1 = E.m("nerv", lambda: V.liso("nerv", (.95, .80, .38), .35, coat=.6, brillo=.12)), E.m("nerv1", lambda: X.luz("nerv1", ELE, 3.5))
    E.malla("n_med", *cable(a[8:], .0050, 14)[::2], m0); E.malla("n_bra", *cable(c, np.linspace(.0040, .0026, 160), 12)[::2], m0)
    ps = []
    for s, y in ((-1, 0), (1, 0)):                                 # raíces hacia el resto del cuerpo: finitas
        T = A1.Tronco(q)
        for u in np.linspace(.0, .34, 11):
            x = np.linspace(0, 1, 14)
            ps.append(cable(T(np.stack([u + .02 * x, s * .058 * x, -.066 + .010 * x], -1)), .0014, 8)[::2])
    E.malla("n_rai", *SA.junta(ps), m0)
    P = None
    if avance is not None and 0 < avance < 2:
        cur, f = (a[:92], avance) if avance < 1 else (c, avance - 1)
        i = int(f * (len(cur) - 1))
        for k, z in (("med", a[:92] if avance >= 1 else a[:max(i, 3)]), ("bra", c[:max(i, 3)] if avance >= 1 else None)):
            if z is not None:
                E.malla("n1" + k, *cable(z, .0058 if k == "med" else .0050, 12)[::2], m1)
        P = cur[i]
        bola(E, "her", P, .010, E.m("rayo", lambda: X.luz("rayo", ELE, 7.)))
        bola(E, "herh", P, .060, E.m("rayoh2", lambda: X.halo("rayoh2", ELE, 2.4)))
    return P


class Todo(X.Cristal):
    """Cabeza, turbante, tronco y brazo cercano de cristal."""
    def malla(self, k, P, ix, m, U=None, C=None):
        if k in ("banda", "casco", "rodete"):
            return self.E.malla("vid_" + k, P, ix, self.E.m("vrosa", lambda: X.cristal("vrosa", (1., .22, .42), .55)))
        return super().malla(k, P, ix, m, U, C)


def camino(b):
    E = V.E
    q = pose(b); q["aire"] = .3
    SA.sala(Todo(E, GAFA + ("cue_tela", "brazo_i"), ("unas", "aros")), 0, q, .7, 0.)
    X.correas(E, q, (1,)); X.luces(E, .62)
    A1.organos(0, q, 0, False, esqueleto(q))
    cerebro(E, q, b, float(1 - sua(b, 18.6, .6)))
    av = float(tramo(b, (18, 0), (18.6, .02), (21.8, 1.0), (22.4, 1.04), (25.6, 1.99)))
    P = tejer(E, q, av)
    a, c = nervios(q, None)
    f = mez(v3(-.24, -.04, .86), v3(-.12, -.10, .98), float(sua(b, 21.6, 3.5)))
    an = -.10 + .05 * (b - 18)
    o = f + v3(1.12 * math.sin(an), -1.30 * math.cos(an), .42)
    E.camara(o, f, (-.45 * (1 - float(sua(b, 21.4, 3))), 0, 1), 38, np.linalg.norm(f - o), 90)


# ---------- Nervio con mielina ----------
NX, DX = (.008, .018, .048), .060
PASO = 4.2


@lru_cache(1)
def cam_ner():
    return V.Camino([(0, 0, 0), (.5, 12, .3), (-.4, 26, .8), (.3, 40, .2), (0, 56, .6), (.3, 74, 0), (0, 90, 0)])


def r_axon(z, R=.80):
    """Vainas gordas con puntas redondeadas; entre una y otra asoma el axón."""
    f = (z / PASO) % 1
    d = np.minimum(f, 1 - f) * PASO
    v = np.clip((d - .20) / .34, 0, 1)
    return np.where(d < .20, .30 + .035 * np.cos(d / .2 * np.pi), .30 + (R - .30) * np.sqrt(np.clip(1 - (1 - v) ** 2, 0, 1)) + .015 * np.sin(z * 6) * v)


def nervio(b):
    E, cam = V.E, cam_ner()
    s = float(tramo(b, (26, .6), (28, 3.), (40, 62.)))
    mi = E.m("miel", lambda: V.tejido("miel", (.92, .80, .58), (.70, .50, .34), NX, DX, relieve=.22, sss=.7, radio=.35, rug=.30, mojado=.8, escala=1.4, color=True))
    z = np.linspace(max(s - 2.2, .05), min(s + 24, 89.5), 900)
    c = cam.en(z)[0]
    # onda de luz: cada pulso prende el nodo siguiente
    n0 = (s + 5.2) / PASO                                      # nodo que está prendiéndose, delante de la cámara
    f = (z / PASO); d = np.minimum(f % 1, 1 - f % 1) * PASO
    ps, us, cs = [], [], []
    for j, (a0, R0, k) in enumerate(((None, 0, 1.), (-.25, 2.35, .85), (3.0, 2.5, .9), (3.95, 2.2, .75), (5.0, 2.4, .8), (3.4, 4.1, .9), (4.4, 4.1, .85), (5.5, 4.1, .8), (.15, 4.3, .9), (2.75, 4.5, .85))):
        cc = c if a0 is None else cam.punto(z, a0 + .06 * np.sin(z * .12 + j), R0 + .1 * np.sin(z * .2 + j))
        q, N, ix = cable(cc, r_axon(z + 1.7 * j) * k, 52 if j == 0 else 28)
        an = np.linspace(0, 6.283, q.shape[1])
        q = q + N * (.012 * np.sin(5 * an[None] + z[:, None] * 2.2) * (np.minimum(((z + 1.7 * j) / PASO) % 1, 1 - ((z + 1.7 * j) / PASO) % 1) * PASO > .3)[:, None])[..., None]
        ps.append((q.reshape(-1, 3), ix)); us.append(np.stack(np.broadcast_arrays(np.cos(an)[None] * .8 + j, np.sin(an)[None] * .8, z[:, None] * .7), -1).reshape(-1, 3))
        cs.append(np.repeat(np.where((np.minimum(((z + 1.7 * j) / PASO) % 1, 1 - ((z + 1.7 * j) / PASO) % 1) * PASO < .22)[:, None], np.array((.75, .55, .95)), np.array((1., 1., 1.)) * (1 if j == 0 else .62)), q.shape[1], 0))
    P, ix = SA.junta(ps)
    E.malla("axones", P, ix, mi, np.concatenate(us), np.concatenate(cs))
    ra, ha = E.m("rayo", lambda: X.luz("rayo", ELE, 7.)), E.m("rayoh", lambda: X.halo("rayoh", ELE, 1.5))
    na = E.m("sodio", lambda: X.luz("sodio", (1., .55, .10), 4.))
    q = V.semillas(26, 19)
    k0 = b * 2                                                  # dos saltos por pulso
    for i in range(int((s - 1) / PASO), int((s + 22) / PASO) + 1):
        zz = i * PASO
        if zz < .3 or zz > 89:
            continue
        dist = zz - (s + 4.9)
        fase = np.clip(1 - abs(dist) / PASO / .62, 0, 1)
        C, Tn, A, B = cam.en(np.array([zz]))
        if fase > 0:
            g = float(sua(fase, 0, 1))
            anillo = cable(np.stack([C[0] + .335 * (math.cos(t) * A[0] + math.sin(t) * B[0]) for t in np.linspace(0, 6.4, 40)]), .055 * g + .004, 12)
            E.malla(f"nodo{i}", *anillo[::2], ra)
            bola(E, f"nh{i}", C[0], .5 + 1.15 * g, ha)
            E.foco(f"ln{i % 3}", C[0] + .9 * B[0] + .5 * A[0], 170 * g, (.30, .62, 1.), .3)
        if -4 < dist < 14:                                       # sodio que entra solo en los nodos
            for h in range(26):
                w = (q["z"][h] + .9 * b) % 1
                a = q["a"][h]
                r = 1.5 * (1 - w) + .34 * w
                p = C[0] + r * (math.cos(a) * A[0] + math.sin(a) * B[0]) + (.55 * q["v"][h] * (1 - w)) * Tn[0]
                bola(E, f"na{i % 7}_{h}", p, .030 * math.sin(math.pi * w) * (.35 + .65 * float(fase > 0)), na)
    p, t, x, y = cam.en(np.array([s, min(s + 4.6, 89)]))
    an = 1.25 + .045 * (b - 26)
    lado = lambda i, r: r * (math.cos(an) * x[i] + math.sin(an) * y[i])
    o, f = p[0] + lado(0, 2.9), p[1] + lado(1, .0)
    E.camara(o, f, lado(0, 1.) + .25 * x[0] * math.sin(b * .6), 62, 5.0, 14.)
    X.fondo(E, (.012, .022, .075), 2.2)
    V.linterna(o, f, x[0], 330, (.95, .92, 1.), .7, .3)
    E.foco("fondo", cam.en(np.array([min(s + 15, 89)]))[0][0] + 2 * y[0], 700, (.55, .30, 1.), 1.2)


# ---------- Unión del nervio con el músculo ----------
NU, DU = (.030, .010, .030), .045


def suelo(x, y):
    """Membrana del músculo con pliegues finos justo debajo del nervio."""
    z = -.055 * (x ** 2) * .55 + .05 * ruido(np.stack([x * .10, y * .10, 0 * x], -1))
    zona = np.exp(-((x / 1.9) ** 4 + (y / 1.7) ** 4))
    pl = (.5 + .5 * np.cos(y * 2 * np.pi / .42 + 1.2 * np.sin(x * 1.3))) ** 1.6
    return z - .42 * zona - .30 * zona * (1 - pl), zona, pl


@lru_cache(1)
def _boton():
    """Terminal del nervio: bulbo aplastado que apoya sobre el músculo y un cuello que sube."""
    co = [(v3(0, 0, .95), v3(0, 0, .75), .62, .95), (v3(-.75, .1, .55), v3(.75, -.1, .55), .72, .72), (v3(0, -.55, .55), v3(0, .55, .55), .68, .68), (v3(0, 0, 1.2), v3(.15, .3, 2.4), .50, .30), (v3(.15, .3, 2.4), v3(.5, .9, 4.2), .30, .30), (v3(.5, .9, 4.2), v3(.7, 1.4, 6.5), .30, .30)]
    from scipy.ndimage import gaussian_filter
    d = .035
    lo = v3(-1.7, -1.6, -.45)
    G = SA.grilla(lo, v3(2.1, 2.2, 6.4), d)
    D = SA.campo(G, lo, d, co, .30, .4)
    D = np.maximum(D, -(G[..., 2] - .02 - .10 * (G[..., 0] ** 2 + G[..., 1] ** 2) * .3))        # abajo es plano: sigue al músculo
    return SA.malla_lisa(gaussian_filter(np.clip(D, -.4, .4), 1.6), d, lo)


def sinapsis(b):
    E = V.E
    X.fondo(E, (.020, .008, .040), 1.4)
    x, y = np.meshgrid(np.linspace(-7, 7, 420), np.linspace(-6, 9, 640), indexing="ij")
    z, zona, pl = suelo(x, y)
    est = .5 + .5 * np.sin(y * 2 * np.pi / .30)
    C = np.array((1., 1., 1.)) * (.72 + .28 * est * (1 - zona))[..., None] + zona[..., None] * np.array((.10, .25, .45))
    E.malla("suelo", np.stack([x, y, z - .15], -1).reshape(-1, 3), tri(420, 640), E.m("mus", lambda: V.tejido("mus", (.62, .10, .10), (.36, .035, .06), NU, DU, relieve=.18, sss=.5, radio=.25, rug=.4, mojado=.6, color=True)), np.stack([x, y, z], -1), C)
    golpe = float(sum(onda(b, t, .12, t + .25, .9) for t in (42, 44, 46, 48)))
    P, ix = _boton()
    E.malla("boton", P, ix, E.m("botonm", lambda: X.cristal("botonm", (.42, .50, 1.), .80)))
    ra, ha = E.m("rayo", lambda: X.luz("rayo", ELE, 7.)), E.m("rayoh", lambda: X.halo("rayoh", ELE, 1.5))
    # la señal llega por el cuello
    f = ((b - 40) / 2) % 1
    if b < 49:
        w = float(sua(f, 0, .85))
        c = mez(v3(.7, 1.4, 6.2), v3(.1, .2, 1.3), w) if w < .999 else v3(.1, .2, 1.2)
        k = 1 - float(sua(f, .8, .2))
        bola(E, "her", c, .12 * k, ra); bola(E, "herh", c, .75 * k, ha)
    # mitocondrias
    p, _, i3 = esfera(30, 40)
    for j, (c, a) in enumerate(((v3(-.45, .1, 1.05), .6), (v3(.5, -.25, 1.0), -.5), (v3(.1, .35, 1.5), 1.3))):
        q = p.reshape(-1, 3) * (.30, .12, .12) * (1 + .03 * np.sin(p.reshape(-1, 3)[:, :1] * 22))
        R = np.array(((math.cos(a), -math.sin(a), 0), (math.sin(a), math.cos(a), 0), (0, 0, 1)))
        E.malla(f"mito{j}", c + q @ R.T, i3, E.m("mito", lambda: V.tejido("mito", (.95, .42, .16), (.65, .20, .08), NU, 0, relieve=.3, sss=.5, radio=.1, mojado=.6)), q * 3)
    # vesículas llenas de acetilcolina: bajan, se funden con la membrana y la sueltan
    mv, mc = E.m("ves", lambda: V.membrana("ves", (.95, .72, .32), NU, 0, .4, .45)), E.m("ach", lambda: X.luz("ach", (1., .50, .08), 3.2))
    s = V.semillas(64, 23)
    for i in range(64):
        a, r = s["a"][i], 1.05 * s["r"][i]
        g = .105 * s["k"][i]
        ba = v3(r * math.cos(a), .85 * r * math.sin(a), .30 + .95 * s["z"][i] ** 1.2 * (1 - .5 * r))
        tur = i % 4
        t0 = 42 + 2 * tur
        sale = i < 36
        k = float(sua(b, t0 - .5, .6)) if sale else 0.
        vac = float(sua(b, t0 + .05, .35)) if sale else 0.
        pz = ba + .025 * v3(math.sin(b * 2 + i), math.cos(b * 1.7 + i), math.sin(b * 1.3 + 2 * i))
        pz[2] = pz[2] * (1 - k) + (.115 - .05 * vac) * k
        M = np.diag([g, g, g * (1 - .75 * vac), 1.]); M[:3, 3] = pz
        if vac < .98:
            E.copia(f"ve{i}", ("bola", V._mbola), M, (1, 1, 1), mv)
            bola(E, f"vn{i}", pz, g * .55 * (1 - vac), mc)
        if sale and vac > 0:
            for h in range(9):                                     # la nube cruza el espacio y toca los receptores
                an = h * 2.4 + i; w = float(np.clip((b - t0 - .1 - .05 * h) / 1.1, 0, 1))
                if 0 < w < 1:
                    e = .10 + .34 * w
                    bola(E, f"ac{i}_{h}", v3(pz[0] + e * math.cos(an) * (h % 3) / 2, pz[1] + e * math.sin(an) * (h % 3) / 2, .06 - .62 * w), .026 * math.sin(math.pi * w) ** .5, mc)
    # receptores en la cresta de los pliegues: se encienden al recibirla
    mr = E.m("rec", lambda: V.tejido("rec", (.25, .75, .70), (.10, .45, .50), NU, 0, relieve=.2, sss=.4, radio=.05, mojado=.7))
    mr2 = E.m("rec2", lambda: X.luz("rec2", (.20, 1., .75), 1. ))
    prende = float(sum(onda(b, t + .7, .2, t + 1.1, .7) for t in (42, 44, 46, 48)))
    g = np.random.default_rng(2)
    for i in range(130):
        xx = g.uniform(-1.6, 1.6); yy = round(g.uniform(-1.45, 1.45) / .42) * .42 - .42 * 1.2 * math.sin(xx * 1.3) / (2 * math.pi)
        zz = float(suelo(np.array([xx]), np.array([yy]))[0][0]) - .15
        M = np.diag([.042, .042, .066, 1.]); M[:3, 3] = (xx, yy, zz + .02)
        E.copia(f"re{i}", ("bola", V._mbola), M, (1, 1, 1), mr2 if prende > .35 + .4 * g.random() else mr)
    k = float(sua(b, 40, 9.5))
    an = -.75 + .75 * k
    d = 5.4 - 2.3 * k
    f_ = v3(.05, 0, mez(.9, .12, float(sua(b, 41, 3))))
    fin = float(sua(b, 48.8, 1.2)) ** 2
    o = f_ + v3(d * math.sin(an), -d * math.cos(an), mez(1.6, .42, float(sua(b, 41, 4))))
    o, f_ = mez(o, v3(.0, -.7, -.10), fin), mez(f_, v3(0, 1.2, -.75), fin)
    E.camara(o, f_, (0, 0, 1), 56, np.linalg.norm(v3(0, -.5, .1) - o), 14.)
    E.foco("cam", o + v3(.8, 0, 1.4), 190, (1., .90, .86), .5)
    E.foco("contra", (-3., 4., 3.), 700, (.45, .40, 1.), 1.)
    E.foco("dentro", (0, 0, 1.4), 30 + 60 * golpe, (.6, .65, 1.), .4)


# ---------- Filamentos ----------
NF, DF = (.045, .008, .012), .050
SEP = .92                                                         # distancia entre filamentos vecinos


def filamentos(b):
    """Miosina (gruesa, con cabezas) y actina (fina, doble hélice): las cabezas se enganchan, reman y las acercan."""
    E = V.E
    y = lambda t: 1.05 * float(sum(sua(b, i, .55) for i in range(50, 58)))
    corre = y(0)                                                   # cuánto se deslizó la actina hacia el centro
    mg = E.m("mio", lambda: V.tejido("mio", (.72, .08, .14), (.44, .02, .07), NF, DF, relieve=.20, sss=.45, radio=.12, rug=.34, mojado=.7, escala=1.6))
    ma = E.m("act", lambda: V.tejido("act", (.98, .66, .16), (.80, .40, .08), NF, DF, relieve=.12, sss=.5, radio=.08, rug=.34, mojado=.7))
    mh = E.m("cab", lambda: V.tejido("cab", (.96, .30, .30), (.74, .12, .16), NF, DF, relieve=.15, sss=.5, radio=.08, rug=.30, mojado=.8))
    zi = np.linspace(-8, 34, 500)
    gruesos = [(0, 0), (SEP * 1.732, 0), (SEP * .866, -SEP * 1.5), (-SEP * .866, -SEP * 1.5), (SEP * .866, SEP * 1.5)]      # los del lado de la cámara no se dibujan
    finos = sorted({(round(gx + SEP * math.cos(math.pi / 6 + i * math.pi / 3), 3), round(gz + SEP * math.sin(math.pi / 6 + i * math.pi / 3), 3)) for gx, gz in gruesos for i in range(6)})
    finos = [f for i, f in enumerate(finos) if all(math.dist(f, g) > .05 for g in finos[:i]) and all(math.dist(f, g) > .3 for g in gruesos)]
    ps = []
    for gx, gz in gruesos:
        t = np.stack([gx + 0 * zi, zi, gz + 0 * zi], -1)
        for h in range(3):
            an = zi * .9 + h * 2.094
            ps.append(cable(t + .085 * np.stack([np.cos(an), 0 * an, np.sin(an)], -1), .118, 12)[::2])
    P, ix = SA.junta(ps)
    E.malla("gruesos", P, ix, mg, P)
    # actina: dos collares de bolitas enrollados
    n = 0
    p, _, i3 = esfera(12, 16)
    bas = p.reshape(-1, 3) * .105
    centro, idx = [], []
    for k, (fx, fz) in enumerate(finos):
        if math.hypot(fx, fz) > 1.9 or (fx < -.5 and fz > .2):
            continue
        for h in range(2):
            z0 = np.arange(-6, 32, .150)
            zz = z0 + (h * .075) - (corre % .150)
            fase = (zz + corre) * .80 + h * math.pi + k
            centro.append(np.stack([fx + .082 * np.cos(fase), zz, fz + .082 * np.sin(fase)], -1))
    centro = np.concatenate(centro)
    P = (centro[:, None] + bas[None]).reshape(-1, 3)
    ix = (i3[None] + (np.arange(len(centro)) * len(bas))[:, None, None]).reshape(-1, 3)
    E.malla("actina", P, ix, ma, P)
    # cabezas: enganchan (90°), reman hacia atrás y se sueltan
    ps = []
    c0, _, ic = esfera(14, 18)
    c0 = c0.reshape(-1, 3)
    cab, cu = [], []
    j = 0
    for gi, (gx, gz) in enumerate(gruesos):
        for i in range(6):
            an = math.pi / 6 + i * math.pi / 3
            fx, fz = gx + SEP * math.cos(an), gz + SEP * math.sin(an)
            if math.hypot(fx, fz) > 1.9 or (fx < -.5 and fz > .2):
                continue
            for zz in np.arange(-3 + .155 * i + .07 * gi, 26, .93):
                j += 1
                fase = (b - 50 + .22 * math.sin(j * 2.4)) % 1 if b >= 49.7 else .9
                rema = float(sua(fase, .0, .5)); suelta = onda(fase, .55, .12, .84, .14)
                r = v3(math.cos(an), 0, math.sin(an))
                a = v3(gx, zz, gz) + r * .17
                g = mez(.45, -.50, rema * (1 - float(sua(fase, .60, .35))))
                pu = a + r * (.40 - .10 * suelta) + v3(0, g * .40 + .05, 0)
                cu.append(cable(np.stack([a, a * .55 + pu * .45 + v3(0, .05, 0), pu]), .036, 8)[::2])
                d = uni(pu - a); l = uni(np.cross(d, v3(.3, .2, .9)))
                M = np.stack([l, d, np.cross(l, d)], 1)
                cab.append(pu + d * .06 + (c0 * (.085, .165, .098)) @ M.T)
    E.malla("cuellos", *SA.junta(cu), mh)
    P = np.concatenate(cab); ix = (ic[None] + (np.arange(len(cab)) * len(c0))[:, None, None]).reshape(-1, 3)
    E.malla("cabezas", P, ix, mh, P)
    ca = E.m("calcio", lambda: X.luz("calcio", (.25, .80, 1.), 3.))
    q = V.semillas(80, 8)
    for i in range(80):
        zz = -2 + (q["z"][i] * 22 + .6 * b) % 22
        bola(E, f"ca{i}", v3(2.2 * q["r"][i] * math.cos(q["a"][i]) + .06 * math.sin(b + i), zz, 2.2 * q["r"][i] * math.sin(q["a"][i])), .022, ca)
    k = (b - 50) / 8
    X.fondo(E, (.045, .008, .014), 1.6)
    o = v3(-1.95 + .35 * k, -1.6 + 3.4 * k, 1.25 - .25 * k)
    f = v3(.15, 1.5 + 3.4 * k, -.05)
    E.camara(o, f, (.45 - .5 * k, 0, 1), 54, np.linalg.norm(v3(-.2, 1.2 + 3.4 * k, .2) - o), 14.)
    pul = onda(b % 1, .0, .15, .2, .6)
    V.linterna(o, f, (1, 0, 0), 190 + 90 * pul, (1, .94, .90), .7, .2)
    E.foco("fondo", (0, 13, 1.5), 500, (1., .35, .30), 1.)
    E.foco("contra", (2.5, 2.5, 2.), 160, (.45, .55, 1.), .5)


# ---------- Biomecánica ----------
def dorsal(q, T, k, e):
    """Dorsal ancho del lado cercano: sale de la espalda y se prende arriba en el húmero."""
    ho, co = q["bz"][-1][:2]
    f = uni(co - ho)
    fin = ho + f * .062 + v3(0, .010, -.006)
    n, m = 60, 70
    r, w = np.meshgrid(np.linspace(0, 1, n), np.linspace(0, 1, m), indexing="ij")
    u0 = .095 + .310 * r
    A = T(np.stack([u0, -.022 - .012 * r, -.088 + .0 * r], -1))
    B = T(np.stack([.10 + .15 * r ** 1.2, -.158 + .016 * r, -.070 + .085 * r], -1))
    B2 = T(np.stack([.055 + .045 * r, -.156 + 0 * r, -.030 + .050 * r], -1))
    C = fin + f * (.020 * (r[..., None] - .5))
    w_ = w[..., None]
    P = (1 - w_) ** 3 * A + 3 * (1 - w_) ** 2 * w_ * B + 3 * (1 - w_) * w_ ** 2 * B2 + w_ ** 3 * C
    fib = .62 + .38 * np.sin(r * 110 + 2 * ruido(np.stack([r, w * .4, 0 * r], -1))) ** 2
    ten = (sua(w, .90, .08) + 1 - sua(w, .0, .16)).clip(0, 1)
    col = (fib * (1 - ten))[..., None] * np.array((1., 1., 1.)) * (1 + 1.1 * k) + ten[..., None] * np.array((1.5, 5., 4.6))
    return P.reshape(-1, 3), tri(n, m), col.reshape(-1, 3)


def musculos(E, q, T, k, e):
    ho, co, mu, u, n_ = q["bz"][-1]
    f = uni(co - ho)
    nn = uni(np.cross(v3(0, 1, 0), f))                             # lado del tríceps
    P, ix, C = dorsal(q, T, k, e)
    E.malla("dorsal", P, ix, E.m("dor", lambda: A1.faja("dor", .93, 1.)), P * 10, C)
    m = E.m("gem2", lambda: V.tejido("gem2", (.74, .085, .06), (.42, .03, .025), dens=0, tipo="musculo", relieve=.22, sss=.35, radio=.03, mojado=.5, color=True))
    ten = E.m("ten2", lambda: V.tejido("ten2", (.93, .86, .74), (.78, .66, .52), dens=0, relieve=.12, sss=.4, radio=.02, escala=8., mojado=.6))
    a, z = ho + v3(.0, .028, -.018) , co - f * .060 + nn * .016
    g, i2, w = BM.huso(a, z, .0185 + .0045 * k, nn * (.020 + .004 * k), corre=.52, n=90, m=40)
    E.malla("triceps", g, i2, m, w, np.ones((g.shape[0] * g.shape[1], 3)) * (1 + .5 * k, 1 + .2 * k, 1 + .1 * k))
    c = np.array([z - f * .02 + nn * .004, z + f * .02, co + nn * .017, co + u * .018 + nn * .012])
    E.malla("tentri", *cable(np.stack([np.interp(np.linspace(0, 3, 40), range(4), c[:, i]) for i in range(3)], 1), np.interp(np.linspace(0, 1, 40), [0, .3, .8, 1], [.0010, .0062, .0056, .0030]), 18)[::2], ten)
    # deltoides posterior y trapecio superior (el que se mete cuando subís los hombros)
    a, z = ho + v3(-.006, .022, -.022), ho + f * .105 + nn * .010
    g, i2, w = BM.huso(a, z, .0150 + .002 * k, nn * .012 - v3(0, .012, 0), corre=.42, n=80, m=36)
    E.malla("deltoides", g, i2, m, w, np.ones((g.shape[0] * g.shape[1], 3)) * (.86 + .3 * k))
    for s in (-1, 1):
        h2 = q["bz"][s][0]
        a, z = T(v3(-.075, s * .020, -.052)), h2 + v3(-.012, -s * .012, .022)
        g, i2, w = BM.huso(a, z, .0125 + .008 * e, v3(-.012 - .010 * e, 0, .006), corre=.5, n=80, m=36)
        E.malla(f"trapecio{s}", g, i2, m, w, np.ones((g.shape[0] * g.shape[1], 3)) * mez((.62, .5, .5), (2.0, 1.6, 1.2), e))


def cam_bio(b):
    if b < 66:
        z = (b - 58) / 8
        f = v3(-.05, -.05, .93)
        return f + v3(.16 - .30 * z, -1.72 + .15 * z, .30), f, (-.10, 0, 1), 40
    z = (b - 66) / 7
    f = v3(-.20, 0, .84)
    return f + v3(.02 + .18 * z, -.98, 1.02), f, (-1., -.10, .25), 40


def biomec(b):
    E = V.E
    q = pose(b); q["aire"] = .3
    k, e = q["k"], sube(b)
    SA.sala(Todo(E, ("cue_tela", "brazo_i"), ("unas", "aros")) if b < 66 else X.Cristal(E, ("cue_tela", "brazo_i"), ("unas", "aros")), 0, q, .15 if e > .4 else .85, 0.)
    X.correas(E, q, (-1, 1) if b < 66 else (1,)); X.luces(E)
    E.foco("detalle", (.0, -1.3, 1.6), 13, (1., .95, .90), .5, (-.05, 0, .85), "AREA")
    T = A1.organos(0, q, 0, False, esqueleto(q))
    act = float(np.clip((baja(b) - baja(b - .05)) * 8, -.5, 1)) * .5 + .5 * k
    musculos(E, q, T, max(0, act) * (1 - .6 * e), e)
    a, c = nervios(q, None)
    E.malla("n_bra", *cable(c, np.linspace(.0040, .0026, 160), 12)[::2], E.m("nerv", lambda: V.liso("nerv", (.95, .80, .38), .35, coat=.6, brillo=.12)))
    o, f, up, fov = cam_bio(b)
    E.camara(o, f, up, fov, np.linalg.norm(f - o), 80)


def puntos(b):
    if not 18 <= b < 73:
        return {}
    q = pose(b); q["aire"] = .3
    if b < 26:
        f = mez(v3(-.24, -.04, .86), v3(-.12, -.10, .98), float(sua(b, 21.6, 3.5)))
        an = -.10 + .05 * (b - 18)
        pr = X.proyecta(f + v3(1.12 * math.sin(an), -1.30 * math.cos(an), .42), f, (-.45 * (1 - float(sua(b, 21.4, 3))), 0, 1), 38)
        a, c = nervios(q, None)
        ce, M, t = X.marco_cabeza(q)
        return dict(cerebro=pr(ce + t * (M @ v3(.1, .45, .4))), medula=pr(a[100]), nervio=pr(c[95]))
    if b < 58:
        return {}
    pr = X.proyecta(*cam_bio(b))
    T = A1.Tronco(q)
    P, _, _ = dorsal(q, T, 0, 0); P = P.reshape(60, 70, 3)
    ho, co, mu, u, n = q["bz"][-1]
    f = uni(co - ho); nn = uni(np.cross(v3(0, 1, 0), f))
    ce, M, t = X.marco_cabeza(q)
    return dict(k=round(q["k"], 3), sube=round(sube(b), 3), ang=round(math.degrees(q["a_brazo"]), 1), dorsal=pr(P[34, 34]), tri=pr(mez(ho, co, .42) + nn * .034), hombro=pr(ho), codo=pr(co), mano=pr(mu), hum=pr(mez(ho, co, .6)),
                oreja=[pr(ce + t * (M @ v3(sg * 1.0, -.25, .1))) for sg in (-1, 1)], hs=[pr(q["bz"][sg][0] + v3(-.03, -sg * .01, .05)) for sg in (-1, 1)], trap=pr(mez(T(v3(-.075, -.02, -.052)), ho, .5) + v3(-.01, 0, .02)))


def tomar(b):
    if b < 6: cuarto(b)
    elif b < 18: corteza(b)
    elif b < 26: camino(b)
    elif b < 40: nervio(b)
    elif b < 50: sinapsis(b)
    elif b < 58: filamentos(b)
    elif b < 73: biomec(b)
    else: cuarto(b)
    V.E.cierra()


if __name__ == "__main__":
    X.principal(globals())
