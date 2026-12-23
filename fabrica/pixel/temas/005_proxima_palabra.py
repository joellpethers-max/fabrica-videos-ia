"""Cómo elige una IA la próxima palabra: bloques, probabilidades, temperatura y vuelta a empezar."""
import math

import numpy as np

from motor import *

IDEA = "Cómo elige una IA la próxima palabra (ChatGPT por dentro)"
TITULO = "¿Cómo elige la IA cada palabra? 🤖"
DESCRIPCION = ("Una IA de texto no busca frases hechas: calcula qué tan probable es cada palabra, elige una, la suma y vuelve a empezar.\n"
               "Los números son un ejemplo y en realidad usa pedacitos de palabras (tokens). Con más \"temperatura\" elige cosas más raras.")
HASHTAGS = "#PorDentro #InteligenciaArtificial #IA #ComoFunciona #Shorts"
FUENTES = ["https://sebastianraschka.com/faq/docs/temperature-topk-topp-sampling.html", "https://arxiv.org/pdf/2402.05201"]
DUR = 32
DROP = (22, 28)
CORTES = (4, 5.5, 27.5, 28.5)
PULSO, CAJA = "tecla", "caja"
SUBIDA = (14, 21.5)
AMBIENTE = (80, 500, [0, 14, 21.4, 21.5, 22, 22.1, 28, 32], [.03, .04, .2, 0, 0, .06, .03, .03])

EVENTOS = [
    (0.0, "la pantalla dice EL GATO TOMA", "tecla"),
    (0.5, "piensa", "tic"),
    (1.0, "piensa más", "tic"),
    (1.5, "responde CEMENTO y Pipo se espanta", "golpe"),
    (2.0, "zoom a la pantalla", "barrido"),
    (4.0, "se abre la máquina", "corte"),
    (6.0, "entra EL", "engranaje"),
    (6.5, "entra GATO", "engranaje"),
    (7.0, "entra TOMA", "engranaje"),
    (7.5, "se prende la máquina", "motor"),
    (8.0, "se cruzan las palabras", "laser"),
    (9.0, "se cruzan otra vez", "laser"),
    (10.0, "sube la barra de LECHE", "resorte"),
    (10.5, "sube la de AGUA", "resorte"),
    (11.0, "sube la de MATE", "resorte"),
    (11.5, "sube la de CEMENTO", "resorte"),
    (12.0, "aparece la aguja", "metal"),
    (13.0, "la aguja prueba", "tic"),
    (14.0, "Pipo gira la perilla", "palanca"),
] + [(14.5 + i / 2, "sube el calor y las barras se emparejan", "tic") for i in range(13)] + [
    (21.0, "CEMENTO casi gana", "tope"),
    (22.0, "baja el calor: LECHE gana", "drop"),
    (22.5, "la bola cae en LECHE", "campana"),
    (23.0, "LECHE se suma a la fila", "engranaje"),
    (24.0, "vuelve a calcular: TIBIA", "laser"),
    (24.5, "se suma TIBIA", "engranaje"),
    (25.0, "vuelve a calcular: Y", "laser"),
    (25.5, "se suma Y", "engranaje"),
    (26.0, "vuelve a calcular: DUERME", "laser"),
    (26.5, "se suma DUERME", "engranaje"),
    (27.0, "Pipo festeja", "magia"),
    (27.5, "se cierra la máquina", "corte"),
    (29.0, "la pantalla muestra la frase", "pop"),
    (30.0, "se borra", "papel"),
    (31.0, "Pipo prueba otra vez", "tecla"),
]
CARTELES = [
    (2.2, 4.2, ["¿CÓMO", "LA ELIGE?"]),
    (6.0, 8.0, ["LEE TODO", "LO ANTERIOR"]),
    (10.0, 12.4, ["CALCULA", "PROBABILIDADES"]),
    (15.0, 17.5, ["MÁS CALOR:", "MÁS RAREZA"]),
    (22.4, 24.0, ["ELIGE UNA"]),
    (24.5, 27.0, ["Y VUELVE", "A EMPEZAR"]),
]
CAMARA = [(0, 135, 262, .95), (1.9, 135, 262, .95), (3.5, 118, 250, 1.5), (4.3, 118, 250, 1.5), (5.6, 135, 246, 1), (14, 135, 246, 1), (21.5, 135, 246, 1.04),
          (22.4, 135, 246, 1), (27.5, 135, 246, 1), (28.8, 135, 262, .95), (32, 135, 262, .95)]

PANT = C("0b2a3a 0f4a56 16707a")
TINTAS = (C("2a6b58 48b083 a2f0bf"), C("0b57b8 1482dc 6fe0ff"), C("8a5a1c d99a2e ffd96b"), C("8c1f2f d63a3f ff7a62"))
OPC = ("LECHE", "AGUA", "MATE", "CEMENTO")
FRIO, CALOR = (.70, .20, .09, .01), (.29, .26, .24, .21)
XB = (46, 100, 154, 208)
BASE = 372  # pie de las barras


def bloque(l, x, y, s, rampa, brillo=.6):
    w = 9 + 4.6 * len(s)
    l.pinta(l.caja(x - w, y - 11, x + w, y + 11), rampa, np.clip(brillo + .3 - (l.Y - y + 11) / 40, 0, 1))
    texto(l, x, y, s, 13, (255, 255, 255))
    return w


def calor(t):
    return .1 * sua(t, 14, .2) + .9 * escalones(t, 14.5, 21, 0, 1) if t < 22 else 1 - sua(t, 22, .15)


def fila(l, t, y=150):
    """Cadena de palabras: las nuevas se agregan a la derecha y todo se corre."""
    pal = [("EL", 6), ("GATO", 6.5), ("TOMA", 7), ("LECHE", 23), ("TIBIA", 24.5), ("Y", 25.5), ("DUERME", 26.5)]
    anchos = [2 * (9 + 4.6 * len(p)) + 6 for p, _ in pal]
    x = 34.0
    corre = sum(anchos[i] * sua(t, h, .25) for i, h in ((0, 24.5), (1, 25.5), (2, 26.5)))
    for i, (p, h) in enumerate(pal):
        k = sua(t, h, .3)
        cx = x + anchos[i] / 2 - corre
        if k > 0:
            if i < 3:
                px, py = mez(-60, cx, k), y
            else:
                px, py = mez(135, cx, k), mez(300, y, k) - 20 * math.sin(k * math.pi)
            if px > -60:
                bloque(l, px, py, p, VIOLETA if i < 3 else TINTAS[0], .6)
        x += anchos[i]


def dentro(t, cam):
    l = Lienzo(cam)
    X, Y = l.X, l.Y
    ts = 21.5 if 21.5 <= t < 22 else t
    # placa de circuito de fondo
    l.color(np.ones_like(X, bool), (13, 10, 34))
    pista = ((X % 30 < 1.4) & (Y % 90 < 60)) | ((Y % 30 < 1.4) & ((X + 45) % 90 < 60))
    l.color(pista, (30, 28, 74))
    l.color(pista & (((X + Y) - ts * 60) % 120 < 14), (74, 96, 190))
    c = calor(ts)
    # cinta
    l.pinta(l.caja(-20, 163, 290, 173), METAL, .4 + .4 * (((X - 40 * ts) % 14) < 7))
    fila(l, ts)
    # máquina: caja de vidrio con las barras
    tiembla = c * 1.6 * math.sin(ts * 80) if t < 22 else 0
    x0, x1 = 14 + tiembla, 256 + tiembla
    l.pinta(l.caja(x0 - 6, 190, x1 + 6, 402), METAL, np.clip(.95 - (Y - 190) / 260, .1, 1))
    l.color(l.caja(x0, 196, x1, 380), (22, 18, 52))
    if c > 0:
        l.pinta(l.caja(x0, 196, x1, 380), C("16123a 3a1636 6e1c34 a82c30"), np.clip(c * (.25 + (Y - 196) / 240) + .05 * np.sin(X / 9 + ts * 12) * c, 0, 1), False)
    for y in range(220, 372, 30):
        l.color(l.caja(x0, y, x1, y + 1), (52, 46, 96))
    if t < 11.5:  # lugares vacíos que esperan un número
        for i, xb in enumerate(XB):
            if t < 10 + i / 2:
                alto = 30 + 22 * abs(math.sin(t * math.pi + i * .8))
                m = l.caja(xb - 19, BASE - alto, xb + 19, BASE)
                l.color(m & ((X + Y - 20 * t) % 10 < 3), (70, 60, 130))
                texto(l, xb, BASE - alto - 14, "?", 22, (169, 139, 255))
    # rayos entre palabras y máquina
    ondas = [(8, .9), (9, .9), (24, .45), (25, .45), (26, .45)]
    for a, d in ondas:
        if a <= t < a + d:
            k = (t - a) / d
            for i, xw in enumerate((40, 88, 146, 200)):
                for xb in XB:
                    p = [(xw, 163), (xb, 200 + 60 * k)]
                    l.color(l.linea([p[0], (mez(xw, xb, k), mez(163, 262, k))], .7), (120, 226, 255) if (i + int(t * 16)) % 2 else (169, 139, 255))
    # barras de probabilidad
    vs = [mez(f, k, c) * (1 + (c * .12 * math.sin(ts * 9 + i * 2) if 14 < ts and t < 22 else 0)) for i, (f, k) in enumerate(zip(FRIO, CALOR))]
    vs = [v / sum(vs) for v in vs]
    for i, xb in enumerate(XB):
        sube = sua(t, 10 + i / 2, .3)
        v = vs[i]
        nombre = OPC[i]
        if t >= 24:  # vueltas siguientes
            r = int((t - 24))
            nombre = (("TIBIA", "FRÍA", "RICA", "AZUL"), ("Y", "PERO", "SIN", "TREN"), ("DUERME", "JUEGA", "SALTA", "VUELA"))[min(r, 2)][i]
            v = (.62, .24, .11, .03)[i] * (.15 + .85 * sua(t - r, 24, .25))
        alto = max(135 * v / .7 * sube, 0)
        if sube > 0:
            gana = i == 0 and t >= 22.4
            l.pinta(l.caja(xb - 19 + tiembla, BASE - alto, xb + 19 + tiembla, BASE), TINTAS[i], np.clip((1 if gana and int(t * 8) % 2 else .75) - (X - xb + 19) / 90, 0, 1))
            texto(l, xb + tiembla, BASE - alto - 9, f"{max(int(round(v * 100)), 1)}%", 13, (255, 255, 255))
        if t >= 10 + i / 2:
            texto(l, xb + tiembla, 391, nombre, 11 if len(nombre) < 7 else 9.5, tuple(int(q) for q in TINTAS[i][2]))
    # bolita que elige
    if t >= 12:
        if t < 14:
            bx = XB[0] + (XB[3] - XB[0]) * (.5 - .5 * math.cos((t - 12) * math.pi))
        elif t < 22:
            bx = mez(XB[0], XB[3], .5 - .5 * math.cos((ts - 14) * math.pi))
            if t >= 21:
                bx = mez(bx, XB[3], sua(t, 21, .3))
        else:
            bx = mez(XB[3], XB[0], sua(t, 22, .35))
        by = 208 + 3 * abs(math.sin(ts * 2 * math.pi))
        l.pinta(l.poli([(bx - 8, by - 5), (bx + 8, by - 5), (bx, by + 9)]), LATON, 1)
    if 22.2 <= t < 23:
        k = sua(t, 22.2, .5)
        for i in range(10):
            a = i * math.pi / 5
            l.color(l.linea([(XB[0] + math.cos(a) * 30 * k, 250 + math.sin(a) * 30 * k), (XB[0] + math.cos(a) * 44 * k, 250 + math.sin(a) * 44 * k)], 1.5), (255, 246, 170))
    # termómetro de la "temperatura"
    l.pinta(l.linea([(66, 440), (150, 440)], 6), METAL, .9)
    l.pinta(l.elipse(62, 440, 11), FUEGO if c > .05 else AGUA, .4)
    l.pinta(l.linea([(64, 440), (66 + 82 * max(c, .06), 440)], 3), FUEGO if c > .05 else AGUA, .5 + .5 * c, False)
    # perilla y Pipo
    g = -2.4 + 3.2 * c
    l.pinta(l.elipse(172, 440, 13), LATON, np.clip(.9 - (Y - 428) / 40, .2, 1))
    l.color(l.linea([(172, 440), (172 + 10 * math.cos(g), 440 + 10 * math.sin(g))], 1.8), BORDE)
    mano = (172 + 12 * math.cos(g), 440 + 12 * math.sin(g)) if 13.6 < t < 22.6 else None
    if t < 14:
        animo = "normal"
    elif t < 18:
        animo = "feliz"
    elif t < 22.4:
        animo = "panico" if not 21.5 <= t < 22 else "susto"
    else:
        animo = "feliz"
    salto = 9 * abs(math.sin((t - 27) * 2 * math.pi)) if t >= 27 else 0
    pipo(l, 230, 449 - salto, animo, ts, (-1, -.6), mano)
    return l


def fuera(t, cam):
    l = Lienzo(cam)
    X, Y = l.X, l.Y
    cuarto(l, C("1b2350 2a3a7a 4058a8 6f8ad8"), C("3a2a5e 55408a 7d62bc a98be0"), (34, 44, 98), 404, 34)
    # estrellitas de luz en la pared
    for i in range(10):
        x, y = (i * 53 + 20) % 262, 24 + (i * 37) % 90
        l.pinta(l.elipse(x, y + 4 * math.sin(x / 30), 3.4), FUEGO if (i + int(t * 2)) % 2 else VIOLETA, .95)
    l.color(np.abs(Y - 18 - 5 * np.sin(X / 30)) < .8, (24, 20, 60))
    # monitor gigante con cara
    l.pinta(l.caja(20, 146, 216, 304), METAL, np.clip(.95 - (Y - 146) / 240, .1, 1))
    l.pinta(l.caja(30, 156, 206, 294), PANT, .55 - (Y - 156) / 400)
    l.color(l.caja(30, 156, 206, 294) & (Y % 4 < 1), (12, 52, 64))
    l.pinta(l.poli([(100, 304), (136, 304), (146, 338), (90, 338)]), METAL, .4)
    l.pinta(l.caja(6, 338, 262, 350), C("6b3a1c 9c5a2c c98a4a"), .7)
    for x in (22, 236):
        l.pinta(l.caja(x, 350, x + 10, 440), C("6b3a1c 9c5a2c c98a4a"), .35)
    # ojitos de la máquina
    raro = 1.5 <= t < 4
    for x in (92, 144):
        if (t % 4) > 3.85:
            l.color(l.caja(x - 8, 178, x + 8, 180), (111, 224, 255))
        else:
            l.color(l.elipse(x, 178, 8, 10), (111, 224, 255))
            l.color(l.elipse(x + (2 if not raro else 4 * math.sin(t * 20)), 176, 3), (11, 42, 58))
    # texto en pantalla
    completa = 29 <= t < 30
    if completa:
        texto(l, 118, 222, "EL GATO TOMA", 16)
        texto(l, 118, 246, "LECHE TIBIA", 18, (162, 240, 191))
        texto(l, 118, 270, "Y DUERME", 18, (162, 240, 191))
    else:
        if t < 28 or t >= 30:
            texto(l, 118, 222, "EL GATO TOMA", 16)
        if raro:
            z = [1.5, 1.2, 1][min(int((t - 1.5) * 30), 2)]
            texto(l, 118, 256, "CEMENTO", 27 * z, (255, 110, 90))
        else:
            n = 1 + int(t * 2) % 3
            for i in range(3):
                l.color(l.elipse(98 + i * 20, 256, 5 if i < n else 3), (162, 240, 191) if i < n else (40, 110, 118))
    # Pipo en la mesa
    if raro:
        animo, y = "susto", 398 - 9 * math.exp(-(t - 1.5) * 5)
    elif t >= 29 and t < 30.5:
        animo, y = "feliz", 398
    else:
        animo, y = "normal", 398
    l.pinta(l.caja(60, 330, 128, 340), C("4a5170 8d97b8 dfe6f7"), .5 + .4 * ((X // 6 + Y // 4) % 2))
    pipo(l, 196, y, animo, t, (-.8, -1), None)
    return l


def escena(t, cam, interior):
    return dentro(t, cam) if interior else fuera(t, cam)
