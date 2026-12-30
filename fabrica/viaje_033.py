#!/usr/bin/env python3
"""033 Footwork con las dos piernas: qué es el tum-tum del corazón. Pipo empuja -> válvula mitral que se cierra (primer ruido) -> válvula aórtica que se cierra (segundo ruido) -> cuerpo de cristal: los dos ruidos llegan al pecho, y qué pasa si aguantás el aire al empujar.

Simplificado a propósito: se muestra el lado izquierdo (el derecho hace lo mismo casi a la vez), el latido va más lento adentro y la onda de sonido se dibuja como un aro de luz.
"""
import math
from functools import lru_cache

import numpy as np

import cine3d as X
import viaje_021 as A1
import viaje_022 as A2
import viaje_023 as A3
import viaje_025 as A5
import viaje_026 as A6
import viaje_029 as A9
from cine3d import BM, F, SA, V, bola, cable, esfera, mez, onda, ruido, sua, tramo, tri, uni, v3  # noqa: F401

NOMBRE, BPM, PULSOS = "viaje_033", 72, 48
CAPAS = 20
SA.COLOR.update(tela=(.02, .16, .30), media=(.95, .80, .55), ribete=(1., .45, .35), muro=(.46, .27, .27), cuero=(.10, .035, .035), cielo=(1., .84, .72))
TUM, TAC = (1., .50, .10), (.20, .62, 1.)                                  # color de cada ruido


# ---------- Ejercicio ----------
def empuja(b):
    """Cada 4 pulsos estira las piernas y vuelve frenando."""
    f = b % 4
    return float(sua(f, .3, 1.5) * (1 - sua(f, 2.1, 1.8)))


def falla(b):
    """El error: aguanta el aire mientras empuja."""
    return float(sua(b, 28.2, .5) * (1 - sua(b, 34.0, .8)))


def presion(b):
    """Presión de la sangre, de ejemplo: sube un poco con cada empuje y mucho más si se aguanta el aire."""
    k = empuja(b)
    return .32 + .13 * k + falla(b) * (.22 + .28 * k)


def ruidos(b):
    """Los dos golpes de cada latido: cierra la mitral y, un tercio después, la aórtica."""
    f = b % 1
    g = lambda c, a: math.exp(-(((f - c + .5) % 1 - .5) / a) ** 2) if (f - c) % 1 < .5 else math.exp(-(((f - c + .5) % 1 - .5) / .025) ** 2)
    return g(.0, .14), .8 * g(.36, .12)


def pose(b):
    k, g = empuja(b), falla(b)
    x = mez(.600, .345, k)
    q = dict(cad=v3(x, 0, .755), hom=v3(x - .50, 0, .765), k=k, g=g, caja=True)
    q["aire"] = float(mez(1 - k, 1., g))
    for m, y in (("a", -1), ("b", 1)):
        bo = SA.BARRA + (-.030, y * .088, .030)
        an = math.radians(mez(222, 206, k))
        d = v3(math.cos(an), 0, math.sin(an))
        t = bo + .150 * d + (-.03, 0, 0)
        h = q["cad"] + v3(.02, y * .088, 0)
        r = SA.rodilla(h, t)
        e = uni(t - r); nn = uni((e[2], 0, -e[0]))
        q[m] = dict(h=h, r=r, t=t, bola=bo, ded=bo + (.028, 0, .058), tal=t + .040 * nn + .030 * d, e=e, nn=nn, k=.35 - .15 * k)
    q["bz"] = {}
    for s in (-1, 1):
        ho = q["hom"] + v3(.015, s * .165, .005)
        q["bz"][s] = X.brazo_libre(ho, ho + .247 * uni(v3(.93, s * .33, -.10)), v3(.98, -s * .02, -.06), s)
    return q


def pecho(q):
    return A1.Tronco(q)(v3(.100, .010, .030))


def cuarto(b):
    E = V.E
    q = pose(b)
    fin = b > 40
    s1, s2 = ruidos(b)
    SA.sala(E, 0, q, .85, .08 * math.sin(b * math.pi / 8), .75 * float(sua(q["k"], .1, .5)) * (b % 4 < 2.1))
    X.luces(E)
    c = pecho(q)
    o0, f0 = v3(2.42, -3.05, 1.95), v3(.44, 0, .84)
    la = max(s1, s2)
    bola(E, "zon", c + v3(0, -.075, .050), .060 + .040 * la, E.m("zonr", lambda: X.halo("zonr", (1., .06, .04), 1.0)))
    if not fin:
        z = float(sua(b, 1.5, 2.5)) ** 1.5
        o, f = mez(o0 + v3(-.12, .22, -.04) * float(sua(b, 0, 1.8)), c + v3(.10, -.38, .30), z), mez(f0, c, min(1, 1.5 * z))
    else:
        z = float(sua(b, 42, 6)); an = -.36 * (1 - z)
        w = o0 - f0
        o, f = f0 + v3(w[0] * math.cos(an) - w[1] * math.sin(an), w[0] * math.sin(an) + w[1] * math.cos(an), w[2] + .2 * math.sin(math.pi * z)), f0
    L = np.linalg.norm(f - o)
    E.camara(o, f, (0, 0, 1), 44, L, 60 if L > 1 else 130)


# ---------- Adentro del corazón ----------
NC, DC = (.060, .010, .010), .040


def abre_mi(b):
    """Mitral: se abre, llena el ventrículo y se cierra de golpe en 6, 8, 10 y 12."""
    f = (b - 4) % 2
    return float(sua(f, .55, .40) * (1 - sua(f, 1.80, .20)))


def abre_ao(b):
    """Aórtica: el chorro la abre y se cierra de golpe en 15, 17, 19 y 21."""
    f = (b - 13) % 2
    return float(sua(f, .50, .22) * (1 - sua(f, 1.80, .20)))


@lru_cache(4)
def _av(cual):
    f = abre_mi if cual == "m" else abre_ao
    x = np.arange(3, 24, .01)
    return x, np.concatenate([[0], np.cumsum([.25 + (5.2 if cual == "m" else 6.5) * f(t) for t in x[:-1]])]) * .01


def sangre(E, k, b, r, s0, zona, ab, y0, y1, n, sem, tam, sg=1, ojo=None):
    """Glóbulos por el camino recto en y. Cerca de la válvula cerrada no hay ninguno; abierta, pasan por el medio."""
    q = V.semillas(n, sem)
    m = E.m("gl" + k, lambda: V.mat_globulo("gl" + k, NC, DC))
    av = float(np.interp(b, *_av(k)))
    L = y1 - y0
    y = y0 + (q["z"] * L + sg * av * (1.2 - .4 * q["r"] ** 2)) % L
    R = r(y, q["a"]) - tam * 1.3
    cer = np.exp(-(np.clip(np.abs(y - zona[0]) - zona[1], 0, None) / .9) ** 2)
    rad = q["r"] * R * (1 - cer * (1 - .50 * R.clip(0, 2.) / R))
    for i in range(n):
        e = 1 - float(cer[i] > .6) * (1 - float(sua(ab, .25, .4)))
        e *= float(sua(y[i], y0, .8) * (1 - sua(y[i], y1 - .8, .8)))
        if ojo is not None:                                               # ninguno se pega a la cámara y tapa la imagen
            e *= float(sua(np.linalg.norm(ojo - v3(rad[i] * math.cos(q["a"][i]), y[i], rad[i] * math.sin(q["a"][i]))), 1.3, 1.1))
        if e < .02:
            continue
        M = np.eye(4); M[:3, :3] = F.giros(q["e"][i:i + 1], np.array([q["f"][i] + b * .9 * q["v"][i]]))[0] * tam * e
        M[:3, 3] = (rad[i] * math.cos(q["a"][i]), y[i], rad[i] * math.sin(q["a"][i]))
        E.copia(f"{k}{i}", ("globulo", V._mglob), M, V.VIVA * 1.3, m)


def aros(E, b, base, r, s0, sentido, col, k):
    """El golpe viaja por la sangre y la pared: aros de luz que salen de la válvula."""
    m = E.m("aro" + k, lambda: X.luz("aro" + k, col, 5.))
    a = np.linspace(0, 2 * np.pi, 121)
    for j in range(3):
        f = ((b - base) % 2) - .11 * j
        if not 0 < f < .95 or b - base < 0:
            f = -1.
        y = s0 + sentido * 7.5 * max(f, 0)
        R = (r(np.full(121, y), a) - .10)
        g = .055 * (1 - .22 * j) * float(np.clip(1 - max(f, 0) / .95, 0, 1)) ** 1.3 * (f > 0) + 1e-4
        E.malla(f"{k}ar{j}", *cable(np.stack([R * np.cos(a), np.full(121, y), R * np.sin(a)], 1), g, 10)[::2], m)


@lru_cache(1)
def _recto():
    return V.Camino([(0, 0, 0), (0, 6, 0), (0, 12, 0), (0, 18, 0), (0, 26, 0)])


def golpe(b, base):
    """Recién cerrada, la válvula vibra."""
    f = (b - base) % 2
    return math.exp(-f / .22) * math.sin(f * 34) if b >= base and f < 1.2 else 0.


def r_mi(S, A):
    S = np.asarray(S, float)
    x = np.stack(np.broadcast_arrays(np.cos(A) * .36, np.sin(A) * .36, S * .06), -1)
    k = np.interp(S, [0, 7.4, 9.5, 26], [.25, .03, 1., 1.])
    return np.interp(S, [-2, 2, 5.5, 7, 8.6, 12, 20, 26], [3.0, 3.1, 2.7, 2.15, 2.65, 2.9, 2.2, 1.0]) - k * .30 * np.exp(-(ruido(x) / .20) ** 2) + .10 * ruido(np.stack(np.broadcast_arrays(np.cos(A) * .2, np.sin(A) * .2, S * .07), -1), 2)


def mitral(b):
    """Desde la aurícula: dos velos con cuerdas que se cierran de golpe."""
    E = V.E
    X.fondo(E, NC, 1.2)
    cam = _recto(); ab = abre_mi(b); gp = golpe(b, 6)
    Pp, _, U, ix = V.tubo(cam, np.linspace(.2, 24, 420), r_mi, 260)
    E.malla("cor", Pp, ix, E.m("cor", lambda: V.tejido("cor", (.74, .17, .12), (.42, .045, .040), NC, DC, vasos=.18, relieve=.16, sss=.5, radio=.4, rug=.40, mojado=.6)), U)
    mv = E.m("velo", lambda: V.membrana("velo", (.95, .72, .58), NC, DC, .30, .12))
    mc = E.m("cuerda", lambda: V.tejido("cuerda", (.95, .80, .66), (.74, .50, .40), NC, DC, relieve=.3, sss=.5, radio=.08))
    ps = []
    rg = np.random.default_rng(5)
    for i, (Q, _, u, ix2) in enumerate(F.hojas(cam, 7., 2.12, 2, ab, 2.7, 0, True, fase=.35, t=b, pared=r_mi)):
        d = np.zeros(3); d[1] = -.16 * gp
        w = np.linspace(0, 1, Q.shape[0])[:, None, None]
        Q = Q + d * np.sin(np.pi * np.clip(w * .8 + .2, 0, 1)) * np.sin(np.pi * np.linspace(0, 1, Q.shape[1]))[None, :, None]
        E.malla(f"velo{i}", Q, ix2, mv, u)
        for g in range(2):                                                # cuerdas: atan el borde a dos columnas del ventrículo
            an = -.35 + (0 if g == 0 else math.pi)
            ba = v3(1.35 * math.cos(an), 13.2, 1.35 * math.sin(an))
            for h in range(7):
                n = int((6 + 5.5 * h) if g == 0 else (83 - 5.5 * h))
                v = Q[-1, n]
                t = np.linspace(0, 1, 16)[:, None]
                c = v * (1 - t) + (ba + .10 * rg.standard_normal(3)) * t + np.sin(t * np.pi) * .16 * ab * rg.standard_normal(3)
                q, _, t3 = cable(c, .022 + .016 * t[:, 0] ** 2, 8)
                ps.append((q.reshape(-1, 3), t3))
    E.malla("cuerdas", *SA.junta(ps), mc)
    ps = []
    for g in range(2):
        an = -.35 + g * math.pi
        w = np.linspace(0, 1, 30)
        c = np.stack([np.cos(an) * (1.35 + 1.5 * w ** 1.6), 13.1 + 3.2 * w, np.sin(an) * (1.35 + 1.5 * w ** 1.6)], 1)
        q, _, t3 = cable(c, np.interp(w, [0, .12, .5, 1], [.06, .30, .52, .75]), 30)
        ps.append(((q + .03 * ruido(q * .2)[..., None]).reshape(-1, 3), t3))
    E.malla("papilar", *SA.junta(ps), E.m("cor", None))
    sangre(E, "m", b, r_mi, 7., (7.9, 1.4), ab, .4, 22, 230, 21, .20, ojo=v3(-1.15 + 1.7 * float(sua(b, 4, 9)), 1.6 + .9 * float(sua(b, 4, 9)), .75 - .9 * float(sua(b, 4, 9))))
    aros(E, b, 6, r_mi, 7., -1, TUM, "m")
    z = float(sua(b, 4, 9))
    f = v3(0, 7.8, 0)
    o = v3(-1.15 + 1.7 * z, 1.6 + .9 * z, .75 - .9 * z) + .035 * gp * v3(1, 0, .6)
    E.camara(o, f, (math.sin(.25 * z), 0, 1), 66, 5.2, 14.)
    V.linterna(o, f, (1, 0, 0), 520, (1., .95, .90), 1.2, .4)
    E.foco("fondo", (0, 13, 0), 620, (1., .42, .25), 1.2)
    E.foco("lado", (1.8, 4.6, 1.2), 200, (1., .80, .62), .6)
    E.foco("golpe", (0, 5.4, 0), 520 * math.exp(-(((b - 6) % 2) / .20)) * (b >= 6), TUM, .8)


def r_ao(S, A):
    """La aorta: tres senos detrás de las hojas y después el tubo."""
    S = np.asarray(S, float)
    se = .34 * np.exp(-((S - 8.0) / 1.15) ** 2) * (.5 + .5 * np.cos(3 * (A - .5) - np.pi))
    return np.interp(S, [-2, 3, 5.6, 6.6, 8., 10., 13, 26], [2.3, 2.1, 1.85, 1.82, 1.95, 1.80, 1.85, 2.0]) + se + .035 * ruido(np.stack(np.broadcast_arrays(np.cos(A) * .3, np.sin(A) * .3, S * .10), -1))


def aortica(b):
    """Desde la aorta: tres hojas que hacen una estrella perfecta al cerrarse."""
    E = V.E
    X.fondo(E, NC, 1.2)
    cam = _recto(); ab = abre_ao(b); gp = golpe(b, 15)
    Pp, _, U, ix = V.tubo(cam, np.linspace(.4, 22, 420), r_ao, 260)
    E.malla("aor", Pp, ix, E.m("aor", lambda: V.tejido("aor", (.88, .46, .33), (.62, .18, .12), NC, DC, vasos=.20, vaso=(.46, .03, .025), tipo="elastica", relieve=.18, sss=.5, radio=.4, rug=.40, mojado=.6)), U)
    mv = E.m("hoja", lambda: V.membrana("hoja", (1., .80, .64), NC, DC, .26, .14))
    for i, (Q, _, u, ix2) in enumerate(F.hojas(cam, 8.1, 1.80, 3, ab, 1.7, 0., fase=.5, t=b * 3, pared=r_ao)):
        w = np.sin(np.pi * np.linspace(0, 1, Q.shape[0]))[:, None] * np.sin(np.pi * np.linspace(0, 1, Q.shape[1]))[None]
        Q = Q - v3(0, .20 * gp, 0) * w[..., None]
        me = .5 + 2 * np.pi * (i + .5) / 3                                # cierra justo: borde contra borde
        Q = Q - (.050 * (1 - ab) * np.linspace(0, 1, Q.shape[0])[:, None] ** 1.5 * np.sin(np.pi * np.linspace(0, 1, Q.shape[1]))[None] ** .8)[..., None] * v3(math.cos(me), 0, -math.sin(me))
        E.malla(f"hoja{i}", Q, ix2, mv, u)
        E.malla(f"bor{i}", *cable(Q[-1][::3], .030, 10)[::2], E.m("borde", lambda: V.tejido("borde", (1., .86, .72), (.86, .62, .50), NC, DC, relieve=.1, sss=.5, radio=.08)))
    sangre(E, "a", b, r_ao, 8., (7.6, 1.1), ab, .6, 17.5, 210, 22, .17, ojo=v3(1.05 - 1.5 * float(sua(b, 13, 9)), 13.4 - .9 * float(sua(b, 13, 9)), .80 - .5 * float(sua(b, 13, 9))))
    aros(E, b, 15, r_ao, 8.2, 1, TAC, "a")
    z = float(sua(b, 13, 9))
    f = v3(0, 7.4, 0)
    o = v3(1.05 - 1.5 * z, 13.4 - .9 * z, .80 - .5 * z) + .03 * gp * v3(.6, 0, 1)
    E.camara(o, f, (math.sin(.5 - .4 * z), 0, math.cos(.5 - .4 * z)), 54, 5.2, 14.)
    V.linterna(o, f, (1, 0, 0), 430, (1., .95, .92), 1.0, .4)
    E.foco("fondo", (0, 4.4, 0), 420, (1., .40, .25), 1.)
    E.foco("lado", (-1.2, 11.2, 1.0), 150, (1., .82, .66), .6)
    E.foco("golpe", (0, 9.6, 0), 420 * math.exp(-(((b - 15) % 2) / .20)) * (b >= 15), TAC, .8)


# ---------- Cuerpo de cristal ----------
def cam_bio(b):
    z = float(sua(b, 25.6, 3.))
    c = pecho(pose(b)); h = (b - 22) / 20
    f = mez(c + v3(.0, 0, .01), v3(.30 + .55 * (pose(b)['cad'][0] - .47), -.03, .92), z)
    return f + mez(v3(.10 - .16 * (b - 22) / 4, -.62, .56), v3(-.25 + .42 * h, -2.95, .24), z), f, (0, 0, 1), 44


def biomec(b):
    E = V.E
    q = pose(b)
    g, k = q["g"], q["k"]
    pr = presion(b); mal = float(np.clip((pr - .45) / .4, 0, 1))
    s1, s2 = ruidos(b)
    junto, SA.cuerpo = SA.cuerpo, A9.pierna_entera
    try:
        SA.sala(X.Cristal(E, ("cue_tela", "cue_piel_a", "cue_media_a", "brazo_i"), ("unas", "aros", "aros_a")), 0, q, mez(.85, .1, g), 0., .8 * float(sua(k, .1, .5)) * (b % 4 < 2.1) * (1 - g))
    finally:
        SA.cuerpo = junto
    X.luces(E)
    E.foco("detalle", (.5, -1.9, 1.3), 24, (1., .95, .90), .6, (.45, 0, .9), "AREA")
    V.E = X.Cristal(E, ("pulmones",), ("transverso",) if b < 27.5 else (), "pulv")
    E.m("pulv", lambda: X.cristal("pulv", (1., .42, .36), .42))
    try:
        T = A1.organos(b, q, 0, True, A2.esqueleto(q))
    finally:
        V.E = E
    BM.pierna(E, q)
    A3.cuadriceps(X.Cristal(E, (), ("corte", "tencua")), q, .15 + .75 * k)
    A5.tapa(E, "tapab", q["b"])
    # corazón: punta hacia abajo y a la izquierda, con sus dos válvulas marcadas
    p, _, i3 = esfera(60, 80)
    lat = 1 - .10 * onda(b % 1, .0, .10, .30, .25)
    x = p.reshape(-1, 3) * (.046, .035, .032)
    x = x * (1 - .30 * np.clip(x[:, :1] / .046, 0, 1)) * lat + (.105, .014, .026)
    E.malla("coraz", T(x), i3, E.m("corv", lambda: A6.membr("corv", (.90, .09, .07), .80, .45, .30, .25)), x)
    tv = [T(np.array(v)) for v in ((.098, .024, .020), (.082, .004, .030))]
    a = np.linspace(0, 2 * np.pi, 61)
    for i, (c, s, col, n) in enumerate(((tv[0], s1, TUM, v3(.9, .2, .3)), (tv[1], s2, TAC, v3(.8, -.4, -.4)))):
        n = uni(n); e1 = uni(np.cross(n, v3(0, 1, .3))); e2 = np.cross(n, e1)
        E.malla(f"val{i}", *cable(c + .0125 * (np.cos(a)[:, None] * e1 + np.sin(a)[:, None] * e2), .0024 + .0012 * s, 12)[::2], E.m(f"val{i}", lambda: X.luz(f"val{i}", col, 3.)))
        bola(E, f"vh{i}", c, .012 + .055 * s, E.m(f"vh{i}", lambda: X.halo(f"vh{i}", col, 1.7)))
        f = (b - (0, .36)[i]) % 1                                          # el ruido llega a la piel del pecho
        R = .030 + .15 * f
        cc = T(v3(.10, .0, .100 - .05 * f))
        an = np.linspace(0, 2 * np.pi, 91)
        P = T(np.stack([.10 + R * np.cos(an), R * .85 * np.sin(an), .104 - 1.9 * (R * np.sin(an)) ** 2 - .3 * (R * np.cos(an)) ** 2], -1))
        E.malla(f"ond{i}", *cable(P, .0030 * (1 - f) ** 1.2 * (1 - .75 * float(sua(b, 26.5, 1.5))) + 1e-5, 8)[::2], E.m(f"val{i}", None))
    # arterias: se hinchan y se encienden cuando sube la presión
    z = q["a"]; fm = uni(z["r"] - z["h"]); at = v3(fm[2], 0, -fm[0])
    ce, M, t = X.marco_cabeza(q)
    aba, L1 = A9.spl([tv[1], T(v3(.045, 0, -.004)), T(v3(.110, 0, -.046)), T(v3(.28, 0, -.042)), T(v3(T.L - .06, -.012, -.034)), z["h"] + v3(.0, .010, -.020), z["h"] + fm * .20 + at * .030, z["r"] - fm * .05 + at * .030, z["r"] + z["e"] * .12 + z["nn"] * .020, z["t"] - z["e"] * .04 + z["nn"] * .016], 260)
    arr, L2 = A9.spl([T(v3(.045, 0, -.004)), T(v3(-.010, -.030, -.002)), T(v3(-.055, -.040, .004)), ce + t * (M @ v3(.10, -.80, -.25))], 120)
    ro = E.m("arte", lambda: A6.membr("arte", (1., .10, .06), .75, .55, .25, .3))
    for nom, c, r0, r1 in (("aorta", aba, .0100, .0062), ("carot", arr, .0080, .0070)):
        u = np.linspace(0, 1, len(c))
        E.malla(nom, *cable(c, (r0 + (r1 - r0) * u) * (1 + .55 * mal + .16 * np.exp(-(((u * 1.4 - b) % 1 - .5) / .12) ** 2)), 18)[::2], ro)
    gR = E.m("sr", lambda: X.luz("sr", (1., .16, .06), 4.5))
    gs = V.semillas(90, 9)
    for i in range(90):
        c = aba if i < 62 else arr
        u = (gs["z"][i] + .30 * b) % 1
        bola(E, f"gs{i}", c[int(u * (len(c) - 1))] + .004 * v3(math.sin(i), math.cos(i * 2.), math.sin(i * 3.)), .0042 * (1 + .4 * mal), gR)
    if mal > .02:
        for i, c in enumerate((T(v3(.08, 0, .01)), T(v3(.26, 0, .01)))):
            bola(E, f"pre{i}", c, (.165, .140)[i] * mal, E.m("preh", lambda: X.halo("preh", (1., .06, .03), 1.5)))
    if b > 34.4:                                                           # el aire sale mientras empuja
        A1.soplo(E, b, dict(q, alza=0.), False, 1.7 * float(sua(k, .08, .3)) * float(b % 4 < 2.3))
    o, f, up, fov = cam_bio(b)
    E.camara(o, f, up, fov, np.linalg.norm(f - o), 80)


def puntos(b):
    if not 22 <= b < 42:
        return {}
    q = pose(b)
    pr = X.proyecta(*cam_bio(b))
    T = A1.Tronco(q)
    s1, s2 = ruidos(b)
    return dict(p=round(presion(b), 3), g=round(q["g"], 3), k=round(q["k"], 3), s1=round(s1, 3), s2=round(s2, 3), mit=pr(T(v3(.098, .024, .020))), aor=pr(T(v3(.082, .004, .030))), pan=pr(T(v3(.27, 0, .09))), cua=pr(mez(q["a"]["h"], q["a"]["r"], .55) + v3(0, 0, .05)), boca=pr(A1.boca_de(dict(q, alza=0.))[0]))


def tomar(b):
    if b < 4: cuarto(b)
    elif b < 13: mitral(b)
    elif b < 22: aortica(b)
    elif b < 42: biomec(b)
    else: cuarto(b)
    V.E.cierra()


if __name__ == "__main__":
    X.principal(globals())
