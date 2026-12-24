"""Sirena (mermaid) en reformer plegable: Pipo es una sirena de verdad; si gira en vez de inclinarse, se retuerce como una toalla."""
import math
from functools import lru_cache

import numpy as np

import taller as ta
import tejidos as tj
from taller import GRIS, NEG, ROJO, TEAL, VERDE_L
from tejidos import Placa, R
from motor import *

LIENZO = (360, 640, 3)
TITULO = "La sirena de Pilates: ¿te inclinás o te escurrís? 🧜"
DESCRIPCION = ("Si girás el tronco, te retorcés como una toalla. Si te inclinás de costado, las costillas de arriba se abren como un acordeón.\n"
               "🐥 Hay un pollito buceando. ¿En qué segundo lo viste?\n"
               "Esquema simplificado: la cola de sirena es un chiste, el tronco no. Si duele, frená y consultá a un profesional.")
HASHTAGS = "#PorDentro #Pilates #Reformer #Sirena #Shorts"
FUENTES = ["https://www.statpearls.com/point-of-care/850", "https://www.physio-pedia.com/Functional_Anatomy_of_the_Thoracic_Spine_and_Rib_Cage"]
IDEA = "Sirena (mermaid) en reformer plegable, bajo el agua"
BPM = 75
VU = 2 * math.pi / 32     # una vuelta por video: lo que flota se repite justo al final
P = .8
DUR = 40 * P
DROP = (26 * P, 33 * P)
CORTES = (-2, -1, DUR + 1, DUR + 2)
PULSO, CAJA, AMBIENTE = "burbuja", "soplido", None
SUBIDA = (18 * P, 25 * P)
SACUDIDA = .35
_e = [(0, "se retuerce", "estirar"), (.5, "chorrea", "chorro"), (1, "afloja", "burbuja"), (2, "se retuerce más", "estirar"), (2.5, "chorrea", "chorro"), (3, "afloja", "burbuja"), (4, "se acerca", "barrido"),
      (5, "corte: el tronco por dentro", "corte"), (6, "gira", "estirar"), (6.5, "cruje", "zap"), (7, "etiqueta", "tecla"), (8, "gira más", "estirar"), (8.5, "cruje", "zap"), (9, "afloja", "soplido"), (10, "gira", "estirar"), (10.5, "cruje", "zap"), (11, "afloja", "soplido"),
      (12, "cara de dolor", "golpe"), (13, "gota", "gota"), (14, "rebobina", "cadena"), (15, "se desenrosca", "resorte"), (16, "tronco derecho", "campana"), (17, "inhala", "aire"),
      (18, "entramos al músculo", "corte"), (19, "tirón rápido", "golpe"), (19.5, "alarma", "zap"), (20, "alarma", "zap"), (21, "estira lento", "estirar"), (22, "etiqueta", "tecla"), (23, "sigue lento", "estirar"), (24, "tranquilo", "campana"),
      (26, "se inclina: se abren las costillas", "drop"), (27, "se abren más", "aire"), (28, "sostiene", "campana"), (29, "vuelve", "soplido"), (30, "se inclina otra vez", "aire"), (31, "se abren más", "aire"), (32, "sostiene", "campana"),
      (33, "por fuera: la sirena completa", "magia"), (34, "se estira", "aire"), (35, "cara feliz", "pop"), (36, "el pollito buzo", "burbuja"), (37, "vuelve", "splash"), (38, "se tienta a girar", "resorte"), (39, "empieza a escurrirse", "gota")]
EVENTOS = [(b * P, q, s) for b, q, s in _e]
CARTELES = [(.15 * P, 3.7 * P, ["¿SIRENA?", "¡TOALLA MOJADA!"]), (7 * P, 11.9 * P, ["GIRA,", "NO SE INCLINA"]), (19 * P, 21.4 * P, ["SENSOR", "DE ESTIRAMIENTO"]),
            (22 * P, 24.9 * P, ["LENTO:", "MENOS ALARMA"]), (27 * P, 32.9 * P, ["COSTILLAS", "COMO ACORDEÓN"]), (35.4 * P, 37 * P, ["¿VISTE", "AL POLLITO?"])]
G = (172, 316, .94)
_c = [(0, *G), (3.4, *G), (4.4, 196, 356, 2.1), (5, 196, 358, 2.3), (5.01, 200, 366, 2.3), (8, 200, 362, 2.6), (12, 200, 362, 2.8), (12.01, 180, 320, 1), (14, 180, 320, 1), (14.01, *G), (15.9, *G),
      (15.91, 198, 362, 2.2), (17.3, 194, 362, 2.5), (18, 184, 374, 8), (18.01, 180, 320, 1), (26, 180, 320, 1), (26.01, 216, 362, 2.1), (33, 216, 360, 2.2), (33.01, *G), (35, *G), (35.01, 180, 320, 1), (37, 180, 320, 1), (37.01, *G), (40, *G)]
CAMARA = [(b * P, x, y, z) for b, x, y, z in _c]


def MUSICA(k):
    p = k.p
    ac = [(0, 4, 7, 11), (5, 9, 12, 16), (-3, 0, 4, 7), (-5, -1, 2, 5)]
    for g in range(40):
        t = g * p
        if g == 25:
            continue
        c, drop = ac[g // 4 % 4], 26 <= g < 35
        if g % 4 == 0:
            for n in c:
                k.nota(t, n + 12, (4 if g != 24 else 1) * p, .13, "colchon")
        if g % 2 == 0:
            k.nota(t, c[0], 1.7 * p, .5 if drop else .34, "bajo")
        k.pon(t, "latido", .8 if drop else .35)
        for j in range(4 if drop or 18 <= g < 25 else 3):       # arpa bajo el agua
            m = 4 if drop or 18 <= g < 25 else 3
            k.nota(t + j * p / m, c[(g + j) % 4] + 12 * (1 + (j + g) % 3), .6, .2 if drop else .13)
        if drop and g % 2:
            k.pon(t + p / 2, "burbuja", .4)


# ---------- Láminas propias: tronco de frente y cola ----------
_AS = [-6, 0, 5, 12, 22, 40, 62, 75, 92, 104, 125, 160, 200, 235, 254]
_AN = tj.PchipInterpolator(_AS, [7, 8, 15, 25, 24.5, 21, 16.5, 17.5, 23, 24, 21, 15, 9, 5, 4])


def _base():
    return Placa(tj.S0, -tj.V1, tj.S1, tj.V1, tj.E, 88)


@lru_cache(1)
def _piel():
    p = _base()
    X, Y = p.X, p.Y
    an = _AN(np.clip(X, -6, 254))
    m = (np.abs(Y) < an) & (X < 252)
    v = .2 + .7 * np.sqrt(np.clip(1 - ((Y / an + .28) / 1.3) ** 2, 0, 1)) + .1 * (p.ruido(6) - .5)
    p.pon(m, tj.PIEL_P, np.clip(v, 0, 1), .9)
    ropa = m & (X > 6 + .012 * Y ** 2 - .4 * np.abs(Y) * (np.abs(Y) > 9))
    pl = np.sin(X * .34 + 8 * p.ruido(7, 2) + np.abs(Y) * .2)
    p.pon(ropa, tj.ROPA, np.clip(v * .95 - .04 - .2 * (pl < -.93) + .1 * (pl > .95), 0, 1), .5)
    for s in (-1, 1):
        p.pon(p.tubo([(16, s * 24), (40, s * 15), (62, s * 11), (86, s * 17)], 1.3) & ropa, tj.TOALLA, np.clip(v, 0, 1), .3)
    p.pon(p.tubo([(24, -19), (30, -9), (27, 0), (30, 9), (24, 19)], .5) & ropa, tj.ROPA, 0, 0)
    # cola: escamas
    cola = m & (X > 84 + 3 * np.cos(Y / 4))
    paso = 6.4
    f = np.floor(X / paso)
    yy = Y / 6.4 + .5 * (f % 2)
    dx, dy = X - f * paso, (yy - np.floor(yy) - .5) * 6.4
    r = np.hypot(dx * .9, dy)
    e = np.clip(1 - r / 6.6, 0, 1)
    ver = R("06302e 0c5a54 12908a 2cc4b0 7af0cc d8ffe8")
    p.pon(cola, ver, np.clip(.12 + .75 * e + .45 * (v - .55) + .1 * np.sin(X / 9), 0, 1), .8)
    p.rgb[cola & (np.abs(r - 5.2) < .45)] *= .55
    p.pon(cola & (np.abs(r - 2) < .5) & (dy < 0) & (dx > .8), ver, 1, 0)
    cin = m & (np.abs(X - 84 - 3 * np.cos(Y / 4)) < 2.2)
    p.pon(cin, R("8a5a08 dc9c14 ffcc3a fff09a"), np.clip(v + .15 * np.sin(Y * 2), 0, 1), .5)
    return p


@lru_cache(1)
def _dentro():
    """Tronco cortado de frente. id: 1 hueso, 2 oblicuos, 4 cuadrado lumbar, 5 pulmón, 8 intercostales."""
    p = _base()
    X, Y = p.X, p.Y
    an = _AN(np.clip(X, -6, 254))
    m = (np.abs(Y) < an) & (X < 252)
    p.pon(m, tj.PIEL_C, .7, .8)
    e = an - np.abs(Y)
    p.pon(m & (e < 2), tj.PIEL_C, np.clip(1 - np.abs(e - .8) / 1.7, .15, 1), 0)
    p.grasa(m & (e >= 2) & (e < 4.2), 1.7)
    d = m & (e >= 3.8)
    p.pon(d, tj.MUSCULO2, .1 + .2 * p.ruido(2), .3)
    for s in (-1, 1):
        f = lambda q: [(x, s * y) for x, y in q]
        # intercostales y pulmón
        p.fibras(d & p.forma(f([(8, 9), (12, 21), (24, 22), (42, 18), (60, 14), (62, 10), (40, 13), (20, 14)])), (8, s * 12), (62, s * 12), paso=.6, luz=3, ident=8, semilla=3 + s)
        pu = d & p.forma(f([(6, 5), (9, 14), (22, 17.4), (42, 14.6), (55, 11), (52, 4.4), (30, 4.6)]))
        b, c, z = p.celdas(pu, 1.6, 4 + s)
        p.pon(pu, R("5e2247 92375f c65c80 ef8fa4 ffbec4"), np.clip(.42 + .3 * (c - .5) + .3 * z + .3 * (p.luz(pu, 7) - .5) - .3 * (b < .16), 0, 1), .5, ident=5)
        # cuadrado lumbar y oblicuos
        p.fibras(d & p.forma(f([(60, 4), (62, 9), (86, 13), (87, 6), (74, 4.4)])), (60, s * 6), (87, s * 10), paso=.6, luz=2.6, ident=4)
        p.fibras(d & p.forma(f([(57, 10), (62, 13.4), (75, 14.6), (88, 18), (86, 12), (74, 9.4), (64, 8.8)])), (57, s * 12), (88, s * 14), paso=.65, curvo=2, luz=3, ident=2)
        p.fibras(d & p.forma(f([(-5, 2), (-5, 5), (6, 11), (10, 14), (11, 9), (4, 4)])), (-5, s * 3), (11, s * 12), paso=.6, luz=2)
        # costillas
        for i in range(10):
            x, w = 5 + 5.5 * i, float(np.interp(i, [0, 2, 5, 9], [15, 20.6, 18.4, 12.4]))
            q = p.tubo(f([(x, 2.6), (x - 1.6, w * .45), (x + .8, w * .84), (x + 4.6, w)]), [1.15, 1.25, 1.25, 1.0])
            p.pon(q, tj.HUESO_C, np.clip(p.luz(q, 1.5, -.7, -.3) * 1.2 - .08, 0, 1), .5, ident=1)
        # clavícula y pelvis
        p.conducto(f([(3.4, 3), (5, 10), (5, 18), (8, 22)]), [1.4, 1.2, 1.2, 1.5], tj.HUESO_C)
        p.esponja(d & p.forma(f([(94, 4), (89, 8), (84, 15), (87, 19.6), (94, 19), (100, 14), (106, 9), (104, 3)])), 1.3, 40 + s, .8)
    for i in range(16):        # columna
        x, w = -3 + 5.75 * i, 2.7 + .13 * i
        p.pon(p.forma([(x + 2.2, -w), (x + 3.6, -w), (x + 3.6, w), (x + 2.2, w)]), tj.DISCO, .8, .3, ident=7)
        p.esponja(p.forma([(x - 2.2, -w), (x, -w * .86), (x + 2.2, -w), (x + 2.2, w), (x, w * .86), (x - 2.2, w)]), 1.0, i, .5)
    p.esponja(p.forma([(90, -5), (90, 5), (98, 4.6), (106, 0), (98, -4.6)]), 1.1, 30, .7)
    # la cola por dentro es... un pescado
    cola = d & (X > 102)
    k = (X - np.abs(Y) * .9) / 6.4
    p.pon(cola, R("0a4a48 128078 2ab49c 7ce0bc c8f8dc"), np.clip(.55 + .3 * np.sin((X + np.abs(Y)) * 1.7) - .5 * (np.abs(k % 1 - .5) > .43) + .2 * (p.ruido(2) - .5), 0, 1), .5)
    for i in range(22):
        x = 108 + 6.3 * i
        w = float(_AN(x)) - 4.4
        if w > 1:
            for s in (-1, 1):
                q = p.tubo([(x, 0), (x + w * .5, s * w * .6), (x + w * .8, s * w)], [.8, .6, .35])
                p.pon(q, tj.HUESO_C, .85, .4)
        p.esponja(p.forma([(x - 2.4, -1.9), (x + 2.4, -1.9), (x + 1.6, 0), (x + 2.4, 1.9), (x - 2.4, 1.9), (x - 1.6, 0)]), .9, i + 50, .4)
    return p


tj.LAMINAS.update(sirena=_piel, sirena_d=_dentro)


@lru_cache(1)
def _aleta():
    p = Placa(-6, -34, 44, 34, 6, 89)
    q = p.forma([(-3, -4), (8, -9), (20, -22), (38, -31), (36, -16), (26, -4), (26, 4), (36, 16), (38, 31), (20, 22), (8, 9), (-3, 4)])
    an = np.arctan2(p.Y, p.X + 6)
    p.pon(q, R("06302e 0c5a54 12908a 2cc4b0 7af0cc d8ffe8"), np.clip(.35 + p.X / 60 + .2 * np.sin(an * 34), 0, 1), .9)
    return p


@lru_cache(3)
def _pez(c):
    p = Placa(-14, -9, 14, 9, 6, 91)
    r = R(ta.AUTOS[c])
    p.pon(p.forma([(-5, 0), (-13, -7), (-10.6, 0), (-13, 7)]), r, .5, .7)
    q = p.forma([(-7, 0), (0, -6.4), (8, -4), (12, 0), (8, 4), (0, 6.4)])
    p.pon(q, r, np.clip(p.luz(q, 6), 0, 1), .8)
    for x in (-1, 4):
        p.pon(q & (np.abs(p.X - x - .06 * p.Y ** 2) < 1), R("ffffff"), 0, .2)
    p.pon(p.elipse_(8, -1.2, 1.5, 1.5), R("ffffff"), 0, .3); p.pon(p.elipse_(8.4, -1.2, .8, .8), R("1c0c14"), 0, 0)
    return p


# ---------- Movimiento ----------
def pose(b):
    """Inclinación (0-1) y giro/retorcida (0-1)."""
    ola = lambda x: sua(x % 2, 0, .7) - sua(x % 2, 1, .9)
    if b < 14:
        return .12, .25 + .75 * ola(b)
    if b < 26:
        return .12 * (1 - sua(b, 14, 1.6)), .25 * (1 - sua(b, 14, 1.6))
    if b < 33:
        q = (b - 26) % 4
        return sua(q, 0, 1.5) - sua(q, 2.8, 1.2), 0
    if b < 37:
        return sua(b, 33, 1.3), 0
    return mez(1, .12, sua(b, 37, 1.6)), .25 * sua(b, 38, 1.8)


CAD = (203, 420)


def esqueleto(b):
    inc, tw = pose(b)
    B = 74 * inc
    dx = -16 * inc
    ond = 7 * math.sin(b * math.pi / 2)

    def rumbo(s):
        tr = -90 - B * np.clip(1 - s / 92, 0, 1) ** .9
        co = -90 - 90 * np.clip((s - 92) / 52, 0, 1) - np.clip((s - 190) / 50, 0, 1) * (46 + 2 * ond)
        return np.where(s < 92, tr, co)
    ss, c, n, g = ta.eje_ang(0, 0, rumbo)
    i = int(np.searchsorted(ss, 100))
    c = c + (np.array([CAD[0] + dx, CAD[1]]) - c[i])
    return (ss, c, n, g), inc, tw, dx


def _bulto(tw, aire=0.0):
    def f(s, v):
        z = 1 - .46 * tw * np.exp(-((s - 60) / 17) ** 2) - .26 * tw * np.exp(-((s - 14) / 18) ** 2)
        return v / (z * (1 + .07 * aire * np.exp(-((s - 30) / 22) ** 2)))
    return f


def brazos(l, ej, inc, tw, cual, delante):
    ap = 1 - .3 * tw
    if not delante:            # el brazo de arriba dibuja un arco
        S = tj.lugar(ej, 13, -20 * ap)
        a = math.radians(mez(112, 64, inc) - 74 * inc * .35 - 118 * tw)
        a2 = a - math.radians(26 + 16 * inc)
    else:
        S = tj.lugar(ej, 13, 19 * ap)
    if not delante:
        E_ = (S[0] + 48 * math.cos(a), S[1] - 48 * math.sin(a))
        M = (E_[0] + 50 * math.cos(a2), E_[1] - 50 * math.sin(a2))
    else:
        M = (BARRA[0] + 1, BARRA[1] - 2)
        d = math.dist(S, M)
        h = math.sqrt(max(49 ** 2 - (d / 2) ** 2, 0))
        ux, uy = (M[0] - S[0]) / d, (M[1] - S[1]) / d
        E_ = ((S[0] + M[0]) / 2 + uy * h, (S[1] + M[1]) / 2 - ux * h)
    ta.lamina(l, ta.eje_libre([S, E_, M], 108), cual)


BARRA = (303, 398)


@lru_cache(1)
def SALA():
    return ta.estudio("0e3a5c 14507a 1c6a98 2a86b4 44a4c8", "0b2c48", "0c3a78 1c6ab0 3a9cd4 7cd0e8 c0f0f0 f0fff0", "e8fff4 ffffff", 77, "8a6a3a b08a4e d2ac68 e8c888 f8e0ac")


@lru_cache(1)
def _marco():
    p = ta.bastidor("plegable", 2, 354)
    for x in (120, 236):          # bisagras: se pliega
        for r, c in ((8, "3a1c5a 5c3290 8450c4 b48cec"), (3, "c4c9d4 ffffff")):
            q = p.elipse_(x, 492, r, r)
            p.pon(q, R(c), p.luz(q, r), .8)
    return p


@lru_cache(1)
def _carro():
    return ta.carro("plegable", False)


def barra(l, oscuro=False):
    c = (60, 86, 108) if oscuro else (226, 230, 240)
    l.color(l.linea([BARRA, (326, 486)], 4.2), NEG); l.color(l.linea([BARRA, (326, 486)], 2.8), c)
    l.color(l.elipse(*BARRA, 7, 7), NEG); l.color(l.elipse(*BARRA, 5.6, 5.6), (34, 60, 78) if oscuro else (132, 80, 196)); l.color(l.elipse(BARRA[0] - 1.6, BARRA[1] - 1.8, 2, 2), c)


def maquina(l, dx, oscuro=False):
    k = dict(tono=ta.noche) if oscuro else {}
    tj.pega(l, "fondo", _marco, **k)
    ta.resortes(l, 214 + dx, 340, 2, oscuro)
    with ta.corrido(l, dx):
        tj.pega(l, "fondo", _carro, **k)
    barra(l, oscuro)


def mar(l, t, fuerza=1.0):
    """Tiñe de agua y dibuja la luz que se mueve."""
    luz = np.sin(l.X / 17 + 2 * np.sin(l.Y / 23 + t * 5 * VU)) * np.sin(l.Y / 15 + 2 * np.sin(l.X / 27 - t * 4 * VU))
    k = np.clip((l.Y - 60) / 600, 0, 1)[..., None]
    a = l.a * (1 - .34 * fuerza) + (np.array([22, 128, 170]) * (1 - k) + np.array([8, 52, 104]) * k) * .34 * fuerza
    l.a = np.clip(a + ((np.abs(luz) < .09) * 26 * fuerza)[..., None] * np.array([.7, 1, 1]), 0, 255).astype(np.uint8)


def burbuja(l, x, y, r):
    l.color(l.elipse(x, y, r + .8), (18, 70, 116))
    m = l.elipse(x, y, r)
    l.a[m] = np.clip(l.a[m] * .55 + np.array([150, 226, 246]) * .5, 0, 255).astype(np.uint8)
    l.color(l.elipse(x - r * .35, y - r * .4, r * .3, r * .24), (255, 255, 255))


def burbujas(l, t, n=16):
    rg = np.random.default_rng(6)
    for i in range(n):
        x, v, r, f = rg.uniform(-10, 350), 21.875 * rg.integers(1, 4), rg.uniform(1.6, 5), rg.uniform(0, 700)
        y = 660 - (f + v * t) % 700
        burbuja(l, x + 6 * math.sin(t * 10 * VU + i), y, r)


def exterior(t, cam):
    l = Lienzo(cam)
    b = t / P
    ej, inc, tw, dx = esqueleto(b)
    malo = b < 14 or b > 38.6
    tj.pega(l, "fondo", SALA)
    mar(l, t)
    for i, (y, v, c) in enumerate(((112, 32.5, 0), (176, -16.25, 1), (246, 32.5, 3), (150, 16.25, 4))):      # peces
        n = 520
        x = (i * 170 + v * t) % n - 80
        ta.rigida(l, _pez(c), x, y + 7 * math.sin(t * 8 * VU + i), 6 * math.sin(t * 25 * VU + i), 1.05, v < 0)
    for i, x in enumerate((-12, 8, 344, 362)):           # algas
        q = [(x + 9 * math.sin(k * .55 + t * 9 * VU + i) * k / 12, 560 - k * (13 + 2 * (i % 2))) for k in range(14)]
        l.color(l.linea(q, 5), NEG); l.color(l.linea(q, 3.8), ((26, 122, 92), (40, 160, 104))[i % 2])
    if 14 <= b < 16 or 33 <= b < 35:                  # el pollito buzo, adentro de una burbuja
        x, y = 40 + 4 * math.sin(t * 3), 372 - 26 * (b % 2)
        ta.rigida(l, ta.pollito(1), x, y, 8 * math.sin(t * 4), .72)
        burbuja(l, x + 14, y - 22, 2.4)
        l.color(l.elipse(x, y, 17.6) & ~l.elipse(x, y, 16.4), (190, 240, 250))
    maquina(l, dx)
    brazos(l, ej, inc, tw, "brazo", False)
    fin = tj.lugar(ej, 246, 0)
    ta.rigida(l, _aleta(), *fin, ta.rumbo_en(ej, 246) + 10 * math.sin(b * math.pi), .95)
    ta.lamina(l, ej, "sirena", _bulto(tw))
    if tw > .1:                      # se escurre como una toalla
        f = _bulto(tw)
        for i in range(6):
            s0 = 26 + 11 * i
            an = lambda s: float(_AN(s)) * (1 - .46 * tw * math.exp(-((s - 60) / 17) ** 2) - .26 * tw * math.exp(-((s - 14) / 18) ** 2)) - 1.5
            q = [tj.lugar(ej, s0 + 15 * u * tw + 2 * math.sin(u * 3), an(s0) * u) for u in np.linspace(-1, 1, 9)]
            l.color(l.linea(q, 1.2 * min(tw * 1.6, 1) + .2), (15, 27, 70)); l.color(l.linea([(x, y + 1.7) for x, y in q[1:-1]], .5), (109, 151, 240))
        for i in range(14):
            sg = 1 if i % 2 else -1
            r = (b * 1.4 + i * .37) % 1
            x0, y0 = tj.lugar(ej, 60 + (i % 5 - 2) * 5, sg * 9)
            x, y = x0 + sg * 46 * r, y0 - 14 * r + 58 * r * r + (i % 3) * 4
            z = (3.4 - 2 * r) * min(1, tw * 1.4)
            if tw > .4:
                l.color(l.elipse(x, y, z + 1), NEG); l.color(l.elipse(x, y, z), (150, 230, 255)); l.color(l.elipse(x - z * .3, y - z * .3, z * .35), (255, 255, 255))
        if tw > .5:
            ta.punzada(l, *tj.lugar(ej, 62, 0), b / 2, .8)
    hx, hy = tj.lugar(ej, -5.8, 0)
    g = math.radians(-90 - 74 * inc)
    hx, hy = hx - 25 * math.cos(g), hy + 25 * math.sin(g)
    an = "dolor" if malo else "foco" if b < 33 else "feliz"
    tj.pega(l, "cara", (an, 0), hx + (math.sin(t * 40) if tw > .5 else 0), hy, 50 * inc + 10 * tw, .86)
    brazos(l, ej, inc, tw, "brazo", True)
    if not malo and b >= 33:
        for i in range(3):
            q = [tj.lugar(ej, s, -34 - 5 * i) for s in np.linspace(8, 74, 14)]
            q = q[:max(2, int(14 * sua(b, 33.2 + .3 * i, 1)))]
            l.color(l.linea(q, 1.4), (134, 245, 150) if i == 0 else (190, 255, 214))
    burbujas(l, t)
    return l


def interior(t, cam):
    l = Lienzo(cam)
    b = t / P
    ej, inc, tw, dx = esqueleto(b)
    ta.fondo_corte(l, t)
    l.a = np.clip(l.a * [1, 1.15, 1.4] + [0, 8, 20], 0, 255).astype(np.uint8)
    maquina(l, dx, True)
    malo = b < 14
    aire = 0 if malo else max(inc, sua(b, 16.4, 1.3) * (b < 18))
    brazos(l, ej, inc, tw, "brazo_d", False)
    ta.rigida(l, _aleta(), *tj.lugar(ej, 246, 0), ta.rumbo_en(ej, 246), .95)
    m, i, s, v = ta.lamina(l, ej, "sirena_d", _bulto(tw, aire))
    if malo:
        z = m & (s > 40) & (s < 84)
        w = np.exp(-((s[z] - 62) / 12) ** 2) * (.25 + .75 * tw)
        ta.rojo(l, z, .8 * w * np.exp(-(v[z] / 15) ** 2))
        for j in range(5):
            s0 = 38 + 10 * j
            an = lambda s: float(_AN(s)) * (1 - .46 * tw * math.exp(-((s - 60) / 17) ** 2) - .26 * tw * math.exp(-((s - 14) / 18) ** 2)) - 3
            q = [tj.lugar(ej, s0 + 14 * u * tw, an(s0) * u) for u in np.linspace(-1, 1, 9)]
            l.color(l.linea(q, .9 * tw + .1), (50, 8, 20))
        # flecha que rodea la cintura
        c = tj.lugar(ej, 62, 0)
        g0 = 200 + 150 * tw
        q = [(c[0] + 27 * math.cos(math.radians(a)), c[1] - 7 * math.sin(math.radians(a))) for a in np.linspace(200, max(g0, 215), 20)]
        l.color(l.linea(q, 2.7), NEG); l.color(l.linea(q, 1.6), ROJO)
        u = np.array(q[-1]) - np.array(q[-3]); u = u / (np.hypot(*u) + 1e-6); n = np.array([-u[1], u[0]]); e = np.array(q[-1])
        l.color(l.poli([tuple(e + u * 9), tuple(e + n * 6), tuple(e - n * 6)]), ROJO)
    else:
        ic = m & (i == 8) & (v < 0)
        ta.brillo(l, ic, inc * (.6 + .4 * math.sin(b * math.pi)), (20, 80, 70), .2)
        ta.brillo(l, m & (i == 5) & (v < 0), .9 * aire, (50, 40, 50), .15)
        ta.brillo(l, m & ((i == 2) | (i == 4)) & (v < 0), .8 * inc)
        ta.brillo(l, m & (i == 1) & (v < 0), .7 * inc, (30, 40, 30), .1)
        if b >= 26:
            q = [tj.lugar(ej, x, -float(_AN(x)) - 7) for x in np.linspace(12, 76, 24)]
            l.color(l.linea(q, 2.6), NEG); l.color(l.linea(q, 1.5), VERDE_L)
            for e, e2 in ((q[0], q[2]), (q[-1], q[-3])):
                u = np.array(e) - np.array(e2); u = u / np.hypot(*u); n = np.array([-u[1], u[0]]); e = np.array(e)
                l.color(l.poli([tuple(e + u * 10), tuple(e + n * 6.4), tuple(e - n * 6.4)]), VERDE_L)
            for j in range(9):            # el aire entra donde hay lugar
                r = (b * .7 + j / 9) % 1
                c = tj.lugar(ej, mez(4, 46, r), -10 + 3 * math.sin(j * 2 + t * 3))
                l.color(l.elipse(*c, 1.7), (210, 246, 255))
    hx, hy = tj.lugar(ej, -5.8, 0)
    g = math.radians(-90 - 74 * inc)
    tj.pega(l, "cara", ("dolor" if malo else "alivio", 0), hx - 25 * math.cos(g), hy + 25 * math.sin(g), 50 * inc + 10 * tw, .86, tono=lambda c: c * [.34, .44, .58] + [8, 20, 40])
    brazos(l, ej, inc, tw, "brazo_d", True)
    burbujas(l, t, 8)
    return l


# ---------- Dentro del músculo: el sensor de estiramiento ----------
@lru_cache(1)
def _huso():
    p = Placa(-20, -60, 380, 700, 3, 93)
    X, Y = p.X, p.Y
    p.pon(np.ones(X.shape, bool), R("2a0814 420e20"), p.ruido(6), 0)
    for i in range(9):          # fibras comunes del músculo
        x = -4 + i * 46
        if 120 < x < 240:
            continue
        m = p.tubo([(x, -60), (x + 4, 200), (x - 3, 420), (x, 700)], 20)
        p.fibras(m, (x, -60), (x, 700), tj.MUSCULO if i % 2 else tj.MUSCULO2, paso=3.2, luz=13, semilla=i)
        p.rgb[m & (np.sin(Y * .9) > .75)] *= .84
    cap = p.forma([(172, -60), (160, 60), (128, 200), (118, 320), (128, 440), (160, 580), (172, 700), (188, 700), (200, 580), (232, 440), (242, 320), (232, 200), (200, 60), (188, -60)])
    p.pon(cap, R("6c5a86 a08cc0 d0c0ea f4ecff"), np.clip(p.luz(cap, 9), 0, 1), 1.4)
    den = p.forma([(174, -60), (165, 66), (135, 204), (126, 320), (135, 436), (165, 574), (174, 700), (186, 700), (195, 574), (225, 436), (234, 320), (225, 204), (195, 66), (186, -60)])
    p.pon(den, R("0e2440 16406a 245e8e"), np.clip(.3 + .6 * p.ruido(7), 0, 1), .8)
    for j, x in enumerate((-24, 0, 24)):
        q = p.tubo([(180 + x * .12, -60), (180 + x * .5, 120), (180 + x, 250), (180 + x, 390), (180 + x * .5, 520), (180 + x * .12, 700)], [5, 7, 9.5, 9.5, 7, 5])
        p.fibras(q, (180, -60), (180, 700), R("6a1c38 a03854 d8707e f8a8a2 ffd8c8"), paso=2.4, luz=7, semilla=20 + j)
        for y in range(256, 390, 15):
            p.pon(p.elipse_(180 + x, y, 4.4, 5.4), R("4a2470 7c48b0 b088dc"), np.clip(.7 - (Y - y) / 10, 0, 1), .8)
    return p


def _tiron(b):
    """Estiramiento y cuánto dispara el sensor (sigue sobre todo a la velocidad)."""
    if b < 19:
        return 0, .08
    if b < 21:
        k = sua(b, 19, .25) - sua(b, 20.4, .6)
        return k, max(math.exp(-(b - 19) * 1.1), .1)
    k = sua(b, 21, 3.4)
    return k, .24


def sensor(t, cam):
    l = Lienzo((180, 320, 1))
    b = t / P
    e, d = _tiron(b)
    al = d > .35
    X = (PX - 180) * (1 + .10 * e) + 180 + (1.5 * math.sin(t * 90) if al and b < 19.8 else 0)
    Y = (PY - 320) / (1 + .26 * e) + 320
    ta.muestra(l, _huso(), X, Y)
    # terminación nerviosa enroscada: las vueltas se separan al estirar
    oro, n_v = (255, 206, 84), 9
    y_ = lambda q: 320 + (q - .5) * 150 * (1 + .55 * e)
    col = (255, 92, 70) if al else (120, 244, 214)
    for x in (-24, 0, 24):
        for i in range(n_v):
            q = [(180 + (x + 12.5 * math.cos(a)) * (1 - .06 * e), y_((i + a / math.pi * .55) / n_v) ) for a in np.linspace(0, math.pi, 9)]
            l.color(l.linea(q, 3.6), NEG); l.color(l.linea(q, 2.3), oro)
            if (b * (4 if al else 1.2) + i / n_v) % 1 < d:
                l.color(l.linea(q, 2.3), col)
    nervio = [(216, 320), (250, 300), (274, 250), (286, 190), (296, 150)]
    cu = tj.curva(nervio, False).tolist()
    l.color(l.linea(cu, 7), NEG); l.color(l.linea(cu, 5.2), (214, 150, 40)); l.color(l.linea([(x - 1.4, y - 1.2) for x, y in cu], 1.7), (255, 236, 160))
    n = 7 if al else 2
    for i in range(n):         # impulsos hacia la médula
        u = (t * (1.5 if al else .5) + i / n) % 1
        ta.chispa(l, *punto(cu, u), 13 if al else 8, col)
    # alarma
    x, y = 300, 128
    on = al and math.sin(t * 26) > -.2
    if on:
        for a in range(200, 341, 28):
            u = math.cos(math.radians(a)), math.sin(math.radians(a))
            l.color(l.linea([(x + u[0] * 34, y + u[1] * 34), (x + u[0] * 47, y + u[1] * 47)], 2.4), (255, 226, 92))
    cup = l.elipse(x, y, 24, 27) & (PY < y + 2)
    l.color((l.elipse(x, y, 26.5, 29.5) & (PY < y + 4)), NEG)
    l.pinta(cup, C("6e1018 c8242c ff5a4a ffc0a8" if on else "4a1a24 7a2c38 a04a54 c87c80") if al or b < 21 else C("0f5a3a 1c9a62 5ae09a d0ffe0"), np.clip(.9 - np.hypot(PX - x + 8, PY - y + 14) / 34, 0, 1))
    l.color(l.caja(x - 31, y, x + 31, y + 14), NEG); l.pinta(l.caja(x - 29, y + 2, x + 29, y + 12), C("48566a 7a8a9e aebccb dfe8f0"), np.clip(1 - (PY - y) / 14, 0, 1))
    if al:
        l.a = np.clip(l.a * [1.05, .88, .88] + np.array([44, 0, 0]) * (.5 + .5 * math.sin(t * 26)) * d, 0, 255).astype(np.uint8)
    v = 14 + 24 * e
    for y, a in ((92, 90), (546, -90)):
        ta.flecha(l, 60, y + (8 if a > 0 else -8), a, v + 12, "8a1c1c ff5a46 ffc0a8" if al else "1c7a68 6ef0d8 d6fff4")
    ta.polvo(l, t, (255, 210, 220), 16, 6)
    return l


def _cara(animo):
    def f(t, c):
        l = ta.retrato(t, t / P, animo, SALA)
        for i in range(12):
            r = (t * (.24 + .02 * (i % 4)) + i * .29) % 1
            burbuja(l, (28 + i * 67) % 350, 660 - 680 * r, 5 + i % 4 * 2.4)
        if animo == "feliz":
            k = sua(t / P, 35.2, .5)
            ta.rigida(l, ta.pollito(1), 196, 198 - 30 * k + 4 * math.sin(t * 7), 0, 2.0 * k + .05)
        l2 = l.a * .86 + np.array([20, 110, 160]) * .14
        l.a = l2.astype(np.uint8)
        return l
    return f


_m = ta.Montaje(P, [(0, 5, "fuera"), (5, 12, "dentro"), (12, 14, "dolor"), (14, 15.9, "fuera"), (15.9, 18, "dentro"), (18, 26, "sensor"), (26, 33, "dentro"), (33, 35, "fuera"), (35, 37, "feliz"), (37, 40, "fuera")], _c,
                {"fuera": exterior, "dentro": interior, "sensor": sensor, "dolor": _cara("dolor"), "feliz": _cara("feliz")},
                [(5, 12, "ANATOMÍA"), (15.9, 25.98, "FISIOLOGÍA"), (25.98, 35, "BIOMECÁNICA")], (14, 15.6), 25,
                [(110, ROJO, None), (490, ROJO, None), (500, ROJO, None), (500, TEAL, None), (500, VERDE_L, None), (520, VERDE_L, None)])
escena, cartel = _m.escena, _m.cartel
