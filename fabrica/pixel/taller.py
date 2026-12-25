"""Taller del estilo "lámina" en alta: sala, reformers, transiciones, letras, primer plano de Pipo y láminas de cada zona del cuerpo.

Lo usan los temas con LIENZO = (360, 640, 3). El cuerpo entero está en tejidos.py; acá van las escenas y las zonas extra.
"""
import math
from functools import lru_cache

import numpy as np

import tejidos as tj
from tejidos import NEGRO, Placa, R
from motor import *

TEAL, ROJO, VERDE_L, GRIS = (110, 240, 216), (255, 74, 66), (134, 245, 150), (190, 196, 214)
NEG = tuple(int(q) for q in NEGRO)


def tj_polar(a, g, r):
    return a[0] + r * math.cos(math.radians(g)), a[1] + r * math.sin(math.radians(g))


@lru_cache(4)
def estudio(pared="16323f 1d4552 265a66 327480 43909a", junta="173845", cielo="2d4f9c 5a78c4 b98bc0 f59a86 ffc27a ffe3a0", sol="ffdf8a fff6d0", semilla=12, piso="4b2716 6e3b20 91522b b56f3b d18f52"):
    """Sala de pilates en alta: pared, ventanal con ciudad, estantes, planta y piso de madera. Cambiar los colores en cada video."""
    p = Placa(-90, -60, 420, 720, 3, 3)
    X, Y = p.X, p.Y
    todo = np.ones(X.shape, bool)
    p.pon(todo, R(pared), np.clip(.62 - np.hypot(X - 150, (Y - 230) * .8) / 520 + .05 * (p.ruido(12) - .5), 0, 1), 0)
    for y in range(-40, 510, 46):  # placas de la pared
        p.pon((np.abs(Y - y) < .8), R(junta), 0, 0)
    for i, y in enumerate(range(-40, 510, 46)):
        for x in range(-120 + 30 * (i % 2), 420, 120):
            p.pon((np.abs(X - x) < .8) & (Y > y) & (Y < y + 46), R(junta), 0, 0)
    # ventanal con ciudad al atardecer
    v = (X > 28) & (X < 206) & (Y > 96) & (Y < 322)
    p.pon((X > 20) & (X < 214) & (Y > 88) & (Y < 332), R("0f2029 dfe8ea ffffff"), np.clip(.95 - (Y - 88) / 900, 0, 1), 1.2)
    p.pon(v, R(cielo), np.clip((Y - 92) / 210 + .04 * np.sin(X / 9), 0, 1), .8)
    p.pon(v & p.elipse_(150, 236, 25, 25), R(sol), .9, 0)
    rg = np.random.default_rng(semilla)
    for capa, c in ((0, "8a5f9a 9c6ea8"), (1, "4d3f7e 5b4b90"), (2, "2a2958 34346a")):
        x = 20
        while x < 210:
            w, h = rg.uniform(12, 26), rg.uniform(20, 66) - capa * 6
            e = v & (X > x) & (X < x + w) & (Y > 322 - h - (2 - capa) * 14)
            p.pon(e, R(c), (X - x < w * .4) * 1.0, 0)
            if capa:
                p.pon(e & ((X - x) % 5 < 1.9) & ((Y % 7) < 2.6) & (np.sin(np.floor((X - x) / 5) * 12.9 + np.floor(Y / 7) * 78.2 + x) > .25), R("ffcf6e"), 0, 0)
            x += w + rg.uniform(-2, 5)
    for x in (87, 146):
        p.pon((np.abs(X - x) < 2.6) & (Y > 90) & (Y < 330), R("a9bcc4 ffffff"), (X < x) * 1.0, .6)
    p.pon((np.abs(Y - 170) < 2.4) & (X > 22) & (X < 212), R("a9bcc4 ffffff"), (Y < 170) * 1.0, .6)
    for a in (30, 58, 120):  # haces de sol
        h = (X - a - (Y - 100) * .55 > 0) & (X - a - (Y - 100) * .55 < 26) & (Y > 100) & (Y < 505)
        p.rgb[h & ~v] = np.clip(p.rgb[h & ~v] * 1.16 + 9, 0, 255)
    # estante
    mad = R("4a2413 7c4021 b0652f d98d48")
    for y in (188, 262):
        p.pon((X > 236) & (X < 352) & (Y > y) & (Y < y + 8), mad, np.clip(.9 - (Y - y) / 9, 0, 1), .8)
    for i, c in enumerate((tj.TOALLA, tj.ROPA, R("8a5a10 d99a2e ffd070 ffe9b0"), tj.TOALLA)):   # toallas enrolladas
        x, y = 250 + 19 * (i % 3) + 9 * (i // 3), 180 - 16 * (i // 3)
        q = p.elipse_(x, y, 9.4, 8.4)
        p.pon(q, c, np.clip(.5 + .5 * np.sin(np.hypot(X - x, Y - y) * 1.9 - np.arctan2(Y - y, X - x)), .1, 1), .8)
    for x, r, c in ((254, 15, R("0d5c73 1687a0 35b6cc 8fe6ee")), (287, 12, R("8f2f1c d25428 ff8a4a ffc79a"))):  # pelotas
        q = p.elipse_(x, 262 - r, r, r)
        p.pon(q, c, p.luz(q, r), .8)
    for x in (324, 329):   # aro
        q = p.elipse_(x, 240, 17, 21) & ~p.elipse_(x, 240, 13.4, 17.4)
        p.pon(q, tj.TOALLA, np.clip(1 - (Y - 222) / 44, 0, 1), .7)
    p.pon((X > 318) & (X < 340) & (Y > 146) & (Y < 188), R("1b6b52 2f9c74 74d6a4"), np.clip(1 - (X - 318) / 24, 0, 1), .8)  # botella
    p.pon((X > 324) & (X < 334) & (Y > 138) & (Y < 147), R("dfe8ea"), 0, .8)
    # planta grande
    p.pon(p.poli([(306, 470), (352, 470), (346, 512), (312, 512)]), R("7c3a24 b45a36 e08a58"), np.clip(1 - (X - 306) / 48, 0, 1), .9)
    for i, a in enumerate((198, 232, 252, 276, 298, 322, 345, 215, 310)):
        L = 74 + 16 * math.sin(i * 2.3)
        q = [(330, 470), tj_polar((330, 470), a + 6, L * .55), tj_polar((330, 470), a - 8, L)]
        h = p.tubo(q, [1.6, 8, 1])
        p.pon(h, R("0f3b34 17594a 24805f 4bb07a 93dc9a"), np.clip(p.luz(h, 7) + .12 * np.sin(X * 1.4 + Y), 0, 1), .7)
        p.pon(p.tubo(q, .5), R("0f3b34"), 0, 0)
    # piso de madera
    s = Y > 508
    k = (X - 180) / (1 + np.maximum(Y - 508, 0) / 190)
    lis = np.floor(k / 26)
    p.pon(s, R(piso), np.clip(.5 + .16 * np.sin(lis * 5.1) + .5 * (p.ruido(1.2) - .5) + .12 * np.sin(k * 2 + 5 * p.ruido(9)) - (Y - 508) / 700, 0, 1), 0)
    p.pon(s & (np.abs(k % 26) < .8), R("3a1c10"), 0, 0)
    p.pon((Y > 497) & (Y < 509), R("0f2029 e8eef0"), np.clip(1.3 - (Y - 497) / 12, 0, 1), .8)
    so = p.elipse_(185, 556, 178, 13) & s
    p.rgb[so] *= .55
    return p


def gotas(l, x, y, b, n=5, c=(150, 226, 255)):
    for i in range(n):
        k = (b * .9 + i / n) % 1
        a = -150 + i * 120 / n
        px, py = x + (14 + 26 * k) * math.cos(math.radians(a)), y + (14 + 26 * k) * math.sin(math.radians(a)) + 26 * k * k
        r = 2.6 * (1 - k * .6)
        l.color(l.elipse(px, py, r + .8, r * 1.4 + .8), tuple(int(q) for q in NEGRO))
        l.color(l.elipse(px, py, r, r * 1.4), c)
        l.color(l.elipse(px - r * .3, py - r * .4, r * .35), (255, 255, 255))


def polvo(l, t, c, n=46, vel=3):
    rg = np.random.default_rng(2)
    for i in range(n):
        x, y = rg.uniform(0, W), (rg.uniform(0, H) - t * vel * rg.uniform(.4, 1.6)) % H
        if math.sin(t * 2 + i * 1.7) > -.3:
            k = 1 + i % 2
            l.a[int(y):int(y) + k, int(x):int(x) + k] = c


def chispa(l, x, y, r, c=TEAL):
    l.color(l.linea([(x - r, y), (x + r, y)], .32 * r ** .5) | l.linea([(x, y - r), (x, y + r)], .32 * r ** .5), c)
    l.color(l.elipse(x, y, r * .5), c)
    l.color(l.elipse(x, y, r * .28), (255, 255, 255))


def corre(l, ej, tray, k, cola=.22, c=TEAL, r=1.0):
    """Impulso que avanza por un nervio de la lámina."""
    q = [tj.lugar(ej, *punto(tray, max(0, k - cola * (1 - i / 9)))) for i in range(10)]
    if k > .02:
        l.color(l.linea(q, [r * (.4 + .06 * i) for i in range(10)]), c)
        l.color(l.linea(q[5:], r * .45), (240, 255, 252))
        chispa(l, *q[-1], r * 2.6, c)


def cinta(a, t):
    """Rebobinado de video: bandas corridas y colores separados."""
    b = np.empty_like(a)
    for y in range(0, H, 4):
        d = int(7 * math.sin(y * .08 + t * 37) * math.sin(y * .013 - t * 9) + (18 if (y // 4 + int(t * 30)) % 23 == 0 else 0))
        b[y:y + 4] = np.roll(a[y:y + 4], d, 1)
    b[..., 0] = np.roll(b[..., 0], 4, 1)
    b[..., 2] = np.roll(b[..., 2], -4, 1)
    b[::4] = (b[::4] * .72).astype(np.uint8)
    y = int(t * 700) % H
    b[y:y + 16] = np.clip(b[y:y + 16].astype(int) + 60, 0, 255)
    return b



# ---------- Reformers ----------
MAT = {"aluminio": ("48566a 7a8a9e aebccb dfe8f0 ffffff", "14161f 242838 3a4056 5b6480"),
       "madera": ("5a2f16 8a4d24 b8753a dca05a f6cd8c", "4a1420 7c2136 a8344c d65a6c"),
       "plegable": ("8a8f9c c4c9d4 e6eaf2 f6f8fc ffffff", "3a1c5a 5c3290 8450c4 b48cec"),
       "torre": ("6e7484 a2a9ba cdd3df eef1f6 ffffff", "123a3c 1c5a5a 2f8680 5cb8ac")}


@lru_cache(4)
def bastidor(mat="aluminio", x0=2, x1=354, polea=False):
    """Marco fijo: riel, patas y, si se pide, poste con polea del lado de la cabeza."""
    p = Placa(x0 - 20, 300, x1 + 20, 570, 3, 4)
    X, Y = p.X, p.Y
    alu, neg = (R(q) for q in MAT[mat])
    caja = lambda a, b, c, d: (X >= a) & (X < c) & (Y >= b) & (Y < d)
    veta = .10 * np.sin(Y * 2.2 + 7 * p.ruido(9)) if mat == "madera" else 0
    for x in (x0 + 16, x1 - 32):
        p.pon(p.poli([(x, 500), (x + 16, 500), (x + 19, 548), (x - 3, 548)]), alu, np.clip(1 - (X - x + 3) / 22 + veta, 0, 1), .9)
        p.pon(caja(x - 7, 546, x + 23, 554), neg, .7, .9)
    p.pon(caja(x0, 482, x1, 502), alu, np.clip(np.interp(Y, [482, 485, 489, 495, 502], [1, .9, .55, .75, .2]) + veta, 0, 1), .9)
    p.pon(caja(x0 + 4, 489.5, x1 - 4, 493), neg, .3, .3)
    for x in range(int(x0) + 18, int(x1) - 4, 30):
        p.pon(p.elipse_(x, 497.6, 1.5, 1.5), neg, .4, 0)
    for x in (x0, x1 - 8):
        p.pon(caja(x, 480, x + 9, 504), neg, .75, .9)
    if polea:
        p.pon(caja(x0 + 6, 392, x0 + 12, 484), alu, np.clip(1 - (X - x0 - 6) / 8 + veta, 0, 1), .9)
        q = p.elipse_(x0 + 9, 390, 7.5, 7.5)
        p.pon(q, R("8a5a1c d99a2e ffd96b fff2b8"), p.luz(q, 7), .9)
        p.pon(p.elipse_(x0 + 9, 390, 2.6, 2.6), neg, .4, .4)
    return p


@lru_cache(4)
def carro(mat="aluminio", hombreras=True):
    """Carro con colchoneta, en su posición de reposo (x de 16 a 224)."""
    p = Placa(6, 408, 236, 492, 3, 5)
    X, Y = p.X, p.Y
    alu, neg = (R(q) for q in MAT[mat])
    for x in (52, 190):
        q = p.elipse_(x, 479, 6, 6)
        p.pon(q, R(MAT["aluminio"][1]), p.luz(q, 6), .8); p.pon(p.elipse_(x, 479, 2, 2), alu, .9, .3)
    veta = .10 * np.sin(Y * 2.6 + 7 * p.ruido(9)) if mat == "madera" else 0
    p.pon((X >= 22) & (X < 220) & (Y >= 462) & (Y < 474), alu, np.clip(np.interp(Y, [462, 465, 474], [1, .7, .25]) + veta, 0, 1), .9)
    q = p.forma([(16, 450), (30, 446.4), (120, 446), (210, 446.4), (224, 450), (223, 461), (120, 463.4), (18, 461)])
    p.pon(q, neg, np.clip(np.interp(Y, [445, 449, 453, 463], [1, .75, .45, .1]) + .08 * (p.ruido(1) - .5), 0, 1), .9)
    p.pon(q & (np.abs(Y - 455.4) < .5) & (X % 5 < 3), neg, 1, 0)
    if hombreras:
        for c in ([(20, 446), (30, 441), (62, 441), (74, 446), (72, 450), (22, 450)], [(72, 448), (71, 424), (76, 418), (82, 421), (83, 448)]):
            q = p.forma(c)
            p.pon(q, neg, np.clip(p.luz(q, 5) + .1, 0, 1), .9)
    return p


def resortes(l, a, b, n=4, oscuro=False):
    """Resortes de colores entre el carro (x=a) y el marco (x=b): las espiras se separan al estirarse."""
    for j in range(n):
        c = [R("7c1018 d8322c ff8a70"), R("10386e 2a74c8 86c4ff"), R("7c5a08 e0a820 ffe487"), R("7c1018 d8322c ff8a70")][j % 4]
        y = 466 + 3.6 * j
        m = l.caja(min(a, b), y - 1.7, max(a, b), y + 1.7)
        f = (l.X - a) / (b - a) * 2 * math.pi * 46
        v = .5 + .5 * np.sin(f + (l.Y - y) * .9)
        if oscuro:
            c = np.clip((c @ [.3, .5, .2])[:, None] * [.16, .26, .36] + [6, 14, 26], 0, 255)
        l.color(l.caja(min(a, b), y - 2.3, max(a, b), y + 2.3) & ~m, NEG)
        hueco = v < .16
        l.pinta(m, c.astype(np.uint8), v, False)
        if abs(b - a) > 150:
            l.color(m & hueco, NEG)


noche = lambda c: (c @ [.3, .5, .2])[:, None] * [.16, .26, .36] + [6, 14, 26]   # la máquina, apenas visible en los cortes


class corrido:
    """with corrido(l, dx, dy): dibuja todo desplazado (el carro y quien va encima)."""
    def __init__(self, l, dx, dy=0):
        self.l, self.d = l, (dx, dy)

    def __enter__(self):
        self.x = self.l.X, self.l.Y, self.l.cx, self.l.cy
        self.l.X, self.l.Y = self.l.X - self.d[0], self.l.Y - self.d[1]
        self.l.cx, self.l.cy = self.l.cx - self.d[0], self.l.cy - self.d[1]

    def __exit__(self, *a):
        self.l.X, self.l.Y, self.l.cx, self.l.cy = self.x


def lamina(l, ej, cual, bulto=None):
    c, m, i, s, v = tj.dobla(l.X, l.Y, ej, cual, l.s, bulto)
    l.a[m] = np.clip(c[m], 0, 255).astype(np.uint8)
    return m, i, s, v


def eje_libre(pts, largo, n=300, suave=0):
    """Eje para tj.dobla a partir de puntos (hombro, codo, mano...)."""
    q = tj.curva(pts, False) if suave else np.array(pts, float)
    d = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(q, axis=0).T))])
    ss = np.linspace(0, largo, n)
    c = np.stack([np.interp(ss / largo * d[-1], d, q[:, i]) for i in (0, 1)], 1)
    c = np.stack([tj.gaussian_filter(np.pad(c[:, i], 20, mode="reflect", reflect_type="odd"), 5)[20:-20] for i in (0, 1)], 1)
    g = np.gradient(c, axis=0)
    g /= np.hypot(g[:, 0], g[:, 1])[:, None] + 1e-9
    return ss, c, np.stack([g[:, 1], -g[:, 0]], 1), g


def fondo_corte(l, t):
    """Fondo casi negro de los cortes por dentro."""
    g = np.hypot(PX - W / 2, PY - H * .55) / 420
    l.pinta(np.ones((H, W), bool), C("050912 07111d 0a1a29 0d2434"), np.clip(.8 - g, 0, 1), False)
    polvo(l, t, (22, 62, 78))


def brillo(l, m, k, c=(46, 20, 6), g=.3):
    """Enciende los píxeles de la máscara; k = fuerza (número o arreglo de esos píxeles)."""
    k = np.broadcast_to(k, (int(m.sum()),))[:, None]
    l.a[m] = np.clip(l.a[m] * (1 + g * k) + np.array(c) * k, 0, 255).astype(np.uint8)


def apaga(l, m):
    g = l.a[m] @ [.35, .45, .2]
    l.a[m] = np.clip(g[:, None] * [.80, .62, .72] + [16, 10, 20], 0, 255).astype(np.uint8)


def rojo(l, m, k):
    """Zona que duele: k de 0 a 1 por píxel de la máscara."""
    k = np.broadcast_to(k, (int(m.sum()),))[:, None]
    l.a[m] = np.clip(l.a[m] * (1 - .45 * k) + np.array([214, 30, 26]) * .55 * k, 0, 255).astype(np.uint8)


def punzada(l, x, y, b, r=1.0):
    k = 1 - math.exp(-(b % 1) * 2.2)
    for a in range(0, 360, 30):
        u = math.cos(math.radians(a)), math.sin(math.radians(a))
        q0, q1 = (9 + 9 * k) * r, (15 + 15 * k) * r
        l.color(l.linea([(x + u[0] * q0, y + u[1] * q0), (x + u[0] * q1, y + u[1] * q1)], 1.1), (255, 226, 92) if a % 60 else (255, 96, 70))


def flecha(l, x, y, ang, largo=31, c="2f9c6a 86f596 d6ffd8"):
    u = np.array([math.cos(math.radians(ang)), -math.sin(math.radians(ang))]); n = np.array([-u[1], u[0]])
    o = np.array([x, y])
    q = [o - n * 4, o + u * (largo - 13) - n * 4, o + u * (largo - 13) - n * 10, o + u * largo, o + u * (largo - 13) + n * 10, o + u * (largo - 13) + n * 4, o + n * 4]
    l.pinta(l.poli([tuple(z) for z in q]), C(c), np.clip(((l.X - x) * u[0] + (l.Y - y) * u[1]) / largo, 0, 1))


def tension(l, a, b, afuera=True, c=(255, 150, 84), r=1.5):
    """Flecha doble entre a y b: puntas hacia afuera = se alarga; hacia adentro = se acorta."""
    d = math.dist(a, b)
    u = np.array([(b[0] - a[0]) / d, (b[1] - a[1]) / d]); n = np.array([-u[1], u[0]])
    for g, col in ((1.3, NEG), (0, c)):
        for o, s in ((np.array(a), -1), (np.array(b), 1)):
            q = o + u * s * (2 if afuera else -9)
            s2 = s if afuera else -s
            l.color(l.poli([tuple(q + u * s2 * (9 + g * 1.6)), tuple(q + n * (6.5 + g * 1.5) - u * s2 * g), tuple(q - n * (6.5 + g * 1.5) - u * s2 * g)]), col)
        l.color(l.linea([tuple(np.array(a) + u * (4 if afuera else 14)), tuple(np.array(b) - u * (4 if afuera else 14))], r + g), col)


# ---------- Músculo suelto que se estira entre dos puntos ----------
@lru_cache(3)
def _huso(tipo):
    p = Placa(-2, -18, 102, 18, 5, 31 + tipo)
    m = p.forma([(8, -2), (24, -10), (50, -14), (76, -10), (92, -2), (92, 2), (76, 10), (50, 14), (24, 10), (8, 2)])
    p.conducto([(0, 0), (12, 0)], [2.4, 2.8], tj.TENDON); p.conducto([(88, 0), (100, 0)], [2.8, 2.4], tj.TENDON)
    p.fibras(m, (0, 0), (100, 0), [tj.MUSCULO, tj.MUSCULO2, R("3a1a28 5c3040 7a4a58 97646e b28288 cba0a2")][tipo], paso=1.5, luz=12, semilla=tipo)
    return p


def huso(l, a, b, grosor, tipo=0, act=0.0, curvo=0.0):
    """Músculo con tendones de a a b; con act se enciende. Devuelve su máscara."""
    p = _huso(tipo)
    d = math.dist(a, b)
    ux, uy = (b[0] - a[0]) / d, (b[1] - a[1]) / d
    q = (l.X - a[0]) * ux + (l.Y - a[1]) * uy
    w = -(l.X - a[0]) * uy + (l.Y - a[1]) * ux - curvo * 4 * (q / d) * (1 - q / d)
    ix, iy = np.floor((q / d * 100 - p.x0) * p.e).astype(int), np.floor((w / grosor * 14 - p.y0) * p.e).astype(int)
    m = (ix >= 0) & (iy >= 0) & (ix < p.w) & (iy < p.h)
    m[m] = p.a[iy[m], ix[m]]
    l.a[m] = np.clip(p.rgb[iy[m], ix[m]], 0, 255).astype(np.uint8)
    if act:
        brillo(l, m, act)
    return m


# ---------- Primer plano de Pipo ----------
def retrato(t, b, animo, fondo, sopla=False):
    l = Lienzo((180, 320, 1))
    bg = Lienzo((190, 230, 2.1))
    tj.pega(bg, "fondo", fondo)
    malo = animo == "dolor"
    l.a = (bg.a * (.62 if malo else .9)).astype(np.uint8)
    if malo:
        z = np.sin(np.arctan2(PY - 340, PX - 180) * 14 + t * 5) > .35
        l.a[z] = np.clip(l.a[z] * .7 + [70, 6, 14], 0, 255).astype(np.uint8)
    x, y = 180 + (2.5 * math.sin(t * 52) if malo else 0), 366 + 3 * math.sin(b * math.pi)
    l.pinta(l.poli(CURVA([((60, 660), (80, 520), (150, 500)), ((150, 500), (190, 494), (226, 500)), ((226, 500), (300, 520), (320, 660))])), C("0f1b46 1a2d70 27459e 3d68cc"), np.clip(1 - (PY - 490) / 170, 0, 1))
    l.pinta(l.linea([(140, 512), (186, 536), (232, 512)], 5), C("7c1c55 e2559a ff86b8"), .8)
    tj.pega(l, "cara", (animo, 0), x, y, 3 * math.sin(b * math.pi / 2) + (5 if malo else -4), 4.1)
    if malo:
        gotas(l, x, y - 70, b, 5)
        for i in range(4):
            k = (b * .7 + i / 4) % 1
            xx, yy = (70, 292, 88, 276)[i], 250 + 180 * k
            l.color(l.elipse(xx, yy, 6.4, 9.4), NEG); l.color(l.elipse(xx, yy, 5, 8), (120, 214, 250)); l.color(l.elipse(xx - 1.6, yy - 2.6, 1.6, 2.4), (255, 255, 255))
    elif sopla:
        for i in range(10):
            q = (b * 1.3 + i / 10) % 1
            l.color(l.elipse(256 + 92 * q, 440 + (i % 5 - 2) * 9 * (1 + q), 9 * (1 - q) + 2, 1.6 * (1 - q) + .5), (235, 250, 255))
    polvo(l, t, (255, 236, 190), 24, 6)
    return l


def muestra(l, placa, Xr, Yr, f=1.0):
    """Pinta una lámina leyendo en coordenadas deformadas (Xr, Yr). Devuelve la máscara."""
    ix, iy = np.floor((Xr - placa.x0) * placa.e).astype(int), np.floor((Yr - placa.y0) * placa.e).astype(int)
    m = (ix >= 0) & (iy >= 0) & (ix < placa.w) & (iy < placa.h)
    m[m] = placa.a[iy[m], ix[m]]
    l.a[m] = np.clip(placa.rgb[iy[m], ix[m]] * f, 0, 255).astype(np.uint8)
    return m


# ---------- Montaje: tomas, cortes digitales y letras ----------
class Montaje:
    """tramos = [(golpe_ini, golpe_fin, toma)], camara = [(golpe, x, y, zoom)], tomas = {nombre: f(t, cam) -> Lienzo},
    capitulos = [(ini, fin, texto)], rebobina = (ini, fin), silencio = golpe del silencio,
    letras = [(ini, fin, y, color, ancla)] en el orden de CARTELES; ancla = f(t) -> punto del mundo que señala, o None."""
    def __init__(self, p, tramos, camara, tomas, capitulos, rebobina, silencio, letras, secos=("dolor",)):
        self.__dict__.update(p=p, tramos=tramos, cam=camara, tomas=tomas, cap=capitulos, reb=rebobina, sil=silencio, let=letras, secos=secos, ult=(180, 320, 1))

    def escena(self, t, cam, interior):
        self.ult = cam
        p, b = self.p, t / self.p
        if self.sil <= b < self.sil + 1:
            t = self.sil * p + (t - self.sil * p) * .12
            b = t / p
        j = next((i for i, (x, y, _) in enumerate(self.tramos) if x <= b < y), len(self.tramos) - 1)
        ini, _, n = self.tramos[j]
        l = Lienzo((180, 320, 1))
        l.a = self.tomas[n](t, cam).a.copy()
        if j and n not in self.secos and b - ini < .35:
            c0 = next(((x, y, z) for bb, x, y, z in reversed(self.cam) if bb <= ini - .005), (180, 320, 1))
            ant = self.tomas[self.tramos[j - 1][2]]((ini - .02) * p, c0).a
            k = (b - ini) / .35
            rg = np.random.default_rng(int(b * 60))
            fil = np.repeat(np.repeat(rg.uniform(-1, 1, (H // 8 + 1, W // 24 + 1)), 8, 0)[:H], 24, 1)[:, :W]
            lim = k * (H + 160) - 80 + fil * 46
            l.a = np.where((PY < lim)[..., None], l.a, ant)
            z = (np.abs(PY - lim) < 9) & (rg.random((H, W)) < .5)
            l.a[z] = np.array([(236, 250, 250), TEAL, (20, 22, 34)], np.uint8)[rg.integers(0, 3, z.sum())]
        if self.reb[0] <= b < self.reb[1]:
            l.a = cinta(l.a, t)
        return l

    def cartel(self, a, t, carteles):
        b = t / self.p
        cap = "REBOBINA" if self.reb[0] <= b < self.reb[1] else next((s for x, y, s in self.cap if x <= b < y), "")
        if cap:
            w = 12 * (len(cap) + 2) + 12
            a[52:78, 14:14 + w] = (6, 10, 18)
            a[76:78, 14:14 + w] = TEAL
            for i in range(8):
                x0, x1 = (20, 22 + 2 * min(i, 7 - i)) if cap != "REBOBINA" else (32 - 2 * min(i, 7 - i), 34)
                a[57 + 2 * i:59 + 2 * i, x0:x1] = (255, 255, 255) if int(t * 4) % 2 or cap != "REBOBINA" else TEAL
            tj.rotulo(a, 40, 61, cap, 2, (255, 255, 255), 0, False)
        for (ini, fin, lin), (yb, col, ancla) in zip(carteles, self.let):
            if not ini <= t < fin:
                continue
            n = int((t - ini) * 34) + 1
            k = 4 if max(map(len, lin)) <= 13 else 3
            ancho = 6 * k * max(map(len, lin)) + 22
            z = a[yb - 24:yb + 40 * len(lin) - 14, int(W / 2 - ancho / 2):int(W / 2 + ancho / 2)]
            z[:] = (z * .42 + np.array([4, 7, 14])).astype(np.uint8)
            if ancla:
                px, py = ancla(t)
                px, py = (px - self.ult[0]) * self.ult[2] + W / 2, (py - self.ult[1]) * self.ult[2] + H / 2
                y0, sg = (yb + 40 * len(lin) - 12, 1) if yb < 300 else (yb - 26, -1)
                d = sua(t, ini, .25)
                for (x0, y1), (x2, y2) in (((W / 2, y0), (W / 2, y0 + 22 * sg)), ((W / 2, y0 + 22 * sg), (px, py))):
                    for q in np.arange(0, d, 1 / max(abs(x2 - x0), abs(y2 - y1), 1)):
                        xx, yy = int(mez(x0, x2, q)), int(mez(y1, y2, q))
                        a[max(yy - 1, 0):max(yy + 2, 0), max(xx - 1, 0):max(xx + 2, 0)] = (255, 255, 255)
                c = int(px), int(py)
                a[max(c[1] - 6, 0):max(c[1] + 7, 0), max(c[0] - 6, 0):max(c[0] + 7, 0)] = (6, 10, 18)
                a[max(c[1] - 4, 0):max(c[1] + 5, 0), max(c[0] - 4, 0):max(c[0] + 5, 0)] = col
            for i, s in enumerate(lin):
                v = s[:max(0, n - sum(map(len, lin[:i])))]
                if v:
                    tj.rotulo(a, W / 2, yb + 40 * i, v + " " * (len(s) - len(v)), k, col if i or len(lin) == 1 else (255, 255, 255))


# ---------- Lámina de costado: cuello, hombro, espalda y muslo (s: 0 nuca, 36 hombro, 136 cadera, 214 rodilla) ----------
_LS = [0, 18, 32, 46, 62, 80, 98, 112, 126, 139, 150, 162, 178, 198, 214]
_LA = tj.PchipInterpolator(_LS, [9, 9, 13, 19, 21, 19.5, 16.5, 15.5, 21, 27.5, 26, 19, 16, 13, 10])
_LF = tj.PchipInterpolator(_LS, [8, 8, 11, 18, 20.5, 19, 17.5, 18, 17, 15, 17, 18.5, 17.5, 14, 12])


@lru_cache(1)
def lamina_lateral():
    """Músculos de la espalda y el hombro vistos de costado, sin la piel. id: 3 dorsal, 5 trapecio, 8 serrato, 1 hueso."""
    p = tj._placa(6)
    X, Y = p.X, p.Y
    at, ad = -_LA(np.clip(X, 0, 214)), _LF(np.clip(X, 0, 214))
    todo = (Y > at) & (Y < ad) & (X >= 0) & (X <= 214)
    p.pon(todo, tj.PIEL_C, .7, .8)
    e = np.minimum(Y - at, ad - Y)
    p.pon(todo & (e < 2), tj.PIEL_C, np.clip(1 - np.abs(e - .8) / 1.7, .15, 1), 0)
    p.grasa(todo & (e >= 2) & (e < 4 + 2 * np.exp(-((X - 140) / 14) ** 2)), 1.75)
    den = todo & (e >= 3.7)
    p.pon(den, tj.MUSCULO2, .1 + .2 * p.ruido(2), .3)
    lim = lambda m: m & den
    # cuello
    p.fibras(lim(p.forma([(-4, -7), (-4, 6), (16, 6), (34, 9), (40, 2), (30, -6)])), (0, 0), (38, 2), tj.MUSCULO2, paso=.7, luz=4)
    p.fibras(lim(p.forma([(-3, -2), (6, 3), (22, 6.4), (36, 9), (35, 5), (20, 1), (5, -4)])), (0, -2), (36, 8), paso=.6, luz=2.6)
    # costillas con sus músculos en medio, y serrato
    for i in range(9):
        x = 45 + 6.4 * i
        q = [(x - 4, -15), (x + 1, -4), (x + 6, 7), (x + 4, 18)]
        p.fibras(lim(p.tubo([(a + 3.2, b) for a, b in q], 1.5)), (x, -8), (x + 6, 10), tj.MUSCULO2, paso=.5, luz=2, fascia=False)
        m = lim(p.tubo(q, 1.55))
        p.pon(m, tj.HUESO_C, np.clip(p.luz(m, 1.8, -.7, -.2) * 1.2 - .1, 0, 1), .4, ident=1)
    for i in range(6):
        x = 58 + 6.6 * i
        p.fibras(lim(p.forma([(x - 7, -4), (x + 1, 6 + .5 * i), (x + 5, 9.4), (x + 2, 3), (x - 3, -5)])), (x - 6, -4), (x + 5, 9), paso=.6, luz=2, ident=8)
    # abdomen: recto y oblicuo
    p.fibras(lim(p.forma([(88, 11), (92, 17), (112, 17), (130, 15), (130, 11), (110, 11.6)])), (88, 14), (130, 13), paso=.6, luz=2.4)
    p.fibras(lim(p.forma([(84, 6), (98, 12), (116, 12.6), (130, 12), (128, 0), (118, -7), (104, -4), (92, 0)])), (88, -4), (126, 13), paso=.75, curvo=2, luz=6, semilla=3)
    # pectoral
    p.fibras(lim(p.forma([(42, 6), (44, 15), (56, 19), (68, 18), (70, 12), (60, 8), (50, 3)])), (68, 17), (45, 4), paso=.7, curvo=2, luz=5, semilla=4)
    # erectores y pelvis
    p.fibras(lim(p.forma([(90, -13), (106, -13.6), (124, -17), (126, -12), (108, -10), (92, -10)])), (90, -12), (126, -14), paso=.6, luz=2)
    p.esponja(lim(p.forma([(119, -12), (118, -2), (124, 7), (130, 9), (132, 3), (131, -6), (128, -14)])), 1.3, 61, .8)
    # muslo y glúteos
    p.fibras(lim(p.forma([(130, 10), (150, 14), (172, 14), (198, 10), (214, 7), (214, 1), (196, 3), (170, 4), (146, 5)])), (132, 9), (214, 4), paso=.8, curvo=3, luz=5)
    p.fibras(lim(p.forma([(146, -10), (160, -15), (182, -12), (212, -7), (214, -3), (190, -3), (164, -4)])), (146, -9), (214, -5), paso=.8, curvo=-3, luz=4)
    p.fibras(lim(p.forma([(121, -6), (128, -14), (140, -11), (150, 0), (152, 5), (140, 6), (128, 4)])), (124, -4), (151, 3), paso=.7, luz=4, semilla=6)
    p.fibras(lim(p.forma([(124, -16), (138, -24), (152, -21), (162, -10), (166, -2), (156, -2), (142, -9), (130, -12)])), (126, -15), (165, -3), paso=.85, curvo=-5, luz=6, semilla=8)
    b_ = lim(p.tubo([(148, 3), (180, 2), (214, 2)], [2.4, 1.8, 1.8]))   # cintilla
    p.pon(b_, tj.TENDON, np.clip(p.luz(b_, 2.4) + .15 * np.sin(X * .7 + Y * 5), 0, 1), .4)
    # dorsal ancho: abanico de la cintura a la axila
    d = lim(p.forma([(47, 5), (56, 5.6), (74, 3), (94, 0), (112, -4), (123, -10), (120, -16.6), (100, -13), (80, -15.4), (66, -17), (62, -11), (54, -3)]))
    p.fibras(d, (118, -13), (48, 4), paso=.8, curvo=4, luz=7, semilla=9, ident=3)
    p.pon(lim(p.forma([(104, -13), (122, -17), (124, -10), (112, -9)])), tj.TENDON, np.clip(.45 + .3 * np.sin(X * 1.1 - Y * 2), 0, 1), 0)   # fascia lumbar
    return p


@lru_cache(1)
def escapula():
    """Omóplato con el infraespinoso; (0, 0) = centro. y hacia abajo, x hacia adelante."""
    p = Placa(-22, -24, 24, 28, 6, 12)
    m = p.forma([(-10, -15), (0, -14), (9, -9), (12, -3), (7, 3), (0, 14), (-4, 21), (-8, 18), (-12, 2)])
    p.esponja(m, 1.3, 5, .9)
    p.fibras(p.forma([(-9.4, -4), (-2, -5), (8, -2.4), (5, 2), (-1, 11), (-4.6, 17), (-7, 13), (-10, 3)]), (-8, 6), (9, -2), paso=.75, curvo=1, luz=4, ident=4)
    p.conducto([(-11, -6), (-2, -8.4), (8, -10), (15, -9)], [1.2, 1.5, 1.6, 2], tj.HUESO_C)
    return p


@lru_cache(1)
def lamina_brazo_d():
    """Brazo por dentro: deltoides, bíceps, tríceps, húmero y antebrazo. id 9 = deltoides posterior."""
    p = tj._placa(8)
    X, Y = p.X, p.Y
    an = np.interp(X, [0, 12, 30, 46, 58, 78, 86], [9, 9.5, 8, 6.4, 7.4, 4.8, 4.8])
    m = ((np.abs(Y) < an) & (X > -3) & (X < 87)) | p.elipse_(-1, 0, 7, 9)
    mano = p.forma([(82, -5), (92, -6.6), (99, -5), (107, -3), (108, 2), (98, 5), (88, 6), (82, 4.6)])
    p.pon(m | mano, tj.PIEL_C, .8, .8)
    n = tj._mengua(m | mano, 9)
    p.pon(n, tj.MUSCULO2, .15, .2)
    p.fibras(n & p.forma([(14, -8), (30, -8), (46, -5), (48, -2), (30, -1), (16, -1)]), (12, -4), (48, -3), paso=.7, curvo=-2, luz=3)
    p.fibras(n & p.forma([(14, 1), (28, 1.6), (45, 2), (46, 5), (30, 7.4), (16, 7)]), (12, 4), (47, 3), paso=.7, curvo=2, luz=3)
    p.fibras(n & p.forma([(44, -5), (58, -7), (78, -3), (80, 3), (58, 6.4), (46, 5)]), (44, 0), (82, 0), tj.MUSCULO2, paso=.7, luz=4)
    p.esponja(p.tubo([(0, 0), (8, 0), (24, 0), (40, 0), (46, 0)], [4.6, 2.8, 2.1, 2.3, 3.6]), 1.1, 3, .7)
    for y in (-1.6, 1.8):
        p.esponja(p.tubo([(49, y), (64, y * 1.3), (81, y)], [1.7, 1.1, 1.5]), .9, 4, .5)
    for i in range(4):
        y = -3.6 + 2.5 * i
        for a, b in ((85, 93), (94.5, 100), (101, 105)):
            p.esponja(p.tubo([(a, y * .9), (b, y)], .95), .8, i, .4)
    p.fibras(p.forma([(-6, -7), (4, -8.6), (16, -6.6), (27, -1), (24, 1), (12, 1), (-5, 0)]), (-5, -4), (26, 0), paso=.8, curvo=-2, luz=4, ident=9)
    p.fibras(p.forma([(-6, 0), (10, .6), (25, .6), (15, 6.8), (2, 8.4), (-6, 6)]), (-5, 3), (26, 0), paso=.8, curvo=2, luz=4, semilla=3)
    return p


tj.LAMINAS.update(lateral=lamina_lateral, brazo_d=lamina_brazo_d)


# ---------- Láminas de frente: pelvis y muslo ----------
ACETABULO = (43, 14)


@lru_cache(1)
def pelvis_frente():
    """Cintura y pelvis de frente; (0, 0) = centro del sacro. id 1 hueso, 6 abdomen."""
    p = Placa(-92, -128, 92, 74, 5, 14)
    X, Y = p.X, p.Y
    a = np.interp(Y, [-128, -90, -60, -30, 0, 24, 44], [58, 53, 54, 66, 76, 79, 76])
    m = (np.abs(X) < a) & (Y < 34 + .0 * X) & (Y > -126)
    baja = p.poli([(-79, 20), (79, 20), (66, 30), (30, 52), (14, 62), (0, 66), (-14, 62), (-30, 52), (-66, 30)])
    m = (np.abs(X) < a) & (Y > -126) & (Y <= 20) | baja
    p.pon(m, tj.PIEL_C, .7, .8)
    e = a - np.abs(X)
    p.pon(m & (e < 3.4), tj.PIEL_C, np.clip(1 - np.abs(e - 1.4) / 2.6, .15, 1), 0)
    p.grasa(m & (e >= 3.4) & (e < 9), 2.6)
    d = m & (e >= 8.4)
    p.pon(d, tj.MUSCULO2, .08 + .2 * p.ruido(3), .3)
    for s in (-1, 1):   # oblicuos, cuadrado lumbar y psoas
        f = lambda q: [(s * x, y) for x, y in q]
        p.fibras(d & p.forma(f([(26, -128), (54, -128), (48, -60), (62, -34), (44, -30), (24, -44)])), (s * 50, -124), (s * 30, -34), paso=1.1, luz=9, semilla=5 + s)
        p.fibras(d & p.forma(f([(9, -110), (17, -96), (24, -50), (40, -10), (52, 18), (44, 24), (30, 4), (14, -40), (8, -80)])), (s * 10, -108), (s * 48, 20), paso=1, curvo=-3 * s, luz=6, semilla=8, ident=4)
    for i in range(5):   # lumbares con discos
        y = -112 + 19.6 * i
        p.pon(p.forma([(-13, y + 7.4), (13, y + 7.4), (13, y + 12), (-13, y + 12)]), tj.DISCO, np.clip(.95 - np.abs(Y - y - 8.6) / 5 + .12 * np.sin(X * 1.6), 0, 1), .5, ident=7)
        for s in (-1, 1):
            p.esponja(p.forma([(s * 10, y - 2), (s * 24, y - 5), (s * 25, y - 1), (s * 11, y + 4)]), 1.8, i, .8)
        p.esponja(p.forma([(-13, y - 7), (0, y - 5.6), (13, y - 7), (11.4, y), (13, y + 7), (0, y + 6), (-13, y + 7), (-11.4, y)]), 1.9, 10 + i, 1)
    for s in (-1, 1):   # ilion, isquion y pubis
        f = lambda q: [(s * x, y) for x, y in q]
        p.esponja(p.forma(f([(15, -14), (26, -38), (46, -46), (63, -36), (66, -18), (58, -4), (59, 12), (52, 26), (40, 30), (28, 28), (10, 40), (2, 40), (2, 31), (18, 21), (28, 10), (22, 2)])), 2.5, 30 + s, 1.6)
        p.esponja(p.forma(f([(8, 36), (13, 40), (24, 52), (36, 56), (46, 44), (44, 28), (39, 30), (38, 44), (30, 47), (20, 40), (14, 34)])), 2.2, 34 + s, 1.3)
        p.pon(p.elipse_(s * ACETABULO[0], ACETABULO[1], 15.4, 15.4), tj.DISCO, np.clip(.5 + (Y - 2) / 40, 0, 1), .8)
        p.pon(p.elipse_(s * ACETABULO[0], ACETABULO[1], 12.8, 12.8), R("0a1626"), 0, 0)
    p.pon(p.elipse_(0, 36, 3, 6.4), tj.DISCO, .8, .6)
    p.esponja(p.forma([(-21, -16), (0, -20), (21, -16), (17, 2), (8, 16), (0, 23), (-8, 16), (-17, 2)]), 2.3, 40, 1.4)
    for s in (-1, 1):   # vasos ilíacos y nervio femoral
        f = lambda q: [(s * x, y) for x, y in q]
        p.conducto(f([(3, -30), (12, -16), (26, 0), (31, 22), (32, 60)]), [2.4, 2.1, 1.8, 1.7, 1.6], tj.ARTERIA)
        p.conducto(f([(7, -34), (15, -20), (22, 0), (26, 22), (27, 60)]), [2.4, 2.1, 1.8, 1.7, 1.6], tj.VENA)
        p.conducto(f([(15, -60), (30, -30), (38, 0), (38, 26), (38, 60)]), [1.2, 1.2, 1.1, 1, 1], tj.NERVIO)
    for i in range(4):
        for s in (-1, 1):
            p.pon(p.elipse_(s * (8 - 1.3 * i), -8 + 6.6 * i, 1.7, 1.2), R("4a2412"), 0, .2)
    return p


@lru_cache(1)
def muslo_frente():
    """Muslo derecho de la imagen, de frente; (0, 0) = cabeza del fémur; hacia afuera = +x. id 9 cuádriceps."""
    p = Placa(-46, -24, 50, 196, 5, 15)
    X, Y = p.X, p.Y
    f = np.interp(Y, [-20, 10, 40, 80, 130, 170, 196], [30, 35.6, 37, 34, 26, 21, 21]); g = np.interp(Y, [-20, 10, 40, 80, 130, 170, 196], [-6, -30, -36, -33, -26, -21, -21])
    m = (X < f) & (X > g) & (Y > -18)
    p.pon(m, tj.PIEL_C, .7, .8)
    e = np.minimum(f - X, X - g)
    p.pon(m & (e < 3.2), tj.PIEL_C, np.clip(1 - np.abs(e - 1.3) / 2.5, .15, 1), 0)
    p.grasa(m & (e >= 3.2) & (e < 8), 2.6)
    d = m & (e >= 7.4)
    p.pon(d, tj.MUSCULO2, .10 + .2 * p.ruido(3), .3)
    p.fibras(d & p.forma([(14, 8), (28, 20), (30, 60), (22, 120), (12, 160), (6, 150), (10, 90), (8, 40)]), (18, 6), (12, 162), paso=1.1, curvo=4, luz=8, ident=9)
    p.esponja(p.poli(tj.curva([(4, -6), (13, -1), (20, -9), (26, -4), (24, 10), (15, 26), (9, 60), (7, 110), (10, 150), (16, 168), (13, 182), (-12, 182), (-15, 168), (-6, 150), (-4, 110), (0, 60), (3, 28), (-1, 12), (-5, 7)])), 2.5, 50, 1.8)
    p.esponja(p.elipse_(0, 0, 11.6, 11.6), 2.3, 51, 1.3)
    p.pon(p.forma([(-16, 183), (15, 183), (14, 187), (-15, 187)]), tj.DISCO, .8, .6)
    p.esponja(p.forma([(-16, 188), (15, 188), (12, 204), (-12, 204)]), 2.4, 52, 1.6)
    p.rgb = p.rgb * np.clip((195 - Y) / 26, 0, 1)[..., None]     # la pierna se pierde en la sombra
    return p


def rigida(l, placa, x, y, ang=0.0, esc=1.0, espejo=False, f=1.0):
    """Pega una lámina girada `ang` grados alrededor de su (0, 0), con espejo opcional. Devuelve la máscara."""
    c, s = math.cos(math.radians(ang)), math.sin(math.radians(ang))
    dx, dy = (l.X - x) / esc, (l.Y - y) / esc
    if espejo:
        dx = -dx
    return muestra(l, placa, c * dx + s * dy, -s * dx + c * dy, f)


# ---------- Bichos y vehículos ----------
@lru_cache(4)
def pollito(alas=0, susto=False):
    """Pollito de perfil mirando a la derecha; (0, 0) = centro, pies en y = 12."""
    p = Placa(-16, -20, 20, 15, 6, 71)
    am = R("a8620c e0981a ffc62e ffe36a fff6b4")
    for x in (-3, 4):
        p.conducto([(x, 8), (x, 11.6), (x + 3.4, 11.8)], .8, R("b8520c f08a28 ffb45a"))
    q = p.forma([(-13, -3), (-9, 0), (-4, -3), (0, -12), (8, -13), (13, -7), (12, 0), (13, 5), (7, 10), (-3, 10), (-10, 6)])
    p.pon(q, am, np.clip(p.luz(q, 10) * 1.05 + .12 * (p.ruido(1) - .5), 0, 1), 1)
    for a, b in (((3, -12), (1, -18)), ((5, -12.6), (6, -18.6))):
        p.conducto([a, b], [1.1, .5], am)
    w = p.forma([(-6, -1), (3, -1), (2, 5), (-5, 6), (-9, 3)]) if not alas else p.forma([(-6, 0), (2, 1), (-1, -7), (-8, -13), (-11, -10)])
    p.pon(w, am, np.clip(p.luz(w, 5) - .1, 0, 1), .8)
    p.pon(p.poli([(12, -7), (19, -5), (12, -2)]), R("b8420c f07a20 ffae52"), np.clip(.6 - p.Y / 9 - .5, 0, 1) + .2, .8)
    r = 3.4 if susto else 2.4
    p.pon(p.elipse_(7.4, -6.4, r, r * 1.15), R("ffffff") if susto else R("1c0c14"), 0, .5)
    p.pon(p.elipse_(8 if susto else 6.8, -6.4 if susto else -7.4, 1.2 if susto else .9, 1.2 if susto else .9), R("1c0c14") if susto else R("ffffff"), 0, 0)
    p.pon(p.elipse_(4, -2, 2.2, 1.4), R("ff9b6a"), 0, 0)
    return p


AUTOS = ("8c1420 d2283a ff5c58 ffa694", "8a5a08 dc9c14 ffcc3a fff09a", "0f5a40 1c946a 48d09a b4f6d4", "123a86 2a68d0 62a4ff c0e0ff", "5a2486 9446cc c886f4 f0d0ff")


@lru_cache(12)
def auto(tipo, col):
    """Vehículo de juguete mirando a la derecha, ruedas apoyadas en y = 0. tipo: 0 auto, 1 colectivo, 2 camión."""
    p = Placa(-32, -34, 32, 3, 6, 72)
    c, vid = R(AUTOS[col]), R("24507a 5aa6d6 b8ecff f2ffff")
    if tipo == 0:
        q = p.forma([(-15, -3), (-16, -9), (-10, -11), (-6, -18), (5, -18), (10, -11), (16, -9), (16, -3)])
        ven, ru = [[(-7.6, -11), (-5, -16), (-.6, -16), (-.6, -11)], [(1, -11), (1, -16), (4.4, -16), (7.6, -11)]], (-9, 9)
    elif tipo == 1:
        q = p.poli([(-26, -3), (-26, -25), (-24, -28), (23, -28), (26, -24), (27, -12), (27, -3)])
        ven, ru = [[(x, -15), (x, -24), (x + 7.6, -24), (x + 7.6, -15)] for x in (-23, -13.5, -4, 5.5, 15)], (-16, 16)
    else:
        q = p.poli([(10, -3), (10, -21), (20, -21), (25, -12), (28, -10), (28, -3)])
        caja = p.poli([(-28, -5), (-28, -29), (8, -29), (8, -5)])
        p.pon(caja, R("7c88a4 b4c0d6 e6eef8 ffffff"), np.clip(1 - (p.Y + 29) / 34, 0, 1), 1)
        for x in range(-23, 6, 6):
            p.pon(caja & (np.abs(p.X - x) < .5), R("7c88a4"), 0, 0)
        p.pon((p.Y > -5.4) & (p.Y < -3) & (p.X > -28) & (p.X < 12), NEGRO_R, 0, 0)
        ven, ru = [[(12.4, -12), (12.4, -18.6), (18.8, -18.6), (22.4, -12)]], (-20, -8, 19)
    p.pon(q, c, np.clip(p.luz(q, 9) * 1.05, 0, 1), 1)
    for v in ven:
        m = p.poli(v)
        p.pon(m, vid, np.clip(.4 - (p.Y + 12) / 14 + .4 * ((p.X - p.Y) % 9 < 2), 0, 1), .7)
    for x in ru:
        p.pon(p.elipse_(x, -3.2, 4.6, 4.6), R("14141e 34364a 5a5e78"), np.clip(.5 - p.Y / 9 - .4, 0, 1), .7)
        p.pon(p.elipse_(x, -3.2, 2, 2), R("aab4c8 f0f4ff"), .6, .3)
    xf = {0: 15, 1: 25.6, 2: 26.4}[tipo]
    p.pon(p.elipse_(xf, -8, 1.6, 2), R("fff4a0"), 0, .4)
    return p


NEGRO_R = R("14141e")


def eje_ang(x, y, rumbo, paso=254 / 699):
    """Eje para tj.dobla desde el hombro (x, y) con rumbo(s) en grados (0 = derecha, 90 = arriba)."""
    ss = np.linspace(0, 254, 700)
    h = np.radians(tj.gaussian_filter(np.pad(np.asarray(rumbo(ss), float), 30, mode="edge"), 9)[30:-30])
    g = np.stack([np.cos(h), -np.sin(h)], 1)
    c = np.array([x, y]) + np.vstack([[0, 0], np.cumsum(g[:-1] * paso, 0)])
    return ss, c, np.stack([g[:, 1], -g[:, 0]], 1), g


def rumbo_en(ej, s):
    """Ángulo en grados (para rigida o pega) de la línea del cuerpo en s."""
    g = ej[3][int(np.clip(np.searchsorted(ej[0], s), 0, len(ej[0]) - 1))]
    return math.degrees(math.atan2(g[1], g[0]))


class escalado:
    """with escalado(l, x, y, ox, oy, k): dibuja a escala k, con el punto (ox, oy) de la escena puesto en (x, y)."""
    def __init__(self, l, x, y, ox, oy, k):
        self.l, self.d = l, (x, y, ox, oy, k)

    def __enter__(self):
        l, (x, y, ox, oy, k) = self.l, self.d
        self.x = l.X, l.Y, l.cx, l.cy, l.s
        l.X, l.Y, l.cx, l.cy, l.s = (l.X - x) / k + ox, (l.Y - y) / k + oy, (l.cx - x) / k + ox, (l.cy - y) / k + oy, l.s * k

    def __exit__(self, *a):
        self.l.X, self.l.Y, self.l.cx, self.l.cy, self.l.s = self.x


@lru_cache(1)
def hueso_frente():
    """Solo el fémur, para que la bola quede delante de la pelvis."""
    p = Placa(-46, -24, 50, 196, 5, 15)
    b = p.poli(tj.curva([(4, -6), (13, -1), (20, -9), (26, -4), (24, 10), (15, 26), (9, 60), (7, 110), (10, 150), (16, 168), (13, 182), (-12, 182), (-15, 168), (-6, 150), (-4, 110), (0, 60), (3, 28), (-1, 12), (-5, 7)]))
    p.esponja(b, 2.5, 50, 1.8)
    q = p.elipse_(0, 0, 11.8, 11.8)
    p.pon(q, tj.DISCO, np.clip(p.luz(q, 3) + .2, 0, 1), .9)      # cartílago
    p.esponja(p.elipse_(0, 0, 9.8, 9.8), 2.2, 51, .9)
    p.rgb = p.rgb * np.clip((195 - p.Y) / 26, 0, 1)[..., None]
    return p


def pierna_frente(l, placa, x, y, ang, k, espejo, f=1.0):
    c, s = math.cos(math.radians(ang)), math.sin(math.radians(ang))
    dx, dy = l.X - x, l.Y - y
    if espejo:
        dx = -dx
    X, Y = c * dx - s * dy, s * dx + c * dy
    return muestra(l, placa, X, np.where(Y > 14, 14 + (Y - 14) / k, Y), f)


def rodilla(C_, T, lado=-1, l1=77.0, l2=75.0):
    """Dónde queda la rodilla entre la cadera y el tobillo, sin que la pierna cambie de largo."""
    d = max(math.dist(C_, T), 1e-6)
    u = (T[0] - C_[0]) / d, (T[1] - C_[1]) / d
    a = (l1 * l1 - l2 * l2 + d * d) / (2 * d)
    h = math.sqrt(max(l1 * l1 - a * a, 0)) * lado
    return C_[0] + u[0] * a - u[1] * h, C_[1] + u[1] * a + u[0] * h


def barra_pies(l, mat, x=286, y=404, oscuro=False):
    """Barra de pies alta, vista de costado."""
    c, n = (R(q)[2] for q in MAT[mat])
    if oscuro:
        c, n = (60, 86, 108), (34, 60, 78)
    c, n = tuple(int(q) for q in c), tuple(int(q) for q in n)
    l.color(l.linea([(x, y), (x + 14, y + 40), (318, 486)], 4.2), NEG); l.color(l.linea([(x, y), (x + 14, y + 40), (318, 486)], 2.8), c)
    l.color(l.elipse(x, y, 7, 7), NEG); l.color(l.elipse(x, y, 5.6, 5.6), n); l.color(l.elipse(x - 1.4, y - 1.6, 2, 2), c)


# ---------- Terminación: luces, reflejos y viñeta ----------
def pulido(f, bloom=.55, vin=.34):
    """Envuelve una toma: los brillos irradian luz y los bordes quedan más oscuros."""
    g = np.clip(1 - vin * np.clip(np.hypot((PX - W / 2) / W, (PY - H / 2) / H) * 1.5 - .35, 0, 1) ** 1.3, 0, 1)[..., None]

    def toma(t, cam):
        l = f(t, cam)
        a = l.a.astype(np.float32)
        q = np.clip(a - 176, 0, 79)[::2, ::2]
        b = np.repeat(np.repeat(tj.gaussian_filter(q, (3.5, 3.5, 0)), 2, 0), 2, 1)
        l.a = np.clip((a + b * bloom) * g, 0, 255).astype(np.uint8)
        return l
    return toma


def reflejo(l, y=553, k=.26):
    """El piso encerado refleja lo que tiene encima (y = altura donde apoyan las patas)."""
    y0 = int((y - l.cy) * l.s + H / 2)
    n = min(H - y0, y0)
    if n > 0 and y0 < H:
        r = l.a[y0 - n:y0][::-1].astype(np.float32)
        w = (k * np.clip(1 - np.arange(n) / (150 * l.s), 0, 1))[:, None, None]
        l.a[y0:y0 + n] = (l.a[y0:y0 + n] * (1 - w) + r * w).astype(np.uint8)


def sombra(l, x, y, rx, ry=4, k=.5):
    m = l.elipse(x, y, rx, ry)
    l.a[m] = (l.a[m] * (1 - k)).astype(np.uint8)


def aura(l, m, c, k=.5, r=8):
    """Resplandor alrededor de una silueta."""
    w = tj.gaussian_filter(m.astype(np.float32), r) * ~m
    l.a = np.clip(l.a + w[..., None] * np.array(c) * k, 0, 255).astype(np.uint8)


# ---------- Cabeza y cuello por dentro ----------
@lru_cache(1)
def cerebro():
    """Cerebro de perfil mirando a la derecha, en las coordenadas de la cabeza de Pipo."""
    p = Placa(-36, -42, 30, 26, 6, 81)
    X, Y = p.X, p.Y
    cr = p.forma([(-30, -10), (-27, -25), (-12, -35), (6, -34), (19, -25), (21, -12), (12, -5), (-2, -3), (-10, 5), (-24, 4)])
    p.pon(cr, tj.HUESO_C, np.clip(p.luz(cr, 5), .2, 1), 1)
    p.pon(tj._mengua(cr, 9), R("2a1420"), 0, .4)
    ta_ = p.forma([(-14, -6), (-6, -6), (-6, 6), (-9, 20), (-14, 20), (-15, 6)])
    p.pon(ta_, R("a8783a dcb468 ffe6a8"), p.luz(ta_, 4), .7)
    cb = p.forma([(-26, -6), (-14, -7), (-12, 1), (-20, 5), (-26, 1)])
    p.pon(cb, R("7a3048 b8586c e88c94 ffc4c0"), np.clip(.55 + .4 * np.sin((Y + .3 * X) * 3.2), 0, 1), .8)
    c = p.forma([(-27, -10), (-25, -23), (-12, -32), (5, -31), (16, -23), (18, -13), (8, -8), (-4, -7), (-14, -6)])
    n1, n2 = p.ruido(5, 3), p.ruido(4, 7)
    g = np.sin(X * .95 + 9 * n1) + np.sin(Y * 1.05 + 9 * n2)
    v = np.clip(.62 + .35 * p.luz(c, 13) - .25 * (np.abs(g) < .24) * 2, 0, 1)
    p.pon(c, R("5c2440 96405c d06c80 f49ca0 ffd0c8"), v, .9)
    p.pon(c & (np.abs(g) < .17), R("6e2a48"), 0, 0)
    p.pon(p.tubo([(-16, -12), (-4, -16), (10, -14)], .7) & c, R("5c2440"), 0, 0)
    return p


@lru_cache(3)
def _cuello(dentro):
    """Cuello de perfil: x crece hacia el cráneo (34), y > 0 = adelante."""
    p = Placa(-2, -13, 40, 13, 6, 82)
    q = p.forma([(-2, -10), (16, -8.6), (40, -10), (40, 9), (18, 7.6), (-2, 10)])
    if not dentro:
        p.pon(q, tj.PIEL_P, np.clip(.75 - p.Y / 26, 0, 1), .9)
        for y in (-3, 3):
            p.pon(p.tubo([(4, y), (20, y * .7), (36, y)], .4), tj.PIEL_P, .3, 0)
        return p
    n = tj._mengua(q, 9)
    if dentro == "hueso":            # solo la columna: se dibuja encima de la cabeza en penumbra
        n = n & False
    else:
        p.pon(q, tj.PIEL_C, .75, .8)
    p.pon(n, tj.MUSCULO2, .25, .3)
    p.fibras(n & (p.Y < -5), (0, -7), (38, -7), paso=.6, luz=2)
    p.fibras(n & (p.Y > 5), (0, 7), (38, 6.6), paso=.6, luz=2)
    if dentro != "hueso":
        p.conducto([(-2, 4), (20, 3.4), (40, 4)], 1.7, R("2f6a7a 6cb4c0 c8f0f0"))
    p.conducto([(-2, -4.4), (20, -4), (40, -4.2)], 1.1, tj.NERVIO)
    for i in range(8):
        x = 1 + 5 * i
        p.pon(p.elipse_(x + 2.5, -.6, .8, 2.4), tj.DISCO, .8, .3)
        p.esponja(p.forma([(x - 1.8, -2.8), (x + 1.8, -2.8), (x + 1.8, 1.8), (x - 1.8, 1.8)]), .9, i, .5)
    return p


def en_cabeza(cab, x, y, esc=.88):
    """Punto del mundo de una coordenada de la cabeza; cab = (x, y, ángulo)."""
    c, s = math.cos(math.radians(cab[2])), math.sin(math.radians(cab[2]))
    return cab[0] + esc * (x * c - y * s), cab[1] + esc * (x * s + y * c)


def _eje_cuello(ej, cab):
    """Del final de la columna del tronco a la base del cráneo; la médula del cuello empalma con la del tronco."""
    a, b = tj.lugar(ej, 5, -7.6), en_cabeza(cab, -8, 17)
    L = max(math.dist(a, b), 1)
    return a, b, L, (b[0] - a[0]) / L, (b[1] - a[1]) / L


def cuello(l, ej, cab, dentro=False, f=1.0):
    """Une la cabeza con el tronco."""
    a, b, L, ux, uy = _eje_cuello(ej, cab)
    dx, dy = l.X - b[0], l.Y - b[1]
    q, w = dx * ux + dy * uy, -dx * uy + dy * ux
    muestra(l, _cuello(dentro), np.where(q > -L, 36 + q, -99), w, f)


def cabeza_rx(l, ej, cab, animo, luz=.5):
    """Cabeza en penumbra con el cerebro a la vista y el cuello por dentro."""
    cuello(l, ej, cab, True)
    m = tj.pega(l, "cara", (animo, 0), cab[0], cab[1], cab[2], .88, tono=lambda c: c * [.42, .46, .60] + [10, 18, 36])
    cuello(l, ej, cab, "hueso", .85)
    z = rigida(l, cerebro(), cab[0], cab[1], cab[2], .88, f=.72 + .4 * luz)
    if luz > .6:
        brillo(l, z, (luz - .6) * 1.2, (60, 60, 20), .1)
    return m | z


def _medula_cuello(ej, cab):
    a, b, L, ux, uy = _eje_cuello(ej, cab)
    return [(p[0] + 4.3 * uy, p[1] - 4.3 * ux) for p in (b, a)]


def ruta(ej, cab, tray):
    """Camino de la señal, siempre por dentro: cerebro, médula y después los puntos (s, v) del cuerpo."""
    q = [en_cabeza(cab, *z) for z in ((2, -20), (-6, -12), (-10, 0), (-10, 12))] + _medula_cuello(ej, cab) + [tj.lugar(ej, s, v) for s, v in tray]
    d = np.concatenate([[0], np.cumsum([math.dist(a, b) for a, b in zip(q, q[1:])])])
    u = np.linspace(0, d[-1], 90)
    return [(float(np.interp(z, d, [p[0] for p in q])), float(np.interp(z, d, [p[1] for p in q]))) for z in u]


def senal(l, q, k, c=TEAL, r=1.0, cola=.2):
    """Impulso que recorre el camino q (k de 0 a 1)."""
    if not 0 < k <= 1:
        return
    j = int(k * (len(q) - 1))
    i = max(0, j - int(cola * len(q)))
    if j > i:
        l.color(l.linea(q[i:j + 1], [r * (.5 + 1.1 * (n / (j - i))) for n in range(j - i + 1)]), c)
        l.color(l.linea(q[(i + j) // 2:j + 1], r * .6), (255, 255, 240))
    chispa(l, *q[j], r * 5, c)
