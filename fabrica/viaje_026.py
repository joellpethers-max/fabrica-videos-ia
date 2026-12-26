#!/usr/bin/env python3
"""026 De rodillas sobre el carro: los cristales del oído. Oído -> laberinto -> canal con líquido -> campo de cristales -> cuerpo de cristal y línea del peso.

Simplificado a propósito: colores y tamaños no son reales, los cristales son muchos más y el movimiento del líquido se agranda.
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

NOMBRE, BPM, PULSOS = "viaje_026", 96, 64
SA.COLOR.update(tela=(.42, .10, .26), media=(.93, .90, .86), ribete=(1., .82, .62), muro=(.24, .40, .40), cuero=(.60, .50, .40), cielo=(1., .92, .80))
ELE = (.12, .55, 1.)


# ---------- Ejercicio ----------
def ciegos(b):
    return 1.6 <= b < 5 or 55.2 <= b < 60.6


def quiebra(b):
    """El error: la cadera se va atrás y la cintura se hunde."""
    return float(sua(b, 41.8, 1.) * (1 - sua(b, 46.2, 1.2)))


def mece(b):
    """Vaivén del carro bajo las rodillas, en metros. Con los ojos cerrados se mueve más."""
    am = 1. + 1.1 * float(sua(b, 1.6, 1.2) * (1 - sua(b, 6, .5))) + 1.1 * float(sua(b, 55.2, 1.2) * (1 - sua(b, 60.6, 1.)))
    return am * .012 * (math.sin(b * math.pi / 2) + .35 * math.sin(b * 2.3 + 1))


def abre(b):
    f = b % 8
    return float(sua(f, .3, 3.0) * (1 - sua(f, 4.2, 3.2)))


def pose(b):
    k, g, d = abre(b), quiebra(b), mece(b)
    x = .30 + d
    ro = v3(x, 0, .712)
    lean = -1.3 * d + .035 * math.sin(b * 1.9) * (1 if ciegos(b) else .3)
    cad = ro + v3(.0 + .45 * lean - .155 * g, 0, .400 - .035 * g)
    hom = cad + v3(.012 + .8 * lean + .150 * g, 0, .500 - .022 * g)
    q = dict(cad=cad, hom=hom, carro=.52 + d, correas=True, k=k, g=g, gira=A5.GIRA, alza=math.radians(80 + 6 * g))
    q["lum"] = cad + v3(.018 + .040 * g, 0, .120)
    q["med"] = cad + v3(.004 + .068 * g + .3 * lean, 0, .290 - .008 * g)
    for n, y in (("a", -1), ("b", 1)):
        r = ro + v3(0, y * .100, 0)
        q[n] = X.pie(dict(h=cad + v3(0, y * .078, -.005), r=r, t=r + v3(-.408, -y * .008, -.014), k=.2), 84)
    q["bz"] = {}
    for s in (-1, 1):                                                       # abraza y abre los brazos contra los resortes
        ho = hom + v3(.012, s * .160, -.014)
        co = ho + .247 * uni(mez(v3(.95, s * .10, -.10), v3(.35, s * .92, -.10), k))
        q["bz"][s] = X.brazo_libre(ho, co, mez(v3(.98, -s * .16, .04), v3(.66, s * .72, .02), k), s)
    return q


def cuarto(b):
    E = V.E
    q = pose(b)
    fin = b > 30
    c = ciegos(b)
    SA.sala(E, 2.7 if c else 0, q, .35 if c else .8, .05 * math.sin(b * math.pi / 8))
    X.correas(E, q); X.luces(E)
    E.foco("cara", (1.6, -1.8, 2.3), 26, (1., .92, .84), .6, (.3, 0, 1.6), "AREA")
    ce, M, t = X.marco_cabeza(q, .05 * math.sin(b * math.pi / 8))
    ore = ce + t * (M @ v3(1.0, -.08, -.02)); ot = ce + t * (M @ v3(-1.0, -.08, -.02))
    ore = ore if ore[1] < ot[1] else ot                                  # la oreja del lado de la cámara
    o0, f0 = v3(2.30, -3.25, 1.85), v3(.26, 0, 1.17)
    if not fin:
        z = .40 * float(sua(b, .4, 2.6)) + .60 * float(sua(b, 3.0, 2.0)) ** 1.6
        o, f = mez(o0, ore + v3(-.03, -.115, .012), z), mez(f0, ore, min(1, 1.35 * z))
    else:
        z = float(sua(b, 52, 12)); an = -.32 * (1 - z)
        w = o0 - f0
        o, f = f0 + v3(w[0] * math.cos(an) - w[1] * math.sin(an), w[0] * math.sin(an) + w[1] * math.cos(an), w[2] + .15 * math.sin(math.pi * z)), f0
    L = np.linalg.norm(f - o)
    E.camara(o, f, (0, 0, 1), 44, L, 60 if L > 1 else 130)


# ---------- El laberinto ----------
NL, DL = (.045, .018, .030), .022


def membr(nombre, col, borde=.85, luz_=.35, minimo=.10, rug=.12):
    q = V.Nodos(nombre)
    k = q.rampa(q("LayerWeight", 1, Blend=.36), .08, .95, minimo, borde)
    b = q.b.inputs
    b["Base Color"].default_value, b["Roughness"].default_value, b["Coat Weight"].default_value = (*col, 1), rug, float(rug < .4)
    b["Emission Color"].default_value, b["Emission Strength"].default_value = (*col, 1), luz_
    return q.fin(q("MixShader", i0=k, i1=q("BsdfTransparent", Color=(.93, .96, 1.)), i2=q.b.outputs[0]), NL, DL)


def aro_canal(j, n=170):
    """Eje de cada canal semicircular: tres aros casi en ángulo recto que salen del vestíbulo."""
    e = (np.array(((1., 0, 0), (0, 0, 1.))), np.array(((0, 1., 0), (0, 0, 1.))), np.array(((.70, .70, 0), (.70, -.70, .10))))[j]
    c = (v3(-.9, .2, 2.2), v3(1.0, 1.5, 2.2), v3(1.9, .1, .35))[j]
    R = (1.75, 1.70, 1.55)[j]
    a = np.linspace(*((-.95, 4.1), (-.95, 4.1), (-2.7, 2.35))[j], n)
    e0, e1 = uni(e[0]), uni(e[1])
    return c + R * (np.cos(a)[:, None] * e0 + np.sin(a)[:, None] * e1)


@lru_cache(1)
def _laberinto():
    from scipy.ndimage import gaussian_filter, gaussian_filter1d
    ejes = []
    co = [(v3(-.5, .3, .1), v3(.6, .5, .0), 1.02, .98), (v3(.6, .5, 0), v3(-.9, -.6, -.7), .82, .66)]
    for j in range(3):
        c = aro_canal(j)
        ce = v3(.1, .4, .1)
        c = np.concatenate([[mez(c[0], ce, .75), mez(c[0], ce, .4)], c, [mez(c[-1], ce, .4), mez(c[-1], ce, .75)]])
        w = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(c, axis=0), axis=1))]); u = np.linspace(0, w[-1], 200)
        c = gaussian_filter1d(np.stack([np.interp(u, w, c[:, k]) for k in range(3)], 1), 5, axis=0, mode="nearest")
        ejes.append(c)
        g = .30 + .34 * np.exp(-((np.arange(200) - 32) / 11) ** 2)              # ampolla: la parte ancha de cada canal
        co += [(c[i], c[i + 1], g[i], g[i + 1]) for i in range(199)]
    d, lo = .062, v3(-4.2, -3.2, -2.6)
    G = SA.grilla(lo, v3(4.8, 4.6, 5.2), d)
    D = gaussian_filter(np.clip(SA.campo(G, lo, d, co, .18, .7), -.7, .7), 1.1)
    P, ix = SA.malla_lisa(D, d, lo)
    # caracol: dos vueltas y media que se achican
    t = np.linspace(0, 1, 420)
    a = 2 * np.pi * 2.6 * t
    r = 1.75 * (1 - t) ** .85 + .12
    car = v3(-2.1, -2.3, -1.6) + np.stack([r * np.cos(a + 1.1), -1.7 * t ** 1.1 + 0 * r, r * np.sin(a + 1.1)], 1)
    ini = np.linspace(0, 1, 30)[:, None] * (car[0] - v3(-.6, -.4, -.5)) + v3(-.6, -.4, -.5)
    car = gaussian_filter1d(np.concatenate([ini[:-1], car]), 6, axis=0, mode="nearest")
    rc = np.interp(np.linspace(0, 1, len(car)), [0, .08, .9, 1], [.60, .56, .24, .10])
    return P, ix, ejes, car, rc


@lru_cache(1)
def _cueva():
    p, _, ix = esfera(200, 280)
    p = p.reshape(-1, 3).astype(float)
    q = p * (18, 22, 18)
    f = np.abs(ruido(q * .032)) * 1.6 + .5 * np.abs(ruido(q * .07, 1)) + .14 * ruido(q * .28, 2)
    return q * (1 - .16 * f)[:, None] + (0, 1.5, .8), ix[:, ::-1]


def cabecea(b):
    return .16 * math.sin(b * .9)


def laberinto(b):
    E = V.E
    X.fondo(E, NL, 1.)
    P, ix = _cueva()
    E.malla("cueva", P, ix, E.m("ote", lambda: V.tejido("ote", (.80, .62, .46), (.48, .30, .22), NL, DL, vasos=.3, vaso=(.50, .06, .04), relieve=.45, sss=.4, radio=.4, rug=.5, mojado=.5)), P * .35)
    g = cabecea(b); R = np.array(((math.cos(g), 0, math.sin(g)), (0, 1, 0), (-math.sin(g), 0, math.cos(g)))); w = lambda p: np.asarray(p) @ R.T
    P, ix, ejes, car, rc = _laberinto()
    E.malla("lab", w(P), ix, E.m("lab", lambda: membr("lab", (.42, .78, 1.), .92, .30)))
    E.malla("caracol", *cable(w(car), rc, 30)[::2], E.m("coc", lambda: membr("coc", (1., .62, .44), .92, .30)))
    E.malla("caracol2", *cable(w(car), rc * .32, 14)[::2], E.m("coc2", lambda: X.luz("coc2", (1., .50, .20), .9)))
    ma = E.m("end", lambda: X.luz("end", (.35, .80, 1.), 3.2))
    q = V.semillas(210, 9)
    for i in range(210):                                                    # líquido: queda atrasado cuando la cabeza gira
        c = ejes[i % 3]
        s = (q["z"][i] - .9 * math.sin((b - .55) * .9) * .11) % 1 * 198
        k = int(s)
        a, r = q["a"][i], .20 * q["r"][i]
        t = uni(c[k + 1] - c[k]); l = uni(np.cross(t, (.3, .5, .8))); m = np.cross(t, l)
        bola(E, f"en{i}", w(mez(c[k], c[k + 1], s - k) + r * (math.cos(a) * l + math.sin(a) * m)), .026 + .016 * abs(q["v"][i]), ma)
    g_ = V.semillas(90, 10)                                                 # los dos grupitos de cristales
    mc = E.m("ote2", lambda: X.luz("ote2", (1., .84, .50), 2.2))
    for i in range(90):
        a, r = g_["a"][i], .52 * g_["r"][i]
        c = v3(.35, .25, -.28) + v3(r * math.cos(a), r * math.sin(a), .03 * g_["v"][i]) if i < 50 else v3(-.55, -.45, -.25) + v3(.03 * g_["v"][i], r * math.cos(a) * .7, r * math.sin(a) * .7)
        bola(E, f"ot{i}", w(c), .034, mc)
    nv = E.m("nv", lambda: V.tejido("nv", (.96, .84, .50), (.80, .56, .24), NL, DL, relieve=.15, sss=.5, radio=.2, rug=.3, mojado=.8))
    ps = []
    fin = v3(-3.6, 9., -1.2)
    for i, c in enumerate((v3(.35, .8, -.7), v3(-.6, .2, -1.1), ejes[0][30], ejes[1][30], ejes[2][30], v3(-2.1, -1.2, -1.6))):
        u = np.linspace(0, 1, 60)[:, None]
        p1, p2 = c + v3(-.2, 1.6, -.5), fin + v3(1.2, -4.2, .1)
        c_ = (1 - u) ** 3 * c + 3 * (1 - u) ** 2 * u * p1 + 3 * (1 - u) * u ** 2 * p2 + u ** 3 * (fin + v3(.16 * math.cos(i), 0, .16 * math.sin(i)))
        ps.append(cable(w(c_), np.interp(u[:, 0], [0, 1], [.09, .15]), 12)[::2])
    E.malla("nervv", *SA.junta(ps), nv)
    z = (b - 5) / 7
    an = -.75 + 1.05 * z
    amp = w(ejes[0][60])
    k = float(sua(b, 9.8, 2.3)) ** 1.5
    f = mez(v3(-.25, 0, .55), amp, min(1, k * 1.3))
    d = 12.2 - 3.0 * z
    o = mez(v3(-.25, 0, .55) + d * v3(math.sin(an), -math.cos(an), .22 - .12 * z), amp + v3(-.30, -.42, .30), k)
    E.camara(o, f, (.08 * math.sin(b * .5), 0, 1), 52, np.linalg.norm(f - o), 14.)
    V.linterna(o, f, (1, 0, 0), 520 * (1 - .8 * k), (1., .94, .88), 1.2, .5)
    E.foco("fondo", (4., 6., 4.), 1100, (.45, .60, 1.), 1.5)
    E.foco("contra", (-6., 2., -2.), 800, (1., .45, .30), 1.5)


# ---------- Dentro de un canal ----------
NK, DK = (.016, .050, .110), .050


@lru_cache(1)
def cam_can():
    return V.Camino([(0, 0, 0), (.4, 7, .3), (1.6, 14, .4), (4.2, 20, .2), (8., 25, -.2), (13, 28, -.3), (19, 29, 0)])


ZC = 16.                                                             # a qué altura del canal está la cúpula


def giro(b):
    """Hacia dónde empuja el líquido: la cabeza gira a un lado y al otro."""
    return float(sum(s * onda(b, t, .6, t + .9, 1.1) for t, s in ((14, 1), (16.2, -1), (18.4, 1), (20.4, -1))))


def r_can(S, A):
    amp = np.exp(-((S - ZC) / 2.6) ** 2)
    return 2.0 + 1.0 * amp - 1.30 * np.exp(-((S - ZC) / 1.0) ** 2) * np.exp(-((((A - 4.4 + np.pi) % (2 * np.pi)) - np.pi) / .75) ** 2) + .05 * ruido(np.stack([np.cos(A) * .5, np.sin(A) * .5, S * .11], -1))


def canal(b):
    E, cam = V.E, cam_can()
    X.fondo(E, NK, 1.4)
    s = float(tramo(b, (12, 1.), (15, 6.6), (21, 9.9)))
    fl = giro(b)
    z = np.linspace(max(s - 1.5, 0), 27, 300)
    P, N, U, ix = V.tubo(cam, z, r_can, 160)
    E.malla("pared", P.reshape(-1, 3), ix, E.m("can", lambda: V.tejido("can", (.56, .74, .90), (.26, .42, .70), NK, DK, tipo="celdas", vasos=.0, relieve=.16, sss=.2, radio=.4, rug=.26, mojado=1.)), U.reshape(-1, 3))
    C, T, A, B = (q_[0] for q_ in cam.en(np.array([ZC])))
    ej = math.cos(4.4) * A + math.sin(4.4) * B                              # la cresta crece desde esta pared hacia el centro
    la = np.cross(T, ej)
    base = C + ej * 2.2
    # cúpula: vela de gel que se dobla con la corriente
    n, m = 60, 80
    v, a = np.meshgrid(np.linspace(0, 1, n), np.linspace(0, 2 * np.pi, m + 1), indexing="ij")
    al = 4.4 * v
    rx = (1.25 + .75 * np.sin(np.pi * np.clip(v * .9 + .05, 0, 1))) * np.sqrt(np.clip(1 - v ** 7, 0, 1)); rt = (.42 - .16 * v) * np.sqrt(np.clip(1 - v ** 7, 0, 1))
    do = lambda h: 1.45 * fl * np.sin(np.clip(h / 4.4, 0, 1) * np.pi * .62) ** 1.3          # arriba y abajo está pegada: se comba al medio
    Q = base[None, None] - ej * al[..., None] + la * (rx * np.cos(a))[..., None] + T * (rt * np.sin(a) + do(al))[..., None]
    E.malla("cupula", Q.reshape(-1, 3), tri(n, m + 1), E.m("cup", lambda: membr("cup", (.55, .95, .95), .95, .38, .26)))
    # células con pelos adentro de la cúpula
    mp, ml, mh = E.m("pel", lambda: V.tejido("pel", (1., .80, .36), (.90, .50, .16), NK, 0, relieve=.05, sss=.4, radio=.1, rug=.3, mojado=.6, brillo=.22)), E.m("chc", lambda: V.tejido("chc", (.96, .46, .52), (.70, .20, .34), NK, 0, relieve=.25, sss=.6, radio=.2, mojado=.8, brillo=.10)), E.m("rayo", lambda: X.luz("rayo", ELE, 6.))
    ps = []
    for i in range(26):
        x, y = ((i % 9) - 4) * .27, ((i // 9) - 1) * .26
        p0 = base - ej * .52 * (1 - .05 * (x / .5) ** 2) + la * x + T * y
        M = np.eye(4); M[:3, :3] = np.stack([la * .13, ej * .30, T * .13], 1); M[:3, 3] = p0 + ej * .20
        E.copia(f"chc{i}", ("bola", V._mbola), M, (1, 1, 1), ml)
        for h in range(5):
            u = np.linspace(0, 1, 16); L = 1.5 + .22 * h
            q0 = p0 + la * .035 * (h - 2) + T * .02 * ((h * 3) % 5 - 2)
            c = q0 - ej * (L * u)[:, None] + T * np.array([do(.5 + L * t) - do(.5) for t in u])[:, None]
            ps.append(cable(c, .017 * (1 - .4 * u), 7)[::2])
        if abs(fl) > .15:                                                   # los pelos se doblan: sale la señal por el nervio
            w = (b * 2.2 + i * .37) % 1
            bola(E, f"ra{i}", p0 + ej * (.35 + 1.6 * w), .055 * abs(fl) * math.sin(math.pi * w), mh)
    E.malla("pelos", *SA.junta(ps), mp)
    # partículas del líquido
    ma = E.m("endo", lambda: X.luz("endo", (.45, .85, 1.), 2.6))
    q = V.semillas(260, 44)
    pos = sum(1.1 * si * (float(sua(b, t, 1.5)) - .0) for t, si in ((14, 1), (16.2, -1), (18.4, 1), (20.4, -1)))
    for i in range(260):
        zz = s - 1 + 14 * q["z"][i]
        amort = 1.6 * math.exp(-((zz - ZC) / 1.6) ** 2)
        zz = zz + pos * 1.9 / (1 + amort)
        r = 1.75 * math.sqrt(q["r"][i])
        if abs(zz - ZC) < .75 or zz < .1:
            continue
        p = cam.punto(np.array([zz]), np.array([q["a"][i] + .04 * b]), np.array([r]))[0]
        bola(E, f"pe{i}", p, .022 + .022 * abs(q["v"][i]), ma)
    o_ = cam.punto(np.array([s]), np.array([4.4 + math.pi + .5]), np.array([.75]))[0]
    f = mez(cam.en(np.array([min(s + 5, 20)]))[0][0], C + ej * .2, float(sua(b, 13, 2.5)))
    E.camara(o_, f, -ej + .10 * la * math.sin(b * .7), 70, np.linalg.norm(C - o_) - .4, 14.)
    V.linterna(o_, f, la, 210, (1., .97, .92), .8, .3)
    E.foco("fondo", cam.en(np.array([22.]))[0][0], 700, (.40, .62, 1.), 1.)
    E.foco("cres", C - ej * .2 + T * 2.2, 260, (1., .62, .40), .6)


# ---------- El campo de cristales ----------
NO, DO = (.040, .030, .060), .030


def _cristalito():
    """Otoconia: barrilito de seis lados con tres caras en punta en cada extremo (calcita)."""
    a = np.arange(6) * np.pi / 3
    an = [(.0, .0, 0)]
    P = []
    for z, r in ((-.62, .80), (-.30, .97), (0, 1.02), (.30, .97), (.62, .80)):
        P += [(r * math.cos(t) * .55, r * math.sin(t) * .55, z + (.10 * (1 if j % 2 else -1) * (z / .62) if abs(z) > .5 else 0)) for j, t in enumerate(a)]
    P += [(0, 0, -1.06), (0, 0, 1.06)]
    ix = []
    for k in range(4):
        for j in range(6):
            q, w = k * 6 + j, k * 6 + (j + 1) % 6
            ix += [(q, w, q + 6), (w, w + 6, q + 6)]
    for j in range(6):
        ix += [(30, (j + 1) % 6, j), (31, 24 + j, 24 + (j + 1) % 6)]
    P, ix = np.array(P, float), np.array(ix)
    return P[ix].reshape(-1, 3), np.arange(len(ix) * 3).reshape(-1, 3)             # caras separadas: aristas vivas


@lru_cache(1)
def _campo():
    """Lugar, giro y tamaño de cada cristal: una alfombra apilada."""
    from scipy.spatial import cKDTree
    rg = np.random.default_rng(26)
    p = np.stack([rg.uniform(-9, 9, 30000), rg.uniform(-5, 20, 30000)], 1)
    g = rg.gamma(5., .046, 30000).clip(.10, .52)
    orden = np.argsort(-g)
    t = cKDTree(p)
    ok = np.ones(len(p), bool); r = []
    for i in orden:
        if ok[i]:
            r.append(i)
            ok[t.query_ball_point(p[i], g[i] * .80)] = False
    p, g = p[r], g[r]
    ej = rg.standard_normal((len(p), 3)); ej[:, 2] *= .45; ej /= np.linalg.norm(ej, axis=1, keepdims=True)
    return p, g, ej, rg.uniform(0, 6.28, len(p)), rg.uniform(0, 1, len(p))


def arrastre(b):
    """Los cristales pesan: cuando el carro arranca o frena, la alfombra se queda atrás."""
    return float(sum(s * onda(b, t, .55, t + .7, 1.0) for t, s in ((22.4, 1), (24.6, -1), (26.8, 1), (28.8, -1), (31, 1))))


def cristales(b):
    E = V.E
    X.fondo(E, NO, 1.4)
    ar = arrastre(b)
    p, g, ej, an, co = _campo()
    base, ib = _cristalito()
    R = F.giros(ej, an + .05 * ar)
    al = .16 * ruido(np.stack([p[:, 0] * .06, p[:, 1] * .06, 0 * p[:, 0]], -1)) + .10 * co
    c = np.stack([p[:, 0] + .62 * ar, p[:, 1], al], 1)
    c += .012 * np.stack([np.sin(b * 3 + an), np.cos(b * 2.6 + an), 0 * an], 1)
    vis = (c[:, 1] > -4.5)
    c, R, g, co = c[vis], R[vis], g[vis], co[vis]
    P = np.einsum("nij,vj->nvi", R, base) * (g * .95)[:, None, None] + c[:, None]
    ix = (ib[None] + (np.arange(len(c)) * len(base))[:, None, None]).reshape(-1, 3)
    C = np.repeat(mez(np.array((1., .90, .70)), np.array((1., .60, .22)), co[:, None] ** 2), len(base), 0)
    o_ = E.malla("oto", P.reshape(-1, 3), ix, E.m("oto", calcita), P.reshape(-1, 3), C)
    o_.data.shade_flat()
    # gel: se tuerce como una gelatina entre los cristales y las células
    nx, ny = 200, 220
    x, y = np.meshgrid(np.linspace(-9, 9, nx), np.linspace(-1.9, 20, ny), indexing="ij")
    for k, z0, mm in (("gel1", -.28, .62), ("gel2", -1.75, .06)):
        z = z0 + .10 * ruido(np.stack([x * .08, y * .08, 0 * x], -1))
        E.malla(k, np.stack([x + mm * ar, y, z], -1).reshape(-1, 3), tri(nx, ny), E.m("gelo", lambda: membr("gelo", (.50, .80, 1.), .62, .16)))
    fr = np.meshgrid(np.linspace(-9, 9, 160), np.linspace(0, 1, 24), indexing="ij")
    E.malla("gelf", np.stack([fr[0] + ar * mez(.62, .06, fr[1] ** 1.0), -1.9 + 0 * fr[0], -.28 - 1.47 * fr[1]], -1).reshape(-1, 3), tri(160, 24), E.m("gelofr", lambda: membr("gelofr", (.50, .80, 1.), .62, .20, .14, .75)))
    # células con pelos
    mc = E.m("cpel", lambda: V.tejido("cpel", (.95, .50, .52), (.68, .22, .36), NO, DO, relieve=.22, sss=.6, radio=.25, rug=.3, mojado=.8, brillo=.06))
    mn = E.m("cnuc", lambda: V.tejido("cnuc", (.44, .10, .36), (.26, .04, .26), NO, DO, relieve=.2, sss=.4, radio=.1, brillo=.05))
    ms = E.m("csop", lambda: V.tejido("csop", (.62, .56, .84), (.40, .34, .66), NO, DO, relieve=.2, sss=.6, radio=.2, rug=.35, mojado=.7))
    mp = E.m("pel2", lambda: V.tejido("pel2", (1., .84, .44), (.92, .56, .20), NO, DO, relieve=.05, sss=.4, radio=.1, rug=.3, mojado=.6, brillo=.20))
    ra = E.m("rayo", lambda: X.luz("rayo", ELE, 6.))
    ps, pn = [], []
    n = 0
    for fy in range(3):
        for i in range(-9, 10):
            x0, y0 = .92 * i + .46 * (fy % 2), -1.35 + .92 * fy
            M = np.diag((.36, .36, .92, 1.)); M[:3, 3] = (x0, y0, -2.75)
            E.copia(f"cp{n}", ("bola", V._mbola), M, (1, 1, 1), mc)
            bola(E, f"cnu{n}", v3(x0, y0 - .24, -3.0), .19, mn)
            M = np.diag((.26, .26, 1.0, 1.)); M[:3, 3] = (x0 + .46, y0 + .05, -2.95)
            E.copia(f"cs{n}", ("bola", V._mbola), M, (1, 1, 1), ms)
            for h in range(9):
                L = .62 + .085 * h
                u = np.linspace(0, 1, 12)
                q0 = v3(x0 - .20 + .05 * h, y0 + .05 * ((h * 4) % 3 - 1), -1.92)
                ps.append(cable(np.stack([q0[0] + (.62 * ar * .62) * u ** 1.5 * (L / 1.3), q0[1] + 0 * u, q0[2] + L * u], 1), .024 * (1 - .3 * u), 7)[::2])
            c_ = np.stack([x0 + .10 * np.sin(np.linspace(0, 5, 30) + n), y0 + 0 * np.linspace(0, 1, 30), np.linspace(-3.6, -7, 30)], 1)
            pn.append(cable(c_, .055, 9)[::2])
            fu = abs(ar)
            for h in range(2):
                w = (b * 1.9 + n * .29 + .5 * h) % 1
                j = int(w * 29)
                bola(E, f"rn{n}_{h}", c_[j], .10 * fu * math.sin(math.pi * w), ra)
            n += 1
    E.malla("pelos2", *SA.junta(ps), mp)
    E.malla("nerv2", *SA.junta(pn), E.m("nv2", lambda: V.tejido("nv2", (.96, .84, .50), (.80, .56, .24), NO, DO, relieve=.15, sss=.5, radio=.2, rug=.3, mojado=.8)))
    s = float(sua(b, 26.2, 3.))                                              # primero vuela al ras de los cristales; después baja a ver los pelos
    k = (b - 21) / 12
    o1, f1 = v3(-1.6 + 1.6 * k, -2.4 + 6.5 * k, 1.75 + .25 * math.sin(k * 5)), v3(.8, 2.0 + 7.0 * k, .0)
    o2, f2 = v3(-1.5 + 1.8 * k, -8.6 + .8 * k, -.4), v3(.0, -1., -1.45)
    o, f = mez(o1, o2, s), mez(f1, f2, s)
    o = o + v3(0, -1.6, .8) * math.sin(math.pi * s)
    E.camara(o, f, (.12 * math.sin(b * .5) * (1 - s), 0, 1), 60, np.linalg.norm(f - o) if s > .5 else 3.4, 13.)
    V.linterna(o, f, (1, 0, 0), 230 + 330 * s, (1., .93, .82), .9, .25)
    E.foco("fondo", (1, 11, 3.6), 5200, (1., .70, .36), 1.)
    E.foco("sol", (-7, 3, 2.4), 3000, (.50, .68, 1.), .5)
    q = V.semillas(120, 71)
    mb = E.m("bri", lambda: X.luz("bri", (1., .85, .55), 3.))
    for i in range(120):                                                    # motas del líquido por encima
        bola(E, f"mo{i}", v3(-7 + 14 * q["z"][i], -2 + 20 * q["f"][i] / 6.283, .7 + 4.5 * q["r"][i]) + .15 * v3(math.sin(b + i), math.cos(b * .8 + i), math.sin(b * .7 + 2 * i)), .018 + .018 * abs(q["v"][i]), mb)
    E.foco("abajo", (0, -4.5, -5.), 260 * s, (.70, .50, 1.), 1.)


def calcita():
    q = V.Nodos("oto")
    b = q.b.inputs
    c = q("Attribute", 0, _attribute_name="c")
    q.une(c, b["Base Color"])
    b["Roughness"].default_value, b["Coat Weight"].default_value, b["Coat Roughness"].default_value = .09, 1., .04
    b["Subsurface Weight"].default_value, b["Subsurface Scale"].default_value = .55, .25
    b["Subsurface Radius"].default_value = (1., .75, .5)
    s = q("MixShader", i0=.42, i1=q.b.outputs[0], i2=q("BsdfTranslucent", Color=c))
    return q.fin(s, NO, DO)


# ---------- Cuerpo de cristal ----------
def cam_bio(b):
    z = (b - 33) / 19
    f = v3(.13, 0, 1.31)
    return f + v3(-.55 + .55 * z, -2.90, .18), f, (0, 0, 1), 42


def masa(q):
    """Centro de masa aproximado de la persona arrodillada."""
    return .50 * mez(q["cad"], q["hom"], .55) + .14 * mez(q["hom"], q["hom"] + v3(.03, 0, .24), 1.) + .24 * mez(q["cad"], q["a"]["r"] * (1, 0, 1), .42) + .12 * mez(q["a"]["r"], q["a"]["t"], .45) * (1, 0, 1)


def biomec(b):
    E = V.E
    q = pose(b); q["aire"] = .3
    g = q["g"]
    SA.sala(X.Cristal(E, ("cue_tela", "brazo_i"), ("unas", "aros")), 0, q, .15 if g > .4 else .85, 0.)
    X.correas(E, q); X.luces(E)
    E.foco("detalle", (-.2, -1.5, 1.7), 16, (1., .95, .90), .5, (.2, 0, 1.2), "AREA")
    T = A1.organos(0, q, 0, False, A5.esqueleto(q))
    m = E.m("mesp", lambda: A4.enciende(V.tejido("mesp", (.74, .085, .06), (.42, .03, .025), dens=0, tipo="musculo", relieve=.22, sss=.35, radio=.03, mojado=.5), 1.))
    on = (1 - .85 * g) * (.65 + .35 * math.sin(b * 2.1) ** 2)
    for sg in (-1, 1):
        w = np.linspace(0, 1, 90)
        c = T(np.stack([mez(.02, T.L - .02, w), sg * (.026 + .006 * np.sin(np.pi * w)), -.098 - .004 * np.sin(np.pi * w)], -1))
        h, N, ix = cable(c, .0015 + .0135 * np.sin(np.pi * w ** .8) ** .6, 30)
        an = np.linspace(0, 6.283, 31)
        U = np.stack(np.broadcast_arrays(np.cos(an)[None], np.sin(an)[None], w[:, None] * .9), -1)
        E.malla(f"erec{sg}", h.reshape(-1, 3), ix, m, U.reshape(-1, 3), np.tile(np.array((.9 * g, .06, .03)) + .25 * (1 - g) * np.array((.42, .10, .05)), (h.shape[0] * h.shape[1], 1)))
        z = q["a" if sg < 0 else "b"]
        d = uni(z["r"] - z["h"])
        a0, z0 = q["cad"] + v3(-.062, sg * .045, .062), z["h"] + d * .165 + v3(-.014, sg * .020, 0)            # glúteo: del hueso de la cadera al fémur
        h, i2, u = BM.huso(a0, z0, .040, v3(-.030, sg * .010, 0), corre=.48, n=100, m=44)
        E.malla(f"glut{sg}", h, i2, m, u, np.tile(np.array((.50, .12, .05)) * on, (h.shape[0] * h.shape[1], 1)))
        # recto del abdomen, adelante
        w = np.linspace(0, 1, 90)
        c = T(np.stack([mez(.175, T.L + .010, w), sg * (.024 - .008 * w), .078 - .010 * w ** 2], -1))
        ta = .0010 + .0125 * np.sin(np.pi * w) ** .4 * (1 - .30 * np.exp(-((w[:, None] - np.array((.22, .44, .66))) / .018) ** 2).sum(1))
        h, N, ix = cable(c, ta, 30)
        E.malla(f"recto{sg}", h.reshape(-1, 3), ix, m, U.reshape(-1, 3), np.tile(np.array((.50, .12, .05)) * on, (h.shape[0] * h.shape[1], 1)))
    for n in "ab":
        A5.tapa(E, "tapa" + n, q[n])
    if g > .05:
        bola(E, "zon", T(v3(T.L - .075, 0, -.060)), .060 * g, E.m("zonr", lambda: X.halo("zonr", (1., .06, .03), 1.6)))
    o, f, up, fov = cam_bio(b)
    E.camara(o, f, up, fov, np.linalg.norm(f - o), 80)


def puntos(b):
    if 5 <= b < 12:
        P, ix, ejes, car, rc = _laberinto()
        return {}
    if not 33 <= b < 52:
        return {}
    q = pose(b)
    pr = X.proyecta(*cam_bio(b))
    T = A1.Tronco(q)
    ce, M, t = X.marco_cabeza(q)
    c = masa(q)
    pi = lambda x: pr(v3(x, 0, .652))
    return dict(g=round(q["g"], 3), masa=pr(c), piso=pi(c[0]), ba=pi(q["a"]["bola"][0]), bb=pi(q["a"]["r"][0] + .045), ore=pr(ce + t * (M @ v3(1.0, -.08, 0))), ojo=pr(ce + t * (M @ v3(0, .06, 1.))), cad=pr(q["cad"]), hom=pr(q["hom"]), rod=pr(q["a"]["r"]),
                glu=pr(q["cad"] + v3(-.085, -.05, -.02)), abd=pr(T(v3(.33, -.02, .080))), lum=pr(T(v3(T.L - .075, 0, -.10))))


def tomar(b):
    if b < 5: cuarto(b)
    elif b < 12: laberinto(b)
    elif b < 21: canal(b)
    elif b < 33: cristales(b)
    elif b < 52: biomec(b)
    else: cuarto(b)
    V.E.cierra()


if __name__ == "__main__":
    X.principal(globals())
