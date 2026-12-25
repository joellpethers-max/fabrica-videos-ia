"""La sala del viaje 3D: Pipo acostado en el reformer haciendo "running" (un talón baja mientras el otro sube)."""
import math
from functools import lru_cache

import numpy as np

import formas3d as F
from formas3d import cable, esfera, ruido

OJO, FOCO = np.array((2.62, -2.80, 1.72)), np.array((.24, .02, .80))
BARRA = np.array((1.32, 0., 1.00))
PIEL, AZUL, ROSA = np.array((.86, .27, .055)), np.array((.018, .075, .42)), np.array((.88, .16, .34))


def _v():
    import viaje3d
    import sys
    return sys.modules.get("__main__") if hasattr(sys.modules.get("__main__"), "tejido") else viaje3d


def cajab(a, b, r=.012, n=5):
    """Caja de esquinas redondeadas: una esfera estirada hasta las paredes."""
    a, b = np.array(a, float), np.array(b, float)
    c, h = (a + b) / 2, np.abs(b - a) / 2
    r = min(r, h.min() * .95)
    ps, cs, n0 = [], [], 0
    s = np.sign(np.arange(2 * n) - n + .5)
    for e in range(3):
        for sg in (-1, 1):
            i, j = (e + 1) % 3, (e + 2) % 3
            A, B = np.meshgrid(np.arange(2 * n), np.arange(2 * n), indexing="ij")
            # cara: normal hacia e, borde redondeado por normalización
            d = np.zeros(A.shape + (3,)); d[..., e] = sg
            d[..., i], d[..., j] = np.where(A < n, A / (n - 1) - 1, (A - n) / (n - 1)), np.where(B < n, B / (n - 1) - 1, (B - n) / (n - 1))
            d /= np.linalg.norm(d, axis=-1, keepdims=True)
            o = np.zeros_like(d); o[..., e] = sg * (h[e] - r); o[..., i] = s[A] * (h[i] - r); o[..., j] = s[B] * (h[j] - r)
            ps.append((c + o + d * r).reshape(-1, 3)); cs.append(F.tri(2 * n, 2 * n) + n0); n0 += len(ps[-1])
    return np.concatenate(ps), np.concatenate(cs)


def junta(q):
    n, ps, cs = 0, [], []
    for p, i in q:
        p = np.asarray(p).reshape(-1, 3)
        ps.append(p); cs.append(np.asarray(i).reshape(-1, 3) + n); n += len(p)
    return np.concatenate(ps), np.concatenate(cs)


def resorte(a, b, r=.016, vueltas=34, g=.0042):
    a, b = np.array(a, float), np.array(b, float)
    t = np.linspace(0, 1, vueltas * 12)
    an = t * vueltas * 2 * np.pi
    p = a + (b - a) * t[:, None] + r * np.stack([0 * t, np.cos(an), np.sin(an)], -1)
    q, _, i = cable(p, g, 6)
    return q, i


# ---------- Pipo ----------
def rodilla(h, a, l1=.43, l2=.41):
    d = a - h
    L = min(np.linalg.norm(d), l1 + l2 - .002)
    u = d / np.linalg.norm(d)
    x = (l1 * l1 - l2 * l2 + L * L) / (2 * L)
    y = math.sqrt(max(l1 * l1 - x * x, 0))
    n = np.array((-u[2], 0, u[0]))
    return h + u * x + n * y


def pose(b, V):
    """k de cada pie: 0 talón arriba (puntas), 1 talón abajo."""
    vivo = float(V.sua(b, 57.2, .3) * (1 - V.sua(b, 62.4, .6)))
    vivo = max(vivo, .22 * float(V.sua(b, .3, .5) * (1 - V.sua(b, 4., .8))))
    w = .5 - .5 * math.cos(math.pi * (b - 58))
    w = float(V.sua(w, .1, .8))
    k0 = V.mez(.78, w, vivo); k1 = V.mez(.16, 1 - w, vivo)
    x = .365 + .006 * math.sin(math.pi * b) * vivo
    q = dict(cad=np.array((x, 0, .755)), hom=np.array((x - .50, 0, .765)))
    for n, y, k in (("a", -.095, k0), ("b", .095, k1)):
        bola = BARRA + (-.030, y, .030)
        ang = float(V.mez(math.radians(208), math.radians(262), k))     # rumbo del pie, de la punta al tobillo
        tob = bola + .150 * np.array((math.cos(ang), 0, math.sin(ang))) + np.array((-.030, 0, .0)) * 1
        tal = tob + .055 * np.array((math.cos(ang) + .55, 0, math.sin(ang) - .1))
        h = q["cad"] + (0.02, y * .95, .0)
        q[n] = dict(h=h, r=rodilla(h, tob), t=tob, tal=tal, bola=bola, ded=bola + (.028, 0, .058), k=k)
    return q


def cuerpo(q):
    """Cuerpo de una sola pieza: huesos envueltos en carne que se funden entre sí (superficie implícita)."""
    from skimage.measure import marching_cubes
    lo, hi, d = np.array((-.22, -.33, .58)), np.array((1.46, .33, 1.36)), .0095
    n = np.ceil((hi - lo) / d).astype(int)
    G = np.stack(np.meshgrid(*[lo[i] + d * np.arange(n[i]) for i in range(3)], indexing="ij"), -1).astype("f4")
    S, H = q["hom"], q["cad"]
    tr = []                                  # (a, b, radio a, radio b, color)
    for y in (-.07, .07):
        tr += [(S + (.03, y, 0), S + (.22, y * .85, .012), .105, .100, 1), (S + (.22, y * .85, .012), H + (-.12, y * .75, -.005), .100, .082, 1), (H + (-.12, y * .75, -.005), H + (0, y, 0), .084, .105, 1)]
    for s in (-1, 1):
        ho = S + (.015, s * .165, .005)
        co, mu = ho + (.24, s * .055, -.045), ho + (.45, s * .035, -.075)
        tr += [(ho, ho + (.10, s * .025, -.012), .062, .052, 1), (ho + (.10, s * .025, -.012), co, .050, .040, 0), (co, mu, .041, .027, 0), (mu, mu + (.055, 0, -.004), .030, .026, 0), (mu + (.05, .012, 0), mu + (.10, .016, -.008), .013, .011, 0), (mu + (.05, -.008, 0), mu + (.105, -.006, -.008), .013, .011, 0)]
    for k in "ab":
        p = q[k]
        m = p["h"] * .5 + p["r"] * .5
        e = p["t"] - p["r"]; e /= np.linalg.norm(e); nn = np.array((e[2], 0, -e[0]))
        ge = p["r"] + e * .115 + nn * (.026 + .010 * (1 - p["k"]))                      # vientre de la pantorrilla (abajo, porque está acostado)
        tr += [(p["h"], m, .098, .080, 1), (m, p["r"], .078, .057, 0), (p["r"], p["r"] + e * .10, .054, .052, 0), (p["r"] + e * .03 + nn * .008, ge, .045, .059, 0),
               (ge, p["r"] + e * .25 + nn * .012, .057, .037, 0), (p["r"] + e * .22, p["t"], .038, .031, 0), (p["t"], p["tal"], .034, .030, 2), (p["t"], p["bola"] + (-.018, 0, 0), .036, .034, 2),
               (p["tal"], p["bola"] + (-.02, 0, 0), .026, .032, 2), (p["bola"] + (-.018, 0, 0), p["ded"] + (-.016, 0, 0), .031, .021, 2)]
    D, cu, col = np.full(G.shape[:3], 9., "f4"), np.full(G.shape[:3], 9., "f4"), np.zeros(G.shape[:3], "i1")
    for a, b, r0, r1, c in tr:
        a, b = np.asarray(a, float), np.asarray(b, float)
        m0 = np.maximum(((np.minimum(a, b) - max(r0, r1) - .08 - lo) / d).astype(int), 0); m1 = np.minimum(((np.maximum(a, b) + max(r0, r1) + .08 - lo) / d).astype(int) + 1, n)
        z = tuple(slice(i, j) for i, j in zip(m0, m1))
        g = G[z]; ab = b - a
        t = np.clip(((g - a) @ ab) / (ab @ ab), 0, 1)
        e = np.linalg.norm(g - a - t[..., None] * ab, axis=-1) - (r0 + (r1 - r0) * t)
        k = .030 if c != 2 else .020
        h = np.clip(.5 + .5 * (D[z] - e) / k, 0, 1)
        nuevo = D[z] * (1 - h) + e * h - k * h * (1 - h)
        q_ = e < cu[z]
        D[z] = nuevo; col[z] = np.where(q_, c, col[z]); cu[z] = np.minimum(cu[z], e)
    P, ix, N, _ = marching_cubes(D, 0., spacing=(d,) * 3)
    P = P + lo
    mejor, c_ = np.full(len(P), 9.), np.zeros(len(P), int)       # de qué parte es cada punto, para vestirlo
    for a, b, r0, r1, c in tr:
        a, b = np.asarray(a, float), np.asarray(b, float); ab = b - a
        t = np.clip(((P - a) @ ab) / (ab @ ab), 0, 1)
        e = np.linalg.norm(P - a - t[:, None] * ab, axis=1) - (r0 + (r1 - r0) * t)
        z = e < mejor - 1e-6; mejor[z], c_[z] = e[z], c
    return P, ix[:, ::-1], c_, q


def cabeza(E, V, C, giro, animo, b):
    """Pipo: redondo, ojos grandes y turbante de toalla rosa."""
    k = .165
    f = np.array((.16, -.72, .67)); f /= np.linalg.norm(f)             # hacia dónde mira la cara
    up = np.array((-1., -.05, .12)); up -= f * (up @ f); up /= np.linalg.norm(up)
    x = np.cross(up, f)
    c, s = math.cos(giro), math.sin(giro)
    f, x = c * f + s * x, c * x - s * f
    M = np.stack([x, up, f], 1)
    w = lambda p: C + k * (np.asarray(p, float) @ M.T)
    piel = E.m("piel_c", lambda: V.liso("piel_c", (1, 1, 1), .42, coat=.25, sss=.35, relieve=.05, escala=70., color=True))
    p, _, ix = esfera(90, 120)
    q = p.reshape(-1, 3) * (1.0, .97, .97)
    q = q * (1 + .03 * np.exp(-((q[:, 1:2] + .75) / .3) ** 2))
    col = np.tile(PIEL, (len(q), 1))
    for sx in (-1, 1):
        d = np.linalg.norm(q - (sx * .62, -.30, .68), axis=1)
        col = col * (1 - .75 * np.exp(-(d / .20) ** 2))[:, None] + np.array((.90, .10, .06)) * (.75 * np.exp(-(d / .20) ** 2))[:, None]
    E.malla("cabeza", w(q), ix, piel, C=col)
    for i, sx in enumerate((-1, 1)):        # orejas
        o = p.reshape(-1, 3) * (.09, .17, .13)
        o = o + (sx * 1.0, -.08, -.02)
        E.malla(f"oreja{i}", w(o), ix, piel, C=np.tile(PIEL * .95, (len(o), 1)))
    blanco = E.m("ojo", lambda: V.liso("ojo", (.93, .92, .90), .12, coat=1., sss=.2))
    iris, negro = E.m("iris", lambda: V.liso("iris", (.22, .075, .02), .25, coat=1.)), E.m("negro", lambda: V.liso("negro", (.004, .004, .005), .08, coat=1.))
    brillo = E.m("chispa", lambda: V.liso("chispa", (1, 1, 1), brillo=2.5))
    par = 1 - .93 * float(any(abs((b % 6.1) - z) < .10 for z in (2.7,)))
    feliz = animo > .5
    for i, sx in enumerate((-1, 1)):
        e = np.array((sx * .31, .06, .84))
        E.malla(f"ojo{i}", w(p.reshape(-1, 3) * (.235, .275 * par, .17) + e), ix, blanco)
        mi = np.array((.05, .02 - .10 * (1 - animo), 0))
        z = e + mi + (0, 0, .085)
        E.malla(f"iris{i}", w(p.reshape(-1, 3) * (.125, .135 * par, .10) + z), ix, iris)
        E.malla(f"pup{i}", w(p.reshape(-1, 3) * (.075, .08 * par, .06) + z + (0, 0, .050)), ix, negro)
        E.malla(f"chi{i}", w(p.reshape(-1, 3) * (.026, .026 * par, .02) + z + (-.045, .05, .095)), ix, brillo)
        t = np.linspace(-1, 1, 16)[:, None]
        alto = .395 + .04 * animo
        c0 = np.array((sx * .31, alto, .90)) + t * np.array((.20, sx * (-.09 * (1 - animo) + .02 * animo), -.05 * sx)) + (1 - t * t) * np.array((0, .05, .03))
        a, _, i2 = cable(c0, .034 * np.sqrt(np.clip(1.02 - t[:, 0] ** 2, .02, 1)), 12)
        E.malla(f"ceja{i}", w(a), i2, E.m("ceja", lambda: V.liso("ceja", (.20, .05, .015), .7, tela=.5)))
    t = np.linspace(-1, 1, 30)[:, None]     # boca
    c0 = np.array((0, -.42, .885)) + t * (.24, 0, 0) + t * t * np.array((0, .15 * (2 * animo - 1), -.045))
    a, _, i2 = cable(c0, .026 * np.sqrt(np.clip(1.02 - t[:, 0] ** 6, .05, 1)), 12)
    E.malla("boca", w(a), i2, E.m("boca", lambda: V.liso("boca", (.16, .015, .012), .35, coat=.5)))
    # turbante: banda enrollada, casquete y rodete torcido
    toalla = E.m("toalla", lambda: V.liso("toalla", tuple(ROSA), .92, tela=1., relieve=1., escala=230.))
    n, m = 60, 200
    A, B = np.meshgrid(np.linspace(0, 2 * np.pi, n + 1), np.linspace(0, 2 * np.pi, m + 1), indexing="ij")
    r1 = .235 + .035 * np.sin(3 * A + 2 * B) + .02 * np.sin(5 * A - 3 * B + 1)
    R = .84 + r1 * .72 * np.cos(A)
    q = np.stack([R * np.cos(B) * 1.10, .69 + r1 * 1.05 * np.sin(A) + .16 * np.cos(B) * 0 - .13 * np.sin(B), R * np.sin(B) * 1.05], -1)
    q = q + .035 * ruido(q * .35)[..., None]
    E.malla("banda", w(q.reshape(-1, 3)), F.tri(n + 1, m + 1), toalla)
    p2, _, i3 = esfera(80, 120)
    p2 = p2.reshape(-1, 3)
    an = np.arctan2(p2[:, 2], p2[:, 0])
    g = p2 * (.90, .74, .88) * (1 + .035 * np.sin(5 * an + 4 * p2[:, 1]))[:, None] + (0, .56, -.05)
    E.malla("casco", w(g), i3, toalla)
    g = p2 * (.50, .42, .48) * (1 + .085 * np.sin(3 * an + 6.5 * p2[:, 1]) + .03 * ruido(p2 * .4))[:, None] + (0, 1.50, -.06)
    E.malla("rodete", w(g), i3, toalla)


# ---------- Sala ----------
@lru_cache(1)
def _fijo():
    q = {}
    q["marco"] = junta([cajab((-1.62, y - .035, .36), (1.62, y + .035, .46), .012) for y in (-.40, .40)] + [cajab((x - .05, -.42, .36), (x + .05, .42, .46), .012) for x in (-1.60, 1.60)] +
                       [cajab((x - .035, y - .035, .0), (x + .035, y + .035, .37), .012) for x in (-1.45, 1.45) for y in (-.38, .38)])
    q["metal"] = junta([cable([(x, -.36, .475), (x, 0, .475), (x, .36, .475)], .008, 12)[::2] for x in ()] + [cable([(-1.55, y, .468), (0, y, .468), (1.55, y, .468)], .010, 12)[::2] for y in (-.355, .355)] +
                       [cable(np.array([(1.12, y, .46), (1.20, y, .70), (1.28, y, .90), (1.32, y * .985, .985), (1.32, y * .93, 1.0), (1.32, y * .8, 1.0)]), .017, 18)[::2] for y in (-.40, .40)])
    q["barra"] = cable([(1.32, y, 1.0) for y in np.linspace(-.34, .34, 12)], .030, 28)[::2]
    q["ventana"] = junta([cajab((x - .03, 2.05, .75), (x + .03, 2.12, 2.75), .008) for x in (-1.75, -.95, -.15, .65)] + [cajab((-1.78, 2.05, z - .03), (.68, 2.12, z + .03), .008) for z in (.75, 1.75, 2.75)])
    q["estante"] = junta([cajab((1.15, 1.85, z), (2.35, 2.15, z + .035), .008) for z in (1.35, 1.95)])
    return q


def sala(E, b):
    V = _v()
    E.fondo.inputs[0].default_value, E.fondo.inputs[1].default_value = (.55, .66, .80, 1), .30
    k = _fijo()
    mm = E.m("madera", lambda: V.madera("madera", (.30, .13, .05), (.58, .32, .15), 1.))
    cromo = E.m("cromo", lambda: V.liso("cromo", (.75, .76, .78), .18, 1., var=.06, escala=30.))
    cuero = E.m("cuero", lambda: V.liso("cuero", (.055, .11, .115), .42, coat=.15, relieve=.35, escala=190.))
    E.malla("marco", *k["marco"], mm); E.malla("metal", *k["metal"], cromo)
    E.malla("barra", *k["barra"], E.m("goma", lambda: V.liso("goma", (.03, .03, .034), .6, relieve=.3, escala=160.)))
    E.malla("ventana", *k["ventana"], E.m("blanca", lambda: V.liso("blanca", (.80, .78, .74), .5)))
    E.malla("estante", *k["estante"], mm)
    E.malla("piso", np.array([(-6, -7, 0), (7, -7, 0), (7, 2.3, 0), (-6, 2.3, 0)], float), np.array([(0, 1, 2), (0, 2, 3)]), E.m("piso", lambda: V.madera("piso", (.33, .17, .085), (.55, .34, .19), .8, .30, .16)))
    muro = E.m("muro", lambda: V.liso("muro", (.42, .50, .46), .85, relieve=.12, escala=26.))
    for i, (x0, x1, z0, z1) in enumerate(((-6, -1.78, 0, 4), (.68, 7, 0, 4), (-1.78, .68, 0, .75), (-1.78, .68, 2.75, 4))):
        E.malla(f"muro{i}", np.array([(x0, 2.15, z0), (x1, 2.15, z0), (x1, 2.15, z1), (x0, 2.15, z1)], float), np.array([(0, 1, 2), (0, 2, 3)]), muro)
    E.malla("cielo", np.array([(-3, 3.2, 0), (2, 3.2, 0), (2, 3.2, 4), (-3, 3.2, 4)], float), np.array([(0, 1, 2), (0, 2, 3)]), E.m("cielo", lambda: V.liso("cielo", (.72, .86, 1.), brillo=1.5)))
    p, _, ix = esfera(40, 56)
    for i, (c, r, col) in enumerate((((1.42, 1.98, 1.52), .13, (.75, .20, .10)), ((1.75, 1.98, 1.49), .10, (.08, .35, .42)), ((2.05, 2.0, 1.50), .11, (.80, .55, .15)), ((-2.35, 1.6, .34), .34, (.20, .42, .46)))):
        E.malla(f"pel{i}", p.reshape(-1, 3) * r + c, ix, E.m(f"pel{i}", lambda: V.liso(f"pel{i}", col, .45, coat=.2, relieve=.05)))
    q = pose(b, V)
    x = q["cad"][0]
    # carro: tapizado, base, hombreras, ruedas y resortes
    E.malla("tapiz", *cajab((x - .98, -.30, .565), (x + .13, .30, .650), .03, 7), cuero)
    E.malla("carro", *cajab((x - 1.0, -.33, .505), (x + .15, .33, .566), .012), mm)
    E.malla("homb", *junta([cajab((x - .69, s * .165 - .055, .64), (x - .62, s * .165 + .055, .80), .028, 7) for s in (-1, 1)]), cuero)
    E.malla("resor", *junta([resorte((x + .14, y, .50), (1.55, y, .43)) for y in (-.20, -.07, .07, .20)]), cromo)
    P, ix, col, _ = cuerpo(q)
    piel = E.m("cuerpo", lambda: V.liso("cuerpo", (1, 1, 1), .44, coat=.18, sss=.30, relieve=.10, escala=90., color=True))
    tela = E.m("tela", lambda: V.liso("tela", tuple(AZUL), .62, tela=.6, relieve=.35, escala=320.))
    media = E.m("media", lambda: V.liso("media", (.80, .20, .36), .85, tela=.8, relieve=.5, escala=300.))
    t = col[ix]
    may = np.where(t[:, 0] == t[:, 1], t[:, 0], t[:, 2])
    for n, (c, m) in enumerate(((0, piel), (1, tela), (2, media))):
        z = ix[may == c]
        u, inv = np.unique(z, return_inverse=True)
        E.malla(f"cue{n}", P[u], inv.reshape(-1, 3), m, C=np.tile(PIEL, (len(u), 1)))
    an = []                                 # ribetes rosas del traje y de las medias
    def aro(c, e, r, g=.0085):
        e = np.asarray(e, float) / np.linalg.norm(e)
        a = np.cross(e, (0, 1, .1)); a /= np.linalg.norm(a); d = np.cross(e, a)
        w = np.linspace(0, 2 * np.pi, 40)[:, None]
        an.append(cable(np.asarray(c) + r * (np.cos(w) * a + np.sin(w) * d), g, 12)[::2])
    for n in "ab":
        z = q[n]
        aro((z["h"] + z["r"]) / 2, z["r"] - z["h"], .0815)
        aro(z["t"] * .93 + z["r"] * .07, z["t"] - z["r"], .0335, .009)
    for w in (-1, 1):
        ho = q["hom"] + (.015, w * .165, .005)
        aro(ho + (.105, w * .026, -.013), (.1, w * .025, -.012), .0525)
    E.malla("aros", *junta(an), E.m("ribete", lambda: V.liso("ribete", (.85, .20, .38), .6, tela=.5)))
    animo = float(V.sua(b, 57, .5) * (1 - V.sua(b, 62.6, .7)))
    cabeza(E, V, q["hom"] + (-.235, 0, .055), .10 * math.sin(b * math.pi / 4), animo, b)
    # luz: ventana de costado, sol bajo y relleno suave
    E.foco("vent", (-.6, 1.95, 1.9), 95, (.86, .93, 1.), 1.7, (.2, 0, .7), "AREA")
    E.foco("clave", (-1.6, -2.6, 3.0), 120, (1., .88, .74), 1.2, (.5, 0, .8), "AREA")
    E.foco("canto", (2.6, .9, 2.2), 60, (1., .74, .52), .6, (.8, 0, .9), "AREA")
    a = q["a"]
    g = a["r"] * .60 + a["t"] * .40 + (0, -.05, -.03)
    if b < 5:
        z = float(V.sua(b, 1.9, 3.1)) ** 1.5
        amp = float(V.sua(b, 0, 3.4))
        o0, f0 = OJO + np.array((-.22, .40, -.08)) * amp, FOCO
        o, f = V.mez(o0, g + np.array((-.02, -.20, .02)), z), V.mez(f0, g, min(1, z * 1.25))
    elif b < 60:
        z = 1 - float(V.sua(b, 57.4, 1.5))
        o, f = V.mez(np.array((2.2, -2.3, 1.45)), g + np.array((-.02, -.22, .02)), z), V.mez(np.array((.70, 0, .86)), g, z)
    elif b < 62:
        z = (b - 60) / 2
        o, f = q['hom'] + np.array((-.17, -.62 + .05 * z, 1.18)), q['hom'] + np.array((-.255, -.01, .08))
    else:
        o, f = OJO, FOCO
    E.camara(o, f, (0, 0, 1) if b < 60 or b >= 62 else (-1, 0, .1), 44 if b < 60 or b >= 62 else 36, np.linalg.norm(f - o), 60 if np.linalg.norm(f - o) > 1 else 160)
