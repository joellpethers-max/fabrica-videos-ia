#!/usr/bin/env python3
"""036 Pies en correas: por qué te suena la panza. Pipo -> adentro del intestino: una ola de músculo empuja líquido y gas -> intestino en corte: el gas pasa por el paso angosto y hace ruido; con comida se apaga -> cuerpo de cristal: el ejercicio aprieta la panza y mueve el gas; la cola no se despega.

Simplificado a propósito: la ola va mucho más rápido que la real, las vellosidades se agrandan y el ruido se dibuja como aros de luz.
"""
import math
from functools import lru_cache

import numpy as np

import cine3d as X
import viaje_021 as A1
import viaje_022 as A2
import viaje_023 as A3
import viaje_025 as A5
import viaje_029 as A9
from cine3d import BM, F, SA, V, bola, cable, esfera, mez, onda, ruido, sua, tramo, tri, uni, v3  # noqa: F401

NOMBRE, BPM, PULSOS = "viaje_036", 90, 60
CAPAS = 24
SA.COLOR.update(tela=(.30, .07, .05), media=(.95, .62, .20), ribete=(1., .86, .50), muro=(.20, .36, .34), cuero=(.035, .075, .080), cielo=(1., .90, .78))
GAS = (.45, .90, 1.)


# ---------- Ejercicio ----------
def estira(b):
    """Cada 4 pulsos estira las piernas y vuelve a juntar las rodillas."""
    f = b % 4
    return float(sua(f, .2, 1.6) * (1 - sua(f, 2.2, 1.7)))


def falla(b):
    """El error: trae las rodillas de más y la cola se despega."""
    return float(sua(b, 34.4, 1.2) * (1 - sua(b, 41., 1.2)))


def ronca(b):
    """Cuánto suena la panza."""
    if b < 6:
        return onda(b, .1, .3, 1.9, .5) + onda(b, 2.7, .3, 4.4, .6)
    if b > 51:
        return onda(b, 55.4, .3, 56.9, .6)
    return 0.


def pose(b):
    k, g = estira(b), falla(b)
    x = mez(.17, .42, k)
    al = .075 * g * (1 - k)
    q = dict(cad=v3(x - .012 * g * (1 - k), 0, .755 + al), hom=v3(x - .50, 0, .765), k=k, g=g, carro=x + .02, correas=True, aire=.2 + .5 * (1 - k), cola=al)
    q["lum"] = q["hom"] + v3(.38, 0, -.006 + .36 * al)
    q["med"] = q["hom"] + v3(.22, 0, .010)
    for n, y in (("a", -1), ("b", 1)):
        h = q["cad"] + v3(.02, y * .088, 0)
        an = math.radians(mez(mez(66, 84, g), 46, k))
        L = mez(mez(.40, .33, g), .826, k)
        t = v3(h[0], y * .055, h[2]) + L * v3(math.cos(an), 0, math.sin(an))
        d = t - h; L = np.linalg.norm(d); u = d / L
        xx = (.43 ** 2 - .41 ** 2 + L * L) / (2 * L)
        nn = v3(-u[2], 0, u[0]) * .80 + v3(0, y, 0) * .60
        nn = uni(nn - u * (nn @ u))
        r = h + u * xx + nn * math.sqrt(max(.43 ** 2 - xx * xx, 0))
        q[n] = X.pie(dict(h=h, r=r, t=t, k=.35), mez(28, 52, k))
    q["bz"] = {}
    for s in (-1, 1):
        ho = q["hom"] + v3(.015, s * .165, .005)
        q["bz"][s] = X.brazo_libre(ho, ho + .247 * uni(v3(.93, s * .33, -.10)), v3(.98, -s * .02, -.06), s)
    return q


def cintas(E, q):
    """Correas: de cada polea a un lazo que abraza el pie."""
    ls, ss = [], []
    for s, k in ((-1, "a"), (1, "b")):
        z = q[k]
        p = uni(z["ded"] - z["bola"]); lat = v3(0, 1, 0); n = uni(np.cross(p, lat))
        n = n * (1 if n @ z["e"] > 0 else -1)
        c = mez(z["bola"], z["t"], .16) + n * .003
        w = np.linspace(0, 2 * np.pi, 60)
        P = c + (.057 * np.cos(w))[:, None] * lat + (.0375 * np.sin(w))[:, None] * n
        T = np.gradient(P, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True)
        N = np.cross(T, p)
        g = np.linspace(0, 2 * np.pi, 13)
        ls.append(((P[:, None] + (.017 * np.cos(g))[None, :, None] * p + (.0032 * np.sin(g))[None, :, None] * N[:, None]).reshape(-1, 3), tri(60, 13)))
        a, b_ = c + n * .040 + v3(0, s * .03, 0), v3(-1.56, s * .36, .94)
        t = np.linspace(0, 1, 60)[:, None]
        afuera = v3(0, s * .17, 0) * np.sin(np.pi * np.clip(t * 1.5, 0, 1))                    # pasa por afuera de la rodilla y del hombro
        ss.append(cable(a + (b_ - a) * t + afuera + v3(0, 0, -.012) * np.sin(np.pi * t), .0052, 12)[::2])
    E.malla("lazos", *SA.junta(ls), E.m("lazo", lambda: V.liso("lazo", (.95, .45, .12), .8, tela=.6, relieve=.3, escala=400.)))
    E.malla("sogas", *SA.junta(ss), E.m("soga", lambda: V.liso("soga", (.62, .56, .44), .85, tela=.4, relieve=.5, escala=420.)))


def panza(q):
    return A1.Tronco(q)(v3(.335, 0, .085))


def aros_piel(E, q, b, k, col=GAS):
    """El ruido sale de la panza: aros finos sobre la remera."""
    T = A1.Tronco(q)
    m = E.m("ruido", lambda: X.luz("ruido", col, 3.))
    an = np.linspace(0, 2 * np.pi, 91)
    for i in range(3):
        f = (b * 1.1 + i / 3) % 1
        R = .018 + .085 * f
        P = T(np.stack([.335 + R * np.cos(an), R * .95 * np.sin(an), .103 - 2.3 * (R * np.sin(an)) ** 2 + .022 * f], -1))
        E.malla(f"rui{i}", *cable(P, .0024 * k * math.sin(math.pi * f) ** .7 + 1e-5, 8)[::2], m)


def cuarto(b):
    E = V.E
    q = pose(b)
    fin = b > 40
    r = ronca(b)
    SA.sala(E, 0, q, .25 if r > .4 else .85, .10 * math.sin(b * math.pi / 15))
    cintas(E, q); X.luces(E)
    if r > .01:
        aros_piel(E, q, b, r)
    c = panza(q)
    o0, f0 = v3(1.95, -3.75, 1.95), v3(.19, 0, .92)
    if not fin:
        z = float(sua(b, 2.6, 2.4)) ** 1.4
        o, f = mez(o0, c + v3(-.10, -.17, .24), z), mez(f0, c, min(1, 1.5 * z))
        o[0] = mez(o0[0], c[0] - .10, min(1., float(sua(b, 1.6, 2.2))))      # primero se corre hacia la cabeza: no choca con las piernas
    else:
        z = float(sua(b, 51, 9)); an = -.38 * (1 - z)
        w = o0 - f0
        o, f = f0 + v3(w[0] * math.cos(an) - w[1] * math.sin(an), w[0] * math.sin(an) + w[1] * math.cos(an), w[2] + .2 * math.sin(math.pi * z)), f0
    L = np.linalg.norm(f - o)
    E.camara(o, f, (0, 0, 1), 44, L, 60 if L > 1 else 130)


# ---------- Adentro del intestino ----------
NI, DI = (.085, .026, .016), .050


@lru_cache(1)
def _tubo():
    return V.Camino([(0, 0, 0), (.3, 5, .1), (1.4, 10, .3), (2.2, 15, .2), (1.2, 21, -.1), (-1.2, 27, .1), (-3.2, 33, .3), (-4, 40, 0)])


def avance(b):
    return 1.0 + 1.0 * (b - 5)


def olas(b):
    """Lugar y fuerza de cada ola de músculo: nace adelante de la cámara y se aleja."""
    r = []
    for j in range(-1, 4):
        f = (b - 5 - 3 * j) / 4.2
        if 0 < f < 1:
            r.append((avance(5 + 3 * j) + 3.6 + 15 * f, float(sua(f, 0, .22))))
    return r


def r_int(S, A, b):
    S = np.asarray(S, float)
    x = np.stack(np.broadcast_arrays(np.cos(A) * .5, np.sin(A) * .5, S * .25), -1)
    n = ruido(x)
    R = 2.05 + .10 * n
    f = ((S + .22 * np.sin(A * 1. + S * .7) + .25 * n) % 1.35) / 1.35 - .5
    R = R - .40 * np.exp(-(f / .115) ** 2) * (.72 + .28 * np.sin(A * 1.5 + np.floor(S / 1.35) * 2.1))      # pliegues circulares
    for s, k in olas(b):
        c = k * np.exp(-((S - s) / 1.25) ** 2)
        R = R * (1 - .80 * c) - .09 * c * np.cos(5 * A + .6) * (1 - c * .3)
    return np.maximum(R, .16)


def vellos(E, k, P, N, h, m, sem=3, t=0.):
    """Vellosidades: deditos que cubren la pared. P base, N hacia adentro."""
    rg = np.random.default_rng(sem)
    n = len(P)
    la = np.array([0, .35, .70, .92, 1.])
    an = np.linspace(0, 2 * np.pi, 7)
    a = np.cross(N, (.3, .8, .5)); a /= np.linalg.norm(a, axis=1, keepdims=True)
    c = np.cross(N, a)
    d = rg.standard_normal((n, 3)) * .30 + .16 * np.sin(t * 1.6 + P * 1.1)
    alto = (h * rg.uniform(.7, 1.25, n))[:, None, None]
    eje = P[:, None] + alto * (la[None, :, None] * N[:, None] + la[None, :, None] ** 2 * d[:, None])
    r = h * .33 * np.array([1.15, 1., .92, .62, .04])
    Q = eje[:, :, None] + r[None, :, None, None] * (np.cos(an)[None, None, :, None] * a[:, None, None] + np.sin(an)[None, None, :, None] * c[:, None, None])
    ix = tri(5, 7)
    ix = (ix[None] + (np.arange(n) * 35)[:, None, None]).reshape(-1, 3)
    E.malla(k, Q.reshape(-1, 3), ix[:, ::-1], m, Q.reshape(-1, 3) * 2)


def mucosa(k="muc"):
    return V.tejido(k, (.93, .47, .36), (.66, .20, .15), NI, DI, vasos=.30, vaso=(.55, .04, .03), relieve=.22, sss=.5, radio=.3, rug=.36, mojado=.8)


def agua(nombre, col=(.95, .68, .22), dens=DI):
    """Jugo del intestino: amarillo, brillante y a medias transparente."""
    q = V.Nodos(nombre)
    u = q("Attribute", 1, _attribute_name="u")
    g = q.ruido(u, 2.2, 3.)
    b = q.b.inputs
    b["Base Color"].default_value, b["Roughness"].default_value, b["Coat Weight"].default_value, b["Coat Roughness"].default_value = (*col, 1), .22, .8, .20
    b["Subsurface Weight"].default_value, b["Subsurface Scale"].default_value = .5, .4
    q.une(q("Bump", Strength=.10, Distance=.08, Height=g), b["Normal"])
    k = q.rampa(q("LayerWeight", 1, Blend=.45), .0, .9, .48, .96)
    return q.fin(q("MixShader", i0=k, i1=q("BsdfTransparent", Color=(1., .88, .60)), i2=q.b.outputs[0]), NI, dens)


def tunel(b):
    E = V.E
    X.fondo(E, NI, 1.4)
    cam = _tubo()
    s0 = avance(b)
    Pp, _, U, ix = V.tubo(cam, np.linspace(max(s0 - 1.5, 0), s0 + 19, 620), lambda S, A: r_int(S, A, b), 240)
    m = E.m("muc", mucosa)
    E.malla("int", Pp, ix, m, U)
    rg = np.random.default_rng(8)                                          # vellosidades fijas a la pared
    n = 105000
    s, a = rg.uniform(0, 24, n), rg.uniform(0, 2 * np.pi, n)
    z = (s > s0 - .2) & (s < s0 + 9.5) & (rg.uniform(0, 1, n) < np.interp(s - s0, [0, 4, 9.5], [1, .8, .35]))
    s, a = s[z], a[z]
    e = .03
    R = r_int(s, a, b)
    P = cam.punto(s, a, R)
    T1, T2 = cam.punto(s + e, a, r_int(s + e, a, b)) - P, cam.punto(s, a + e, r_int(s, a + e, b)) - P
    N = np.cross(T1, T2); N /= np.linalg.norm(N, axis=1, keepdims=True) + 1e-9
    C = cam.en(s)[0] - P
    N = N * np.sign((N * C).sum(1))[:, None]
    vellos(E, "vel", P, N, .125, m, t=b)
    # líquido al fondo: la ola lo empuja hacia adelante
    ss = np.linspace(s0 - 1., s0 + 18, 420)
    c = cam.en(ss)[0]
    ta = np.gradient(c, axis=0); ta[:, 2] = 0; ta /= np.linalg.norm(ta, axis=1, keepdims=True)
    la = np.stack([ta[:, 1], -ta[:, 0], 0 * ta[:, 0]], 1)
    ol = olas(b)
    R = np.full(len(ss), 2.05); ola = np.zeros(len(ss))
    for w, k in ol:
        g = k * np.exp(-((ss - w) / 1.25) ** 2)
        R = R * (1 - .80 * g); ola += .55 * k * np.exp(-((ss - w - 2.2) / 1.1) ** 2)
    ni = -1.34 * R / 2.05 + ola * .8
    v = np.linspace(-1, 1, 70)
    an = np.sqrt(np.maximum(R ** 2 - ni ** 2, .01)) * 1.10
    Q = c[:, None] + (an[:, None] * v[None])[..., None] * la[:, None]
    Q[..., 2] += ni[:, None] + .045 * np.sin(ss[:, None] * 3.1 - b * 5 + 2 * v[None]) + .03 * np.sin(v[None] * 9 + b * 4 + ss[:, None] * 2)
    E.malla("agua", Q.reshape(-1, 3), tri(len(ss), 70), E.m("agua", lambda: agua("agua")), Q.reshape(-1, 3))
    # burbujas de gas: flotan, y cuando la ola las alcanza salen disparadas hacia adelante
    mg = E.m("gas", lambda: X.cristal("gas", (.80, .96, 1.), .85))
    q = V.semillas(130, 31)
    for i in range(130):
        s = s0 + 1.2 + (q["z"][i] * 17 - s0 * .55) % 17
        em = 0.
        for w, k in ol:
            d = s - w
            em += 2.3 * k * math.exp(-((d + .3) / 1.5) ** 2)
        s = s + em
        R1 = float(np.interp(s, ss, R)); n1 = float(np.interp(s, ss, ni))
        t = .05 + .17 * q["r"][i] ** 3
        t = min(t, .42 * R1)
        y = q["v"][i] * .72 * math.sqrt(max(R1 ** 2 - n1 ** 2, .01))
        su = .10 * math.sin(b * 2 + q["f"][i])
        j = int(np.clip(np.searchsorted(ss, s), 0, len(ss) - 1))
        P = c[j] + y * la[j] + v3(0, 0, n1 + t * .45 + (.35 * em + su) * .5)
        t *= float(sua(s - s0, 1.1, .9) * (1 - sua(s - s0, 16, 1.5)))
        bola(E, f"gas{i}", P, max(t, 1e-4), mg)
    # el ruido: aros que nacen en el paso angosto
    mr = E.m("ruido", lambda: X.luz("ruido", GAS, 3.))
    a = np.linspace(0, 2 * np.pi, 91)
    for j, (w, k) in enumerate((ol + [(0, 0), (0, 0)])[:2]):
        for h in range(2):
            f = (b * 1.5 + h / 2) % 1
            s = max(w - .6 - 2.6 * f, s0 + .9)
            R_ = np.full(91, 1.22 * (1 - .72 * k * math.exp(-((s - w) / 1.4) ** 2)))
            E.malla(f"ar{j}{h}", *cable(cam.punto(np.full(91, s), a, R_) + v3(0, 0, .10), .024 * k * math.sin(math.pi * f) + 1e-4, 8)[::2], mr)
    o = cam.en(np.array([s0]))[0][0] + v3(.15 * math.sin(b * .8), 0, .35)
    f = cam.en(np.array([s0 + 5.]))[0][0] + v3(0, 0, -.25)
    E.camara(o, f, (.16 * math.sin(b * .5), 0, 1), 74, 5., 14.)
    V.linterna(o, f, (1, 0, 0), 340, (1., .95, .88), .9, .3)
    E.foco("fondo", cam.en(np.array([s0 + 15.]))[0][0], 700, (1., .52, .30), 1.)
    E.foco("lado", cam.en(np.array([s0 + 6.]))[0][0] + v3(0, 0, .9), 90, (1., .80, .60), .25)


# ---------- Intestino en corte ----------
def comida(b):
    return float(sua(b, 21.4, 1.6))


def xola(b):
    """Dónde está la ola: pasa una cada 4 pulsos."""
    return -3.6 + 1.9 * ((b - 14) % 4)


def xluz(b):
    """Lo mismo para la cámara y la luz, que vuelven al principio de a poco en vez de saltar."""
    f = (b - 14) % 4
    return -3.6 + 1.9 * f - 7.6 * float(sua(f, 2.5, 1.5))


def r_cor(x, a, b):
    R = 1.02 + .05 * np.sin(x * 1.1 + 1) + .025 * ruido(np.stack(np.broadcast_arrays(np.cos(a) * .6, np.sin(a) * .6, x * .5), -1))
    f = ((x + .10 * np.sin(2 * a)) % .46) / .46 - .5
    xw = xola(b)
    c = np.exp(-((x - xw) / .62) ** 2) * float(sua(xw, -3.6, .6) * (1 - sua(xw, 3.4, .6)))
    R = R * (1 - .76 * c)
    return R - .13 * np.exp(-(f / .13) ** 2) * (1 - .6 * c), c


def corte(b):
    E = V.E
    X.fondo(E, (.045, .020, .030), 1.5)
    cm = comida(b)
    m, mu = E.m("mucc", lambda: V.tejido("mucc", (.93, .47, .36), (.66, .20, .15), dens=0, vasos=.25, vaso=(.55, .04, .03), relieve=.18, sss=.5, radio=.2, rug=.38, mojado=.7)), E.m("musc", lambda: V.tejido("musc", (.80, .20, .15), (.50, .07, .05), dens=0, relieve=.25, sss=.4, radio=.15, rug=.4, mojado=.6, color=True))
    x = np.linspace(-6.5, 6.5, 560)
    A0, A1_ = math.radians(-8), math.radians(188)                          # queda la mitad de atrás
    a = np.linspace(A0, A1_, 130)
    X_, A = np.meshgrid(x, a, indexing="ij")
    R, c = r_cor(X_, A, b)
    P = np.stack([X_, R * np.sin(A), R * np.cos(A)], -1)                   # a=0 arriba, 90 atrás, 180 abajo
    E.malla("ci", P.reshape(-1, 3), tri(len(x), len(a)), m, np.stack([np.cos(A), np.sin(A), X_], -1).reshape(-1, 3))
    gr = .20 + .20 * c                                                     # donde aprieta, el músculo engorda
    Re = R * 0 + (1.02 + .05 * np.sin(X_ * 1.1 + 1)) * (1 - .70 * c) + gr
    Po = np.stack([X_, Re * np.sin(A), Re * np.cos(A)], -1)
    E.malla("ce", Po.reshape(-1, 3), tri(len(x), len(a))[:, ::-1], mu, Po.reshape(-1, 3) * 2, (np.array((1., .9, .85)) * (1 + .5 * c[..., None])).reshape(-1, 3))
    for i in (0, -1):                                                      # caras del corte: mucosa, submucosa clara y dos capas de músculo
        w = np.linspace(0, 1, 26)
        Q = P[:, i][:, None] * (1 - w[None, :, None]) + Po[:, i][:, None] * w[None, :, None]
        Q[..., 1] -= .012 * np.sin(np.pi * w)[None]
        col = np.where(w < .22, 1, np.where(w < .40, 2, np.where(w < .74, 3, 4)))
        co = np.array(((0, 0, 0), (1.15, 1.9, 1.9), (1.2, 3.4, 3.6), (1., .75, .7), (.80, .45, .45)))[col]
        co = np.repeat(co[None], len(x), 0) * (1 + .45 * c[:, 0][:, None, None] * (col > 2)[None, :, None])
        E.malla(f"ca{i}", Q.reshape(-1, 3), tri(len(x), 26) if i == 0 else tri(len(x), 26)[:, ::-1], mu, Q.reshape(-1, 3) * 2, co.reshape(-1, 3))
    rg = np.random.default_rng(4)
    n = 16000
    s, h = rg.uniform(-4.6, 4.6, n), rg.uniform(A0 + .05, A1_ - .05, n)
    e = .02
    f = lambda s, h: (lambda r: np.stack([s, r * np.sin(h), r * np.cos(h)], -1))(r_cor(s, h, b)[0])
    p = f(s, h); N = np.cross(f(s + e, h) - p, f(s, h + e) - p); N /= np.linalg.norm(N, axis=1, keepdims=True) + 1e-9
    N = N * np.sign((N * (np.stack([s, 0 * s, 0 * s], -1) - p)).sum(1))[:, None]
    vellos(E, "velc", p, N, .070, m, 5, b)
    # líquido: adelante de la ola se junta; por el hueco pasa un chorrito
    xw = xola(b); fu = float(sua(xw, -3.6, .6) * (1 - sua(xw, 3.4, .6)))
    R0, c0 = r_cor(x, 0 * x + math.pi, b)
    Rt = r_cor(x, 0 * x, b)[0]
    ni = -.42 + fu * (.50 * np.exp(-((x - xw - 1.15) / .75) ** 2) - .22 * np.exp(-((x - xw + 1.2) / .9) ** 2)) + .022 * np.sin(x * 6 - b * 6) + .018 * np.sin(x * 11 + b * 7)
    ni = mez(ni, .92 * Rt, cm)
    ni = np.clip(ni, -R0 * .55, Rt * .93)
    v = np.linspace(0, 1, 30)
    at = np.sqrt(np.maximum(np.minimum(R0, 3) ** 2 - ni ** 2, .002))
    S = np.stack([np.repeat(x[:, None], 30, 1), at[:, None] * v[None] - .02, np.repeat(ni[:, None], 30, 1)], -1)
    D = np.stack([np.repeat(x[:, None], 30, 1), np.full((len(x), 30), -.02), -R0[:, None] * .985 * (1 - v[None]) + ni[:, None] * v[None]], -1)
    ma = E.m("aguac", lambda: agua("aguac", (.95, .66, .20), 0))
    if cm < .97:
        for k, Q in (("as", S), ("af", D)):
            E.malla(k, Q.reshape(-1, 3), tri(len(x), 30), ma, Q.reshape(-1, 3) * 1.5)
    if cm > .01:                                                           # comida a medio digerir: llena el tubo y tapa el ruido
        g = V.semillas(420, 12)
        mc = E.m("papi", lambda: V.tejido("papi", (.86, .62, .34), (.58, .34, .14), dens=0, relieve=.5, sss=.4, radio=.15, rug=.5, mojado=.6))
        xs = -4.8 + (g["z"] * 9.6 + .22 * (b - 21)) % 9.6
        for i in range(420):
            r_ = float(r_cor(np.array(xs[i]), np.array(g["a"][i] / 2), b)[0]) - .10
            an = g["a"][i] / 2
            rr = r_ * g["r"][i] * .92
            M = np.eye(4); k = (.15 + .09 * abs(g["v"][i])) * min(1., r_ / .6) * float(sua(cm, .5 * abs(g["v"][i]), .45)) + 1e-4
            M[:3, :3] = F.giros(g["e"][i:i + 1], np.array([g["f"][i]]))[0] * v3(1., .8, 1.15) * k
            M[:3, 3] = (xs[i], rr * math.sin(an) + .02, rr * math.cos(an))
            E.copia(f"pa{i}", ("papa", _papa), M, (1, 1, 1), mc)
    # gas: adelante de la ola se aprieta; por el paso angosto se escapa en burbujas
    mg = E.m("gasc", lambda: X.cristal("gasc", (.75, .95, 1.), .9))
    g = V.semillas(150, 44)
    for i in range(150):
        if i < 90 and fu > 0:                                              # chorro por el hueco
            f_ = (g["z"][i] + b * .85) % 1
            dx = 1.25 - 3.0 * f_
            px = xw + dx
            ab = .10 + .45 * sua(abs(dx), .25, .8)
            pz = float(np.interp(px, x, ni)) * (1 - math.exp(-(dx / .5) ** 2)) + g["v"][i] * ab * .55 * (1 if dx < 0 else .5)
            P = v3(px, .05 + .5 * ab * g["r"][i], pz)
            t = (.028 + .060 * g["r"][i] ** 2) * (.55 + .6 * abs(dx)) * math.sin(math.pi * f_) ** .5 * fu * (1 - .96 * cm)
        else:                                                              # burbujas que flotan
            px = -4.4 + (g["z"][i] * 8.8 + .30 * (b - 14)) % 8.8
            t = (.04 + .13 * g["r"][i] ** 3) * (1 - .96 * cm)
            t = t * (1 - .8 * math.exp(-((px - xw) / .6) ** 2) * fu)
            P = v3(px, .10 + .45 * g["r"][i], float(np.interp(px, x, ni)) + t * .5 + .02 * math.sin(b * 3 + i))
        bola(E, f"gc{i}", P, max(t, 1e-4), mg)
    mr = E.m("ruido", lambda: X.luz("ruido", GAS, 3.))
    an = np.linspace(0, 2 * np.pi, 121)
    for i in range(4):
        f_ = (b * 1.0 + i / 4) % 1
        R_ = .35 + 2.3 * f_
        E.malla(f"ac{i}", *cable(np.stack([xw + R_ * np.cos(an), 0 * an - .30, R_ * np.sin(an)], 1), .020 * fu * math.sin(math.pi * f_) * (1 - .93 * cm) + 1e-5, 8)[::2], mr)
    def asas():                                                            # otras vueltas del intestino, desenfocadas detrás
        w = np.linspace(0, 1, 500)
        ps = []
        for z0, y0, fa in ((2.55, 1.0, 0.), (-2.55, .9, 1.9), (4.7, 2.6, .8), (-4.8, 2.4, 3.), (.4, 4.0, 2.2)):
            c = np.stack([-9 + 18 * w, y0 + .5 * np.sin(w * 9 + fa), z0 + .55 * np.sin(w * 11 + fa * 2)], 1)
            ps.append(cable(c, 1.12 * (1 + .07 * np.sin(w * 60 + fa)), 60)[::2])
        return SA.junta(ps)
    P_, ix_ = _asas(asas)
    E.malla("asas", P_, ix_, E.m("asas", lambda: V.tejido("asas", (.84, .42, .36), (.62, .20, .17), dens=0, vasos=.6, vaso=(.55, .03, .04), relieve=.18, sss=.5, radio=.3, rug=.34, mojado=.8)), P_ * .8)
    z = (b - 14) / 13
    f = v3(mez(-.55, .45, z) + .10 * xluz(b), .15, .0)
    o = f + v3(-1.1 + 2.0 * z, -7.0 + .5 * z, 1.5 - .4 * z)
    E.camara(o, f, (0, 0, 1), 46, np.linalg.norm(v3(f[0], .1, 0) - o), 9.)
    E.foco("cam", o + v3(-2.5, .5, 2.5), 700, (1., .94, .86), 1.6)
    E.foco("lado", (4.5, -4., 1.), 420, (1., .70, .50), 1.2)
    E.foco("contra", (-3, 2.2, 4.4), 320, (.60, .75, 1.), 1.)
    E.foco("dentro", (xluz(b) + 1.2, -.9, .3), 50, (1., .85, .65), .4)


_asas_ = {}


def _asas(f):                                                              # se calcula una sola vez
    if "x" not in _asas_:
        _asas_["x"] = f()
    return _asas_["x"]


def _papa():
    p, _, i = esfera(20, 26)
    return p * (1 + .22 * ruido(p * .6)[..., None]), i


# ---------- Cuerpo de cristal ----------
@lru_cache(1)
def _tripas():
    """Recorrido del intestino delgado y del grueso en coordenadas del tronco."""
    from scipy.interpolate import CubicSpline
    p, rg = [], np.random.default_rng(6)
    filas = [(.300, .030), (.330, .048), (.352, .016), (.378, .046), (.402, .020), (.425, .040)]
    for i, (u, z) in enumerate(filas):
        ys = np.linspace(-.058, .058, 5) * (1 if i % 2 == 0 else -1)
        for j, y in enumerate(ys):
            p.append((u + .012 * (-1) ** j + .003 * rg.standard_normal(), y, z + .010 * math.sin(j * 1.7 + i)))
    p = np.array(p)
    w = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))])
    de = CubicSpline(w, p)(np.linspace(0, w[-1], 900))
    g = np.array([(.455, -.050, .020), (.430, -.084, .022), (.370, -.092, .022), (.305, -.090, .020), (.272, -.070, .034), (.270, 0, .050), (.262, .070, .032), (.300, .092, .016), (.370, .094, .016), (.430, .084, .016), (.462, .045, .000), (.480, .008, -.030)])
    w = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(g, axis=0), axis=1))])
    return de, CubicSpline(w, g)(np.linspace(0, w[-1], 500))


def aprieta(q):
    """Cuánto aprietan los muslos la panza."""
    return float(1 - q["k"])


def tripas(E, q, b):
    T = A1.Tronco(q)
    de, gr = _tripas()
    ap = aprieta(q)
    u = np.linspace(0, 1, len(de))
    f = lambda x: np.exp(-(((x * 7 - b * .55) % 1 - .5) / .10) ** 2)
    o = f(u)
    sq = v3(1 - .05 * ap, 1 + .05 * ap, 1 - .12 * ap)
    c0 = v3(.36, 0, .02)
    m = E.m("tri", lambda: V.tejido("tri", (.95, .34, .24), (.72, .13, .09), dens=0, escala=40., vasos=.25, vaso=(.60, .05, .05), relieve=.15, sss=.5, radio=.02, rug=.36, mojado=.6, color=True, brillo=.10))
    Q, _, ix = cable(T((de - c0) * sq + c0), .0118 * (1 - .38 * o) * (1 + .05 * np.sin(u * 420)), 20)
    E.malla("delg", Q.reshape(-1, 3), ix, m, Q.reshape(-1, 3), np.repeat(mez(np.array((1., 1., 1.))[None], np.array((1.6, 1.3, .9))[None], o[:, None]), 21, 0))
    u2 = np.linspace(0, 1, len(gr))
    h = .0178 * (1 + .13 * np.abs(np.sin(u2 * 62)) ** .6 - .08)
    Q, _, ix = cable(T((gr - c0) * sq + c0), h, 24)
    E.malla("grue", Q.reshape(-1, 3), ix, E.m("gru", lambda: V.tejido("gru", (.72, .26, .24), (.46, .10, .11), dens=0, escala=30., vasos=.3, relieve=.15, sss=.5, radio=.02, rug=.38, mojado=.6)), Q.reshape(-1, 3))
    # estómago: una bolsa con forma de J arriba a la izquierda
    w = np.linspace(0, 1, 60)
    e = np.stack([.185 + .085 * w ** .8, .050 - .075 * w ** 2.2, .020 + .022 * np.sin(w * 2.6)], 1)
    Q, _, ix = cable(T(e), np.interp(w, [0, .06, .25, .55, .85, 1], [.004, .022, .034, .027, .014, .010]), 36)
    E.malla("esto", Q.reshape(-1, 3), ix, E.m("est", lambda: V.tejido("est", (.86, .28, .20), (.58, .11, .09), dens=0, escala=26., vasos=.35, relieve=.15, sss=.5, radio=.02, rug=.36, mojado=.6)), Q.reshape(-1, 3))
    # gas que viaja: se ve a través de la pared
    ml = E.m("gasl", lambda: X.luz("gasl", (.10, .75, 1.), 2.6))
    c = T((de - c0) * sq + c0)
    g = V.semillas(46, 20)
    for i in range(46):
        x = (g["z"][i] + .010 * b + .050 * float(np.interp(b % 4, [0, 2.2, 3.9, 4], [0, 0, 1, 1])) + .050 * (b // 4)) % 1
        P = c[int(x * 899)] + v3(0, -.0125, .002)
        bola(E, f"gl{i}", P, .0032 + .0034 * g["r"][i] ** 2, ml)
    return T


def cam_bio(b):
    z = (b - 27) / 24
    x = pose(b)["cad"][0]
    f = v3(.09 + .70 * (x - .25), -.01, .90)
    return f + v3(-.30 + .50 * z, -1.50, .92 - .16 * z), f, (0, 0, 1), 43


def biomec(b):
    E = V.E
    q = pose(b)
    g, k = q["g"], q["k"]
    junto, SA.cuerpo = SA.cuerpo, A9.pierna_entera
    try:
        SA.sala(X.Cristal(E, ("cue_tela", "cue_piel_a", "cue_media_a", "brazo_i"), ("unas", "aros", "aros_a")), 0, q, mez(.85, .15, g), .10 * math.sin(b * math.pi / 15))
    finally:
        SA.cuerpo = junto
    BM.pierna(X.Cristal(E, (), ("rotuliano",)), q)
    cintas(E, q); X.luces(E)
    E.foco("detalle", (.3, -1.8, 1.5), 22, (1., .95, .90), .6, (.35, 0, .85), "AREA")
    A1.organos(b, q, 0, False, A2.esqueleto(q))
    T = tripas(E, q, b)
    A5.tapa(E, "tapab", q["b"])
    r = onda(b % 4, 2.4, .5, 3.7, .5) * (b > 28)
    aros_piel(E, q, b, r)
    # columna baja: verde apoyada, roja cuando la cola se despega
    e = T(v3(T.L - .03, 0, -.085))
    if g > .02:
        bola(E, "zon", e + v3(0, -.03, 0), .085 * g * (.35 + .65 * (1 - k)), E.m("zonr", lambda: X.halo("zonr", (1., .05, .02), 1.5)))
    o, f, up, fov = cam_bio(b)
    E.camara(o, f, up, fov, np.linalg.norm(f - o), 80)


def puntos(b):
    if not 27 <= b < 51:
        return {}
    q = pose(b)
    pr = X.proyecta(*cam_bio(b))
    T = A1.Tronco(q)
    z = q["a"]
    return dict(k=round(q["k"], 3), g=round(q["g"], 3), al=round(q["cola"], 4), pan=pr(T(v3(.335, -.02, .10))), tri=pr(T(v3(.36, -.06, .05))), cad=pr(z["h"]), rod=pr(z["r"]), hom=pr(q["hom"]), col=pr(q["cad"] + v3(-.01, -.09, -.098)), pa=pr(v3(q["cad"][0] - .20, -.30, .652)), pb=pr(v3(q["cad"][0] + .12, -.30, .652)))


def tomar(b):
    if b < 5: cuarto(b)
    elif b < 14: tunel(b)
    elif b < 27: corte(b)
    elif b < 51: biomec(b)
    else: cuarto(b)
    V.E.cierra()


if __name__ == "__main__":
    X.principal(globals())
