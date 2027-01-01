#!/usr/bin/env python3
"""037 Plancha larga en el reformer: por qué te falta el aire. Pipo traba el aire -> la sangre se llena de dióxido de carbono -> las neuronas de la base del cerebro dan la alarma -> cuerpo de cristal: la orden baja al diafragma, y qué pasa con la cintura si no respirás.

Simplificado a propósito: las moléculas se agrandan muchísimo, se dibujan pocas neuronas y el nervio frénico se muestra de un solo lado. Lo que corta la apnea también depende de otras señales (el propio diafragma).
"""
import math
from functools import lru_cache

import numpy as np

import cine3d as X
import viaje_021 as A1
import viaje_022 as A2
import viaje_024 as A4
import viaje_025 as A5
import viaje_029 as A9
from cine3d import BM, F, SA, V, bola, cable, esfera, mez, onda, ruido, sua, tramo, tri, uni, v3  # noqa: F401

NOMBRE, BPM, PULSOS = "viaje_037", 78, 52
CAPAS = 26
SA.COLOR.update(tela=(.03, .24, .27), media=(.96, .88, .76), ribete=(1., .55, .30), muro=(.40, .30, .24), cuero=(.16, .045, .06), cielo=(1., .88, .76))
CO2, ALARMA = (.55, .30, 1.), (1., .36, .06)


# ---------- Ejercicio ----------
def atras(b):
    """Cada 4 pulsos el carro se va hacia atrás y vuelve."""
    f = b % 4
    return float(sua(f, .2, 1.7) * (1 - sua(f, 2.1, 1.8)))


def traba(b):
    """El error: aguanta el aire."""
    if b < 24:
        return 1.
    if b < 44:
        return float(sua(b, 28., .6) * (1 - sua(b, 34.2, .8)))
    return float(sua(b, 50.6, 1.2))


def hunde(b):
    """Y la cintura se cae."""
    if not 24 <= b < 44:
        return 0.
    return float(sua(b, 29.4, 2.2) * (1 - sua(b, 34.2, 1.6)))


def co2(b):
    """Cuánto dióxido de carbono se juntó, de ejemplo."""
    return float(tramo(b, (0, .45), (5, .55), (14, .92), (24, .40), (28, .40), (34, .96), (37, .55), (40, .34), (44, .32), (50, .32), (52, .45)))


def pose(b):
    k, g = atras(b), hunde(b)
    te = math.radians(mez(3, 21, k))
    W = v3(1.268, 0, 1.062)
    S = W + .462 * v3(-math.sin(te), 0, math.cos(te))                       # hombros
    al = .832                                                              # altura del tobillo con el talón levantado
    dz = S[2] - al
    fi = math.asin(dz / 1.345)
    R = np.array(((-math.cos(fi), 0, math.sin(fi)), (0, 1, 0), (-math.sin(fi), 0, -math.cos(fi))))
    u, n = R @ v3(1, 0, 0), R @ v3(0, 0, 1)
    vi = .0012 * math.sin(b * 29) * (traba(b) if b < 24 else g)
    hom = S - R @ v3(.015, 0, .005)
    cad = hom + .50 * u + n * (.034 * g - .010 + vi)
    q = dict(hom=hom, cad=cad, gira=R, alza=math.pi - fi - .22, k=k, g=g, fi=fi)
    q["med"] = hom + .215 * u - n * (.012 - .020 * g)
    q["lum"] = hom + .380 * u + n * (.052 * g - .006 + vi)
    for m, y in (("a", -1), ("b", 1)):
        h = cad + R @ v3(.02, y * .080, -.004)
        t = v3(S[0] - 1.345 * math.cos(fi), y * .070, al)
        d = t - h; L = np.linalg.norm(d); d = d / L
        L1, L2 = .43, .41
        x = (L1 ** 2 - L2 ** 2 + min(L, .838) ** 2) / (2 * min(L, .838))
        r = h + d * x * L / min(L, .838) + uni(v3(-d[2], 0, d[0]) * (1 if -d[2] * n[0] + d[0] * n[2] > 0 else -1)) * math.sqrt(max(L1 ** 2 - x * x, 0)) * .5
        z = X.pie(dict(h=h, r=r, t=t, k=.45), 12)
        z["bola"] = t + v3(.020, 0, -.150); z["ded"] = z["bola"] + v3(.052, 0, -.008); z["tal"] = t + v3(-.050, 0, -.012)
        q[m] = z
    q["carro"] = q["a"]["t"][0] + .60
    q["bz"] = {}
    for s in (-1, 1):
        ho = hom + R @ v3(.015, s * .165, .005)
        w = v3(W[0], s * .185, W[2])
        co = ho + .247 * uni(w - ho + v3(-.012, s * .02, 0))
        f = uni(v3(.86, -s * .05, -.50))
        q["bz"][s] = (ho, co, w, f, uni(v3(f[2], 0, -f[0])))
    # respira: toma aire al irse, lo suelta al volver
    f = b % 4
    q["aire"] = float(mez(float(sua(f, .2, 1.8) * (1 - sua(f, 2.2, 1.7))), .92, traba(b)))
    q["sale"] = float(sua(f, 2.1, .3) * (1 - sua(f, 3.6, .4))) * (1 - traba(b))
    return q


def pecho(q):
    return A1.Tronco(q)(v3(.09, -.03, .02))


def cuarto(b):
    E = V.E
    q = pose(b)
    fin = b > 40
    SA.sala(E, 0, q, .15 if b < 5 or b > 50.6 else .85, .05 * math.sin(b * math.pi / 6.5), .8 * q["sale"])
    X.luces(E)
    E.mat["cielo"].node_tree.nodes["Principled BSDF"].inputs["Emission Strength"].default_value = 1.5
    E.foco("cara", (2.3, -2.0, 1.7), 26, (1., .92, .84), .8, (1.3, 0, 1.6), "AREA")
    if q["sale"] > .02:
        A1.soplo(E, b, q, False, 1.3 * q["sale"])
    ce, M, t = X.marco_cabeza(q)
    o0, f0 = v3(3.30, -3.15, 1.62), v3(.90, 0, 1.17)
    if not fin:
        z = float(sua(b, 1.8, 3.2)) ** 1.5
        cu = ce + v3(-.045, -.160, .0)                                        # la sien: por ahí entra a la sangre de la cabeza
        o, f = mez(o0, cu + v3(.03, -.15, .01), z), mez(f0, cu, min(1, 1.5 * z))
    else:
        z = float(sua(b, 44, 8)); an = -.42 * (1 - z)
        w = o0 - f0
        o, f = f0 + v3(w[0] * math.cos(an) - w[1] * math.sin(an), w[0] * math.sin(an) + w[1] * math.cos(an), w[2] + .25 * math.sin(math.pi * z)), f0
    L = np.linalg.norm(f - o)
    E.camara(o, f, (0, 0, 1), 42, L, 60 if L > 1 else 130)


# ---------- La sangre se llena de dióxido de carbono ----------
NS, DS = (.075, .012, .018), .045


@lru_cache(1)
def _vaso():
    return V.Camino([(0, 0, 0), (.4, 6, .2), (-.6, 13, .9), (-2.2, 20, .6), (-2.4, 28, -.6), (-.5, 36, -.8), (1, 44, 0)])


def r_vaso(S, A):
    return 2.35 + .12 * ruido(np.stack(np.broadcast_arrays(np.cos(A) * .5, np.sin(A) * .5, np.asarray(S) * .12), -1))


def _mco2():
    """Molécula de dióxido de carbono: un carbono entre dos oxígenos."""
    p, _, i = esfera(18, 24)
    p = p.reshape(-1, 3)
    return SA.junta([(p * .62, i), (p * .50 + v3(.86, 0, 0), i), (p * .50 - v3(.86, 0, 0), i)])


def molecula(E, k, c, tam, b, i, m):
    M = np.eye(4)
    g = V.semillas(400, 77)
    M[:3, :3] = F.giros(g["e"][i:i + 1], np.array([g["f"][i] + b * .9 * g["v"][i]]))[0] * tam
    M[:3, 3] = c
    E.copia(k, ("co2", _mco2), M, (1, 1, 1), m)


def mat_co2():
    return V.liso("co2m", (.42, .20, .95), .22, brillo=.55, coat=1., sss=.3)


def sangre(b):
    E = V.E
    X.fondo(E, NS, 1.3)
    cam = _vaso()
    s0 = .8 + 1.35 * (b - 5)
    Pp, _, U, ix = V.tubo(cam, np.linspace(max(s0 - 1, 0), s0 + 20, 420), r_vaso, 220)
    E.malla("vas", Pp, ix, E.m("vas", lambda: V.tejido("vas", (.80, .25, .20), (.50, .07, .07), NS, DS, tipo="celdas", relieve=.30, sss=.5, radio=.4, rug=.38, mojado=.7)), U)
    o = cam.punto(np.array([s0]), np.array([.9]), np.array([.35]))[0]
    f = cam.en(np.array([s0 + 5.5]))[0][0]
    av = 2.6 * (b - 5)
    c = co2(b)
    V.pon_globulos(cam, 120, 11, b, av, s0 + .5, 18, r_vaso, .34, mez(V.VIVA * 1.25, np.array((.42, .03, .05)), .45 * float(sua(b, 7, 6))), E.m("gls", lambda: V.mat_globulo("gls", NS, DS)), o, libre=1.5)
    m = E.m("co2m", mat_co2)
    g = V.semillas(300, 52)
    d_ = np.arange(300) / 300
    for i in range(300):
        # entran desde la pared y se van juntando: cada una aparece en su momento
        ap = float(sua(c, .34 + .58 * d_[i], .05))
        s = s0 + .9 + (g["z"][i] * 15 + av * .95 - s0) % 15
        r = float(r_vaso(s, g["a"][i])) - .25
        rr = r * mez(1., g["r"][i] * .92, float(sua(c, .36 + .58 * d_[i], .14)))
        P = cam.punto(np.array([s]), np.array([g["a"][i] + .15 * b * g["v"][i]]), np.array([rr]))[0]
        di = np.linalg.norm(P - o)
        t = .115 * ap * float(sua(di, 1.1, .9) * (1 - sua(s - s0, 13.5, 2.)))
        molecula(E, f"m{i}", P, max(t, 1e-4), b, i, m)
    E.camara(o, f, (.25 * math.sin(b * .35), 0, 1), 72, 4.5, 14.)
    V.linterna(o, f, (1, 0, 0), 330, (1., .95, .92), .9, .3)
    E.foco("fondo", cam.en(np.array([s0 + 14.]))[0][0], 620, (1., .42, .30), 1.)
    E.foco("lila", cam.en(np.array([s0 + 5.]))[0][0], 160 * max(0., c - .4) * 1.7, CO2, .6)


# ---------- Las neuronas que avisan ----------
NB, DB = (.014, .016, .050), .030


def disparos(b):
    """Cada vez más seguido."""
    ts = [17., 18.2, 19.2, 20., 20.7, 21.3, 21.8, 22.25, 22.7, 23.1, 23.5, 23.9]
    return sum(onda(b, t - .06, .08, t + .03, .28) for t in ts), ts


@lru_cache(1)
def _lugares():
    rg = np.random.default_rng(21)
    L = [v3(0, 0, 0)]
    while len(L) < 22:
        c = v3(rg.uniform(-7, 7), rg.uniform(-1.5, 12), rg.uniform(-7, 7))
        if all(np.linalg.norm(c - d) > 3.1 for d in L) and not (c[1] < 2.5 and math.hypot(c[0], c[2]) < 4):
            L.append(c)
    return L


def capilar_c():
    from scipy.interpolate import CubicSpline
    p = np.array([(-9, 1.5, 5.5), (-4.5, .6, 3.0), (-1.7, .5, 1.1), (-1.35, .5, -1.2), (-2.6, 1., -4.), (-5., 2., -8.)])
    return CubicSpline(np.arange(6), p)(np.linspace(0, 5, 260))


def neuronas(b):
    E = V.E
    X.fondo(E, NB, 1.7)
    al, _ = disparos(b)
    al = min(al, 1.2)
    base = float(sua(b, 15.5, 3.5))                                         # se van cargando
    m = E.m("neu7", lambda: A2.mat_neurona("neu7"))
    for i, c in enumerate(_lugares()):
        ph = 0 if i == 0 else .12 * np.linalg.norm(c) / 3
        a_ = min(disparos(b - ph)[0], 1.2)
        col = mez(np.array((.10, .16, .55)), np.array((1.3, .42, .05)), base) * (.8 + .5 * base) + a_ * np.array((2.6, .95, .15)) * (1. if i == 0 else .7)
        M = np.eye(4)
        an = 1.1 * i
        M[:3, :3] = np.array(((math.cos(an), -math.sin(an), 0), (math.sin(an), math.cos(an), 0), (0, 0, 1))) * (1.15 if i == 0 else .9); M[:3, 3] = c
        E.copia(f"nq{i}", (f"mot{i % 4}", lambda i=i: A4.motora(i % 4)), M, col, m)
    # capilar con sangre: de ahí sale el dióxido de carbono
    c = capilar_c()
    E.malla("cap", *cable(c, .62 + .03 * np.sin(np.arange(260) * .2), 40)[::2], E.m("cap7", lambda: V.membrana("cap7", (.95, .32, .26), NB, DB, .45, .62, tipo="celdas")), c[:, None].repeat(41, 1).reshape(-1, 3))
    g = V.semillas(60, 8)
    gm = E.m("glb", lambda: V.mat_globulo("glb", NB, DB))
    for i in range(26):
        f = (i / 26 + .035 * b) % 1
        P = c[int(f * 259)] + .16 * g["e"][i] / 2
        M = np.eye(4); M[:3, :3] = F.giros(g["e"][i:i + 1], np.array([g["f"][i] + .5 * b]))[0] * .36; M[:3, 3] = P
        E.copia(f"gq{i}", ("globulo", V._mglob), M, np.array((.55, .03, .04)), gm)
    mc = E.m("co2m", mat_co2)
    h = V.semillas(170, 63)
    LU = _lugares()
    for i in range(170):                                                   # cruzan la pared y llegan a las neuronas
        f = (h["z"][i] + .16 * (b - 14)) % 1
        ini = c[int(mez(40, 190, h["k"][i] * 5 % 1))] + .5 * uni(h["e"][i])
        q = LU[0] if i % 3 else LU[1 + i % 21]
        fin = q + .95 * uni(h["e"][(i * 7) % 170])
        P = mez(ini, fin, float(sua(f, .1, .85))) + .5 * math.sin(math.pi * f) * h["e"][(i * 3) % 170] * .6
        t = .105 * math.sin(math.pi * f) ** .5 * float(sua(b, 14 + 1.5 * h["v"][i] * h["v"][i], .8))
        molecula(E, f"m{i}", P, max(t, 1e-4), b, i, mc)
    # la alarma baja por el cable
    d, ts = disparos(b)
    for j, t in enumerate(ts):
        f = (b - t) / 1.1
        k = float(0 < f < 1)
        z = -.5 - 10 * max(0., min(f, 1.))
        w = (-z - .5) / 12
        P = 1.15 * v3(.14 * math.sin(w * 9), .14 * math.cos(w * 7) - .14 + 1.2 * w ** 2, z)
        bola(E, f"al{j}", P, .15 * k + 1e-4, E.m("rayo7", lambda: X.luz("rayo7", ALARMA, 7.)))
        bola(E, f"ah{j}", P, .75 * k + 1e-4, E.m("rayoh7", lambda: X.halo("rayoh7", ALARMA, 1.3)))
    bola(E, "ahh", v3(0, 0, 0), 1.7 + .9 * al, E.m("almh", lambda: X.halo("almh", ALARMA, .55))) if al > .03 else None
    z = (b - 14) / 10
    an = -.55 + .55 * z
    di = float(tramo(b, (14, 7.8), (18, 6.2), (24, 6.4)))
    f = v3(-.35 * (1 - z), 0, .15 - .6 * float(sua(b, 20, 4)))
    o = f + di * v3(math.sin(an), -math.cos(an), .16 + .12 * z)
    E.camara(o, f, (.05 * math.sin(b), 0, 1), 56, di, 9.)
    E.foco("cam", o + v3(1.5, 0, 2.), 420, (.80, .80, 1.), .6)
    E.foco("contra", f + v3(-3.5, 5, 2.5), 800, (.75, .30, 1.), 1.2)
    E.foco("contra2", f + v3(4., 4, -2.), 560, (.15, .50, 1.), 1.2)
    E.foco("alarma", v3(.3, -1.4, .4), 260 * al, ALARMA, .5)


# ---------- Cuerpo de cristal ----------
def esqueleto(q):
    """Brazo cercano, clavícula y omóplato con el cuerpo inclinado boca abajo."""
    ho, co, mu, u, n = q["bz"][-1]
    f = uni(mu - co)
    q2 = dict(q, bz={-1: (ho, co, mu, f, uni(np.cross(v3(0, 1, 0), f)))})
    B = A2.esqueleto(q2)[:3] + A2.esqueleto(q)[3:-2]
    T = A1.Tronco(q)
    g = lambda *x: T(v3(*x) + v3(-.030, 0, 0))
    B.append([(g(-.012, -.012, .068), g(-.020, -.075, .058), .0085, .0072), (g(-.020, -.075, .058), g(.003, -.151, .039), .0072, .0088)])
    a, b_, c_ = g(.019, -.129, -.017), g(.115, -.092, -.070), g(-.012, -.060, -.072)
    B.append([(a, b_, .0100, .0062), (b_, c_, .0062, .0058), (c_, a, .0058, .0080), (mez(a, b_, .5), mez(c_, b_, .5), .0070, .0055), (mez(a, c_, .5), mez(b_, c_, .3), .0060, .0050), (a, g(.001, -.155, .029), .0080, .0072)])
    return B


def cam_bio(b):
    z = (b - 24) / 20
    x = pose(b)["hom"][0]
    f = v3(1.10 + .6 * (x - 1.2), -.02, 1.34)
    return f + v3(1.10 - .95 * z, -2.42 - .10 * z, .22 - .10 * z), f, (0, 0, 1), 42


def frenico(q):
    """Del cuello, por al lado del corazón, hasta el diafragma: todo por dentro."""
    T = A1.Tronco(q)
    U0, alto = A1.domo(q["aire"])
    ce, M, t = X.marco_cabeza(q)
    h = lambda *x: ce + t * (M @ v3(*x))
    c, _ = A9.spl([h(0, -.45, -.30), h(0, -.80, -.38), T(v3(-.045, -.004, -.045)), T(v3(-.010, -.030, -.014)), T(v3(.050, -.036, .018)), T(v3(.120, -.046, .030)), T(v3(U0 - alto * .93, -.046, .022))], 200)
    return c


def biomec(b):
    E = V.E
    q = pose(b)
    g, k = q["g"], q["k"]
    al = traba(b) * float(sua(b, 29, 2.5)) * (.55 + .45 * math.sin(b * math.pi * 2)) if b < 35 else 0.
    SA.sala(A2.Todo(E, A2.GAFA + ("cue_tela", "brazo_i"), ("unas", "aros")), 0, q, .15 if traba(b) > .4 else .85, .0)
    X.luces(E, .62)
    E.mat["cielo"].node_tree.nodes["Principled BSDF"].inputs["Emission Strength"].default_value = .42      # contraluz suave: se ve mejor el cristal
    E.foco("detalle", (.9, -2.0, 1.6), 24, (1., .95, .90), .6, (.8, 0, 1.2), "AREA")
    T = A1.organos(b, q, float(traba(b)), True, esqueleto(q))
    w, _ = A2.cerebro(E, q, b, 0.)
    for n in "ab":
        A5.tapa(E, "tapa" + n, q[n])
    tr = w(np.array([[0, -.45, -.30]]))[0]
    bola(E, "bulbo", tr, .017, E.m("bulm", lambda: X.luz("bulm", ALARMA, 3.)))
    if al > .02:
        bola(E, "bulh", tr, .05 + .07 * al, E.m("bulh", lambda: X.halo("bulh", (1., .12, .03), 1.8)))
    c = frenico(q)
    E.malla("fren", *cable(c, .0036, 12)[::2], E.m("nerv", lambda: V.liso("nerv", (.95, .80, .38), .35, coat=.6, brillo=.25)))
    for j in range(4):                                                     # una orden por cada vez que toma aire; con la alarma, muchas
        per = 4. if traba(b) < .5 else 1.
        f = ((b + .5 + j * per / 4 * (per < 2)) % per) / 1.1
        ok = 0 < f < 1 and (j == 0 or per < 2)
        P = c[int(np.clip(f, 0, 1) * 199)] if ok else c[0]
        bola(E, f"ord{j}", P, .0085 * ok + 1e-4, E.m("rayo7", lambda: X.luz("rayo7", ALARMA, 7.)))
        bola(E, f"orh{j}", P, .045 * ok + 1e-4, E.m("rayoh7", lambda: X.halo("rayoh7", ALARMA, 1.3)))
    if g > .02:
        bola(E, "zon", q["lum"] - (q["gira"] @ v3(0, 0, 1)) * .05 + v3(0, -.03, 0), .10 * g, E.m("zonr", lambda: X.halo("zonr", (1., .05, .02), 1.5)))
    if q["sale"] > .02:
        A1.soplo(E, b, q, False, 1.5 * q["sale"])
    o, f, up, fov = cam_bio(b)
    E.camara(o, f, up, fov, np.linalg.norm(f - o), 80)


def puntos(b):
    if not 24 <= b < 44:
        return {}
    q = pose(b)
    pr = X.proyecta(*cam_bio(b))
    T = A1.Tronco(q)
    U0, alto = A1.domo(q["aire"])
    ce, M, t = X.marco_cabeza(q)
    return dict(g=round(q["g"], 3), c=round(co2(b), 3), tr=round(traba(b), 3), sale=round(q["sale"], 3), k=round(q["k"], 3), hom=pr(q["hom"]), lum=pr(q["lum"]), cad=pr(q["cad"]), tob=pr(q["a"]["t"]), dia=pr(T(v3(U0 - alto * .6, -.08, .0))), bul=pr(ce + t * (M @ v3(0, -.45, -.30))))


def tomar(b):
    if b < 5: cuarto(b)
    elif b < 14: sangre(b)
    elif b < 24: neuronas(b)
    elif b < 44: biomec(b)
    else: cuarto(b)
    V.E.cierra()


if __name__ == "__main__":
    X.principal(globals())
