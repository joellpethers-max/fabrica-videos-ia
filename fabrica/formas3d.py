"""Formas orgánicas en numpy para los viajes 3D: tubos por dentro, válvulas, glóbulos, cordones."""
import math
from functools import lru_cache

import numpy as np
from scipy.ndimage import gaussian_filter  # noqa: F401


@lru_cache(1)
def _ruido3():
    rng = np.random.default_rng(3)
    f = np.fft.fftfreq(64) * 64
    k = np.sqrt(f[:, None, None] ** 2 + f[None, :, None] ** 2 + f[None, None, :] ** 2)
    o = []
    for _ in range(4):          # ruido suave que se repite sin costura
        a = np.fft.ifftn(np.fft.fftn(rng.standard_normal((64,) * 3)) * np.exp(-((k - 5) / 3.2) ** 2)).real
        o.append(np.clip(a / a.std() * .21 + .5, 0, 1))
    return (np.stack(o, -1) * 65535).astype(np.uint16)


def ruido(x, canal=0):
    """El mismo ruido, en numpy, para deformar las mallas. x: (..., 3), un período por unidad."""
    a = _ruido3()[..., canal]
    q = np.asarray(x, np.float32)[..., ::-1] * 64
    i = np.floor(q).astype(int)
    f = q - i
    f = f * f * (3 - 2 * f)
    r = 0
    for d in range(8):
        e = np.array([(d >> 2) & 1, (d >> 1) & 1, d & 1])
        j = (i + e) % 64
        r = r + a[j[..., 0], j[..., 1], j[..., 2]] * np.prod(np.where(e, f, 1 - f), -1)
    return r / 32767.5 - 1


def normales(P):
    """Normales de una grilla (n, m, 3)."""
    n = np.cross(np.gradient(P, axis=0), np.gradient(P, axis=1))
    return n / (np.linalg.norm(n, axis=-1, keepdims=True) + 1e-9)


@lru_cache(64)
def tri(n, m, cierra=False):
    """Triángulos de una grilla n x m (cierra: la última columna se une con la primera)."""
    i, j = np.mgrid[0:n - 1, 0:m if cierra else m - 1]
    a, b, c, d = i * m + j, i * m + (j + 1) % m, (i + 1) * m + j, (i + 1) * m + (j + 1) % m
    return np.stack([a, b, c, b, d, c], -1).reshape(-1).astype("i4").reshape(-1, 3)


# ---------- Formas ----------
@lru_cache(2)
def globulo(n=30, m=44):
    """Glóbulo rojo: disco hundido en el centro (medidas reales: 7,8 de ancho y 2,2 de espesor), radio 1."""
    r = np.sin(np.linspace(0, np.pi, n))
    s = np.where(np.linspace(0, np.pi, n) < np.pi / 2, 1, -1)
    y = s * np.sqrt(np.maximum(1 - r * r, 0)) * (.207 + 2.003 * r * r - 1.123 * r ** 4) * .5
    a = np.linspace(0, 2 * np.pi, m, endpoint=False)
    P = np.stack([r[:, None] * np.cos(a), np.repeat(y[:, None], m, 1), r[:, None] * np.sin(a)], -1)
    Q = np.concatenate([P, P[:, :1]], 1)
    N = normales(Q)[:, :-1]
    N = np.where((np.sum(N * P, -1) < 0)[..., None], -N, N)
    N[0], N[-1] = (0, 1, 0), (0, -1, 0)
    return P.astype("f4"), N.astype("f4"), tri(n, m, True)


def giros(ej, an):
    """Matrices de giro (k, 3, 3) alrededor de los ejes ej (k, 3) con ángulos an (k,)."""
    e = ej / np.linalg.norm(ej, axis=1, keepdims=True)
    x, y, z = e.T
    c, s = np.cos(an), np.sin(an)
    d = 1 - c
    return np.stack([np.stack([c + x * x * d, x * y * d - z * s, x * z * d + y * s], -1), np.stack([y * x * d + z * s, c + y * y * d, y * z * d - x * s], -1),
                     np.stack([z * x * d - y * s, z * y * d + x * s, c + z * z * d], -1)], 1)


class Camino:
    """Curva suave en el espacio, con ejes que no giran de golpe."""
    def __init__(self, pts, n=1200):
        from scipy.interpolate import CubicSpline
        pts = np.array(pts, float)
        d = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(pts, axis=0), axis=1))])
        f = CubicSpline(d, pts)
        u = np.linspace(0, d[-1], n)
        P = f(u)
        self.s = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))])
        self.P, self.L = P, self.s[-1]
        T = np.gradient(P, self.s, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True)
        A = np.zeros_like(T); a = np.array([1., 0, 0]) if abs(T[0, 0]) < .9 else np.array([0, 1., 0])
        for i in range(n):
            a = a - T[i] * (a @ T[i]); a /= np.linalg.norm(a); A[i] = a
        self.T, self.A, self.B = T, A, np.cross(T, A)

    def en(self, s):
        g = lambda q: np.stack([np.interp(s, self.s, q[:, k]) for k in range(3)], -1)
        return g(self.P), g(self.T), g(self.A), g(self.B)

    def punto(self, s, a, r):
        """Punto a distancia r del eje, en el ángulo a, a la altura s."""
        P, _, A, B = self.en(s)
        return P + (np.asarray(r) * np.cos(a))[..., None] * A + (np.asarray(r) * np.sin(a))[..., None] * B


def tubo(cam, s, radio, n=200):
    """Pared interior: radio(S, A) da el radio en cada punto. Devuelve posiciones, normales, coordenadas de tejido e índices."""
    a = np.linspace(0, 2 * np.pi, n + 1)
    S, A = np.meshgrid(s, a, indexing="ij")
    R = radio(S, A)
    P, _, X, Y = cam.en(s)
    P = P[:, None] + (R * np.cos(A))[..., None] * X[:, None] + (R * np.sin(A))[..., None] * Y[:, None]
    N = normales(P)
    m = N[:, 0] + N[:, -1]; N[:, 0] = N[:, -1] = m / np.linalg.norm(m, axis=-1, keepdims=True)
    return P, N, np.stack([np.cos(A), np.sin(A), S], -1), tri(len(s), n + 1)


def cable(P, r, n=10):
    """Cordón que pasa por los puntos P (k, 3), radio r (número o (k,))."""
    P = np.asarray(P, float)
    T = np.gradient(P, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True) + 1e-9
    a = np.cross(T, (.31, .87, .38)); a /= np.linalg.norm(a, axis=1, keepdims=True) + 1e-9
    b = np.cross(T, a)
    g = np.linspace(0, 2 * np.pi, n + 1)
    N = np.cos(g)[None, :, None] * a[:, None] + np.sin(g)[None, :, None] * b[:, None]
    return P[:, None] + N * np.broadcast_to(r, len(P))[:, None, None], N, tri(len(P), n + 1)


def esfera(n=20, m=28):
    a, b = np.linspace(0, np.pi, n), np.linspace(0, 2 * np.pi, m + 1)
    P = np.stack([np.sin(a)[:, None] * np.cos(b), np.repeat(np.cos(a)[:, None], m + 1, 1), np.sin(a)[:, None] * np.sin(b)], -1)
    return P.astype("f4"), P.astype("f4"), tri(n, m + 1)


def hojas(cam, s0, R, n, abre, hondo=1.2, rebote=0., aguas_abajo=False, nu=90, nv=40, fase=0., t=0., pared=None):
    """Válvula de n hojas, prendida a la pared en s0. abre: 0 cerrada, 1 abierta. Devuelve lista de (P, N, U, idx).

    Las de las venas y la aorta son bolsillos (el fondo queda aguas arriba); con aguas_abajo=True son velos como los de la tricúspide."""
    u, v = np.meshgrid(np.linspace(0, 1, nu), np.linspace(0, 1, nv))
    r = []
    for i in range(n):
        an = fase + 2 * np.pi * (i + u) / n
        arco = np.sin(np.pi * u) ** .8
        c0, c1 = fase + 2 * np.pi * i / n, fase + 2 * np.pi * (i + 1) / n
        k = np.abs(1 - 2 * u)
        k = k * k * (1.6 - .6 * k)                                     # el borde libre cerrado llega hasta el centro
        ac = np.where(u < .5, c0, c1)
        x1, y1 = R * k * np.cos(ac), R * k * np.sin(ac)                 # cerrada
        gap = .035 * R * arco; x1 += gap * np.cos(c0 / 2 + c1 / 2); y1 += gap * np.sin(c0 / 2 + c1 / 2)
        fl = 1 + .025 * np.sin(9 * u + 11 * t + i) * abre
        x2, y2 = R * (1 - .16 * arco) * fl * np.cos(an), R * (1 - .16 * arco) * fl * np.sin(an)
        ab = np.clip(abre * (.62 + .80 * arco), 0, 1)                    # el medio de cada hoja se abre primero: boca redondeada
        xb, yb = x1 * (1 - ab) + x2 * ab, y1 * (1 - ab) + y2 * ab         # borde libre
        Ra = R * 1.02
        if pared is not None:              # sigue la pared de verdad y se mete un poco: sin huecos ni bordes sueltos
            sa = s0 + 0 * arco if aguas_abajo else s0 - hondo * arco
            Ra = pared(sa, an) + .06
        xa, ya = Ra * np.cos(an), Ra * np.sin(an)              # prendida a la pared
        w = v ** (1.0 + .5 * (1 - abre))
        panza = np.sin(np.pi * v) * arco * R * (.20 * (1 - abre) + .05) * (-1 if not aguas_abajo else .6)
        X, Y = xa * (1 - w) + xb * w, ya * (1 - w) + yb * w
        if aguas_abajo:
            s = s0 + hondo * v * (.35 + .65 * arco) * (.55 + .45 * abre) + .3 * panza
        else:
            s = s0 - hondo * arco * (1 - v) + panza + rebote * arco * v
        P, _, A, B = cam.en(s.ravel())
        Q = P + X.ravel()[:, None] * A + Y.ravel()[:, None] * B
        Q = Q.reshape(nv, nu, 3)
        r.append((Q, normales(Q), np.stack([u * 2.2 + i * 3, v * 1.1, 0 * u], -1), tri(nv, nu)))
    return r
