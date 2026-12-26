#!/usr/bin/env python3
"""025 Remo sentado: por qué a la noche medís menos. Espalda -> disco entre dos vértebras -> gel con agua -> el agua sale de día y vuelve de noche -> cómo come el disco -> cuerpo de cristal.

Simplificado a propósito: tamaños y colores no son reales y el paso del día a la noche se muestra en segundos.
"""
import math
from functools import lru_cache

import numpy as np

import cine3d as X
import viaje_021 as A1
import viaje_022 as A2
import viaje_023 as A3
import viaje_024 as A4
from cine3d import BM, F, SA, V, bola, cable, esfera, mez, onda, ruido, sua, tramo, tri, uni, v3  # noqa: F401

NOMBRE, BPM, PULSOS = "viaje_025", 84, 56
SA.COLOR.update(tela=(.05, .10, .30), media=(.90, .88, .86), ribete=(.55, .80, 1.), muro=(.62, .60, .56), cuero=(.36, .30, .25), cielo=(1., .94, .84))
GIRA = np.array(((0., 0, 1), (0, 1, 0), (-1, 0, 0)))             # del cuerpo acostado al cuerpo sentado
AGUA = (.10, .55, 1.)


# ---------- Ejercicio ----------
def rema(b):
    """0 manos junto al pecho, 1 brazos estirados al frente."""
    f = b % 4
    return float(sua(f, .1, 1.5) * (1 - sua(f, 2.0, 1.8)))


def hunde(b):
    """El error: se desploma y saca el cuello."""
    return float(sua(b, 39.6, 1.0) * (1 - sua(b, 43.6, 1.3)))


def crece(b):
    return float(sua(b, 43.8, 1.6) * (1 - sua(b, 51., 3.)))


def pose(b):
    k, s, a = rema(b), hunde(b), crece(b)
    x = .02 - .035 * k
    cad = v3(x, 0, .755)
    hom = v3(x + .020 + .150 * s + .02 * k, 0, 1.262 + .016 * a - .070 * s)
    q = dict(cad=cad, hom=hom, carro=.56 - .035 * k, correas=True, k=k, s=s, gira=GIRA, alza=math.radians(80 + 14 * s))
    q["lum"] = cad + v3(.018 - .085 * s, 0, .125 - .006 * s)
    q["med"] = cad + v3(.004 - .060 * s, 0, .305 - .030 * s)
    for n, y in (("a", -.075), ("b", .075)):
        h = cad + v3(.02, y * 1.05, .0)
        q[n] = X.pie(dict(h=h, r=h + v3(.428, .004 * np.sign(y), .010), t=h + v3(.838, .006 * np.sign(y), -.020), k=.4), 18)
    q["bz"] = {}
    for g in (-1, 1):
        ho = hom + v3(.012, g * .160, -.012 + .030 * s)
        co = ho + .247 * uni(mez(v3(-.30, g * .30, -.92), v3(.93, g * .12, -.36), k))
        q["bz"][g] = X.brazo_libre(ho, co, mez(v3(.93, -g * .12, .30), v3(.99, -g * .02, -.03), k), g)
    return q


def cuarto(b):
    E = V.E
    q = pose(b)
    fin = b > 30
    SA.sala(E, 0, q, .9 if fin else .75, .06 * math.sin(b * math.pi / 7))
    X.correas(E, q); X.luces(E)
    esp = q["lum"] + v3(-.02, 0, .02)
    o0, f0 = v3(2.05, -3.30, 1.75), v3(.25, 0, 1.0)
    if not fin:                                                            # rodea a Pipo y entra por la espalda
        z = float(sua(b, .6, 3.4)); an = -1.62 * z
        w = o0 - f0
        o = f0 + v3(w[0] * math.cos(an) - w[1] * math.sin(an), w[0] * math.sin(an) + w[1] * math.cos(an), w[2]) * (1 - .45 * z)
        y = float(sua(b, 2.4, 1.6)) ** 1.4
        o, f = mez(o, esp + v3(-.30, -.08, .05), y), mez(f0, esp, min(1, .5 * z + y))
    else:
        z = float(sua(b, 50, 6)); an = -.35 * (1 - z)
        w = o0 - f0
        o, f = f0 + v3(w[0] * math.cos(an) - w[1] * math.sin(an), w[0] * math.sin(an) + w[1] * math.cos(an), w[2] + .2 * math.sin(math.pi * z)), f0
    L = np.linalg.norm(f - o)
    E.camara(o, f, (0, 0, 1), 44, L, 60 if L > 1 else 130)


# ---------- El disco entre dos vértebras ----------
ND, DD = (.045, .020, .040), .012


def borde(a, r=1.):
    """Contorno del cuerpo de la vértebra visto desde arriba: riñón ancho, chato atrás."""
    x, y = np.cos(a), np.sin(a)
    return np.stack([3.6 * r * np.sign(x) * np.abs(x) ** .88, 2.65 * r * y - .42 * np.clip(y, 0, 1) ** 2 * np.exp(-(x / .55) ** 2) * r], -1)      # y > 0 es la parte de atrás


def vertebra(sg, z0):
    """Cuerpo con cintura, platillos planos y labio en el borde; atrás, el arco. sg: 1 arriba, -1 abajo."""
    n, m = 150, 261
    w = np.linspace(0, 1, n); a = np.linspace(0, 2 * np.pi, m)
    # perfil: centro del platillo -> borde -> cintura -> hacia afuera de cuadro
    r = np.interp(w, [0, .28, .315, .345, .40, .55, .75, 1], [0, .93, .985, 1., .985, .86, .82, .97])
    z = np.interp(w, [0, .24, .285, .315, .345, .42, 1], [.20, .10, .02, .0, .07, .45, 5.2])
    from scipy.ndimage import gaussian_filter1d
    r, z = gaussian_filter1d(r, 1.6, mode="nearest"), gaussian_filter1d(z, 1.6, mode="nearest"); r[0] = 0
    A, R = np.meshgrid(a, r, indexing="xy")
    xy = borde(A, 1.) * R[..., None]
    Z = np.repeat(z[:, None], m, 1)
    P = np.concatenate([xy, Z[..., None]], -1)
    P = P + (.10 * ruido(P * .13) + .035 * ruido(P * .5, 1))[..., None] * np.array((.7, .7, .25)) * np.clip(R, 0, 1)[..., None]
    P[..., 2] = z0 + sg * P[..., 2]
    return P.reshape(-1, 3), tri(n, m)[:, ::-sg], P.reshape(-1, 3) * .6


ABRE = (-2.75, -.62)                                                    # sector abierto hacia la cámara, para ver las capas y el centro


def alto(b):
    """Altura del disco: baja con el peso de cada brazada y vuelve."""
    return 2.05 - .34 * float(sum(onda(b, t, .5, t + .8, .8) for t in (6, 8, 10)))


def disco(b):
    E = V.E
    X.fondo(E, ND, 1.)
    h = alto(b); ab = 1 + .10 * (2.05 - h) / .34
    hueso = E.m("hue", lambda: V.tejido("hue", (.93, .90, .82), (.80, .74, .62), ND, DD, vasos=.10, vaso=(.62, .30, .22), relieve=.26, sss=.12, radio=.25, rug=.42, mojado=.6, escala=1.3))
    for k, sg in (("va", 1), ("vb", -1)):
        P, ix, U = vertebra(sg, sg * h / 2)
        E.malla(k, P, ix, hueso, U)
        a = np.linspace(0, 2 * np.pi, 180)                               # platillo de cartílago
        rr = np.linspace(.002, 1, 40)
        A, R = np.meshgrid(a, rr, indexing="xy")
        Q = np.concatenate([borde(A, .93) * R[..., None], (sg * (h / 2 + .20 - .11 * R ** 3 - .06))[..., None]], -1)
        E.malla("pl" + k, Q.reshape(-1, 3), tri(40, 180), E.m("pla", lambda: V.tejido("pla", (.78, .84, .88), (.60, .68, .74), ND, DD, relieve=.06, sss=.7, radio=.4, rug=.18, mojado=1.)), Q.reshape(-1, 3))
    # anillo: capas de fibras cruzadas, abiertas adelante
    mf = E.m("ani", lambda: V.tejido("ani", (.95, .90, .82), (.84, .72, .60), ND, DD, relieve=.10, sss=.15, radio=.15, rug=.28, mojado=.9, color=True))
    ps, cs = [], []
    for c in range(9):
        r = .97 - .052 * c
        n = int(150 * r)
        w = np.linspace(0, 1, 16)
        tw = .36 * (1 if c % 2 else -1)
        a0, a1 = ABRE[0] - .10 * c + .75, ABRE[1] + .10 * c - .75
        for i in range(n):
            a = 2 * np.pi * i / n + tw * (w - .5)
            am = 2 * np.pi * i / n - 2 * np.pi
            am = am + 2 * np.pi if am < -np.pi else am
            if a0 < am < a1:                                                    # escalera de capas en el corte
                continue
            pan = 1 + (.075 * ab + .55 * (ab - 1)) * np.sin(np.pi * w)
            xy = borde(a, r) * pan[:, None]
            z = (w - .5) * (h + .06 * r)
            ps.append(cable(np.concatenate([xy, z[:, None]], 1), .050, 7)[::2])
            cs.append(np.tile(np.array((1., 1., 1.)) * ((1.06, 1.0, .94) if c % 2 else (.90, .78, .66)), (16 * 8, 1)))
    E.malla("anillo", *SA.junta(ps), mf, None, np.concatenate(cs))
    # núcleo: gel brillante que se aplasta y se ensancha
    p, _, i3 = esfera(110, 150)
    p = p.reshape(-1, 3).astype(float)
    s2 = np.sign(p) * np.abs(p) ** (.80, .80, .72)
    q = s2 * (1.72 * ab, 1.18 * ab, h / 2 * .90) * (1 + .05 * ruido(p * .30 + .02 * b))[:, None] + (0, .10, 0)
    E.malla("nucleo", q, i3, E.m("nuc", gel))
    s = V.semillas(110, 15)
    ma = E.m("agu", lambda: X.luz("agu", AGUA, 3.))
    for i in range(110):
        a, r = s["a"][i] + .1 * b, .92 * s["r"][i]
        z = (s["z"][i] - .5) * h * .72 * math.sqrt(max(1 - r * r, .05))
        bola(E, f"ga{i}", v3(1.66 * ab * r * math.cos(a), .10 + 1.12 * ab * r * math.sin(a), z), .022 + .022 * abs(s["v"][i]), ma)
    z = float(sua(b, 4, 8.))
    an = tramo(b, (4, -.62), (9.5, .25), (12.2, .05))
    d = float(tramo(b, (4, 19.), (7.4, 10.5), (10.2, 7.0), (12.2, 2.1)))
    f = mez(v3(0, -.4, .05), v3(0, .1, 0), z)
    o = f + d * v3(math.sin(an), -math.cos(an), .26 * (1 - z) + .02)
    E.camara(o, f, (.10 * math.sin(b * .5), 0, 1), 52, max(np.linalg.norm(f - o) - 1.2, .8), 14.)
    V.linterna(o, f, (1, 0, 0), 1700 * min(1, d / 11), (1., .96, .90), 1.4, .6)
    E.foco("fondo", (6.5, 5.5, 3.5), 1500, (.45, .60, 1.), 1.5)
    E.foco("contra", (-7.5, -1., 2.), 900, (1., .66, .45), 1.)
    E.foco("gel", (0, .1, 0), 60, (.35, .70, 1.), .8)


def gel():
    q = V.Nodos("nuc")
    fr = q("LayerWeight", 1, Blend=.40)
    k = q.rampa(fr, .05, .95, .34, .95)
    b = q.b.inputs
    b["Base Color"].default_value, b["Roughness"].default_value, b["Coat Weight"].default_value = (.30, .62, .95, 1), .08, 1.
    b["Subsurface Weight"].default_value, b["Subsurface Scale"].default_value = .5, .4
    b["Emission Color"].default_value, b["Emission Strength"].default_value = (.10, .42, .95, 1), .40
    return q.fin(q("MixShader", i0=k, i1=q("BsdfTransparent", Color=(.72, .88, 1.)), i2=q.b.outputs[0]), ND, DD)


# ---------- Adentro del gel ----------
def noche(b):
    return float(sua(b, 21.2, 2.2))


@lru_cache(3)
def cepillo(sem):
    """Proteoglicano: un eje con cientos de pelitos, como un cepillo de botella. Largo 1 a lo largo de y."""
    rg = np.random.default_rng(sem)
    w = np.linspace(-1, 1, 60)
    eje = np.stack([.10 * np.sin(w * 2.6 + sem), w * 3.2, .10 * np.cos(w * 2.1 + sem)], 1)
    ps = [cable(eje, .055, 10)[::2]]
    for i in range(420):
        t = rg.uniform(-.98, .98)
        c = np.array([np.interp(t, w, eje[:, k]) for k in range(3)])
        a = i * 2.39996
        d = v3(math.cos(a), rg.uniform(-.25, .25), math.sin(a))
        L = rg.uniform(.55, .82) * (1 - .35 * abs(t) ** 3)
        u = np.linspace(0, 1, 7)
        l = np.cross(d, (0, 1., 0))
        ps.append(cable(c + d * L * u[:, None] + l * .10 * np.sin(u[:, None] * 4 + i), .017 * (1 - .35 * u), 6)[::2])
    return SA.junta(ps)


def nucleo(b):
    """Red fina de colágeno y cepillos que retienen agua: de día el peso la exprime, de noche vuelve."""
    E = V.E
    n = noche(b)
    seco = float(tramo(b, (12, 0.), (14.4, 0.), (15.4, .35), (16.2, .28), (17.2, .62), (18.0, .55), (19.2, 1.), (21.4, 1.), (26, .0)))
    tar = float(sua(b, 13.6, 5.4))                                         # de la mañana al atardecer
    col = mez(mez((.040, .095, .150), (.150, .055, .030), tar), (.006, .012, .055), n)
    X.fondo(E, tuple(col), 1.5)
    ap = v3(1 + .04 * seco, 1 + .02 * seco, 1 - .42 * seco)
    NB, DB = (.040, .045, .090), .040                                 # fijo: los materiales se crean una sola vez por máquina
    mc = E.m("cep", lambda: V.tejido("cep", (.62, .80, .96), (.36, .52, .86), NB, DB, relieve=.08, sss=.7, radio=.2, rug=.30, mojado=.7, brillo=.16))
    rg = np.random.default_rng(6)
    for i in range(40):
        c = v3(rg.uniform(-6.5, 6.5), rg.uniform(-1, 16), rg.uniform(-5, 5))
        if math.hypot(c[0], c[2]) < 1.75:
            c = c * v3(1, 1, 1) + 1.9 * uni(v3(c[0] + .01, 0, c[2]))
        a, e = rg.uniform(-.8, .8), rg.uniform(-.5, .5)
        R = np.array(((math.cos(a), -math.sin(a), 0), (math.sin(a), math.cos(a), 0), (0, 0, 1))) @ np.array(((1, 0, 0), (0, math.cos(e), -math.sin(e)), (0, math.sin(e), math.cos(e))))
        M = np.eye(4); M[:3, :3] = ap[:, None] * R * (1 - .13 * seco); M[:3, 3] = c * ap + .06 * v3(math.sin(b * .6 + i), 0, math.cos(b * .5 + i))
        E.copia(f"ce{i}", (f"cepi{i % 3}", lambda i=i: cepillo(i % 3)), M, (1, 1, 1), mc)
    ps = []
    w = np.linspace(0, 1, 50)
    for i in range(70):                                                    # colágeno: hilos finos sueltos
        a, z = rg.uniform(-8, 8, 2), rg.uniform(-6, 6, 2)
        c = np.stack([mez(a[0], a[1], w) + .4 * np.sin(w * 7 + i), rg.uniform(1, 16) + 5 * (w - .5) * rg.uniform(-1, 1), mez(z[0], z[1], w) + .4 * np.cos(w * 6 + i)], 1)
        if np.min(np.hypot(c[:, 0], c[:, 2])) > 1.1:
            ps.append(cable(c * ap, .028, 7)[::2])
    E.malla("hilos", *SA.junta(ps), E.m("hil", lambda: V.tejido("hil", (.92, .82, .78), (.72, .58, .62), NB, DB, relieve=.05, sss=.6, radio=.1, rug=.35, mojado=.5)))
    # agua: gotas abrazadas a los cepillos; con el peso se escapan y a la noche vuelven
    ma, mh = E.m("agu2", lambda: X.luz("agu2", AGUA, 2.6)), E.m("aguh2", lambda: A3.gota())
    q = V.semillas(330, 61)
    for i in range(330):
        a, r = q["a"][i], 1.05 + 4.6 * q["r"][i]
        p = v3(r * math.cos(a), -1 + 15 * (q["f"][i] / 6.283), r * math.sin(a) * .9)
        va = i % 10 < 5                                                       # buena parte se queda: el disco nunca se seca del todo
        sal = seco * (0 if va else 1) * (1.0 + .8 * abs(q["v"][i]))
        k = sal ** 1.4
        p = p * ap + (0 if va else 1) * .5 * np.sin(b * 1.9 + i) * v3(.2, .1, .1) + v3(p[0] * .35, 2.0 * q["v"][i], 5.5 * np.sign(p[2])) * k + .07 * v3(math.sin(b * 1.3 + i), math.cos(b + 2 * i), math.sin(b * 1.7 + 3 * i))
        g = (.055 + .085 * abs(q["v"][i])) * (1 - .15 * seco)
        if math.hypot(p[0], p[2]) > .75:
            bola(E, f"gt{i}", p, g, mh if i % 3 else ma)
    s = float(tramo(b, (12, -2.4), (20, 3.0), (26, 7.0)))
    o, f = v3(.22 * math.sin(b * .6), s, .15 * math.cos(b * .7)), v3(.5 * math.sin(b * .4), s + 4.5, .1)
    E.camara(o, f, (.25 * math.sin(b * .3), 0, 1), 78, 4., 12.)
    V.linterna(o, f, (1, 0, 0), 105 * (1 - .45 * n), tuple(mez(mez((1., .97, .92), (1., .70, .42), tar), (.55, .70, 1.), n)), .8, .3)
    E.foco("arriba", (0, s + 5, 6.), 700 * (1 - .4 * n), tuple(mez(mez((.80, .92, 1.), (1., .48, .18), tar), (.35, .50, 1.), n)), 1.6)
    E.foco("fondo", (1.5, s + 12, -2.), 600, tuple(mez(mez((.70, .85, 1.), (1., .40, .20), tar), (.45, .40, 1.), n)), 1.4)


# ---------- Cómo come el disco ----------
NP, DP = (.055, .022, .055), .042


@lru_cache(1)
def _asas():
    """Capilares del hueso que terminan en asa debajo del platillo."""
    rg = np.random.default_rng(12)
    r = []
    for i in range(34):
        x, y, a = rg.uniform(-6, 6), rg.uniform(-3.5, 11), rg.uniform(0, 3.14)
        if any(math.hypot(x - c[0, 0], y - c[0, 1]) < 1.15 for c in r):
            continue
        w = np.linspace(0, 1, 90)
        an = np.pi * w
        d = v3(math.cos(a), math.sin(a), 0) * .34
        z = -.62 - .3 * rg.random()
        c = np.stack([x + d[0] * -np.cos(an), y + d[1] * -np.cos(an), z - 5.5 * np.clip(np.abs(w - .5) * 2 - .25, 0, 1) - .34 * (1 - np.sin(an))], 1)
        c[:, 0] += .16 * np.sin(c[:, 2] * 1.6 + i); c[:, 1] += .16 * np.cos(c[:, 2] * 1.4 + i)
        r.append(c)
    return r


def platillo(b):
    """Los capilares llegan hasta el borde del disco; el oxígeno y el azúcar siguen solos, flotando."""
    E = V.E
    X.fondo(E, NP, 1.3)
    x, y = np.meshgrid(np.linspace(-9, 9, 260), np.linspace(-6, 16, 320), indexing="ij")
    z = .10 * ruido(np.stack([x, y, 0 * x], -1) * .07) + .035 * ruido(np.stack([x, y, 0 * x], -1) * .22, 1)
    E.malla("cartp", np.stack([x, y, z], -1).reshape(-1, 3), tri(260, 320), E.m("cap", lambda: X.cristal("cap", (.62, .86, 1.), .55)), np.stack([x, y, z], -1))
    mv = E.m("asa", lambda: V.membrana("asa", (.86, .16, .13), NP, DP, .45, .35))
    q = V.semillas(400, 17)
    mg = E.m("gp", lambda: V.mat_globulo("gp", NP, DP))
    n = 0
    for j, c in enumerate(_asas()):
        E.malla(f"asa{j}", *cable(c, .135, 18)[::2], mv)
        for h in range(7):
            w = (h / 7 + .16 * b + .13 * j) % 1
            i = int(w * 89)
            M = np.eye(4); M[:3, :3] = F.giros(q["e"][n:n + 1], np.array([q["f"][n] + b]))[0] * .105; M[:3, 3] = c[i]
            E.copia(f"gpo{n}", ("globulo", V._mglob), M, mez(V.VIVA, V.OSCURA, w) * 1.4, mg); n += 1
    mo, ma = E.m("oxi", lambda: X.luz("oxi", (.25, .75, 1.), 4.)), E.m("azu", lambda: X.luz("azu", (1., .62, .10), 3.4))
    A = _asas()
    for i in range(300):                                                    # difusión: suben a los saltitos y se van perdiendo
        c = A[i % len(A)][45]
        f = (q["z"][i] + .11 * b) % 1
        a = q["a"][i]
        h = f ** .8 * 4.6
        p = c + v3(.55 * f ** .5 * math.cos(a) * 1.7, .55 * f ** .5 * math.sin(a) * 1.7, h) + .06 * v3(math.sin(5 * b + i), math.cos(4.3 * b + 2 * i), math.sin(4.7 * b + 3 * i))
        bola(E, f"nu{i}", p, .050 * math.sin(math.pi * min(1, f * 1.02)) ** .5, mo if i % 2 else ma)
    # células del disco esperando la comida
    mc, mn = E.m("cel", lambda: V.membrana("cel", (.66, .84, 1.), NP, DP, .5, .70)), E.m("celn", lambda: V.tejido("celn", (.95, .50, .62), (.70, .22, .40), NP, DP, relieve=.3, sss=.6, radio=.15, mojado=.6, brillo=.15))
    for i, c in enumerate(((-1.7, 1.6, 2.5), (1.5, 2.8, 3.0), (-.5, 5.0, 2.3), (2.9, 5.8, 2.4), (-3.4, 5.2, 3.3), (.9, 8.2, 3.2), (-2.2, 9., 2.4), (4.4, 9., 3.4))):
        c = v3(*c) + .10 * v3(math.sin(b * .8 + i), 0, math.cos(b * .7 + 2 * i))
        M = np.eye(4) ; M[:3, :3] = np.diag((.62, .56, .44)); M[:3, 3] = c
        E.copia(f"cd{i}", ("bola", V._mbola), M, (1, 1, 1), mc)
        bola(E, f"cn{i}", c + v3(.05, 0, .02), .24, mn)
    s = (b - 26) / 5
    o, f = v3(-1.3 + .9 * s, -5.6 + 2.0 * s, -.9 + 3.0 * float(sua(s, 0, 1))), v3(.1, 2.4 + 1.2 * s, -.35 + 1.7 * float(sua(s, 0, 1)))
    E.camara(o, f, (.12 * math.sin(b * .5), 0, 1), 62, np.linalg.norm(v3(-1.7, 1.6, 1.) - o), 12.)
    V.linterna(o, f, (1, 0, 0), 230, (1., .95, .90), .9, .4)
    E.foco("fondo", (0, 12, 4.), 900, (.40, .60, 1.), 1.6)
    E.foco("abajo", (0, 3, -3.2), 420, (1., .30, .18), 1.2)


# ---------- Cuerpo de cristal ----------
def esqueleto(q):
    return A2.esqueleto(q)[:-2]                                        # brazo; clavícula y omóplato van aparte porque el tronco está parado


def tapa(E, k, z):
    """Corte del muslo donde termina el short de cristal: músculo por grupos alrededor del hueso."""
    f = uni(z["r"] - z["h"]); ar = uni((-f[2], 0, f[0])); lat = v3(0, 1, 0)
    p = np.stack(np.meshgrid(np.linspace(0, 1, 30), np.linspace(0, 2 * np.pi, 91), indexing="ij"), -1).reshape(-1, 2)
    y = p[:, :1] * .0795
    P = (z["h"] + z["r"]) / 2 + f * .003 + y * np.cos(p[:, 1:]) * lat + y * np.sin(p[:, 1:]) * ar - f * .006 * np.sqrt(np.clip(1 - p[:, :1] ** 6, 0, 1))
    bo = (p[:, 0] > .90)[:, None] | (np.abs(np.sin(p[:, 1:] * 2.5 + .6)) < .05 + .02 / (p[:, :1] + .1))
    E.malla(k, P, tri(30, 91)[:, ::-1], E.m("cortem", lambda: V.tejido("cortem", (.62, .07, .055), (.42, .03, .03), dens=0, escala=60., relieve=.25, sss=.35, radio=.02, mojado=.05, rug=.8, color=True)), P, np.where(bo, np.array((1.45, 6., 5.)), np.array((1., 1., 1.))))


def cam_bio(b):
    z = (b - 31) / 19
    f = v3(.16, 0, 1.27)
    return f + v3(-.66 + .36 * z, -2.80 + .06 * z, .16), f, (0, 0, 1), 42


def biomec(b):
    E = V.E
    q = pose(b); q["aire"] = .3
    s, a = q["s"], crece(b)
    SA.sala(X.Cristal(E, ("cue_tela", "brazo_i"), ("unas", "aros")), 0, q, .15 if s > .4 else .85, 0.)
    X.correas(E, q); X.luces(E)
    E.foco("detalle", (-.3, -1.4, 1.5), 14, (1., .95, .90), .5, (.0, 0, 1.0), "AREA")
    T = A1.organos(0, q, 0, False, esqueleto(q))
    m = E.m("mesp", lambda: A4.enciende(V.tejido("mesp", (.74, .085, .06), (.42, .03, .025), dens=0, tipo="musculo", relieve=.22, sss=.35, radio=.03, mojado=.5), 1.))
    on = np.clip(.35 + .65 * a + .3 * q["k"], 0, 1) * (1 - .8 * s)
    for sg in (-1, 1):                                                     # erectores de la columna a los dos lados
        w = np.linspace(0, 1, 90)
        c = T(np.stack([mez(.02, T.L - .02, w), sg * (.026 + .006 * np.sin(np.pi * w)), -.098 - .004 * np.sin(np.pi * w)], -1))
        g, N, ix = cable(c, .0015 + .0135 * np.sin(np.pi * w ** .8) ** .6 * (1 + .12 * on), 30)
        an = np.linspace(0, 6.283, 31)
        U = np.stack(np.broadcast_arrays(np.cos(an)[None], np.sin(an)[None], w[:, None] * .9), -1)
        E.malla(f"erec{sg}", g.reshape(-1, 3), ix, m, U.reshape(-1, 3), np.tile(np.array((.42, .10, .05)) * on, (g.shape[0] * g.shape[1], 1)))
        # trapecio y cuello: trabajan de más cuando la cabeza se va adelante
        ce, M, t = X.marco_cabeza(q)
        n0 = ce + t * (M @ v3(sg * .20, -.72, -.45))
        a0, z0 = n0, q["bz"][sg][0] + v3(-.030, -sg * .030, .020)
        g, i2, u = BM.huso(a0, z0, .0135 + .006 * s, v3(-.012, 0, .004), corre=.5, n=80, m=36)
        E.malla(f"trap{sg}", g, i2, m, u, np.tile(np.array((.9, .10, .03)) * s, (g.shape[0] * g.shape[1], 1)))
    for n in "ab":
        tapa(E, "tapa" + n, q[n])
    if s > .05:
        bola(E, "zon", T(v3(T.L - .085, 0, -.055)), .055 * s, E.m("zonr", lambda: X.halo("zonr", (1., .06, .03), 1.6)))
    o, f, up, fov = cam_bio(b)
    E.camara(o, f, up, fov, np.linalg.norm(f - o), 80)


def puntos(b):
    if b < 4:
        q = pose(b)
        return {}
    if not 31 <= b < 50:
        return {}
    q = pose(b)
    pr = X.proyecta(*cam_bio(b))
    T = A1.Tronco(q)
    ce, M, t = X.marco_cabeza(q)
    return dict(s=round(q["s"], 3), a=round(crece(b), 3), col=[pr(T(v3(u, 0, -.112))) for u in np.linspace(-.02, T.L - .01, 14)], ore=pr(ce), hom=pr(q["bz"][-1][0]), cad=pr(q["cad"]), alto=pr(ce + v3(0, 0, .30)), dis=pr(T(v3(T.L - .085, 0, -.055))), ere=pr(T(v3(T.L * .45, -.03, -.105))))


def tomar(b):
    if b < 4: cuarto(b)
    elif b < 12: disco(b)
    elif b < 26: nucleo(b)
    elif b < 31: platillo(b)
    elif b < 50: biomec(b)
    else: cuarto(b)
    V.E.cierra()


if __name__ == "__main__":
    X.principal(globals())
