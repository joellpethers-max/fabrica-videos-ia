"""La sala del viaje 3D: Pipo acostado en el reformer haciendo "running" (un talón baja mientras el otro sube)."""
import math
from functools import lru_cache

import numpy as np

import formas3d as F
from formas3d import cable, esfera, ruido

OJO, FOCO = np.array((2.62, -2.80, 1.72)), np.array((.24, .02, .80))
BARRA = np.array((1.32, 0., 1.00))
PIEL, AZUL, ROSA = np.array((.86, .27, .055)), np.array((.018, .075, .42)), np.array((.88, .16, .34))
COLOR = dict(tela=AZUL, media=(.80, .20, .36), ribete=(.85, .20, .38), muro=(.42, .50, .46), cuero=(.055, .11, .115), cielo=(.72, .86, 1.))      # cada video cambia la ropa y la sala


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


def cadena(pts, radios, corre=None, n=30, redondo=.035):
    """Miembro liso: una curva sin quiebres con el grosor cambiando de a poco. radios: (altura 0..1, radio)."""
    from scipy.interpolate import PchipInterpolator
    from scipy.ndimage import gaussian_filter1d
    pts = np.asarray(pts, float)
    d = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(pts, axis=0), axis=1))])
    m = 400
    u = np.linspace(0, d[-1], m)
    c = np.stack([np.interp(u, d, pts[:, k]) for k in range(3)], 1)
    c = gaussian_filter1d(c, redondo / d[-1] * m, axis=0, mode="nearest", radius=int(3 * redondo / d[-1] * m))
    c = c + (pts[0] - c[0]) * np.clip(1 - u / .08, 0, 1)[:, None] + (pts[-1] - c[-1]) * np.clip(1 - (d[-1] - u) / .08, 0, 1)[:, None]
    x, r = np.array(radios, float).T
    w = np.linspace(0, 1, n + 1)
    c = np.stack([np.interp(w * d[-1], u, c[:, k]) for k in range(3)], 1)
    if corre is not None:                    # el eje de la carne se corre respecto del hueso (la pantorrilla va atrás)
        x2, k2 = np.array(corre[1], float).T
        c = c + np.asarray(corre[0])[None] * PchipInterpolator(x2, k2)(w)[:, None]
    r = PchipInterpolator(x, r)(w)
    return [(c[i], c[i + 1], r[i], r[i + 1]) for i in range(n)]


def campo(G, lo, d, tr, k=0., margen=.10):
    """Distancia a un grupo de conos (k: cuánto se funden entre sí)."""
    n = np.array(G.shape[:3])
    D = np.full(G.shape[:3], 9., "f4")
    for a, b, r0, r1 in tr:
        a, b = np.asarray(a, float), np.asarray(b, float)
        m0 = np.clip(((np.minimum(a, b) - max(r0, r1) - margen - lo) / d).astype(int), 0, n); m1 = np.clip(((np.maximum(a, b) + max(r0, r1) + margen - lo) / d).astype(int) + 1, 0, n)
        z = tuple(slice(i, j) for i, j in zip(m0, m1))
        g, ab = G[z], b - a
        t = np.clip(((g - a) @ ab) / (ab @ ab + 1e-12), 0, 1)
        e = np.linalg.norm(g - a - t[..., None] * ab, axis=-1) - (r0 + (r1 - r0) * t)
        D[z] = funde(D[z], e, k) if k else np.minimum(D[z], e)
    return D


def funde(a, b, k):
    h = np.clip(.5 + .5 * (a - b) / k, 0, 1)
    return a * (1 - h) + b * h - k * h * (1 - h)


def grilla(lo, hi, d):
    n = np.ceil((np.asarray(hi) - lo) / d).astype(int)
    return np.stack(np.meshgrid(*[lo[i] + d * np.arange(n[i]) for i in range(3)], indexing="ij"), -1).astype("f4")


def malla_lisa(D, d, lo):
    """Superficie de D = 0 con los triángulos emparejados: sin puntos pegados, que ensucian la luz."""
    from scipy.sparse import coo_matrix, diags
    from skimage.measure import marching_cubes
    P, ix, _, _ = marching_cubes(D, 0., spacing=(d,) * 3)
    a = np.concatenate([ix[:, [0, 1]], ix[:, [1, 2]], ix[:, [2, 0]]])
    W = coo_matrix((np.ones(len(a) * 2), (np.concatenate([a[:, 0], a[:, 1]]), np.concatenate([a[:, 1], a[:, 0]]))), shape=(len(P),) * 2).tocsr()
    W = diags(1 / np.asarray(W.sum(1)).ravel()) @ W
    P = P.astype(float)
    for k in (.55, -.57, .55, -.57, .55, -.57):       # empareja sin achicar
        P = P + k * (W @ P - P)
    return P + lo, ix[:, ::-1]


def cerca(P, tr):
    m = np.full(len(P), 9.)
    for a, b, r0, r1 in tr:
        a, b = np.asarray(a, float), np.asarray(b, float); ab = b - a
        t = np.clip(((P - a) @ ab) / (ab @ ab + 1e-12), 0, 1)
        m = np.minimum(m, np.linalg.norm(P - a - t[:, None] * ab, axis=1) - (r0 + (r1 - r0) * t))
    return m


def cortar(P, ix, L):
    """Parte la malla justo por donde L vale 0: borde recto y limpio. Devuelve puntos, triángulos con L<0 y con L>=0, y L."""
    pos = L[ix] >= 0
    c = pos.sum(1)
    neg, sip, mix = ix[c == 0], ix[c == 3], ix[(c == 1) | (c == 2)]
    if not len(mix):
        return P, neg, sip, L
    p = L[mix] >= 0
    solo = np.where(p.sum(1) == 1, np.argmax(p, 1), np.argmin(p, 1))
    f = np.arange(len(mix))
    a, b, e = mix[f, solo], mix[f, (solo + 1) % 3], mix[f, (solo + 2) % 3]
    ar = np.sort(np.concatenate([np.stack([a, b], 1), np.stack([a, e], 1)]), 1)
    u, inv = np.unique(ar, axis=0, return_inverse=True)
    inv = inv.reshape(-1)
    t = (L[u[:, 0]] / (L[u[:, 0]] - L[u[:, 1]]))[:, None]
    Q = np.concatenate([P, P[u[:, 0]] * (1 - t) + P[u[:, 1]] * t])
    ab, ae = inv[:len(mix)] + len(P), inv[len(mix):] + len(P)
    uno, dos = np.stack([a, ab, ae], 1), np.concatenate([np.stack([ab, b, e], 1), np.stack([ab, e, ae], 1)])
    arriba = p[f, solo]
    d2 = np.concatenate([arriba, arriba])
    return Q, np.concatenate([neg, uno[~arriba], dos[d2]]), np.concatenate([sip, uno[arriba], dos[~d2]]), np.concatenate([L, np.zeros(len(u))])


def brazo(q, s):
    """Brazo real: hombro, bíceps, codo, antebrazo y muñeca. Devuelve los conos, el codo y la muñeca."""
    if "bz" in q:                            # brazo libre: hombro, codo y muñeca puestos por la pose
        ho, co, mu = q["bz"][s][:3]
        f = co - ho
        n = np.cross((0, 1., 0), f); n = n / np.linalg.norm(n)
        eje = -n                             # el bíceps queda del lado hacia donde se dobla el codo
    else:
        ho = q["hom"] + (.015, s * .165, .005)
        co, mu = ho + (.235, s * .080, -.050), ho + (.445, s * .096, -.0865)
        eje = (0, 0, 1.)
    c = cadena((ho, co, mu), ((0, .0600), (.10, .0585), (.22, .0490), (.34, .0455), (.46, .0385), (.53, .0375), (.62, .0405), (.72, .0370), (.86, .0275), (.95, .0225), (1, .0225)),
               (eje, ((0, 0), (.2, .002), (.34, .006), (.5, 0), (.62, .003), (.8, 0), (1, 0))), 44, .030)
    return c, co, mu


def plano_manga(q, s):
    """Corte recto de la manga: punto y dirección."""
    if "bz" in q:
        ho, co = q["bz"][s][:2]
        e = (co - ho) / np.linalg.norm(co - ho)
        return ho + e * .1027, e
    e = np.array((.235, s * .080, -.050)); e /= np.linalg.norm(e)
    return q["hom"] + (.110, s * .200, -.013), e


def mano(mu, s, giro=None):
    """Mano abierta con la palma hacia abajo (giro: (hacia dónde van los dedos, hacia dónde mira la palma)). Devuelve palma, dedos y uñas."""
    if giro is not None:
        u, n = (np.asarray(v, float) / np.linalg.norm(v) for v in giro)
        n = n - u * (u @ n); n /= np.linalg.norm(n)
        M = np.stack([u, np.cross(-n, u), -n], 1)
        o = np.array((0, 0, .6835))
        x = lambda p: mu + M @ (np.asarray(p, float) - o)
        palma, dedos, un = mano(o, s)
        return [(x(a), x(b), c, d) for a, b, c, d in palma], [[(x(a), x(b), c, d) for a, b, c, d in q] for q in dedos], [(x(e), M @ v, g, -n) for e, v, g, _ in un]
    ad = -s                                  # el pulgar queda del lado del cuerpo
    w = lambda x, y, z: mu + (x, ad * y, z)
    z0 = .6565 - mu[2]                       # altura de los dedos apoyados en el tapizado
    nud = ((.086, .0265, .0088, .070), (.090, .0085, .0091, .079), (.086, -.0095, .0088, .072), (.077, -.0265, .0078, .055))
    palma = [(w(-.012, 0, .001), w(.012, .003, 0), .0225, .0200), (w(.012, .003, 0), w(.012, -.003, 0), .0190, .0190)]
    palma += [(w(.014, y * .45, -.002), w(x - .006, y, z0 + .0085), .0165, .0118) for x, y, _, _ in nud] + [(w(.018, .014, -.007), w(.050, .030, z0 + .007), .0150, .0125), (w(.02, -.014, -.007), w(.060, -.025, z0 + .005), .0145, .0105)]
    dedos, un = [], []
    for i, (x, y, g, L) in enumerate(nud):
        ab = y * 2.6                         # abanico leve de los dedos
        u = np.array((1., ad * ab, 0)) / math.hypot(1, ab)
        a = w(x - .004, y, z0 + .0090)
        b = a + u * L * .44 + (0, 0, .0035)
        c = b + u * L * .30 + (0, 0, -.0050)
        e = c + u * L * .22; e[2] = mu[2] + z0 + g * .10
        dedos.append([(a, a + (b - a) * .5, g * 1.10, g * .94), (a + (b - a) * .5, b, g * .94, g * 1.02), (b, b + (c - b) * .5, g * 1.02, g * .87), (b + (c - b) * .5, c, g * .87, g * .92), (c, e, g * .92, g * .76)])
        un.append((e, (e - c) / np.linalg.norm(e - c), g * .76, np.array((0, 0, 1.))))
    a, b, c, e = w(.016, .015, -.003), w(.046, .040, z0 + .010), w(.070, .053, z0 + .0085), w(.090, .058, z0 + .0035)
    dedos.append([(a, b, .0165, .0118), (b, c, .0118, .0104), (c, e, .0108, .0088)])
    un.append((e, (e - c) / np.linalg.norm(e - c), .0088, np.array((0, 0, 1.))))
    return palma, dedos, un


def brazos(q):
    """Los dos brazos con sus manos, en malla fina: {lado: (puntos, triángulos, color)} y las uñas."""
    from scipy.ndimage import gaussian_filter
    r, un = {}, []
    p0, _, i0 = esfera(16, 22)
    for s in (-1, 1):
        c, co, mu = brazo(q, s)
        c = c[7:]
        palma, dedos, u = mano(mu, s, q["bz"][s][3:5] if "bz" in q else None)
        t = np.array([x[k] for x in c + palma + sum(dedos, []) for k in (0, 1)])
        d = .0034
        lo = t.min(0) - .065
        G = grilla(lo, t.max(0) + .06, d)
        B = funde(campo(G, lo, d, c, 0, .05), campo(G, lo, d, palma, .012, .05), .012)
        D = np.minimum.reduce([funde(B, campo(G, lo, d, x, .003, .05), .007) for x in dedos])
        o, e = plano_manga(q, s)
        D = np.maximum(D, -((G - o) @ e + .003))        # nace justo en la boca de la manga
        P, ix = malla_lisa(gaussian_filter(np.clip(D, -.05, .05), 1.), d, lo)
        col = np.tile(PIEL, (len(P), 1)) * (1 + .05 * ruido(P * 2.2))[:, None]
        rojo = np.zeros(len(P))              # nudillos, puntas de los dedos y codo, apenas más rosados
        for x in dedos:
            for z, g in ((x[0][0], .012), (x[-2][0] if len(x) > 3 else x[1][0], .009), (x[-1][1], .011)):
                rojo = np.maximum(rojo, np.exp(-(np.linalg.norm(P - z, axis=1) / g / 1.25) ** 2))
        rojo = np.maximum(rojo, .6 * np.exp(-(np.linalg.norm(P - co, axis=1) / .045) ** 2))
        col = col * (1 - .22 * rojo)[:, None] + np.array((.90, .16, .08)) * (.22 * rojo)[:, None]
        r["i" if s < 0 else "d"] = P, ix, np.clip(col, 0, 1)
        for e, v, g, dorso in u:             # uñas
            l = np.cross(dorso, v); l /= np.linalg.norm(l); n = np.cross(v, l)
            o = e + v * g * .22 + n * g * .74
            x = p0.reshape(-1, 3)
            un.append((o + x[:, :1] * v * g * .78 + x[:, 1:2] * l * g * .62 + (x[:, 2:] * .26 - .22 * x[:, 1:2] ** 2) * n * g, i0))
    return r, junta(un)


def cuerpo(q):
    """Cuerpo liso de una sola pieza. Devuelve {parte: (puntos, triángulos)}: tela, piel, piel_a, media, media_a."""
    from scipy.ndimage import gaussian_filter
    lo, hi, d = np.array((-.22, -.36, .56)), np.array((1.46, .36, 1.36)), .0085
    S, H = q["hom"], q["cad"]
    if "bz" in q or q.get("caja"):           # la caja sigue a la pose
        t = np.array([q[n][x] for n in "ab" for x in ("r", "t", "tal", "ded")] + [S + (-.12, 0, 0), H] + [brazo(q, s)[0][14][0] for s in (-1, 1)] + [q[x] + (0, 0, d_) for x in ("med", "lum", "hom") if x in q and "gira" in q for d_ in (-.05, .06)] + [S + (.07, 0, 0)] * ("gira" in q))      # doblado hacia adelante, la espalda es lo más alto
        lo, hi = t.min(0) - .12, t.max(0) + .12
        lo[1], hi[1] = min(lo[1], -.34), max(hi[1], .34)
        lo[2] = min(lo[2], .60)
    G = grilla(lo, hi, d)
    Lu = q.get("lum", H + (-.12, 0, -.004))  # cintura
    Me = q.get("med", S + (.22, 0, .010))    # mitad de la espalda
    tor = []
    for y in (-.07, .07):
        tor += [(S + (.03, y, 0), Me + (0, y * .85, 0), .104, .098), (Me + (0, y * .85, 0), Lu + (0, y * .75, 0), .098, .084), (Lu + (0, y * .75, 0), H + (0, y, 0), .084, .102)]
    if "gira" in q:                          # de pie, sentado o de rodillas se ve de frente: sin surco al medio
        c = [S, Me, Lu, H]
        ade = np.asarray(q["gira"], float) @ np.array((0, 0, 1.)) * .004
        tor += [(c[0] + ade, c[1] + ade, .107, .102), (c[1] + ade, c[2] + ade, .102, .090), (c[2] + ade, c[3] + ade, .090, .104)]
    M = {}
    for n in "ab":
        p = q[n]
        e = p["t"] - p["r"]; e /= np.linalg.norm(e); nn = np.array((e[2], 0, -e[0])); nn /= np.linalg.norm(nn)
        ac = 1 - p["k"]                      # con el talón arriba el gemelo se acorta y engorda un poco
        pierna = cadena((p["h"], p["r"], p["t"]), ((0, .101), (.12, .097), (.28, .083), (.42, .067), (.50, .0585), (.57, .0535), (.68, .0570 + .002 * ac), (.78, .0480), (.89, .0345), (.96, .0300), (1, .0305)),
                        (nn, ((0, 0), (.25, -.004), (.45, 0), (.55, .003), (.68, .013 + .003 * ac), (.80, .008), (.93, .001), (1, 0))), 44)
        pie = [(p["t"], p["tal"], .0315, .0290), (p["t"], p["bola"] + (-.018, 0, 0), .0335, .0320), (p["tal"], p["bola"] + (-.02, 0, 0), .0265, .0310), (p["bola"] + (-.018, 0, 0), p["ded"] + (-.016, 0, 0), .0310, .0225)]
        M[n] = pierna, pie
    for s in (-1, 1):                        # acá solo la manga; el brazo y la mano van aparte, con más detalle
        M["i" if s < 0 else "d"] = [(*t[:2], t[2] + .0055, t[3] + .0055) for t in brazo(q, s)[0] if np.linalg.norm(np.asarray(t[0]) - (q["bz"][s][0] if "bz" in q else q["hom"] + (.015, s * .165, .005))) < .150], []
    T = campo(G, lo, d, tor, .035)
    D = None
    for n, (br, ext) in M.items():
        X = campo(G, lo, d, br)
        if n in "id":                        # la manga termina en un corte recto y macizo, del que sale el brazo
            w = -1 if n == "i" else 1
            o, e = plano_manga(q, w)
            X = np.where(X < 5, np.maximum(X, ((G - o) @ e).astype("f4")), X)
        if ext:
            X = funde(X, campo(G, lo, d, ext, .022), .022)
        X = np.where(X < 5, funde(T, X, .045 if len(ext) == 4 else .022), T)
        D = X if D is None else funde(D, X, .010)
    P, ix = malla_lisa(gaussian_filter(np.minimum(D, .2), 1.25), d, lo)
    # hasta dónde llega cada prenda: L < 0 adentro de la tela; L2 > 0 adentro de la media
    dt = cerca(P, tor)
    dm = {n: cerca(P, br + ext) for n, (br, ext) in M.items()}
    n_ = list(dm)
    quien = np.argmin(np.stack([dm[n] for n in n_]), 0)
    cual = np.where(dt < np.min(np.stack([dm[n] for n in n_]), 0) - .004, -1, quien)
    L, L2, pa = np.full(len(P), -.05), np.full(len(P), -.05), np.full(len(P), -.05)
    for i, n in enumerate(n_):
        z = cual == i
        if n in "ab":
            p = q[n]; f, e = p["r"] - p["h"], p["t"] - p["r"]
            lf, le = np.linalg.norm(f), np.linalg.norm(e)
            L[z] = (P[z] - (p["h"] + p["r"]) / 2) @ f / lf
            v = (P[z] - p["r"]) @ e / le - .93 * le
            pie = cerca(P[z], M[n][1]) < cerca(P[z], M[n][0]) - .012
            L2[z] = np.where(pie, np.maximum(v, .01), v)
            sg = lambda a, c: np.linalg.norm(P[z] - a - np.clip(((P[z] - a) @ (c - a)) / ((c - a) @ (c - a)), 0, 1)[:, None] * (c - a), axis=1)
            tib = sg(p["r"], p["t"]) < sg(p["h"], p["r"])      # con la rodilla muy doblada la cola queda a la altura del tobillo, pero es short
            L[z] = np.where((L2[z] > -.1) & (tib | pie), np.maximum(L[z], .01), L[z])
            if n == "a":
                pa[z] = 1.
    r = {}
    m = len(P)
    def usa(P, ix):
        u, inv = np.unique(ix, return_inverse=True)
        return P[u], inv.reshape(-1, 3)
    P1, tela, resto, _ = cortar(P, ix, L)
    r["tela"] = usa(P1, tela)
    k = len(P1) - m
    if k:                                    # los puntos nuevos del borde heredan los datos del punto más cercano
        from scipy.spatial import cKDTree
        j = cKDTree(P).query(P1[m:])[1]
        pa, L2 = np.concatenate([pa, pa[j]]), np.concatenate([L2, np.full(k, -.05)])
    P2, piel, media, _ = cortar(P1, resto, L2)
    if len(P2) > len(P1):
        from scipy.spatial import cKDTree
        pa = np.concatenate([pa, pa[cKDTree(P1).query(P2[len(P1):])[1]]])
    for x, t in (("piel", piel), ("media", media)):
        z = (pa[t] > 0).sum(1) >= 2
        r[x], r[x + "_a"] = usa(P2, t[~z]), usa(P2, t[z])
    return r


def mez_(a, b, k):
    return a * (1 - k) + b * k


def cabeza(E, V, C, giro, animo, b, alza=0., boca=0.):
    """Pipo: redondo, ojos grandes y turbante de toalla rosa."""
    k = .165
    f = np.array((.16, -.72, .67)); f /= np.linalg.norm(f)             # hacia dónde mira la cara
    up = np.array((-1., -.05, .12)); up -= f * (up @ f); up /= np.linalg.norm(up)
    x = np.cross(up, f)
    c, s = math.cos(giro), math.sin(giro)
    f, x = c * f + s * x, c * x - s * f
    if alza:                                 # levanta la cabeza hacia las rodillas
        c, s = math.cos(alza), math.sin(alza)
        A = np.array(((c, 0, s), (0, 1, 0), (-s, 0, c)))
        x, up, f = A @ x, A @ up, A @ f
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
    if boca:                                 # sopla: la boca se junta y se abre redonda
        w2 = np.linspace(0, 2 * np.pi, 30)[:, None]
        c0 = mez_(c0, np.array((0, -.42, .895)) + np.concatenate([.075 * np.cos(w2), .085 * np.sin(w2), 0 * w2], 1), boca)
        E.malla("bocaf", w(p.reshape(-1, 3) * (.075, .085, .035 + .001) * max(boca, .01) + (0, -.42, .872)), ix, E.m("negro", None))
    a, _, i2 = cable(c0, .026 * np.sqrt(np.clip(1.02 - (1 - boca) * t[:, 0] ** 6, .05, 1)), 12)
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
    q["ventana"] = junta([cajab((x - .03, 2.05, .75), (x + .03, 2.12, 2.75), .008) for x in (-1.75, -.95, -.15, .65)] + [cajab((-1.785, 2.044, z - .031), (.685, 2.126, z + .031), .008) for z in (.75, 1.75, 2.75)])
    q["estante"] = junta([cajab((1.15, 1.85, z), (2.35, 2.15, z + .035), .008) for z in (1.35, 1.95)])
    return q


def sala(E, b, q=None, animo=None, giro=None, boca=0.):
    """Dibuja la sala, el reformer y a Pipo. Con q usa esa pose (otro ejercicio) y la cámara la pone quien llama."""
    V, otra = _v(), q is not None
    E.fondo.inputs[0].default_value, E.fondo.inputs[1].default_value = (.55, .66, .80, 1), .30
    k = _fijo()
    mm = E.m("madera", lambda: V.madera("madera", (.30, .13, .05), (.58, .32, .15), 1.))
    cromo = E.m("cromo", lambda: V.liso("cromo", (.75, .76, .78), .18, 1., var=.06, escala=30.))
    cuero = E.m("cuero", lambda: V.liso("cuero", tuple(COLOR["cuero"]), .42, coat=.15, relieve=.35, escala=190.))
    E.malla("marco", *k["marco"], mm); E.malla("metal", *k["metal"], cromo)
    if otra and q.get("correas"):
        for i, y in enumerate((-.36, .36)):   # columnas con polea en la cabecera
            E.malla(f"col{i}", *junta([cable([(-1.56, y, z) for z in np.linspace(.40, .90, 8)], .016, 18)[::2], cable([(-1.56, y + t, .90) for t in (-.018, 0, .018)], .040, 30)[::2]]), cromo)
    E.malla("barra", *k["barra"], E.m("goma", lambda: V.liso("goma", (.03, .03, .034), .6, relieve=.3, escala=160.)))
    E.malla("ventana", *k["ventana"], E.m("blanca", lambda: V.liso("blanca", (.80, .78, .74), .5)))
    E.malla("estante", *k["estante"], mm)
    E.malla("piso", np.array([(-6, -7, 0), (7, -7, 0), (7, 2.3, 0), (-6, 2.3, 0)], float), np.array([(0, 1, 2), (0, 2, 3)]), E.m("piso", lambda: V.madera("piso", (.33, .17, .085), (.55, .34, .19), .8, .30, .16)))
    muro = E.m("muro", lambda: V.liso("muro", tuple(COLOR["muro"]), .85, relieve=.12, escala=26.))
    for i, (x0, x1, z0, z1) in enumerate(((-6, -1.78, 0, 4), (.68, 7, 0, 4), (-1.78, .68, 0, .75), (-1.78, .68, 2.75, 4))):
        E.malla(f"muro{i}", np.array([(x0, 2.15, z0), (x1, 2.15, z0), (x1, 2.15, z1), (x0, 2.15, z1)], float), np.array([(0, 1, 2), (0, 2, 3)]), muro)
    E.malla("cielo", np.array([(-3, 3.2, 0), (2, 3.2, 0), (2, 3.2, 4), (-3, 3.2, 4)], float), np.array([(0, 1, 2), (0, 2, 3)]), E.m("cielo", lambda: V.liso("cielo", tuple(COLOR["cielo"]), brillo=1.5)))
    p, _, ix = esfera(40, 56)
    for i, (c, r, col) in enumerate((((1.42, 1.98, 1.52), .13, (.75, .20, .10)), ((1.75, 1.98, 1.49), .10, (.08, .35, .42)), ((2.05, 2.0, 1.50), .11, (.80, .55, .15)), ((-2.35, 1.6, .34), .34, (.20, .42, .46)))):
        E.malla(f"pel{i}", p.reshape(-1, 3) * r + c, ix, E.m(f"pel{i}", lambda: V.liso(f"pel{i}", col, .45, coat=.2, relieve=.05)))
    q = q or pose(b, V)
    x = q.get("carro", q["cad"][0])
    # carro: tapizado, base, hombreras, ruedas y resortes
    E.malla("tapiz", *cajab((x - .98, -.30, .565), (x + .13, .30, .650), .03, 7), cuero)
    E.malla("carro", *cajab((x - 1.0, -.33, .505), (x + .15, .33, .566), .012), mm)
    E.malla("homb", *junta([cajab((x - .69, s * .165 - .055, .64), (x - .62, s * .165 + .055, .80), .028, 7) for s in (-1, 1)]), cuero)
    E.malla("resor", *junta([resorte((x + .14, y, .50), (1.55, y, .43)) for y in (-.20, -.07, .07, .20)]), cromo)
    c = cuerpo(q)
    piel = E.m("cuerpo", lambda: V.liso("cuerpo", (1, 1, 1), .46, coat=.10, sss=.35, relieve=.035, escala=160., color=True))
    tela = E.m("tela", lambda: V.liso("tela", tuple(COLOR["tela"]), .62, tela=.6, relieve=.22, escala=380.))
    media = E.m("media", lambda: V.liso("media", tuple(COLOR["media"]), .85, tela=.8, relieve=.25, escala=340.))
    for n, m in (("tela", tela), ("piel", piel), ("piel_a", piel), ("media", media), ("media_a", media)):
        E.malla("cue_" + n, *c[n], m, C=np.tile(PIEL, (len(c[n][0]), 1)))
    br, un = brazos(q)
    for n, (Pp, ix, co) in br.items():
        E.malla("brazo_" + n, Pp, ix, piel, C=co)
    E.malla("unas", *un, E.m("una", lambda: V.liso("una", (.90, .42, .22), .22, coat=.6, sss=.3)))
    def aro(c, e, r, g=.0075, fijo=False):               # ribetes rosas: siguen el contorno real de la prenda
        e = np.asarray(e, float) / np.linalg.norm(e)
        a = np.cross(e, (0, 1, .1)); a /= np.linalg.norm(a); d = np.cross(e, a)
        w = np.linspace(0, 2 * np.pi * 1.03, 76)          # se pisa un poco: sin costura
        P = np.concatenate([x[0] for x in cc.values()])
        P = P[np.abs((P - c) @ e) < .012]
        P = P[np.linalg.norm(P - c, axis=1) < r * 1.30]
        x, y = (P - c) @ a, (P - c) @ d
        an, R = np.arctan2(y, x), np.hypot(x, y)
        k = np.exp(6. * np.cos(w[:, None] - an[None]) * 4)
        R = (k * R).sum(1) / k.sum(1) if len(P) > 12 and not fijo else np.full(len(w), r)
        return cable(np.asarray(c) + (R * np.cos(w))[:, None] * a + (R * np.sin(w))[:, None] * d, g, 14)[::2]
    cc, an = c, {"": [], "_a": []}
    for n in "ab":
        z = q[n]
        k = "_a" if n == "a" else ""
        an[""].append(aro((z["h"] + z["r"]) / 2, z["r"] - z["h"], .083))
        an[k].append(aro(z["t"] * .93 + z["r"] * .07, z["t"] - z["r"], .033, .008))
    for w in (-1, 1):
        p, e = plano_manga(q, w)
        t = min(brazo(q, w)[0], key=lambda t: abs((t[0] - p) @ e))
        an[""].append(aro(t[0], e, t[2] + .0035, .0080, True))
    for k in an:
        E.malla("aros" + k, *junta(an[k]), E.m("ribete", lambda: V.liso("ribete", tuple(COLOR["ribete"]), .6, tela=.5)))
    if animo is None:
        animo = float(V.sua(b, 57, .5) * (1 - V.sua(b, 62.6, .7)))
    al = q.get("alza", 0.)
    cc_ = q["hom"] + (-.235 * math.cos(al) + .055 * math.sin(al), 0, .055 * math.cos(al) + .235 * math.sin(al))
    cabeza(E, V, cc_, .10 * math.sin(b * math.pi / 4) if giro is None else giro, animo, b, al, boca)
    # luz: ventana de costado, sol bajo y relleno suave
    E.foco("vent", (-.6, 1.95, 1.9), 95, (.86, .93, 1.), 1.7, (.2, 0, .7), "AREA")
    E.foco("clave", (-1.6, -2.6, 3.0), 120, (1., .88, .74), 1.2, (.5, 0, .8), "AREA")
    E.foco("canto", (2.6, .9, 2.2), 60, (1., .74, .52), .6, (.8, 0, .9), "AREA")
    if otra:
        return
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
