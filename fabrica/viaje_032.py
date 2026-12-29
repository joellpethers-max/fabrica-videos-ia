#!/usr/bin/env python3
"""032 Sentado en la caja del reformer: por qué se te duerme la pierna. Pipo -> el nervio apretado -> los cables se apagan -> vuelve la sangre y disparan solos -> cuerpo de cristal con el nervio ciático.

Simplificado a propósito: se dibujan pocos cables y los minutos van en segundos. No reemplaza una consulta: si pasa seguido o no se va, hay que consultar.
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

NOMBRE, BPM, PULSOS = "viaje_032", 84, 56
CAPAS = 20
SA.COLOR.update(tela=(.05, .22, .15), media=(.88, .42, .34), ribete=(1., .74, .62), muro=(.34, .30, .46), cuero=(.13, .08, .05), cielo=(1., .86, .80))
ORO, CHISPA = np.array((1., .66, .14)), np.array((.62, .55, 1.))
LAT = v3(0, 1, 0)
BORDE, TAPA = .56, .930                                                    # dónde termina la caja y su altura


# ---------- Ejercicio ----------
def libre(b):
    """0 sentado atrás con el borde clavado en el muslo, 1 sentado sobre los huesos con el muslo libre."""
    if b < 30:
        return 0.
    if b < 47:
        return float(sua(b, 36.6, 2.0))
    return float(tramo(b, (47, 1.), (52.6, 1.), (54.8, 0.), (56, 0.)))


def hormigas(b):
    """Cuánto hormiguea el pie."""
    if b < 5:
        return float(sua(b, .3, 1.2))
    if b < 47:
        return float(sua(b, 38.6, 1.2) * (1 - sua(b, 41.6, 3.)))
    return 0.


def tobillo(b):
    """El pie se mueve en círculos chicos: la bomba de la pantorrilla."""
    if b < 30:
        return 34.
    k = float(sua(b, 41., 1.2)) if b < 47 else float(1 - sua(b, 52.4, 1.6))
    return 34 - 6 * k + 24 * k * math.sin(b * math.pi / 2 * 1.0)


def pose(b):
    s = libre(b)
    x = BORDE - mez(.305, .085, s)
    cad = v3(x, 0, TAPA + .104)
    en = .030 * (1 - s)
    hom = cad + v3(.016 + en, 0, .502 - .010 * (1 - s))
    q = dict(cad=cad, hom=hom, carro=BORDE - .13, s=s, k=s, gira=A5.GIRA, alza=math.radians(80 + 5 * (1 - s)), ang=66)
    q["lum"] = cad + v3(.016 - .030 * (1 - s), 0, .124)
    q["med"] = cad + v3(.004 - .012 * (1 - s), 0, .302)
    ho = hormigas(b)
    for n, y in (("a", -1), ("b", 1)):
        h = cad + v3(.02, y * .082, -.004)
        r = h + v3(.428, y * .012, -.022 + .010 * s)
        ba = .012 * math.sin(b * .9 + y) * (1 - s)
        t = r + .41 * uni(v3(.05 + ba, 0, -1))
        q[n] = X.pie(dict(h=h, r=r, t=t, k=.4), tobillo(b + (0 if n == "a" else .5)) if n == "a" or b > 30 else 30)
    if ho > 0:
        for k in ("bola", "ded"):
            q["a"][k] = q["a"][k] + ho * v3(.0012 * math.sin(b * 27), 0, .0016 * math.sin(b * 33))
    q["bz"] = {}
    for g in (-1, 1):
        o = hom + v3(.012, g * .160, -.014)
        co = o + .247 * uni(v3(.02, g * .20, -.97))
        q["bz"][g] = X.brazo_libre(o, co, v3(.86, -g * .26, -.44), g)
    return q


def caja(E):
    """Caja larga del reformer, con su tapizado."""
    E.malla("cajam", *SA.cajab((BORDE - .44, -.29, .652), (BORDE - .006, .29, .894), .012), E.m("madera", None))
    E.malla("cajat", *SA.cajab((BORDE - .45, -.30, .886), (BORDE, .30, TAPA), .020, 7), E.m("cuero", None))


def aprieta_en(q):
    """Punto del muslo donde se clava el borde."""
    z = q["a"]
    f = uni(z["r"] - z["h"])
    return z["h"] + f * ((BORDE - .012 - z["h"][0]) / f[0]) + v3(0, 0, -.052)


def chispas(E, q, k, b, n=70):
    if k < .01:
        return
    z = q["a"]
    g = V.semillas(n, 17)
    m = [E.m("ch0", lambda: X.luz("ch0", (.75, .68, 1.), 6.)), E.m("ch1", lambda: X.luz("ch1", (1., .72, .22), 6.))]
    pts = [z["tal"], z["t"], z["bola"], z["ded"]]
    for i in range(n):
        u = g["z"][i] * 3; j = min(int(u), 2)
        c = mez(pts[j], pts[j + 1], u - j)
        t = b * 2.3 + g["f"][i] * 3
        ci = math.floor(t); fr = t - ci
        d = uni(v3(math.sin(ci * 12.9 + i), -.7 + .5 * math.cos(ci * 7.7 + i), math.cos(ci * 4.1 + 2 * i)))
        bola(E, f"ch{i}", c + d * (.034 + .050 * fr), .0036 * math.sin(math.pi * fr) * k, m[i % 2])


def cuarto(b):
    E = V.E
    q = pose(b)
    fin = b > 40
    SA.sala(E, 0, q, .85 if fin else .30, .10 * math.sin(b * math.pi / 7), 0 if fin else .35 * float(sua(b, .5, 1.)))
    caja(E); X.luces(E)
    E.foco("cara", (2.0, -2.2, 1.9), 30, (1., .92, .84), .8, (.3, 0, 1.3), "AREA")
    chispas(E, q, hormigas(b), b)
    o0, f0 = v3(2.55, -3.60, 1.70), v3(.52, 0, 1.12)
    if not fin:
        c = aprieta_en(q)
        pie = q["a"]["t"] + v3(.04, 0, -.02)
        y = float(sua(b, .5, 1.9)); z = float(sua(b, 2.7, 2.2)) ** 1.5
        o1, f1 = pie + v3(.85, -1.30, .52), pie + v3(-.10, 0, .30)        # primero el pie que hormiguea, después el borde de la caja
        o, f = mez(o0, o1, .62 * y), mez(f0, f1, .62 * y)
        g = c + v3(.03, -.03, .02)
        o, f = mez(o, g + v3(.22, -.24, .03), z), mez(f, g, min(1, 1.4 * z))
        bola(E, "zon", c + v3(.012, -.075, .005), .050 * float(sua(b, 2.4, .8)) * (1 + .08 * math.sin(b * 6)), E.m("zonr", lambda: X.halo("zonr", (1., .06, .02), .9)))
    else:
        z = float(sua(b, 47, 9)); an = -.35 * (1 - z)
        w = o0 - f0
        o, f = f0 + v3(w[0] * math.cos(an) - w[1] * math.sin(an), w[0] * math.sin(an) + w[1] * math.cos(an), w[2] + .2 * math.sin(math.pi * z)), f0
    L = np.linalg.norm(f - o)
    E.camara(o, f, (0, 0, 1), 46, L, 60 if L > 1 else 130)


# ---------- El nervio apretado ----------
NG, DG = (.085, .030, .020), .028


def pisa(b):
    return float(tramo(b, (5, 0.), (6.2, 0.), (9., 1.), (13, 1.)))


@lru_cache(1)
def _fase_n():
    x = np.arange(4, 14, .01)
    return x, np.concatenate([[0], np.cumsum([1.3 + 0 * t for t in x[:-1]])]) * .01


def tronco(b):
    """El nervio es un manojo de cables con sus propios vasitos: el borde lo aplasta en el medio."""
    E = V.E
    X.fondo(E, NG, 1.2)
    k = pisa(b)
    y = np.linspace(-12, 12, 360)
    pz = np.exp(-(y / 1.9) ** 2) * k
    sx, sz = 1 - .60 * pz, 1 + .30 * pz
    R = 1.75
    a = np.linspace(0, 2 * np.pi, 97)
    P = np.stack(np.broadcast_arrays((R * sx)[:, None] * np.cos(a), y[:, None], (R * sz)[:, None] * np.sin(a)), -1)
    E.malla("epi", P.reshape(-1, 3), tri(360, 97), E.m("epi", lambda: A6.membr("epi", (1., .84, .62), .46, .16, .05, .18)))
    ner = E.m("fas", lambda: A4.enciende(V.tejido("fas", (.98, .82, .44), (.84, .56, .22), NG, DG, relieve=.16, sss=.5, radio=.15, rug=.3, mojado=.8, escala=1.4), 1.))
    ps, cs = [], []
    arr = float(sua(b, 7.6, 1.8))
    for i in range(7):
        an, d = (0, 0) if i == 0 else (i * 1.047 + .3, .98)
        c = np.stack([d * math.cos(an) * sx + .05 * np.sin(y * .7 + i), y, d * math.sin(an) * sz + .05 * np.cos(y * .6 + i)], 1)
        q, _, ix = cable(c, .43 * np.sqrt(sx) * (1 + .02 * np.sin(y * 3 + i)), 28)
        q = c[:, None] + (q.reshape(len(y), 29, 3) - c[:, None]) * np.stack([np.sqrt(sx), 1 + 0 * sx, np.sqrt(sz)], 1)[:, None]
        ps.append((q.reshape(-1, 3), ix))
        l = np.exp(-(((y * .16 - b * 1.05 + i * .143) % 1 - .5) / .085) ** 2)      # la sensación sube desde el pie
        corta = 1 - arr * (1 / (1 + np.exp(-(y + .5) * 2.4)))                         # no pasa del apretón
        cs.append(np.repeat(((.08 + 2.1 * l) * corta)[:, None] * ORO, 29, 0))
    P, ix = SA.junta(ps)
    E.malla("fas", P, ix, ner, P * (1, .4, 1), np.concatenate(cs))
    # vasitos del nervio: se vacían en el apretón
    mv = E.m("vas", lambda: A6.membr("vas", (1., .20, .14), .80, .45, .22, .2))
    mg = E.m("glg", lambda: V.mat_globulo("glg", NG, DG))
    g = V.semillas(90, 6)
    av = float(tramo(b, (5, 0.), (7, 3.2), (9, 5.2), (13, 5.4)))
    for j, a0 in enumerate((-1.95, -1.15)):
        an = a0 + .30 * np.sin(y * .42 + 2 * j)
        c = np.stack([(R * sx + .10) * np.cos(an), y, (R * sz + .10) * np.sin(an)], 1)
        rr = .20 * (1 - .78 * pz) * (1 - .30 * k * (y > 0))
        q, _, ix = cable(c, rr, 24)
        E.malla(f"vas{j}", q, ix, mv)
        for i in range(34):
            u = ((g["z"][45 * j + i] * 24 + av) % 24) / 24
            n = int(u * 359)
            vac = 1 - k * float(np.exp(-((y[n]) / 2.6) ** 2)) * .98
            M = np.eye(4); M[:3, :3] = F.giros(g["e"][i:i + 1], np.array([g["f"][i] + av]))[0] * .125 * max(.02, vac)
            M[:3, 3] = c[n]
            E.copia(f"gg{j}_{i}", ("globulo", V._mglob), M, V.VIVA * 1.3, mg)
    # los dos lados del apretón: músculo de un lado, borde de la caja a través de la piel del otro
    m = E.m("alr", lambda: V.tejido("alr", (.62, .11, .09), (.34, .03, .03), NG, DG, tipo="musculo", relieve=.3, sss=.4, radio=.2, rug=.4, mojado=.7, escala=.6))
    pi = E.m("pig", lambda: V.tejido("pig", (.90, .40, .16), (.70, .22, .08), NG, DG, relieve=.12, sss=.6, radio=.3, rug=.45, mojado=.35, escala=.8))
    for sg, mat, cerca in ((-1, m, 3.15), (1, pi, 3.15)):
        x0 = sg * mez(5.4, cerca, k)
        s_, _, i3 = esfera(90, 120)
        s_ = s_.reshape(-1, 3)
        P = s_ * (2.35, 3.1, 2.3) * (1 + .03 * ruido(s_ * .5))[:, None] + (x0 + sg * .1, 0, .55)
        E.malla(f"lado{sg}", P, i3, mat, s_ * (1.4, 1.4, 1.4))
    z = float(sua(b, 5, 8)); an = -.42 + .62 * z; d = 14.2 - 4.4 * float(sua(b, 5.2, 5))
    f = v3(0, .1, -.1)
    o = f + v3(d * math.sin(an), 2.0 - 2.6 * z, -d * math.cos(an))
    E.camara(o, f, (.10 * math.sin(b * .4), 1, 0), 54, np.linalg.norm(f - o) - 1.7, 10.)
    V.linterna(o, f, (1, 0, 0), 1500, (1., .95, .90), 1.7, .7)
    E.foco("cantos", (3.5, 7.5, -5.5), 1300, (.55, .62, 1.), 1.3)
    E.foco("fondo", (0, -7, 4.), 900, (1., .45, .30), 1.6)


# ---------- Los cables se apagan y después disparan solos ----------
NK, DK = (.030, .026, .062), .040
CABLES = [(1.28 * i + .10 * math.sin(i * 5.), .18 * math.cos(i * 3.), .40 + .05 * math.sin(i * 7.)) for i in range(-5, 6)] + [(1.28 * i + .62, 1.12 + .10 * math.sin(i * 2.), .42) for i in range(-6, 6)]


def energia(b, i):
    """Cada cable aguanta un rato distinto sin sangre."""
    t = 14.2 + 4.6 * ((i * .618) % 1)
    if b < 21:
        return float(1 - sua(b, t, 1.3))
    return float(sua(b, 22.4 + 1.5 * ((i * .381) % 1), 1.0))


@lru_cache(1)
def _estallidos():
    """(cable, dónde, cuándo): disparos sueltos, sin orden, mientras vuelve la sangre."""
    rg = np.random.default_rng(32)
    r = []
    for t in np.arange(22.6, 30.2, .034):
        if rg.uniform() < np.interp(t, [22.6, 24, 27.6, 30], [.35, 1., 1., .25]):
            r.append((int(rg.integers(len(CABLES))), rg.uniform(1, 15), t + rg.uniform(-.05, .05)))
    return r


def corriente(b):
    return 0. if b < 21 else float(tramo(b, (21, 0.), (22, .6), (24, 8.), (30, 40.)))


def cables(b):
    E = V.E
    vu = b >= 21
    X.fondo(E, NK, 1.2)
    y = np.linspace(-4, 21, 760)
    m = E.m("axo", lambda: A4.enciende(V.tejido("axo", (.93, .88, .74), (.72, .60, .46), NK, DK, relieve=.10, sss=.6, radio=.2, rug=.28, mojado=.9), 1.))
    ps, cs, em = [], [], []
    est = [e for e in _estallidos() if 0 < b - e[2] < 1.3] if vu else []
    ha = E.m("esh", lambda: X.halo("esh", (.55, .48, 1.), 1.5)); pu = E.m("esl", lambda: X.luz("esl", (.85, .82, 1.), 8.))
    for i, (x, z, r) in enumerate(CABLES):
        en = energia(b, i)
        fz = (y / 3.6 + i * .37) % 1
        cu = np.exp(-(np.minimum(fz, 1 - fz) / .035) ** 2)                      # nodos: donde el cable queda descubierto
        x2, z2 = x + .16 * np.sin(y * .35 + i), z + .12 * np.cos(y * .3 + i)
        c = np.stack([x2, y, z2], 1)
        q, _, ix = cable(c, r * (1 - .55 * cu) * (1 + .03 * np.sin(y * 4 + i)), 26)
        ps.append((q.reshape(-1, 3), ix))
        l = np.exp(-(((y * .11 - b * 1.0 + i * .273) % 1 - .5) / .055) ** 2)
        orden = en * (1 if not vu else float(sua(b, 28., 1.8)))
        luz_ = (.13 * en + 2.4 * l * orden)[:, None] * ORO + (cu * (.55 * en))[:, None] * np.array((.20, .75, 1.))
        for k, y0, t0 in est:
            if k == i:
                dt = b - t0
                luz_ = luz_ + (6.5 * math.exp(-dt * 2.2) * np.exp(-((np.abs(y - y0) - dt * 6.5) / .42) ** 2))[:, None] * (CHISPA if (k + int(y0 * 3)) % 3 else ORO * 1.2)
        cs.append(np.repeat(luz_, 27, 0))
    P, ix = SA.junta(ps)
    luz_ = np.concatenate(cs)
    E.malla("axo", P, ix, m, P * (1, .5, 1), luz_)
    for h, (k, y0, t0) in enumerate(est):
        dt = b - t0
        x, z, r = CABLES[k]
        c = v3(x + .16 * math.sin(y0 * .35 + k), y0, z + .12 * math.cos(y0 * .3 + k))
        id_ = _estallidos().index((k, y0, t0)) % 90
        bola(E, f"eh{id_}", c, 1.25 * math.exp(-dt * 2.8) * min(1, dt / .06) + .001, ha)
        for j in range(5):
            d = uni(v3(math.sin(j * 2.4 + h), .6 * math.cos(j * 1.9 + k), 1.2 + math.cos(j * 3.1)))
            bola(E, f"el{id_}_{j}", c + d * (r + 1.5 * dt), .060 * max(0., 1 - dt / .8), pu)
    # capilares encima de los cables: vacíos primero, después la sangre vuelve de golpe
    ll = float(sua(b, 21.2, 1.8)) if vu else .0 if b > 14 else float(1 - sua(b, 13, 1.))
    mv = E.m("capk", lambda: A6.membr("capk", (1., .30, .24), .70, .30, .08, .16))
    mg = E.m("glk", lambda: V.mat_globulo("glk", NK, DK))
    g = V.semillas(130, 9); av = corriente(b)
    yy = np.linspace(-4, 21, 260)
    for j, x0 in enumerate((-2.55, 1.95)):
        cx, cz = x0 + .55 * np.sin(yy * .38 + 2 * j), -.92 + .12 * np.cos(yy * .6 + j)
        E.malla(f"capk{j}", *cable(np.stack([cx, yy, cz], 1), .19 + .13 * ll, 28)[::2], mv)
        for i in range(60):
            u = (g["z"][60 * j + i] * 25 + av) % 25
            n = int(u / 25 * 259)
            pasa = float(np.clip((ll * 1.25 - g["r"][60 * j + i]) / .2, 0, 1))
            M = np.eye(4); M[:3, :3] = F.giros(g["e"][i:i + 1], np.array([g["f"][i] + av * .3]))[0] * .215 * max(pasa, .001)
            M[:3, 3] = (cx[n] + .06 * math.sin(i), yy[n], cz[n] + .06 * math.cos(i))
            E.copia(f"gk{j}_{i}", ("globulo", V._mglob), M, V.VIVA * 1.35, mg)
    med = float(np.mean([energia(b, i) for i in range(len(CABLES))]))
    cao = (math.exp(-((b - 25.8) / 2.6) ** 2)) if vu else 0.
    if not vu:
        z = float(sua(b, 13, 8)); f = v3(-.2 + .4 * z, 5.2 + 2.6 * z, .1); an, d, hh = .50 - .45 * z, 7.6 - 1.0 * z, -4.6 + .6 * z
    else:
        z = float(sua(b, 21, 9)); f = v3(.2 - .3 * z, 7.8 + 1.2 * z, .1); an, d, hh = -.55 + .85 * z, 5.6 + 1.2 * z, -6.0 + .8 * z
    o = f + v3(d * math.sin(an), -d * math.cos(an), hh) + .022 * cao * v3(math.sin(b * 43), math.cos(b * 37), 0)
    E.camara(o, f, (.10 * math.sin(b * .4), 0, -1), 54, np.linalg.norm(f - o) - .3, 11.)
    V.linterna(o, f, (1, 0, 0), 620 * (.30 + .70 * med), (1., .95, .92), 1.4, .5)
    E.foco("fondo", (2, 17, -4.), 1500 * (.35 + .65 * med), tuple(mez((.30, .45, 1.), (1., .55, .30), med)), 1.6)
    E.foco("azul", (-6, 6, -4.), 700, (.40, .50, 1.), 1.)


# ---------- Cuerpo de cristal con el nervio ciático ----------
def cam_bio(b):
    z = (b - 30) / 17
    f = v3(.47 + .13 * float(sua(b, 36.6, 3.)), -.03, 1.42)
    return f + v3(.52 - .60 * z, -3.45, .02), f, (0, 0, 1), 46


def ciatico(q):
    """De la columna, por detrás de la cadera, por debajo del muslo y detrás de la rodilla, hasta la planta del pie."""
    from scipy.interpolate import CubicSpline
    z = q["a"]; T = A1.Tronco(q)
    f = uni(z["r"] - z["h"]); at = v3(f[2], 0, -f[0])
    p = np.array([T(v3(T.L * .55, 0, -.066)), T(v3(T.L - .075, -.006, -.064)), T(v3(T.L - .02, -.040, -.066)), z["h"] + v3(-.050, .018, -.028), z["h"] + f * .10 + at * .046 - LAT * .022, z["h"] + f * .24 + at * .046 - LAT * .028, z["r"] - f * .06 + at * .038 - LAT * .030, z["r"] + z["e"] * .06 + z["nn"] * .036 - LAT * .030, z["r"] + z["e"] * .20 + z["nn"] * .030 - LAT * .042, z["t"] - z["e"] * .05 + z["nn"] * .022 - LAT * .024, z["t"] + z["nn"] * .016 + z["e"] * .012 - LAT * .026, mez(z["t"], z["bola"], .45) - LAT * .026, z["bola"] + v3(-.02, -.024, .008)])
    u = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))])
    return CubicSpline(u, p)(np.linspace(0, u[-1], 400))


def biomec(b):
    E = V.E
    q = pose(b); q["aire"] = .4
    s, ho = q["s"], hormigas(b)
    junto, SA.cuerpo = SA.cuerpo, A9.pierna_entera
    try:
        SA.sala(X.Cristal(E, ("cue_tela", "cue_piel_a", "cue_media_a", "brazo_i"), ("unas", "aros", "aros_a")), 0, q, mez(.2, .85, s), 0., .3 * ho)
    finally:
        SA.cuerpo = junto
    caja(E); X.luces(E)
    E.foco("detalle", (.7, -2.0, 1.2), 24, (1., .95, .90), .6, (.45, 0, 1.0), "AREA")
    A1.organos(0, q, 0, False, A5.esqueleto(q))
    BM.pierna(X.Cristal(E, (), ("rotuliano",)), q)
    A5.tapa(E, "tapab", q["b"])
    c = ciatico(q)
    pt = aprieta_en(q)
    n0 = int(np.argmin(np.linalg.norm(c - pt, axis=1)))
    baja = float(tramo(b, (30, 0.), (37.6, 0.), (41.2, 1.), (47, 1.)))           # la luz vuelve de a poco hacia el pie
    hasta = n0 + (399 - n0) * baja
    i_ = np.arange(400)
    on = 1 / (1 + np.exp((i_ - hasta) / 5.))
    l = np.exp(-(((i_ / 95. + b * .9) % 1 - .5) / .13) ** 2)
    col = (on * (.42 + 1.3 * l))[:, None] * np.array((1., .40, .015))
    if ho > 0:
        rg = np.random.default_rng(int(b * 14))
        ch = sum(np.exp(-((i_ - rg.uniform(n0, 400)) / 5.) ** 2) for _ in range(6))
        col = col + (ho * 2.6 * ch)[:, None] * CHISPA
    m = E.m("cia", lambda: A4.enciende(V.tejido("cia", (.16, .15, .26), (.09, .08, .16), dens=0, relieve=.08, sss=.3, radio=.01, rug=.35, mojado=.7), 1.6))
    q_, _, ix = cable(c, np.interp(i_, [0, 60, 260, 399], [.0085, .0125, .0110, .0058]), 16)
    E.malla("cia", q_.reshape(-1, 3), ix, m, q_.reshape(-1, 3), np.repeat(col, 17, 0))
    if s < .98:
        bola(E, "zon", pt + v3(0, -.02, .006), .060 * (1 - s) * (1 + .08 * math.sin(b * 6)), E.m("zonr", lambda: X.halo("zonr", (1., .05, .02), .9)))
    chispas(E, q, ho, b)
    o, f, up, fov = cam_bio(b)
    E.camara(o, f, up, fov, np.linalg.norm(f - o), 80)


def puntos(b):
    if not 30 <= b < 47:
        return {}
    q = pose(b)
    pr = X.proyecta(*cam_bio(b))
    c = ciatico(q)
    return dict(s=round(q["s"], 3), h=round(hormigas(b), 3), bor=pr(v3(BORDE, -.30, TAPA - .01)), nal=pr(c[120]), rod=pr(q["a"]["r"]), pie=pr(q["a"]["bola"]), isq=pr(q["cad"] + v3(0, -.08, -.09)), pan=pr(q["a"]["r"] + q["a"]["e"] * .14 + q["a"]["nn"] * .045))


def tomar(b):
    if b < 5: cuarto(b)
    elif b < 13: tronco(b)
    elif b < 30: cables(b)
    elif b < 47: biomec(b)
    else: cuarto(b)
    V.E.cierra()


if __name__ == "__main__":
    X.principal(globals())
