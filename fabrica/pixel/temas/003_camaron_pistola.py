"""Camarón pistola: la pinza se carga, dispara un chorro y la burbuja que se forma implota."""
import math

import numpy as np

from motor import *

IDEA = "El camarón pistola: la burbuja que dispara"
TITULO = "¿Un camarón que dispara burbujas? 🦐"
DESCRIPCION = ("El camarón pistola cierra su pinza tan rápido que lanza un chorro de agua (unos 90 km/h) y se forma una burbuja. El estruendo no es la pinza: es la burbuja al implotar.\n"
               "Va en cámara muy lenta: de verdad dura cerca de una milésima de segundo. ¿Qué abrimos la próxima?")
HASHTAGS = "#PorDentro #CamaronPistola #Animales #Ciencia #Shorts"
FUENTES = ["https://pubmed.ncbi.nlm.nih.gov/11586346/", "https://physicsworld.com/a/the-bubble-bursts-for-shrimps/", "https://arxiv.org/pdf/0712.2257"]
DUR = 32
DROP = (22, 28)
CORTES = (4, 5.5, 27.5, 28.5)
PULSO, CAJA = "gota", "caja"
SUBIDA = (14, 21.5)
AMBIENTE = (90, 600, [0, 14, 21.4, 21.5, 22, 22.1, 25, 27, 32], [.05, .05, .16, 0, 0, .3, .2, .05, .05])

EVENTOS = [
    (0.0, "Pipo flota y mira la pinza", "burbuja"),
    (0.5, "Pipo la toca", "tecla"),
    (1.0, "la pinza se abre", "resorte"),
    (1.5, "¡clac! Pipo sale empujado", "golpe"),
    (2.0, "zoom a la pinza", "barrido"),
    (4.0, "corte de la pinza", "corte"),
    (6.0, "se abre un paso", "engranaje"),
    (6.5, "se abre otro paso", "clic"),
    (7.0, "se abre otro paso", "engranaje"),
    (7.5, "queda abierta del todo", "clic"),
    (8.0, "brilla el tapón", "campana"),
    (9.0, "brilla el hueco", "campana"),
    (10.0, "el músculo tira", "estirar"),
    (11.0, "tira más", "estirar"),
    (12.0, "tira más", "estirar"),
    (13.0, "tira más y tiembla", "estirar"),
    (14.0, "aparece un cangrejo", "tope"),
] + [(14.5 + i / 2, "el cangrejo baja y la tensión sube", "burbuja") for i in range(13)] + [
    (21.0, "el cangrejo abre las pinzas", "tope"),
    (22.0, "¡dispara! El tapón entra en el hueco", "drop"),
    (22.5, "el chorro forma una burbuja", "splash"),
    (23.0, "la burbuja crece", "glup"),
    (23.5, "la burbuja crece más", "glup"),
    (24.0, "la burbuja tiembla", "burbuja"),
    (24.5, "se achica de golpe", "zap"),
    (25.0, "implota: luz y onda de choque", "golpe"),
    (25.5, "el cangrejo sale volando", "resorte"),
    (26.0, "el cangrejo da vueltas", "resorte"),
    (26.5, "desaparece", "pop"),
    (27.0, "Pipo festeja", "magia"),
    (27.5, "se cierra el corte", "corte"),
    (29.0, "Pipo se acerca otra vez", "burbuja"),
    (30.0, "mira la pinza", "burbuja"),
    (31.0, "se tienta", "gota"),
]
CARTELES = [
    (2.4, 4.4, ["PINZA", "GIGANTE"]),
    (8.0, 9.9, ["TAPÓN", "Y HUECO"]),
    (11.0, 13.0, ["SE CARGA"]),
    (22.6, 24.4, ["CHORRO", "A 90 KM/H"]),
    (25.1, 27.0, ["¡LA BURBUJA", "IMPLOTA!"]),
]
CAMARA = [(0, 135, 270, .95), (2, 135, 270, .95), (3.6, 112, 300, 1.5), (4.4, 112, 300, 1.5), (5.6, 135, 258, 1), (14, 135, 258, 1.04),
          (21.5, 132, 258, 1.08), (22.4, 135, 258, 1), (27.5, 135, 258, 1), (28.8, 135, 270, .95), (32, 135, 270, .95)]

CASCO = C("7a1f3d b8324a e8604c ffa27a")
MUSCULO = C("7c2348 c23a6b f56f95 ffc0cf")
CARNE = C("f2b8a0 ffd9c0")
ARENA = C("8a6a4a c79a62 f0cd8c ffe9b8")
MAR = C("08215c 0b4a96 1680c4 39bfe0 8cecf0")
CORAL = C("7b2a8c c04ac0 ff8ad0")
P = (135, 348)  # bisagra
FIJO = [(64, 356), (58, 304), (70, 256), (100, 220), (108, 226), (111, 262), (113, 300), (114, 334), (122, 356)]
MOVIL = [(151, 356), (156, 312), (146, 262), (117, 218), (110, 226), (113, 262), (116, 300), (118, 334), (121, 354)]
TAPON = [(116, 272), (98, 276), (89, 291), (98, 306), (118, 311)]
CAVIDAD = [(114, 267), (95, 272), (84, 291), (95, 311), (116, 316)]
PALMA = [(64, 354), (52, 386), (56, 432), (78, 462), (128, 462), (152, 430), (160, 386), (151, 354)]
BOCA = (110, 222)
BURB = (110, 192)


def gira(pts, g):
    c, s = math.cos(math.radians(g)), math.sin(math.radians(g))
    return [(P[0] + (x - P[0]) * c - (y - P[1]) * s, P[1] + (x - P[0]) * s + (y - P[1]) * c) for x, y in pts]


def encoge(pts, k):
    x0, y0 = sum(p[0] for p in pts) / len(pts), sum(p[1] for p in pts) / len(pts)
    return [(mez(x0, x, k), mez(y0, y, k)) for x, y in pts]


def estado(t):
    """Ángulo de la pinza (grados) y tensión del músculo (0-1)."""
    if t < 4:
        return 24 * sua(t, 1, .2) * (1 - sua(t, 1.5, .08)), 0
    if t < 22:
        g = escalones(t, 6, 8, 0, 46)
        ten = .55 * escalones(t, 10, 14, 0, 1) + .45 * escalones(t, 14, 21.5, 0, 1)
        if t < 21.5:
            g += ten * 1.6 * math.sin(t * 70)
        return g, ten
    return 46 * (1 - sua(t, 22, .1)), 1 - sua(t, 22, .3)


def fondo(l, t):
    X, Y = l.X, l.Y
    rayo = .1 * (np.sin((X + Y * .45) / 17 + math.sin(t * math.pi / 8)) > .55) * (Y < 400)
    l.pinta(np.ones_like(X, bool), MAR, np.clip(.92 - (Y - 10) / 480 + rayo, 0, 1), False)
    for i, (x, y, r) in enumerate(((20, 330, 46), (262, 352, 52), (215, 372, 34))):  # rocas lejanas
        l.pinta(l.elipse(x, y + 60, r, r * 1.5), C("0b2f6e 124a8c 1c68a8"), np.clip(.8 - (Y - y) / 110, 0, 1), False)
    for i, x in enumerate((8, 22, 236, 250, 264)):  # algas
        q = [(x + 7 * math.sin(t * math.pi / 2 + i + k * .7) * k / 6, 462 - k * (15 + 3 * (i % 3))) for k in range(8)]
        l.pinta(l.linea(q, [6 - k * .6 for k in range(8)]), VERDE, .3 + .12 * (i % 3))
    suelo = 446 + 5 * np.sin(X / 23) + 3 * np.sin(X / 9)
    l.pinta(Y > suelo, ARENA, np.clip(.85 - (Y - suelo) / 60, .1, 1) - .18 * (np.sin(X / 5 + Y / 3) > .86), False)
    l.color((Y > suelo) & (Y < suelo + 1.6), (255, 240, 200))
    for x, h in ((196, 34), (212, 48), (228, 30)):  # coral
        l.pinta(l.linea([(x, 462), (x - 3, 462 - h * .6), (x + 5, 462 - h)], [6, 5, 4]), CORAL, .6)
    for i in range(9):  # burbujas: suben con periodo de 4 s
        k = (t / 4 + i * .37) % 1
        x = (18 + i * 61) % 270 + 5 * math.sin(k * 12 + i)
        r = 2 + i % 3
        m = l.elipse(x, 450 - 440 * k, r + 1)
        l.color(m & ~l.elipse(x, 450 - 440 * k, r), (170, 236, 250))


def camaron(l, t, g):
    """Cuerpo del camarón, medio escondido detrás de su propia pinza."""
    y = 412 + 1.5 * math.sin(t * math.pi)
    for d in (-1, 1):  # antenas
        q = [(26 + d * 7, y - 24), (18 + d * 16, y - 60), (12 + d * 26 + 5 * math.sin(t * math.pi + d), y - 100)]
        l.pinta(l.linea(q, 1), CASCO, .9, False)
    for i in range(4):
        l.pinta(l.elipse(8 - i * 9, y + 14 + i * 7, 25 - i * 3, 21 - i * 2), CASCO, np.clip(.75 - (l.Y - y) / 70 - i * .06, 0, 1))
    l.pinta(l.elipse(26, y, 25, 22), CASCO, np.clip(.85 - (l.Y - y + 18) / 60, 0, 1))
    enojo = 1 if g > 2 else 0
    for x in (18, 38):
        l.pinta(l.linea([(x, y - 14), (x, y - 24)], 3), CASCO, .6)
        l.pinta(l.elipse(x, y - 28, 8.5), C("dfe6f7 ffffff"), .9)
        l.color(l.elipse(x + 3, y - 28 - 3 * enojo, 3.6), BORDE)
        l.color(l.elipse(x + 2, y - 30 - 3 * enojo, 1.1), (255, 255, 255))
    l.color(l.linea([(20, y + 3), (28, y + (6 if not enojo else 1)), (36, y + 3)], 1.2), BORDE)


def pinza(l, t, g):
    v = lambda x0: np.clip(.95 - (l.X - x0) / 90 - (l.Y - 230) / 420, .05, 1)
    movil = l.poli(gira(MOVIL, g)) | l.poli(gira(TAPON, g))
    l.pinta(l.poli(PALMA), CASCO, v(60))
    l.pinta(movil, CASCO, v(100))
    l.pinta(l.poli(FIJO), CASCO, v(55))
    for x, y, r in ((84, 382, 6), (108, 410, 8), (78, 424, 5), (132, 392, 5), (80, 300, 4), (76, 330, 5)):
        l.pinta(l.elipse(x, y, r, r * .8), CASCO, .95, False)
    l.pinta(l.elipse(*P, 7), LATON, .7)


def cangrejo(l, x, y, t, abre, ko=False, giro=0.0):
    ca, sa = math.cos(giro), math.sin(giro)
    r = lambda pts: [(x + a * ca - b * sa, y + a * sa + b * ca) for a, b in pts]
    for d in (-1, 1):
        for k in range(3):
            w = 3 * math.sin(t * 4 * math.pi + k * 2 + d)
            l.pinta(l.linea(r([(d * 14, 4), (d * (24 + k * 3), 2 + k * 5 + w), (d * (27 + k * 2), 11 + k * 4 + w)]), 1.8), GOMA, .4)
        l.pinta(l.linea(r([(d * 18, -2), (d * 34, 2)]), 3), GOMA, .6)
        l.pinta(l.poli(r([(d * 32, 8), (d * (31 - 2 * abre), 20 + 2 * abre), (d * 36, 14), (d * (43 + 3 * abre), 20 + 2 * abre), (d * 45, 6), (d * 38, -2)])), GOMA, .75)
    l.pinta(l.poli(r([(-22, -3), (-15, -12), (15, -12), (22, -3), (14, 10), (-14, 10)])), GOMA, np.clip(.9 - (l.Y - y + 12) / 34, 0, 1))
    for d in (-7, 7):
        ex, ey = r([(d, -4)])[0]
        if ko:
            for a in (-1, 1):
                l.color(l.linea([(ex - 4, ey - 4 * a), (ex + 4, ey + 4 * a)], 1), BORDE)
        else:
            l.pinta(l.elipse(ex, ey, 5), C("dfe6f7 ffffff"), .9)
            l.color(l.elipse(ex, ey + 2, 2.2), BORDE)
            l.color(l.linea([(ex - 5, ey - 6 + d * .3), (ex + 5, ey - 6 - d * .3)], 1.3), BORDE)
    if not ko:
        l.color(l.linea(r([(-6, 6), (0, 4), (6, 6)]), 1.1), BORDE)


def buzo(l, x, y, animo, t, mira=(0, 0), mano=None):
    pipo(l, x, y, animo, t, mira, mano)
    aro = l.elipse(x, y - 13, 41, 43)
    l.color(aro & ~l.elipse(x, y - 13, 39, 41), (205, 246, 255))
    l.color(l.linea(CURVA([((x - 31, y - 26), (x - 26, y - 44), (x - 12, y - 49))]), 1.4), (255, 255, 255))


def fuera(t, cam):
    l = Lienzo(cam)
    g, _ = estado(t)
    fondo(l, t)
    camaron(l, t, g)
    pinza(l, t, g)
    if 1.5 <= t < 2.1:  # burbujita del primer disparo
        k = sua(t, 1.5, .5)
        for i in range(8):
            a = i * math.pi / 4
            l.color(l.linea([(118 + math.cos(a) * 26 * k, 205 + math.sin(a) * 26 * k), (118 + math.cos(a) * 36 * k, 205 + math.sin(a) * 36 * k)], 1.5), (255, 246, 170))
    flota = 4 * math.sin(t * math.pi)
    x, y, animo, mira, mano = 212, 318, "normal", (-1, -.3), None
    if t < 4:
        empuja = sua(t, 1.5, .25)
        x += 16 * empuja
        if .3 < t < 1.5:
            q = sua(t, .3, .2)
            mano = (mez(186, 150, q), mez(330, 292, q))
        animo = "susto" if t >= 1 else "normal"
    elif t < 32:
        vuelve = escalones(t, 29, 31, 0, 1)
        x += 16 * (1 - vuelve)
        animo = "feliz" if t < 29 else "normal"
    buzo(l, x, y + flota, animo, t, mira, mano)
    return l


def dentro(t, cam):
    l = Lienzo(cam)
    X, Y = l.X, l.Y
    fondo(l, t)
    camaron(l, t, 9)
    oscurecer(l)
    g, ten = estado(t)
    mp = l.poli(PALMA)
    # cáscara cortada y hueco interior
    l.pinta(mp, CASCO, .55)
    hueco = l.poli(encoge(PALMA, .86))
    l.color(hueco, HUECO)
    # músculos: el grande cierra, el chico abre y la mantiene trabada
    ac, ab = gira([(121, 362), (151, 362)], g)
    grosor = 17 + 7 * ten
    grande = l.linea([(86, 446), (mez(86, ac[0], .5) - 6, 404), (ac[0] - 4, ac[1] + 8), ac], [grosor, grosor + 3, 9, 4])
    chico = l.linea([(140, 444), (147, 410), ab], [8, 10 - 2 * ten, 4])
    fib = lambda m: .5 + .25 * (np.floor((X - Y * .25) / 3) % 2) + ten * .3 * math.sin(t * 40) ** 2
    l.pinta(grande & (hueco | (Y < 356)), MUSCULO, np.clip(fib(grande) * (.75 + .4 * ten), 0, 1))
    l.pinta(chico & (hueco | (Y < 356)), C("6b3aa8 9a63e0 d0aaff"), fib(chico))
    # dedo fijo con el hueco
    fijo = l.poli(FIJO)
    l.pinta(fijo, CASCO, np.clip(.9 - (X - 58) / 90, .2, 1))
    l.pinta(l.poli(encoge(FIJO, .8)) & fijo, CARNE, .5, False)
    cav = l.poli(CAVIDAD)
    l.pinta(cav, AGUA, .45 + .2 * np.sin(Y / 3 - t * 2 * math.pi))
    # dedo móvil con el tapón
    movil = l.poli(gira(MOVIL, g))
    tapon = l.poli(gira(TAPON, g))
    l.pinta(tapon, LATON, .8)
    l.pinta(movil, CASCO, np.clip(.9 - (X - 100) / 110, .25, 1))
    l.pinta(l.poli(gira(encoge(MOVIL, .78), g)), CARNE, .5, False)
    l.pinta(l.elipse(*P, 8), LATON, .8)
    l.color(l.elipse(*P, 3), BORDE)
    for ini, m in ((8, tapon), (9, cav)):  # se iluminan cuando los nombra el cartel
        if ini <= t < ini + 1 and int((t - ini) * 8) % 2 == 0:
            l.color(m, (255, 255, 235))
    if 10 <= t < 21.5:  # flechas de fuerza, una por golpe
        k = (t * 2) % 1
        for i in range(1 + int(ten * 3)):
            y = 432 - 14 * i + 7 * k
            l.color(l.linea([(80, y), (87, y + 6), (94, y)], 1.6), (255, 240, 150))
    # cangrejo
    if 14 <= t < 27:
        baja = .5 * sua(t, 14, .25) + .5 * escalones(t, 14.5, 21, 0, 1)
        x, y, giro = 112 + 9 * math.sin(t * math.pi), mez(20, 142, baja), 0
        if t >= 21:
            x = mez(x, 112, sua(t, 21, .3)) if t < 21.5 else 112
        if t >= 25:
            v = max(t - 25.1, 0)
            x, y, giro = 112 + 118 * v, 142 + 30 * v * v, v * 7
        cangrejo(l, x, y, t if not 21.5 <= t < 22 else 21.5, 1 + 2.5 * sua(t, 21, .2), t >= 25, giro)
    # disparo
    if 22 <= t < 24.5:
        ancho = 9 * (1 - sua(t, 23.2, 1.2)) + 1
        alto = 62 * sua(t, 22, .25)
        chorro = (np.abs(X - BOCA[0]) < ancho * (.5 + (BOCA[1] - Y) / 90)) & (Y < BOCA[1]) & (Y > BOCA[1] - alto)
        corriente(l, chorro, t, 0, -1, 260)
    if 22.5 <= t < 25:
        r = 4 + 22 * (escalones(t, 22.5, 24, 0, 1)) - 23 * sua(t, 24.5, .48)
        if t >= 24:
            r += 1.6 * math.sin(t * 50)
        r = max(r, 2)
        bx, by = BURB
        rx = r * (1 + .1 * math.sin(t * 9))
        l.pinta(l.elipse(bx, by, rx, r), C("7ad8f0 c8f6ff ffffff"), np.clip(.2 + np.hypot(X - bx, Y - by) / r * .8, 0, 1))
        l.color(l.elipse(bx - r * .4, by - r * .4, r * .2), (255, 255, 255))
        if t >= 24.5:
            for i in range(10):  # el agua aprieta hacia adentro
                a, q = i * math.pi / 5, 40 - 20 * ((t * 3) % 1)
                l.color(l.linea([(bx + math.cos(a) * q, by + math.sin(a) * q), (bx + math.cos(a) * (q + 8), by + math.sin(a) * (q + 8))], 1.3), (150, 232, 255))
    if 25 <= t < 27:
        bx, by = BURB
        d = np.hypot(X - bx, Y - by)
        for i in range(3):  # ondas de choque
            q = (t - 25 - i * .25) * 210
            if q > 0:
                l.color(np.abs(d - q) < 3.4 - i, ((255, 250, 200), (120, 226, 255), (80, 150, 240))[i])
        if t < 25.6:
            k = 1 - sua(t, 25, .6)
            an = np.arctan2(Y - by, X - bx)
            l.pinta(d < 70 * k * (.34 + .66 * np.abs(np.cos(an * 4 + .3)) ** 7), FUEGO, np.clip(1.15 - d / 60, 0, 1), False)
            l.color(d < 20 * k, (255, 255, 255))
        if t < 25.12:
            l.a = (l.a * .3 + 178).astype(np.uint8)
    # Pipo mira desde abajo
    if t < 14:
        animo, mira = "normal", (-1, -.6)
    elif t < 25:
        animo, mira = "panico" if t < 21.5 or t >= 22 else "susto", (-.8, -1)
    else:
        animo, mira = "feliz" if t >= 26 else "susto", (-.8, -1)
    salto = 10 * abs(math.sin((t - 26) * 2 * math.pi)) if t >= 26 else 0
    buzo(l, 218, 392 - salto + 3 * math.sin(t * math.pi), animo, t if not 21.5 <= t < 22 else 21.5, mira)
    return l


def escena(t, cam, interior):
    return dentro(t, cam) if interior else fuera(t, cam)
