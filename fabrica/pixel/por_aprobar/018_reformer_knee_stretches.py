"""Knee stretches en reformer de madera con una torre de vasos sobre la espalda: si la espalda se mueve, se cae todo."""
import math
from functools import lru_cache

import numpy as np

import taller as ta
import tejidos as tj
from taller import GRIS, NEG, ROJO, TEAL, VERDE_L
from tejidos import Placa, R
from motor import *

LIENZO = (360, 640, 3)
TITULO = "¿Tu espalda aguanta la torre de vasos? 🥛 Knee stretches"
DESCRIPCION = ("Las piernas van y vienen, la espalda ni se entera. Si la cintura se mueve con las rodillas, se cae todo.\n"
               "Esquema simplificado: los tiempos de la señal están en cámara lenta y no todas las personas activan igual. No lo pruebes con vasos de vidrio. Si duele, frená y consultá a un profesional.")
HASHTAGS = "#PorDentro #Pilates #Reformer #Core #Shorts"
FUENTES = ["https://pubmed.ncbi.nlm.nih.gov/9493770/", "https://pubmed.ncbi.nlm.nih.gov/18448877/", "https://pmc.ncbi.nlm.nih.gov/articles/PMC1315330"]
IDEA = "Knee stretches con una torre de vasos sobre la espalda"
BPM = 120
P = .5
DUR = 64 * P
DROP = (40 * P, 52 * P)
CORTES = (-2, -1, DUR + 1, DUR + 2)
PULSO, CAJA, AMBIENTE = "tic", "golpe", None
SUBIDA = (27 * P, 39 * P)
SACUDIDA = .5
_e = [(0, "tiembla la torre", "cristal"), (1, "se mueve la espalda", "resorte"), (2, "se inclina", "estirar"), (3, "cae el primero", "soplido"), (4, "caen dos", "splash"), (5, "caen todos", "splash"), (6, "se acerca", "barrido"),
      (7, "corte: la cintura por dentro", "corte"), (8, "etiqueta", "tecla"), (9, "se hunde", "zap"), (10, "sube", "resorte"), (11, "se hunde", "zap"), (12, "etiqueta: dormido", "tecla"), (13, "se hunde", "zap"), (14, "sube", "resorte"), (15, "se hunde", "zap"),
      (17, "cara de dolor", "splash"), (18, "gota", "gota"), (20, "rebobina", "cadena"), (21, "vuelven los vasos", "cadena"), (23, "torre lista", "campana"), (24, "se enciende el abdomen", "laser"), (25, "firme", "tope"), (26, "se acerca", "barrido"),
      (27, "entramos a los nervios", "corte"), (28, "sale la señal", "zap"), (29, "etiqueta", "tecla"), (30, "abdomen", "clic"), (31, "pierna", "clic"), (32, "sale otra", "zap"), (33, "abdomen", "clic"), (34, "pierna", "clic"), (35, "otra", "zap"), (36, "abdomen", "clic"), (37, "pierna", "clic"), (38, "listas", "magia"),
      (40, "empuja a toda velocidad", "drop")]
_e += [(b, "sube de nivel" if b in (44, 48) else "empuja" if b % 2 == 0 else "vuelve", "magia" if b in (44, 48) else "estirar" if b % 2 == 0 else "soplido") for b in range(41, 52)]
_e += [(52, "por fuera: ni una gota", "campana"), (53, "vuelve", "soplido"), (54, "empuja", "estirar"), (55, "vuelve", "soplido"), (56, "empuja", "estirar"), (57, "cara feliz", "pop"), (58, "gota quieta", "campana"), (60, "otra vez", "barrido"), (61, "se afloja", "resorte"), (62, "tiembla", "campana"), (63, "se mueve", "resorte")]
_e = [(b, q, "campana" if s == "cristal" else s) for b, q, s in _e]
EVENTOS = [(b * P, q, s) for b, q, s in _e]
CARTELES = [(.2 * P, 5.9 * P, ["¿AGUANTA?", "¡SE CAE TODO!"]), (8 * P, 11.9 * P, ["LA CINTURA", "SE MUEVE"]), (12 * P, 16.9 * P, ["ABDOMEN", "DORMIDO"]),
            (29 * P, 38.9 * P, ["EL ABDOMEN", "ARRANCA ANTES"]), (41 * P, 51.9 * P, ["PIERNAS SÍ,", "ESPALDA NO"]), (57 * P, 60.1 * P, ["NI UNA", "GOTA"])]
G = (170, 342, 1.12)
_c = [(0, *G), (2.4, *G), (3.4, 184, 326, 1.5), (5, 184, 340, 1.5), (6.2, 176, 352, 1.6), (6.6, 172, 356, 1.7), (7, 172, 358, 1.8), (7.01, 180, 378, 1.45), (12, 178, 378, 1.55), (17, 176, 376, 1.65), (17.01, 180, 320, 1), (20, 180, 320, 1), (20.01, *G), (23.9, *G),
      (23.91, 186, 346, 1.36), (25.4, 184, 352, 1.5), (26, 176, 364, 2.0), (27, 170, 376, 7), (27.01, 180, 320, 1), (40, 180, 320, 1), (40.01, 172, 356, 1.32), (43.99, 172, 356, 1.38), (44, 140, 372, 1.62), (47.99, 142, 370, 1.68), (48, 176, 344, 1.3), (52, 176, 342, 1.36), (52.01, *G), (57, *G), (57.01, 180, 320, 1), (60, 180, 320, 1), (60.01, *G), (64, *G)]
CAMARA = [(b * P, x, y, z) for b, x, y, z in _c]


@lru_cache(1)
def SALA():
    return ta.estudio("4a2030 6a2e3e 8c4250 ac5c62 c87c78", "3a1826", "2a5a8c 4c8cc0 86c0dc c8e8e0 fff0c0 ffdc94", "fff4c0 fffdf0", 27, "4a2a14 6e4220 966034 bc8450 dcac78")


def MUSICA(k):
    p = k.p
    ac = [(0, 4, 7), (-3, 0, 4), (-5, -1, 2), (-7, -3, 0)]
    for g in range(64):
        t = g * p
        if g == 39:
            continue
        c, drop, micro = ac[g // 4 % 4], 40 <= g < 57, 27 <= g < 39
        k.nota(t, c[0] - 5 + (7 if g % 2 else 0), .2, .5 if drop else .34, "tuba")
        k.pon(t + p / 2, "tic", .45 if drop else .25)
        if drop:
            k.pon(t, "latido", .9)
            if g % 2:
                k.pon(t, "caja", .5)
        esc = (0, 2, 4, 7, 9, 12, 9, 7)
        for j in range(4 if drop else 2):         # copitas afinadas, cada vez más rápidas
            n = 4 if drop else 2
            if micro and j == 0 and g % 3:
                continue
            k.nota(t + j * p / n, 19 + esc[(g * (3 if drop else 1) + j * 2) % 8], .18, .17 if drop else .13)
        if g % 4 == 0:
            for x in c:
                k.nota(t, x + 7, (4 if g != 36 else 3) * p, .07, "colchon")


# ---------- Movimiento ----------
def suelta(b):
    """Cuánto acompaña la espalda a las piernas (0 = quieta)."""
    if b < 20:
        return .35 + .65 * sua(b, 0, 2)
    return 1 - sua(b, 20, 2.5) if b < 60 else .35 * sua(b, 60, 3)


def esqueleto(b):
    e = .5 - .5 * math.cos(b * math.pi)          # las rodillas empujan y vuelven
    m = suelta(b)
    dx = -58 * e
    w = m * math.sin(b * math.pi - .6)
    S = (226, 365 + 6 * w)
    C_ = (129, 361 - 9 * w)
    K = (165 + dx, 433)
    T = (K[0] - 75, 438)
    return dict(ej=tj.eje(S, C_, K, T, 3 + 13 * m * (.5 + .5 * math.sin(b * math.pi)) - 6 * m), S=S, C=C_, K=K, T=T, dx=dx, m=m, w=w, e=e, cab=(S[0] + 30, S[1] + 6 + 4 * w, 66 + 8 * w))


# ---------- La torre de vasos ----------
AN, AL = 21, 25
PISOS = {n: [((j - (n - f - 1) / 2) * (AN + 1), f) for f in range(n) for j in range(n - f)] for n in (3, 4, 5)}
TAM = {3: 1, 4: .88, 5: .78}


def nivel(b):
    """Pisos de la torre: en el final cada nivel suma uno."""
    return 3 if b < 44 or b >= 60 else 4 if b < 48 else 5

CAE = (4.5, 4.9, 5.2, 4.0, 3.7, 3.0)
VX = (-30, 12, 34, -24, 30, 26)


@lru_cache(1)
def _recta():
    """Inclinación de la espalda quieta: ahí la bandeja tiene que quedar a nivel."""
    ej = tj.eje((226, 365), (129, 361), (165, 433), (90, 438), 3)
    a, z = tj.lugar(ej, 26, -21.5), tj.lugar(ej, 70, -19.5)
    return math.atan2(a[1] - z[1], a[0] - z[0])


def bandeja(ej):
    """Centro e inclinación de la bandeja, apoyada en la espalda."""
    a, z = tj.lugar(ej, 26, -21.5), tj.lugar(ej, 70, -19.5)
    return ((a[0] + z[0]) / 2, (a[1] + z[1]) / 2 - 1.5), math.atan2(a[1] - z[1], a[0] - z[0]) - _recta()


def vaso(l, x, y, a, seco=False, z=1.0):
    """Vaso con base en (x, y), girado a radianes; el agua queda siempre horizontal."""
    c, s = math.cos(a), math.sin(a)
    q = lambda u, v: (x + z * (u * c - v * s), y + z * (u * s + v * c))
    fuera = l.poli([q(-7.6, 0), q(-9.6, -AL + 1), q(9.6, -AL + 1), q(7.6, 0)])
    dentro = l.poli([q(-6.4, -1.8), q(-8.2, -AL + 2.4), q(8.2, -AL + 2.4), q(6.4, -1.8)])
    g = tj._crece(fuera, 1)
    l.color(g, NEG)
    l.a[fuera] = (226, 244, 250)
    l.a[dentro] = (l.a[dentro] * .3 + np.array([96, 130, 150]) * .7).astype(np.uint8)
    if not seco:
        cy = q(0, -AL * .74)[1]
        ag = dentro & (l.Y > cy)
        l.pinta(ag, C("1c6cb0 2f98dc 62c4f4 a8ecff"), np.clip(.85 - (l.Y - cy) / 24 / z - (l.X - x + 8) / 60, 0, 1), False)
        l.color(dentro & (np.abs(l.Y - cy) < .8), (226, 252, 255))
    l.color(l.linea([q(-6, -AL + 5), q(-5, -5)], .8), (255, 255, 255))


def torre(l, b, ej, limite=600):
    (x0, y0), a = bandeja(ej)
    c, s = math.cos(a), math.sin(a)
    q = lambda u, v: (x0 + u * c - v * s, y0 + u * s + v * c)
    l.color(l.linea([q(-36, 0), q(36, 0)], 3.4), NEG)
    l.pinta(l.linea([q(-36, 0), q(36, 0)], 2.2), C("8a5a1c d99a2e ffd96b fff2b8"), np.clip(.8 - (l.Y - y0 + 3) / 9 + .1 * np.sin(l.X), 0, 1), False)
    inc = a * 1.4 + (.10 * math.sin(b * math.pi * 1.0) * suelta(b) if b < 6 else 0)      # la torre exagera cada movimiento
    n = nivel(b)
    z = TAM[n]
    for i, (u, f) in enumerate(PISOS[n]):
        px, py = q(u * z + inc * 34 * f, -2.6 - f * (AL + .4) * z)
        an = a + inc * .5 * f
        if b < 23.5:
            t0 = CAE[i]
            d = b - t0 if b < 20 else (1 - sua(b, 20, 2.8)) * 3
            if d > 0:
                px += VX[i] * d
                py += -26 * d + 46 * d * d
                an += (.9 if VX[i] > 0 else -.9) * d
                if b < 20 and py > 440:
                    k = (py - 440) / 90
                    if k < 1:            # salpica contra el carro
                        for j in range(9):
                            g = -math.pi * (j + .5) / 9
                            l.color(l.elipse(px + 34 * k * math.cos(g), 442 + 34 * k * math.sin(g) + 30 * k * k, 2.6 * (1 - k) + .4), (128, 214, 250))
                    continue
                if py > limite:
                    continue
                for j in range(5):       # agua que se derrama
                    l.color(l.elipse(px + 9 * math.sin(j * 2 + b * 3), py - AL - 4 - 5 * j * min(d, 1), 2.2 - .3 * j), (128, 214, 250))
        vaso(l, px, py, an, b < 20 and b - CAE[i] > .5 and b < 20, z)


@lru_cache(1)
def _marco():
    return ta.bastidor("madera", -60, 340)


@lru_cache(1)
def _carro():
    return ta.carro("madera", False)


def maquina(l, dx, oscuro=False):
    k = dict(tono=ta.noche) if oscuro else {}
    tj.pega(l, "fondo", _marco, **k)
    ta.resortes(l, 214 + dx, 326, 4, oscuro)
    with ta.corrido(l, dx):
        tj.pega(l, "fondo", _carro, **k)
    ta.barra_pies(l, "madera", y=424, oscuro=oscuro)


def _pie(l, T, dentro):
    tj.pega(l, "pie", (dentro,), *T, 172)


def exterior(t, cam):
    l = Lienzo(cam)
    b = t / P
    h = esqueleto(b)
    S, m = h["S"], h["m"]
    tj.pega(l, "fondo", SALA)
    maquina(l, h["dx"])
    ta.sombra(l, h["K"][0] - 34, 448, 62)
    _pie(l, h["T"], False)
    M, i, s, v = ta.lamina(l, h["ej"], "piel")
    if m > .6:
        x, y = tj.lugar(h["ej"], 78, -8)
        z = l.elipse(x, y, 21, 12) & M
        ta.rojo(l, z, .3 + .4 * abs(h["w"]))
    torre(l, b, h["ej"])
    mal = b < 20 or b > 62.5
    an = "dolor" if mal and b > .0 else "foco" if b < 55 or b > 60 else "feliz"
    ta.cuello(l, h["ej"], h["cab"])
    tj.pega(l, "cara", (an, 0), *h["cab"], .86)
    ta.lamina(l, ta.eje_libre([(S[0] - 1, S[1] + 2), (S[0] + 24, S[1] + 38), (286, 424)], 108), "brazo")
    if mal and 2 < b < 20:
        ta.gotas(l, S[0] + 34, S[1] - 12, b)
    if 40 < b < 60:
        (x, y), a = bandeja(h["ej"])
        for j in (-1, 1):            # la torre, clavada en su lugar
            l.color(l.linea([(x + j * 46, y - 4), (x + j * 46, y - 100)], 1.7), NEG)
            l.color(l.linea([(x + j * 46, y - 4), (x + j * 46, y - 100)], .9), VERDE_L)
    ta.reflejo(l)
    ta.polvo(l, t, (255, 236, 200), 28, 5)
    return l


def interior(t, cam):
    b = t / P
    h = esqueleto(b)
    ej, m, S = h["ej"], h["m"], h["S"]
    mal = m > .5
    l = Lienzo(cam)
    ta.fondo_corte(l, t)
    maquina(l, h["dx"], True)
    act = 0 if mal else sua(b, 23.9, 1.2) * (.65 + .35 * math.cos(b * math.pi * 2))
    ta.lamina(l, ta.eje_libre([(S[0] - 1, S[1] + 2), (S[0] + 24, S[1] + 38), (286, 424)], 108), "brazo_d")
    cab = h["cab"]
    ta.cabeza_rx(l, ej, cab, "dolor" if mal else "foco", .3 if mal else .5 + .5 * math.exp(-(b % 2) * 2))
    _pie(l, h["T"], True)
    M, i, s, v = ta.lamina(l, ej, "dentro")
    rec = M & (i == 6)
    ta.aura(l, M, (200, 40, 40) if mal else (40, 170, 150), .5 if mal else .3 + .4 * act)
    if mal:
        ta.apaga(l, rec)
        for j, (x, y) in enumerate(tj.LUMBARES):
            c = tj.lugar(ej, x, y - 3)
            z = l.elipse(*c, 6.5, 7.5) & M
            ta.rojo(l, z, (.35 + .65 * abs(h["w"])) * np.clip(1.2 - np.hypot(l.X - c[0], l.Y - c[1]) / 7, 0, 1)[z])
            ta.chispa(l, *tj.lugar(ej, x + 2, y - 7), 1 + 3.4 * abs(h["w"]), (255, 92, 60))
        x, y = tj.lugar(ej, 74, 30)
        f = 1 if math.cos(b * math.pi - .6) > 0 else -1
        ta.flecha(l, x, y + 12 - 14 * (f < 0) + 8 * h["w"], 90 * f, 28, "8a1c1c ff5a46 ffc0a8")
    else:
        ta.brillo(l, rec, act)
        ta.brillo(l, M & (i == 4), .5 * act)
        faja = M & (v > 2) & (s > 50) & (s < 92)          # el transverso, como una faja
        r = np.clip(np.sin(s * 1.1) * 2 - 1, 0, 1)
        ta.brillo(l, faja, .7 * act * r[faja], (20, 90, 76), .1)
        ta.brillo(l, M & ((i == 9) | (i == 3)), .5 * (.5 + .5 * math.sin(b * math.pi)))
        q = [tj.lugar(ej, x, -15.5) for x in np.linspace(12, 82, 14)]
        l.color(l.linea(q, 1.8), NEG); l.color(l.linea(q, 1.0), VERDE_L)
        k = ((b + 1) % 2) / 2            # primero la orden al abdomen, después a la pierna
        med = [(12, -12), (30, -12.4), (52, -12)]
        ta.senal(l, ta.ruta(ej, cab, med + [(60, -4), (66, 8), (72, 13)]), min(k * 2, 1), TEAL, 1.1)
        if k > .22:
            ta.senal(l, ta.ruta(ej, cab, med + [(84, -9), (100, 0), (120, 7), (140, 9)]), min((k - .22) * 1.6, 1), (255, 206, 84), 1.0)
        if b >= 40:            # las piernas, a toda velocidad
            f = 1 if math.sin(b * math.pi) > 0 else -1
            ta.flecha(l, h["K"][0] - 12 * f, h["K"][1] + 24, 180 if f > 0 else 0, 38)
    torre(l, b, ej)
    return l


# ---------- La carrera de señales: abdomen contra pierna ----------
@lru_cache(1)
def _pistas():
    p = Placa(-10, -10, 370, 650, 3, 62)
    X, Y = p.X, p.Y
    p.pon(np.ones(X.shape, bool), R("0a1220 101f34 183250"), np.clip(.3 + .6 * p.ruido(14), 0, 1), 0)
    for k in range(26):             # tejido de fondo
        rg = np.random.default_rng(k)
        x, y = rg.uniform(0, 360), rg.uniform(60, 640)
        q = p.tubo([(x, y), (x + rg.uniform(-60, 60), y + 60), (x + rg.uniform(-80, 80), y + 130)], .9)
        p.pon(q, R("1c3a58"), 0, 0)
    for x0 in (96, 264):
        p.conducto([(x0, y) for y in range(178, 402, 6)], 4.2, R("7a5410 c8922a f4cc62 ffeaa4"))
        for y in range(196, 380, 48):          # vainas de mielina
            q = p.forma([(x0 - 10, y), (x0 - 17, y + 8), (x0 - 17, y + 32), (x0 - 10, y + 40), (x0 + 10, y + 40), (x0 + 17, y + 32), (x0 + 17, y + 8), (x0 + 10, y)])
            p.pon(q, R("5a4a7c 9a86c0 d4c4ec fff6ff"), np.clip(p.luz(q, 13) + .1 * np.sin(Y * .9), 0, 1), 1.4)
            for d in (-9, -3, 3, 9):
                p.pon(q & (np.abs(X - x0 - d) < .5), R("7a68a4"), 0, 0)
        rg = np.random.default_rng(int(x0))
        for g in range(-170, 175, 38):         # dendritas
            if 60 < g < 120:
                continue
            r1, r2 = rg.uniform(44, 60), rg.uniform(66, 84)
            a1, a2 = g + rg.uniform(-10, 10), g + rg.uniform(-22, 22)
            o = (x0, 150)
            p.pon(p.tubo([o, ta.tj_polar(o, g, 28), ta.tj_polar(o, a1, r1), ta.tj_polar(o, a2, r2)], [9, 6, 3, 1.4]), R("5c3a7c 9464bc cca0ec f0dcff"), np.clip(.8 - (Y - 90) / 150, 0, 1), 1.2)
            p.pon(p.tubo([ta.tj_polar(o, a1, r1 * .8), ta.tj_polar(o, a1 + 24, r1 + 14)], [2.6, 1.2]), R("5c3a7c 9464bc cca0ec"), .6, .8)
        q = p.forma([(x0 - 30, 150), (x0 - 20, 124), (x0, 116), (x0 + 22, 126), (x0 + 30, 152), (x0 + 14, 174), (x0, 190), (x0 - 14, 174)])
        p.pon(q, R("5c3a7c 9464bc cca0ec f0dcff"), np.clip(p.luz(q, 22) + .1 * (p.ruido(2) - .5), 0, 1), 1.6)
        n = p.elipse_(x0, 148, 11, 11)
        p.pon(n, R("3a1c66 5c38a0 8c6cd4"), p.luz(n, 10), 1.2)
        p.pon(p.elipse_(x0 - 2, 146, 4, 4), R("e8d8ff"), 0, .6)
        for d in (-34, -17, 0, 17, 34):        # llegada al músculo
            p.conducto([(x0, 394), (x0 + d * .5, 410), (x0 + d, 424)], [3, 2.4, 1.8], R("7a5410 c8922a f4cc62 ffeaa4"))
    for x0, sem in ((96, 1), (264, 2)):
        for j in range(5):
            x = x0 - 48 + 24 * j
            q = p.forma([(x - 9, 424), (x - 13, 450), (x - 13, 496), (x - 9, 522), (x + 9, 522), (x + 13, 496), (x + 13, 450), (x + 9, 424)]) if sem == 2 else p.forma([(x - 12, 424), (x - 12, 522), (x + 12, 522), (x + 12, 424)])
            p.fibras(q, (x, 420), (x, 526), R("4a1226 7c2038 b23a4c dc6a68 ffa894"), paso=2.4, luz=8, semilla=sem * 10 + j)
            for y in range(430, 522, 11):
                p.pon(q & (np.abs(Y - y) < 1.2), R("f4c8c8"), 0, 0)
    return p


def carrera(t, cam):
    l = Lienzo((180, 320, 1))
    b = t / P
    ta.muestra(l, _pistas(), PX, PY)
    ini, dur = (28, 4) if b < 32 else (32, 3) if b < 35 else (35, 3)
    f = (b - ini) / dur
    if b < 28:
        f = -1
    for x0, a, c in ((96, .02, TEAL), (264, .32, (255, 206, 84))):
        k = (f - a) / .40
        if b >= 38:
            k = 1.05
        if 0 < k < 1:
            y = mez(140, 420, k)
            z = (np.abs(PX - x0) < 19) & (PY < y) & (PY > y - 90)
            w = np.clip(1 - (y - PY[z]) / 90, 0, 1)[:, None]
            l.a[z] = np.clip(l.a[z] * (1 - .5 * w) + np.array(c) * .75 * w, 0, 255).astype(np.uint8)
            if y > 190:
                ta.chispa(l, x0, 192 + 48 * round((y - 192) / 48), 22, c)      # salta de nudo en nudo
            else:
                ta.aura(l, np.hypot(PX - x0, PY - 150) < 26, c, 1.3, 14)
            ta.chispa(l, x0, y, 14, (255, 255, 255))
        if k >= 1:
            g = math.exp(-(k - 1) * .5)
            z = (np.abs(PX - x0) < 62) & (PY > 422) & (PY < 524)
            z &= (l.a[..., 0] > 60)
            ta.brillo(l, z, g, tuple(int(q * .42) for q in c), .3)
            for j in range(5):
                ta.chispa(l, x0 - 48 + 24 * j, 426, 11 * g * (.7 + .3 * math.sin(t * 20 + j)), c)
    if b >= 28:
        for x0, n, a, c in ((96, "1°", .42, TEAL), (264, "2°", .72, (255, 206, 84))):
            if f >= a:
                tj.rotulo(l.a, x0 + 1, 486, n, 3, c, 2)
    for x, n, c in ((96, "ABDOMEN", TEAL), (264, "PIERNA", (255, 206, 84))):
        tj.rotulo(l.a, x, 465, n, 2, (255, 255, 255), 2)
    ta.polvo(l, t, (170, 220, 255), 22, 6)
    return l


_m = ta.Montaje(P, [(0, 7, "fuera"), (7, 17, "dentro"), (17, 20, "dolor"), (20, 23.9, "fuera"), (23.9, 27, "dentro"), (27, 40, "carrera"), (40, 52, "dentro"), (52, 57, "fuera"), (57, 60, "feliz"), (60, 64, "fuera")], _c,
                {"fuera": ta.pulido(exterior), "dentro": ta.pulido(interior, .7), "carrera": ta.pulido(carrera), "dolor": lambda t, c: ta.retrato(t, t / P, "dolor", SALA), "feliz": lambda t, c: ta.retrato(t, t / P, "feliz", SALA)},
                [(7, 17, "ANATOMÍA"), (23.9, 39.98, "FISIOLOGÍA"), (39.98, 57, "BIOMECÁNICA")], (20, 23.4), 39,
                [(116, ROJO, None), (510, ROJO, lambda t: tj.lugar(esqueleto(t / P)["ej"], 74, -8)), (510, GRIS, lambda t: tj.lugar(esqueleto(t / P)["ej"], 66, 13)),
                 (562, TEAL, None), (520, VERDE_L, None), (520, VERDE_L, None)])
escena = _m.escena


def cartel(a, t, carteles):
    _m.cartel(a, t, carteles)
    b = t / P
    if 40 <= b < 57:                 # como en un juego: cada nivel, una torre más alta
        n = nivel(b) - 2
        k = max(0, 1 - (b - (40, 44, 48)[n - 1]) * 1.5)
        tj.rotulo(a, 292, 58 - int(6 * k), "NIVEL %d" % n, 3 if k > .4 else 2, (255, 255, 255) if k > .4 else (255, 214, 90), 2)
