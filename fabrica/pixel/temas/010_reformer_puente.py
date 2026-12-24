"""Puente (bridge) en reformer de aluminio: glúteo que sube la cadera o lumbares que pagan la cuenta. Estilo "lámina" en alta."""
import math
from functools import lru_cache

import numpy as np

import tejidos as tj
from tejidos import NEGRO, Placa, R
from motor import *

LIENZO = (360, 640, 3)
TITULO = "¿Te duele la espalda en el puente? Mirá por dentro 🍑"
DESCRIPCION = ("En el puente tiene que subir la cadera, no arquearse la cintura. El glúteo mayor extiende la cadera; si no alcanza, compensan las lumbares.\n"
               "Esquema simplificado: también trabajan isquios, abdomen y espalda. Si duele, frená y consultá a un profesional.")
HASHTAGS = "#PorDentro #Pilates #Reformer #Biomecánica #Shorts"
FUENTES = ["https://pmc.ncbi.nlm.nih.gov/articles/PMC4905915/", "https://pmc.ncbi.nlm.nih.gov/articles/PMC4793023", "https://www.ncbi.nlm.nih.gov/books/NBK538193/",
           "https://georgewatts.org/lesson-planner/yoga_pilates_poses/bridge-on-reformer"]
IDEA = "Puente (bridge) en reformer de aluminio"
BPM = 80  # una ola lenta: sube y baja con la respiración
P = 60 / BPM
DUR = 44 * P
DROP = (28 * P, 34 * P)
CORTES = (-2, -1, DUR + 1, DUR + 2)   # las transiciones son propias
PULSO, CAJA, AMBIENTE = "gota", "soplido", None
SUBIDA = (18 * P, 27 * P)
SACUDIDA = .5
_e = [(0, "Pipo tiembla arriba, mal arqueado", "golpe"), (1, "punzada", "zap"), (2, "punzada más fuerte", "zap"), (3, "acercamiento a la cintura", "barrido"), (4, "destello rojo", "zap"),
      (5, "corte: se ve por dentro", "corte"), (6, "sale la etiqueta: lumbares", "tecla"), (7, "las vértebras se aprietan", "tope"), (8, "aprietan más", "tope"), (9, "chispa roja", "zap"),
      (10, "la cámara baja al glúteo", "soplido"), (11, "etiqueta del glúteo", "tecla"), (12, "chispa que se apaga", "gota"), (13, "se apaga otra", "gota"),
      (14, "cara de dolor", "golpe"), (15, "rebobinado", "cadena"), (16, "vuelve a la camilla", "tope"), (17, "exhala", "suspiro"),
      (18, "sale la orden por la médula", "laser"), (19, "llega al glúteo", "laser"), (20, "entramos a las fibras", "corte"), (21, "primera chispa", "laser"), (22, "tira", "estirar"),
      (23, "otra chispa", "laser"), (24, "tira más", "estirar"), (25, "chispas seguidas", "laser"), (25.5, "chispa", "laser"), (26, "tira al máximo", "estirar"), (26.5, "chispa", "laser"),
      (28, "el glúteo se enciende y sube la cadera", "drop"), (29, "sube", "estirar"), (30, "sube", "estirar"), (31, "sube", "estirar"), (32, "llega arriba", "campana"), (33, "sostiene", "latido"),
      (34, "por fuera: hombro", "tecla"), (35, "cadera", "tecla"), (36, "rodilla: línea recta", "campana"), (37, "tilde verde", "magia"), (38, "cara de alivio", "pop"), (39, "sopla", "suspiro"),
      (40, "baja de a poco", "soplido"), (41, "apoya", "tope"), (42, "se agranda y arquea otra vez", "resorte"), (43, "ay", "golpe")]
EVENTOS = [(b * P, q, s) for b, q, s in _e]
CARTELES = [
    (.15 * P, 2.9 * P, ["¿PUENTE?", "¡MI ESPALDA!"]),
    (6 * P, 9.9 * P, ["LUMBARES", "SE APRIETAN"]),
    (11 * P, 13.9 * P, ["EL GLÚTEO", "AFLOJA"]),
    (21 * P, 26.9 * P, ["CADA CHISPA", "TIRA MÁS"]),
    (29 * P, 33.9 * P, ["GLÚTEO TIRA,", "CADERA SUBE"]),
    (36 * P, 38 * P, ["LÍNEA RECTA"]),
]
#        beat, x, y, zoom (los cortes secos son dos claves casi en el mismo instante)
_c = [(0, 178, 332, 1), (3, 178, 332, 1), (3.6, 168, 392, 2.5), (5, 166, 392, 2.7), (5.01, 172, 384, 2.5), (9.7, 166, 388, 3.1), (10.7, 204, 420, 2.9), (14, 208, 420, 3.1),
      (14.01, 180, 320, 1), (15, 180, 320, 1), (15.01, 178, 332, 1), (17.4, 178, 345, 1.04), (18, 150, 408, 2.6), (19.2, 206, 418, 3.2), (20, 208, 420, 5), (20.01, 180, 320, 1), (28, 180, 320, 1),
      (28.01, 206, 424, 2.9), (32, 204, 404, 2.7), (34, 204, 402, 2.6), (34.01, 178, 332, 1), (38, 178, 344, 1.03), (38.01, 180, 320, 1), (40, 180, 320, 1), (40.01, 178, 332, 1), (44, 178, 332, 1)]
CAMARA = [(b * P, x, y, z) for b, x, y, z in _c]
TEAL, ROJO, VERDE_L = (110, 240, 216), (255, 74, 66), (134, 245, 150)


def MUSICA(k):
    p = k.p
    acordes = [(0, 3, 7), (-4, 0, 3), (3, 7, 10), (-2, 2, 5)]
    for g in range(44):
        t = g * p
        if g == 27:
            continue
        c = acordes[g // 4 % 4]
        dentro = 5 <= g < 14 or 18 <= g < 28
        drop = 28 <= g < 34
        if g % 4 == 0:
            for n in c:
                k.nota(t, n + 12, (3 if g == 24 else 4) * p, .17 if dentro else .13, "colchon")
        if g % 2 == 0:
            k.nota(t, c[0], 1.6 * p, .5 if drop else .36, "bajo")
        k.pon(t, "latido", 1.0 if drop else .6 if dentro else .35)
        if dentro:
            k.pon(t + p / 3, "latido", .3)
        arp = c + (c[0] + 12,)
        for j in range(4 if drop or 23 <= g < 27 else 2):
            q = j * p / (4 if drop or 23 <= g < 27 else 2)
            k.nota(t + q, arp[(g + j) % 4] + 12, .35, .2 if drop else .13)
        if not dentro and g % 2 or drop:
            k.pon(t + p / 2, "tic", .4)
        if drop and g % 2:
            k.pon(t, "caja", .5)


# ---------- Escenografía ----------
def _estudio():
    p = Placa(-60, -60, 420, 700, 3, 3)
    X, Y = p.X, p.Y
    todo = np.ones(X.shape, bool)
    p.pon(todo, R("16323f 1d4552 265a66 327480 43909a"), np.clip(.62 - np.hypot(X - 150, (Y - 230) * .8) / 520 + .05 * (p.ruido(12) - .5), 0, 1), 0)
    for y in range(-40, 510, 46):  # placas de la pared
        p.pon((np.abs(Y - y) < .8), R("173845"), 0, 0)
    for i, y in enumerate(range(-40, 510, 46)):
        for x in range(-60 + 30 * (i % 2), 420, 120):
            p.pon((np.abs(X - x) < .8) & (Y > y) & (Y < y + 46), R("173845"), 0, 0)
    # ventanal con ciudad al atardecer
    v = (X > 28) & (X < 206) & (Y > 96) & (Y < 322)
    p.pon((X > 20) & (X < 214) & (Y > 88) & (Y < 332), R("0f2029 dfe8ea ffffff"), np.clip(.95 - (Y - 88) / 900, 0, 1), 1.2)
    p.pon(v, R("2d4f9c 5a78c4 b98bc0 f59a86 ffc27a ffe3a0"), np.clip((Y - 92) / 210 + .04 * np.sin(X / 9), 0, 1), .8)
    p.pon(v & p.elipse_(150, 236, 25, 25), R("ffdf8a fff6d0"), .9, 0)
    rg = np.random.default_rng(12)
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
    p.pon(s, R("4b2716 6e3b20 91522b b56f3b d18f52"), np.clip(.5 + .16 * np.sin(lis * 5.1) + .5 * (p.ruido(1.2) - .5) + .12 * np.sin(k * 2 + 5 * p.ruido(9)) - (Y - 508) / 700, 0, 1), 0)
    p.pon(s & (np.abs(k % 26) < .8), R("3a1c10"), 0, 0)
    p.pon((Y > 497) & (Y < 509), R("0f2029 e8eef0"), np.clip(1.3 - (Y - 497) / 12, 0, 1), .8)
    so = p.elipse_(185, 556, 178, 13) & s
    p.rgb[so] *= .55
    return p


def tj_polar(a, g, r):
    return a[0] + r * math.cos(math.radians(g)), a[1] + r * math.sin(math.radians(g))


def _maquina():
    """Reformer moderno de aluminio, con el carro quieto (resortes pesados)."""
    p = Placa(-20, 380, 380, 570, 3, 4)
    X, Y = p.X, p.Y
    alu = R("48566a 7a8a9e aebccb dfe8f0 ffffff")
    neg = R("14161f 242838 3a4056 5b6480")
    caja = lambda x0, y0, x1, y1: (X >= x0) & (X < x1) & (Y >= y0) & (Y < y1)
    for x in (18, 326):   # patas
        p.pon(p.poli([(x, 500), (x + 16, 500), (x + 19, 548), (x - 3, 548)]), alu, np.clip(1 - (X - x + 3) / 22, 0, 1), .9)
        p.pon(caja(x - 7, 546, x + 23, 554), neg, .7, .9)
    # riel
    p.pon(caja(2, 482, 354, 502), alu, np.interp(Y, [482, 485, 489, 495, 502], [1, .9, .55, .75, .2]), .9)
    p.pon(caja(6, 489.5, 350, 493), neg, .3, .3)
    for x in range(20, 350, 30):
        p.pon(p.elipse_(x, 497.6, 1.5, 1.5), neg, .4, 0)
    for x in (2, 346):
        p.pon(caja(x, 480, x + 9, 504), neg, .75, .9)
    # resortes de colores
    for j, c in enumerate((R("7c1018 d8322c ff8a70"), R("10386e 2a74c8 86c4ff"), R("7c5a08 e0a820 ffe487"), R("7c1018 d8322c ff8a70"))):
        y = 466 + 3.6 * j
        q = caja(214, y - 1.7, 336, y + 1.7)
        p.pon(q, c, .5 + .5 * np.sin((X + Y * .5) * 2.4 + j), .4)
    p.pon(caja(334, 460, 342, 484), alu, .5, .9)
    # carro
    for x in (52, 190):
        q = p.elipse_(x, 479, 6, 6)
        p.pon(q, neg, p.luz(q, 6), .8); p.pon(p.elipse_(x, 479, 2, 2), alu, .9, .3)
    p.pon(caja(22, 462, 220, 474), alu, np.interp(Y, [462, 465, 474], [1, .7, .25]), .9)
    q = p.forma([(16, 450), (30, 446.4), (120, 446), (210, 446.4), (224, 450), (223, 461), (120, 463.4), (18, 461)])
    p.pon(q, neg, np.clip(np.interp(Y, [445, 449, 453, 463], [1, .75, .45, .1]) + .08 * (p.ruido(1) - .5), 0, 1), .9)
    p.pon(q & (np.abs(Y - 455.4) < .5) & (X % 5 < 3), R("9aa6c4"), 0, 0)
    # apoyacabeza y hombrera
    q = p.forma([(20, 446), (30, 441), (62, 441), (74, 446), (72, 450), (22, 450)])
    p.pon(q, neg, np.clip(p.luz(q, 5) + .1, 0, 1), .8)
    q = p.forma([(72, 448), (71, 424), (76, 418), (82, 421), (83, 448)])
    p.pon(q, neg, np.clip(p.luz(q, 5) + .1, 0, 1), .9)
    # barra de pies
    p.pon(p.tubo([(338, 486), (328, 456), (317, 430)], 3.4), alu, np.clip(1 - (X - 312) / 32 + (Y - 430) / 90, 0, 1), .9)
    p.pon(p.elipse_(338, 486, 7, 7), alu, .55, .9); p.pon(p.elipse_(338, 486, 3, 3), neg, .4, .3)
    q = p.elipse_(316, 429, 8, 8)
    p.pon(q, neg, p.luz(q, 8), .9)
    return p


def pose(b):
    """Altura de la cadera (0-1), arco lumbar, activación del glúteo."""
    e = lambda a, d=.5: sua(b, a, d)
    if b < 15:
        return .62 + .05 * math.sin(b * 2 * math.pi), 11 + 2.2 * max(0, math.exp(-(b % 1) * 4)), .08
    if b < 16.2:
        k = e(15, 1)
        return .62 * (1 - k), 11 * (1 - k), .08
    if b < 28:
        return .012 * math.sin(b * math.pi), 1.5 * (1 - e(17, 1)), .15 + .55 * e(19, .4)
    if b < 40:
        h = sum(e(28 + i, .55) for i in range(4)) / 4
        return h + .012 * math.sin(b * math.pi) * (h > .9), -1.5 * h, .7 + .3 * max(math.exp(-(b % 1) * 2), .45)
    if b < 42:
        k = sum(e(40 + .5 * i, .4) for i in range(3)) / 3
        return 1 - k, -1.5 * (1 - k), .5 * (1 - k) + .08
    k = e(42, .6)
    return .62 * k + .05 * k * math.sin(b * 2 * math.pi), 11 * k + 2.2 * k * math.exp(-(b % 1) * 4), .08


def esqueleto(b):
    h, arco, act = pose(b)
    S = (92, 430 - 2 * h)
    C = (192 - 3 * h, 421 - 43 * h)
    F = (296, 406)
    dx, dy = F[0] - C[0], F[1] - C[1]
    d = math.hypot(dx, dy)
    q = (78 ** 2 - 76 ** 2 + d * d) / (2 * d)
    z = math.sqrt(max(78 ** 2 - q * q, 0))
    K = (C[0] + dx / d * q + dy / d * z, C[1] + dy / d * q - dx / d * z)
    return tj.eje(S, C, K, F, arco), act, h, arco


def _lamina(l, ej, cual, bulto=None):
    c, m, i, s, v = tj.dobla(l.X, l.Y, ej, cual, l.s, bulto)
    l.a[m] = np.clip(c[m], 0, 255).astype(np.uint8)
    return m, i, s, v


def brazo(l, h):
    S = np.array([98, 431 - 2 * h]); M = np.array([140, 440.]); T = np.array([186, 441.])
    k = np.linspace(0, 1, 40)[:, None]
    P_ = (1 - k) ** 2 * S + 2 * k * (1 - k) * M + k * k * T
    ss = np.linspace(0, 108, 300)
    c = np.stack([np.interp(ss, np.linspace(0, 108, 40), P_[:, i]) for i in (0, 1)], 1)
    g = np.gradient(c, axis=0); g /= np.hypot(g[:, 0], g[:, 1])[:, None]
    _lamina(l, (ss, c, np.stack([g[:, 1], -g[:, 0]], 1) , g), "brazo")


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


def exterior(t, cam):
    l = Lienzo(cam)
    b = t / P
    ej, act, h, arco = esqueleto(b)
    tj.pega(l, "fondo", _estudio)
    # luz viva: el sol late en el piso y flota polvo
    tj.pega(l, "fondo", _maquina)
    malo = b < 15 or b >= 42.3
    tj.pega(l, "pie", (False,), 296, 406, -14 + 2 * math.sin(b * 6) * malo)
    _lamina(l, ej, "piel")
    if malo:  # la cintura en rojo, latiendo con la punzada
        c, m, i, s, v = tj.dobla(l.X, l.Y, ej, "piel", l.s)
        k = math.exp(-(b % 1) * 2.2)
        z = m & (((s - 74) / 21) ** 2 + ((v + 13) / 13) ** 2 < .45 + .55 * k)
        l.a[z] = np.clip(l.a[z] * [.55, .45, .5] + [140, 18, 22], 0, 255).astype(np.uint8)
        px, py = tj.lugar(ej, 74, -14)
        for a in range(20, 170, 25):
            q0, q1 = 11 + 9 * (1 - k), 17 + 15 * (1 - k)
            u = math.cos(math.radians(a)), math.sin(math.radians(a))
            l.color(l.linea([(px + u[0] * q0, py + u[1] * q0), (px + u[0] * q1, py + u[1] * q1)], 1.1), (255, 226, 92) if a % 50 else (255, 96, 70))
    an = "dolor" if malo else "foco" if b < 32 else "alivio" if b < 38 else "feliz"
    cx, cy = 60 + (1.1 * math.sin(t * 40) if malo else 0), 420 - .6 * math.sin(b * math.pi)
    tj.pega(l, "cara", (an, int(b % 4 > 3.85 and not malo)), cx, cy, -84 + (4 * math.sin(b * 3) if malo else 0), .9)
    brazo(l, h)
    if malo:
        gotas(l, 66, 404, b)
    if 34 <= b < 40:  # hombro, cadera, rodilla
        pts = [tj.lugar(ej, s, 0) for s in (6, 100, 176)]
        n = 1 + int(b >= 35) + int(b >= 36)
        if n > 1:
            fin = pts[n - 1]
            k = sua(b, 33 + n, .35)
            q = pts[:n - 1] + [(mez(pts[n - 2][0], fin[0], k), mez(pts[n - 2][1], fin[1], k))]
            l.color(l.linea(q, 3), tuple(int(q) for q in NEGRO)); l.color(l.linea(q, 1.6), VERDE_L)
        for i, (x, y) in enumerate(pts[:n]):
            r = 6 + 5 * math.exp(-max(b - 34 - i, 0) * 4)
            l.color(l.elipse(x, y, r + 1.6), tuple(int(q) for q in NEGRO)); l.color(l.elipse(x, y, r), VERDE_L); l.color(l.elipse(x, y, r * .5), (255, 255, 255))
        if b >= 37:
            for x, y, s in [(70, 330, 0), (150, 306, 1), (236, 296, 2), (300, 330, 3)]:
                k = (b * 1.4 + s * .23) % 1
                l.color(l.linea([(x - 5 * (1 - k), y - 20 * k), (x + 5 * (1 - k), y - 20 * k)], .9) | l.linea([(x, y - 20 * k - 5 * (1 - k)), (x, y - 20 * k + 5 * (1 - k))], .9), VERDE_L)
    polvo(l, t, (255, 236, 190), 30, 5)
    return l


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


def interior(t, cam):
    l = Lienzo(cam)
    b = t / P
    ej, act, h, arco = esqueleto(b)
    l.a[:] = (5, 9, 18)
    g = np.hypot(PX - W / 2, PY - H * .55) / 420
    l.pinta(np.ones((H, W), bool), C("050912 07111d 0a1a29 0d2434"), np.clip(.8 - g, 0, 1), False)
    polvo(l, t, (22, 62, 78))
    tj.pega(l, "fondo", _maquina, tono=lambda c: (c @ [.3, .5, .2])[:, None] * [.16, .26, .36] + [6, 14, 26])
    tj.pega(l, "pie", (True,), 296, 406, -14)
    f = 1 + .20 * act * (b >= 16)

    def bulto(s, v):  # el glúteo engorda cuando tira; aflojado, cae
        z = np.exp(-((s - 107) / 13) ** 2)
        k = 1 + (f - 1 - (.10 if b < 15 else 0)) * z
        return np.where(v < 0, v / k, v)
    m, i, s, v = _lamina(l, ej, "dentro", bulto)
    a = l.a.astype(np.float32)
    glu = m & (i == 3)
    if b < 15:    # sin fuerza: apagado
        g = a[glu] @ [.35, .45, .2]
        a[glu] = g[:, None] * [.80, .62, .72] + [16, 10, 20]
    else:
        p_ = np.exp(-(b % 1) * 2.2) if b >= 28 else act * .5
        onda = np.clip(np.sin(s[glu] * .55 - t * 11) * 2 - 1, 0, 1)
        a[glu] = a[glu] * (1 + .30 * act * p_) + np.array([46, 20, 6]) * act * p_ + onda[:, None] * np.array([26, 74, 66]) * act * (b >= 19)
    if b < 15 or b > 42:   # lumbares apretadas
        k = .35 + .65 * math.exp(-(b % 1) * 2.4)
        z = m & (((s - 74) / 18) ** 2 + ((v + 8) / 9.5) ** 2 < 1)
        w = (1 - (((s - 74) / 18) ** 2 + ((v + 8) / 9.5) ** 2)[z]).clip(0, 1) ** .6
        a[z] = a[z] * (1 - .45 * k * w[:, None]) + np.array([214, 30, 26]) * .55 * k * w[:, None]
    l.a = np.clip(a, 0, 255).astype(np.uint8)
    if 5 <= b < 15:
        k = math.exp(-(b % 1) * 3)
        for j, (x, y) in enumerate(tj.LUMBARES[1:]):  # apófisis que chocan por detrás
            px, py = tj.lugar(ej, x - 3, y - 7.4)
            chispa(l, px, py, 1.6 + 3.4 * k * (.7 + .3 * (j % 2)), (255, 92, 60))
        if b >= 10:   # la orden llega débil y se apaga
            k = b % 1
            corre(l, ej, tj.NERVIO_GLUTEO[2:], k * .8, .1, (92, 124, 140), .5 * (1 - k) + .1)
    if 18 <= b < 20:
        corre(l, ej, tj.NERVIO_GLUTEO, min((b - 18) / 1.1, 1), .3)
        if b >= 19.1:
            for r in tj.RAMAS:
                corre(l, ej, r, min((b - 19.1) / .5, 1), .5, TEAL, .7)
    if 28 <= b < 34:
        k = b % 1
        corre(l, ej, tj.NERVIO_GLUTEO[2:], min(k * 3, 1), .3)
        for r in tj.RAMAS:
            corre(l, ej, r, min(max(k * 3 - .7, 0), 1), .5, TEAL, .8)
        # flecha: hacia dónde va la cadera
        x, y = tj.lugar(ej, 100, 27)
        y -= 6 + 5 * math.exp(-k * 3)
        fl = l.poli([(x - 4, y), (x - 4, y - 18), (x - 10, y - 18), (x, y - 31), (x + 10, y - 18), (x + 4, y - 18), (x + 4, y)])
        l.pinta(fl, C("2f9c6a 86f596 d6ffd8"), np.clip(1 - (l.Y - y + 31) / 34, 0, 1))
    return l


# ---------- Dentro del músculo ----------
_N = [[(-20, 118), (70, 132), (150, 168), (238, 190), (380, 176)],
      [(70, 132), (62, 190), (74, 250), (66, 300)], [(150, 168), (160, 230), (150, 290), (166, 352)], [(238, 190), (246, 240), (262, 280), (256, 318)],
      [(150, 210), (118, 236), (112, 270), (116, 392)], [(246, 236), (300, 262), (318, 300), (314, 372)], [(160, 250), (204, 270), (214, 310), (210, 420)]]


@lru_cache(1)
def _fibras_l():
    p = Placa(-60, -40, 420, 720, 2, 21)
    X, Y = p.X, p.Y
    p.pon(np.ones(X.shape, bool), R("240812 3a0f1c"), p.ruido(3), 0)
    n1, n2 = p.ruido(9, 1), p.ruido(1.2, 2)
    paso = 52
    for i in range(-1, 9):
        x0 = -60 + i * paso + 12
        cx = x0 + paso / 2 + 5 * np.sin(Y / 97 + i * 1.9)
        u = (X - cx) / (paso / 2 - 3.4)
        m = np.abs(u) < 1
        red = np.sqrt(np.clip(1 - u ** 2, 0, 1))
        y = Y + 5 * red + 2.5 * (n1 - .5) * 6
        ban = np.abs((y / 4.6 + i * .37) % 1 - .5) * 2          # estrías: sarcómeros en fila
        v = .02 + .5 * red - .16 * (u > .45) + .22 * (ban > .5) - .20 * (ban < .2) + .16 * (n2 - .5) + .08 * (np.abs((u * 6 + .6 * np.sin(Y / 21)) % 1 - .5) > .4)
        p.pon(m, tj.MUSCULO, np.clip(v, 0, 1), 1)
        rg = np.random.default_rng(i + 30)
        for y0 in np.arange(-30, 720, 74):  # núcleos pegados al borde
            y1, d = y0 + rg.uniform(-16, 16), 1 if rg.random() > .5 else -1
            c = x0 + paso / 2 + 5 * math.sin(y1 / 97 + i * 1.9) + d * 17.5
            q = p.elipse_(c, y1, 3.6, 8)
            p.pon(q, R("3c1f52 6b4390 a77cc9 dcbcf0"), np.clip(p.luz(q, 4) + .2 * (n2 - .5), 0, 1), .6)
    for i in (0, 3, 6):   # capilares con glóbulos rojos
        x = -60 + i * paso + 12
        c = [(x + 5 * math.sin(y / 97 + i * 1.9 - .9), y) for y in range(-60, 760, 40)]
        p.conducto(c, 4.6, R("5a0a16 8c1622 c02a30 ec6a5a"))
        for y in range(-50, 740, 13):
            xx = x + 5 * math.sin(y / 97 + i * 1.9 - .9)
            q = p.elipse_(xx, y, 3.2, 4.4)
            p.pon(q, R("7c0f18 d42a2c ff7a64"), np.where(p.elipse_(xx, y, 1.4, 2.2), .3, .75), .4)
    return p


@lru_cache(1)
def _nervio_l():
    p = Placa(-60, -40, 420, 720, 2, 22)
    for j, q in enumerate(_N):
        p.conducto(q, [7.5, 7, 6, 5, 5] if j == 0 else [3.8, 3, 2.6, 2.4], tj.NERVIO)
    for q in _N[:1]:   # vaina con nudos
        for k in np.arange(.06, 1, .11):
            x, y = punto(tj.curva(q, False).tolist(), k)
            p.pon(p.tubo([(x, y - 6.4), (x + .6, y + 6.4)], .9), R("2f2a66"), 0, 0)
    for q in _N[1:]:   # botón terminal en racimo
        x, y = q[-1]
        for a, d, r in ((200, 13, 5.4), (160, 11, 5), (125, 13, 5.6), (90, 15, 6), (55, 13, 5.6), (20, 11, 5), (-20, 13, 5.4), (90, 5, 7)):
            c = tj_polar((x, y + 4), a, d)
            e = p.elipse_(*c, r, r)
            p.pon(e, tj.NERVIO, np.clip(p.luz(e, r, -.5, -.9) * 1.1, 0, 1), .7)
    return p


def micro(t):
    l = Lienzo((180, 320, 1))
    b = t / P
    tir = sum(sua(b, a, .35) * d for a, d in ((22, .25), (24, .3), (26, .35)))      # acortamiento acumulado
    tir += .05 * math.exp(-(b % 1) * 4) * (b >= 21)
    X, Y = l.X, l.Y
    z = 1 + .10 * sua(b, 20, 8)
    Xr, Yr = (X - 180) / z + 180, (Y - 320) / z + 320
    for nom, arte in ((_fibras_l, True), (_nervio_l, False)):
        rgb, a, e, x0, y0 = tj._chica("fondo", nom, 2)
        yy = (Yr - 340) * (1 + .42 * tir) + 340 if arte else Yr
        xx = (Xr - 180) * (1 - .05 * tir) + 180 if arte else Xr
        if arte:
            yy = (yy + 40) % 760 - 40
        ix, iy = np.clip(((xx - x0) * e).astype(int), 0, rgb.shape[1] - 1), np.clip(((yy - y0) * e).astype(int), 0, rgb.shape[0] - 1)
        m = a[iy, ix]
        l.a[m] = np.clip(rgb[iy, ix][m] * (.84 + .4 * tir if arte else 1), 0, 255).astype(np.uint8)
    en = lambda x, y: ((x - 180) * z + 180, (y - 320) * z + 320)
    golpes = [21, 23, 25, 25.5, 26, 26.5]
    for g in golpes:
        d = b - g
        if not 0 <= d < 1.6:
            continue
        k = min(d / .35, 1)
        tr = tj.curva(_N[0], False).tolist()
        q = [en(*punto(tr, max(0, k * .75 - .02 * i))) for i in range(9)]
        if d < .45:
            l.color(l.linea(q, 4), TEAL); l.color(l.linea(q, 1.8), (240, 255, 252))
        for j, r in enumerate(_N[1:]):
            kk = min(max((d - .12 - .03 * j) / .3, 0), 1)
            rr = tj.curva(r, False).tolist()
            if 0 < kk < 1:
                q = [en(*punto(rr, max(0, kk - .05 * i))) for i in range(8)]
                l.color(l.linea(q, 2.6), TEAL); chispa(l, *q[0], 9)
            if kk >= 1:
                f = d - .42 - .03 * j
                x, y = en(*r[-1])
                if f < .5:   # el racimo se enciende y suelta el mensajero
                    an = l.elipse(x, y + 6, 25 + 14 * f) & ~l.elipse(x, y + 6, 22.6 + 14 * f)
                    l.color(an, TEAL)
                    for i in range(14):
                        an_ = 10 + i * 160 / 13
                        c = tj_polar((x, y + 6), an_, 21 + 22 * f + 4 * math.sin(i * 7))
                        l.color(l.elipse(*c, 1.6), (190, 255, 236))
                for sg in (-1, 1):   # la onda corre por la fibra a los dos lados
                    yo = y + 14 + sg * f * 330
                    cx = x + 0
                    ban = (np.abs(Y - yo - 4 * np.sqrt(np.clip(1 - ((X - cx) / 23) ** 2, 0, 1))) < 3.2) & (np.abs(X - cx) < 22)
                    l.a[ban] = np.clip(l.a[ban] * .3 + np.array(TEAL) * .72, 0, 255).astype(np.uint8)
    polvo(l, t, (255, 190, 170), 20, 14)
    return l


def retrato(t, animo):
    """Primer plano de la cara."""
    l = Lienzo((180, 320, 1))
    b = t / P
    bg = Lienzo((190, 230, 2.1))
    tj.pega(bg, "fondo", _estudio)
    l.a = (bg.a * (.62 if animo == "dolor" else .9)).astype(np.uint8)
    if animo == "dolor":   # rayos rojos detrás
        an = np.arctan2(PY - 340, PX - 180)
        z = np.sin(an * 14 + t * 5) > .35
        l.a[z] = np.clip(l.a[z] * .7 + [70, 6, 14], 0, 255).astype(np.uint8)
    x, y = 180 + (2.5 * math.sin(t * 52) if animo == "dolor" else 0), 366 + 3 * math.sin(b * math.pi)
    l.pinta(l.poli(CURVA([((60, 660), (80, 520), (150, 500)), ((150, 500), (190, 494), (226, 500)), ((226, 500), (300, 520), (320, 660))])), C("0f1b46 1a2d70 27459e 3d68cc"), np.clip(1 - (PY - 490) / 170, 0, 1))
    l.pinta(l.linea([(140, 512), (186, 536), (232, 512)], 5), C("7c1c55 e2559a ff86b8"), .8)
    tj.pega(l, "cara", (animo, 0), x, y, 3 * math.sin(b * math.pi / 2) + (5 if animo == "dolor" else -4), 4.1)
    if animo == "dolor":
        gotas(l, x, y - 70, b, 5)
        for i in range(4):
            k = (b * .7 + i / 4) % 1
            xx, yy = (70, 292, 88, 276)[i], 250 + 180 * k
            l.color(l.elipse(xx, yy, 6.4, 9.4), tuple(int(q) for q in NEGRO)); l.color(l.elipse(xx, yy, 5, 8), (120, 214, 250)); l.color(l.elipse(xx - 1.6, yy - 2.6, 1.6, 2.4), (255, 255, 255))
    else:
        k = sua(b, 39, .5)
        for i in range(10):   # sopla
            q = (b * 1.3 + i / 10) % 1
            if b >= 39:
                l.color(l.elipse(256 + 92 * q, 440 + (i % 5 - 2) * 9 * (1 + q), 9 * (1 - q) + 2, 1.6 * (1 - q) + .5), (235, 250, 255))
    polvo(l, t, (255, 236, 190), 24, 6)
    return l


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


TRAMOS = [(0, 5, "fuera"), (5, 14, "dentro"), (14, 15, "dolor"), (15, 17.6, "fuera"), (17.6, 20, "dentro"), (20, 28, "micro"), (28, 34, "dentro"), (34, 38, "fuera"), (38, 40, "alivio"), (40, 44, "fuera")]


def _toma(n, t, cam):
    return {"fuera": lambda: exterior(t, cam), "dentro": lambda: interior(t, cam), "micro": lambda: micro(t)}.get(n, lambda: retrato(t, n))().a


def escena(t, cam, interior_):
    _ult[0] = cam
    b = t / P
    if 27 <= b < 28:   # silencio: todo contenido
        t = 27 * P + (t - 27 * P) * .12
        b = t / P
    j = next(i for i, (x, y, _) in enumerate(TRAMOS) if x <= b < y or i == len(TRAMOS) - 1)
    ini, fin, n = TRAMOS[j]
    l = Lienzo((180, 320, 1))
    l.a = _toma(n, t, cam).copy()
    if j and n != "dolor" and b - ini < .3:   # corte digital: bloques que se deshacen de arriba a abajo
        ta = (ini - .02) * P
        c0 = next(((x, y, z) for bb, x, y, z in reversed(_c) if bb <= ini - .005), (180, 320, 1))
        ant = _toma(TRAMOS[j - 1][2], ta, c0)
        k = (b - ini) / .3
        rg = np.random.default_rng(int(b * 60))
        fil = np.repeat(rg.uniform(-1, 1, (H // 8 + 1, W // 24 + 1)), 8, 0)[:H]
        fil = np.repeat(fil, 24, 1)[:, :W]
        lim = k * (H + 160) - 80 + fil * 46
        l.a = np.where((PY < lim)[..., None], l.a, ant)
        z = (np.abs(PY - lim) < 9) & (rg.random((H, W)) < .5)
        l.a[z] = np.array([(236, 250, 250), TEAL, (20, 22, 34)], np.uint8)[rg.integers(0, 3, z.sum())]
    if 15 <= b < 16.4:
        l.a = cinta(l.a, t)
    return l


# ---------- Letras ----------
_ult = [(180, 320, 1)]


def ancla(b, cam):
    """Punto de la pantalla que señala cada cartel."""
    ej = esqueleto(b)[0]
    s, v = (74, -8) if b < 10 else (108, -17)
    x, y = tj.lugar(ej, s, v)
    return (x - cam[0]) * cam[2] + W / 2, (y - cam[1]) * cam[2] + H / 2


def cartel(a, t, carteles):
    b = t / P
    cap = "" if b < 5 else "ANATOMÍA" if b < 14 else "" if b < 15 else "REBOBINA" if b < 16.4 else "" if b < 17.6 else "FISIOLOGÍA" if b < 27.98 else "BIOMECÁNICA" if b < 38 else ""
    if cap:
        w = 12 * (len(cap) + 2) + 12
        a[52:78, 14:14 + w] = (6, 10, 18)
        a[76:78, 14:14 + w] = TEAL
        pl = int(t * 4) % 2
        for i in range(8):   # triángulo de play
            x0, x1 = (20, 20 + 2 * min(i, 7 - i) + 2) if cap != "REBOBINA" else (34 - 2 * min(i, 7 - i) - 2, 34)
            a[57 + 2 * i:59 + 2 * i, x0:x1] = (255, 255, 255) if pl or cap != "REBOBINA" else TEAL
        tj.rotulo(a, 40, 61, cap, 2, (255, 255, 255), 0, False)
    for ini, fin, lin in carteles:
        if not ini <= t < fin:
            continue
        n = int((t - ini) * 34) + 1          # se escribe letra por letra
        flecha_ = 5 <= b < 14
        k = 4 if max(map(len, lin)) <= 12 else 3
        yb = 170 if b < 3 or 5 <= b < 10 or b >= 34 else 478
        ancho = 6 * k * max(map(len, lin)) + 22
        z = a[yb - 24:yb + 40 * len(lin) - 14, int(W / 2 - ancho / 2):int(W / 2 + ancho / 2)]   # respaldo oscuro
        z[:] = (z * .42 + np.array([4, 7, 14])).astype(np.uint8)
        x = W / 2
        if flecha_:
            px, py = ancla(b, _ult[0])
            y0, sg = (yb + 40 * len(lin) - 12, 1) if yb < 300 else (yb - 26, -1)
            d = sua(t, ini, .25)
            for (x0, y1), (x2, y2) in (((x, y0), (x, y0 + 22 * sg)), ((x, y0 + 22 * sg), (px, py))):
                m = max(abs(x2 - x0), abs(y2 - y1), 1)
                for q in np.arange(0, d, 1 / m):
                    xx, yy = int(mez(x0, x2, q)), int(mez(y1, y2, q))
                    a[max(yy - 1, 0):yy + 2, max(xx - 1, 0):xx + 2] = (255, 255, 255)
            c = int(px), int(py)
            a[c[1] - 6:c[1] + 7, c[0] - 6:c[0] + 7] = (6, 10, 18); a[c[1] - 4:c[1] + 5, c[0] - 4:c[0] + 5] = ROJO if b < 10 else (170, 176, 200)
        col2 = ROJO if b < 10 else (190, 196, 214) if b < 14 else TEAL if b < 28 else VERDE_L
        for i, s in enumerate(lin):
            v = s[:max(0, n - sum(map(len, lin[:i])))]
            if v:
                tj.rotulo(a, x, yb + 40 * i, v + " " * (len(s) - len(v)), k, col2 if i or len(lin) == 1 else (255, 255, 255))
