"""Ascensor: se cortan los cables y el limitador de velocidad clava las cuñas en los rieles."""
import math

import numpy as np

from motor import *

IDEA = "El freno de seguridad del ascensor que impide la caída"
TITULO = "¿Y si se cortan los cables del ascensor? 🛗"
DESCRIPCION = ("Si el ascensor va demasiado rápido, unas pesas se abren, traban la rueda y el cable clava cuñas en los rieles. Todo mecánico.\n"
               "Va exagerado y en cámara lenta: de verdad hay varios cables, es rarísimo que fallen todos y el freno actúa enseguida.")
HASHTAGS = "#PorDentro #Ascensor #ComoFunciona #Ingenieria #Shorts"
FUENTES = ["https://patents.justia.com/patent/9033111", "https://patents.google.com/patent/US5782319"]
DUR = 32
DROP = (22, 28)
CORTES = (4, 5.5, 27.5, 28.5)
PULSO, CAJA = "tic", "metal"
SUBIDA = (14, 21.5)
AMBIENTE = (120, 1400, [0, 8, 14, 21.4, 21.5, 22, 22.1, 24, 24.2, 32], [.02, .02, .12, .3, 0, 0, .4, .1, .02, .02])

EVENTOS = [
    (0.0, "Pipo adentro del ascensor", "campana"),
    (0.5, "toca el botón", "tecla"),
    (1.0, "se prende la luz", "campana"),
    (1.5, "tirón: la cabina baja de golpe", "golpe"),
    (2.0, "zoom", "barrido"),
    (4.0, "corte del hueco", "corte"),
    (6.0, "se corta un cable", "zap"),
    (6.5, "se corta otro", "zap"),
    (7.0, "se corta otro", "zap"),
    (7.5, "se corta el último", "zap"),
    (8.0, "empieza a caer", "barrido"),
    (9.0, "la rueda gira", "engranaje"),
    (10.0, "gira más rápido", "engranaje"),
    (11.0, "gira más rápido", "engranaje"),
    (12.0, "las pesas se abren", "metal"),
    (13.0, "se abren más", "metal"),
    (14.0, "Pipo empieza a flotar", "resorte"),
] + [(14.5 + i / 2, "pasa un piso y las pesas se abren", "tic") for i in range(13)] + [
    (21.0, "las pesas rozan el tope", "metal"),
    (22.0, "¡se traba! Las cuñas muerden los rieles", "drop"),
    (22.5, "chispas", "fuego"),
    (23.0, "más chispas", "fuego"),
    (23.5, "más chispas", "fuego"),
    (24.0, "frena del todo", "tope"),
    (24.5, "rebote", "resorte"),
    (25.0, "luz verde", "campana"),
    (25.5, "Pipo respira", "suspiro"),
    (26.0, "Pipo festeja", "magia"),
    (27.0, "Pipo salta", "pop"),
    (27.5, "se cierra el corte", "corte"),
    (29.0, "Pipo se sacude", "burbuja"),
    (30.0, "mira el botón", "tic"),
    (31.0, "se tienta", "tic"),
]
CARTELES = [
    (2.2, 4.2, ["¿Y SI", "SE CORTA?"]),
    (9.0, 11.0, ["MIDE LA", "VELOCIDAD"]),
    (12.0, 13.9, ["LAS PESAS", "SE ABREN"]),
    (22.3, 24.2, ["¡MUERDE", "LOS RIELES!"]),
    (25.0, 27.0, ["SIN", "ELECTRICIDAD"]),
]
CAMARA = [(0, 135, 262, .95), (1.9, 135, 262, .95), (3.5, 135, 288, 1.5), (4.3, 135, 288, 1.5), (5.6, 135, 246, 1), (21.5, 135, 246, 1.04),
          (22.5, 135, 246, 1), (27.5, 135, 246, 1), (28.8, 135, 262, .95), (32, 135, 262, .95)]

PARED = C("3d2a63 5a3f8c 7d5cb8 a98be0")
CABINA = C("8a4b1f c97a2e f2b04a ffe08a")
LADRILLO = C("3a2233 5c3442 7e4a4e a0665a")
X0, X1, Y0, Y1 = 68, 184, 226, 356  # cabina
RUEDA = (218, 160)


def caida(t):
    """Metros (píxeles) caídos y velocidad."""
    t = 21.5 if 21.5 <= t < 22 else t
    if t < 8:
        return 0, 0
    if t < 22:
        u = t - 8
        return 9.6 * u * u, 19.2 * u
    u = min(t - 22, 2)
    return 1749.6 + 259 * (u - u * u / 4), 259 * (1 - u / 2)


def chispas(l, x, y, t, d):
    for i in range(12):
        k = (t * 3 + i * .29) % 1
        a = -.5 - i * .17
        px, py = x + d * math.cos(a) * 44 * k, y + math.sin(a) * 60 * k + 20 * k * k
        l.pinta(l.linea([(px, py), (px - d * 5 * math.cos(a), py - 5 * math.sin(a))], 1.6), FUEGO, 1 - .5 * k, False)


def cabina(l, t, dy):
    """Cabina cortada por el frente."""
    l.pinta(l.caja(X0 - 6, Y0 - 9 + dy, X1 + 6, Y1 + 9 + dy), METAL, .55)
    l.pinta(l.caja(X0, Y0 + dy, X1, Y1 + dy), CABINA, np.clip(.95 - (l.Y - Y0 - dy) / 200, 0, 1))
    for x in (X0 + 29, X0 + 58, X0 + 87):
        l.color(l.caja(x, Y0 + dy, x + 1.2, Y1 - 26 + dy), (170, 92, 30))
    l.pinta(l.caja(X0, Y1 - 26 + dy, X1, Y1 - 22 + dy), LATON, .9, False)
    l.pinta(l.caja(X0 + 34, Y0 + 2 + dy, X1 - 34, Y0 + 7 + dy), C("ffe9a0 ffffff"), .8, False)


def limitador(l, t):
    """Lupa con la rueda, las dos pesas y el tope."""
    x, y = RUEDA
    s, _ = caida(t)
    l.pinta(l.elipse(x, y, 47), LATON, .85)
    l.color(l.elipse(x, y, 43), (22, 18, 52))
    trab = t >= 22
    abre = .35 * escalones(t, 12, 14, 0, 1) + .55 * escalones(t, 14, 21.5, 0, 1) + (.1 if trab else 0)
    g = (s if t < 22 else 1749.6) / 16
    # tope fijo con dientes
    for k in range(6):
        a = k * math.pi / 3 + .3
        l.pinta(l.poli([(x + 42 * math.cos(a - .12), y + 42 * math.sin(a - .12)), (x + 35 * math.cos(a), y + 35 * math.sin(a)), (x + 42 * math.cos(a + .2), y + 42 * math.sin(a + .2))]),
                GOMA, .9 if trab else .5)
    aro = l.elipse(x, y, 25)
    l.pinta(aro, METAL, np.clip(.9 - (l.Y - y + 25) / 70, .2, 1))
    for k in range(5):
        a = g + k * math.tau / 5
        l.color(l.elipse(x + 16 * math.cos(a), y + 16 * math.sin(a), 4), (40, 36, 80))
    for d in (0, math.pi):  # pesas
        a = g + d
        r0, r1 = 13, 18 + 17 * abre
        bx, by = x + r0 * math.cos(a), y + r0 * math.sin(a)
        px, py = x + r1 * math.cos(a + .5), y + r1 * math.sin(a + .5)
        l.pinta(l.linea([(bx, by), (px, py)], 3), LATON, .5)
        l.pinta(l.elipse(px, py, 7.5), FUEGO if trab else LATON, .7 if trab else .9)
    l.pinta(l.elipse(x, y, 5), METAL, .9)
    if trab and t < 22.5:
        for k in range(8):
            a = k * math.pi / 4
            l.color(l.linea([(x + 30 * math.cos(a), y + 30 * math.sin(a)), (x + 44 * math.cos(a), y + 44 * math.sin(a))], 1.6), (255, 240, 150))


def dentro(t, cam):
    l = Lienzo(cam)
    X, Y = l.X, l.Y
    s, v = caida(t)
    q = Y + s
    # pared del hueco: pasa hacia arriba mientras la cabina cae
    fila = np.floor(q / 13)
    junta = ((q % 13) < 1.3) | (((X + 13 * (fila % 2)) % 26) < 1.3)
    l.pinta(np.ones_like(X, bool), LADRILLO, .35 + .1 * ((np.floor((X + 13 * (fila % 2)) / 26) + fila) % 3), False)
    l.color(junta, (44, 26, 44))
    oscurecer(l)
    piso = q % 150
    l.pinta(piso < 13, METAL, .25, False)
    l.color((piso < 14.5) & (piso >= 13), BORDE)
    for k in range(-1, 5):  # luces de cada piso
        y = k * 150 - s % 150 + 60
        l.pinta(l.caja(4, y, 20, y + 34), C("8a5a1c ffd96b"), .9)
    if v > 60:  # líneas de velocidad
        l.color(((X * 7 // 11) % 17 < 1) & (((Y - t * 700 + (X // 11) * 61) % 190) < v / 5) & (X > 24), (92, 104, 190))
    # rieles
    for x in (49, 203):
        l.pinta(l.caja(x - 5, -80, x + 5, 600), METAL, .75 - np.abs(X - x) / 9)
        l.color(l.caja(x - 5, -80, x + 5, 600) & ((q % 75) < 2), (60, 66, 104))
    dy = 0
    if t >= 22:
        dy = 9 * math.exp(-(t - 24) * 5) * math.sin((t - 24) * 22) if t >= 24 else 1.6 * math.sin(t * 95)
    # cables principales
    for i in range(4):
        x = 114 + i * 8
        corte = 6 + i / 2
        if t < corte:
            l.pinta(l.linea([(x, -80), (x, Y0 - 9)], 1.7), METAL, .5 + .5 * (np.floor(Y / 4) % 2))
        else:
            k = sua(t, corte, .35)
            f = math.sin(t * 9 + i) * 5
            l.pinta(l.linea(CURVA([((x, Y0 - 9 + dy), (x + (i - 1.5) * 10, Y0 - 34 + dy), (x + (i - 1.5) * 20 + f, Y0 - 20 + 8 * k + dy))]), 1.7), METAL, .7)
            if t < corte + 1.2:
                l.pinta(l.linea([(x, -80), (x + 3 * f * (1 - k), mez(Y0 - 40, -60, sua(t, corte, 1)))], 1.7), METAL, .7)
            if t < corte + .2:
                l.color(l.elipse(x, Y0 - 38, 9), (255, 246, 170))
    # cable del limitador y palanca
    tira = sua(t, 22, .12)
    rx = RUEDA[0] + 25
    for x in (RUEDA[0] - 25, rx):
        l.pinta(l.linea([(x, 160), (x, 600)], 1.5), LATON, .4 + .6 * (np.floor((q if t < 22 else Y) / 5) % 2))
    limitador(l, t)
    # soporte y cuñas: suben y aprietan el riel
    yb = Y1 + 48 + dy
    for x in (88, 164):
        l.pinta(l.caja(x - 4, Y1 + dy, x + 4, yb), METAL, .4)
    l.pinta(l.caja(26, yb, 226, yb + 8), METAL, np.clip(.9 - (Y - yb) / 12, .2, 1))
    for x in (49, 203):
        a = mez(13, 5, tira)
        y = yb - 9 * tira
        for e in (-1, 1):
            l.pinta(l.poli([(x + e * a, y), (x + e * (a + 13), y), (x + e * (a + 6), y - 34), (x + e * a, y - 34)]), FUEGO if 22 <= t < 24.3 else GOMA, .8)
    cabina(l, t, dy)
    l.pinta(l.linea([(164, yb - 6), (RUEDA[0] - 25, yb - 12 - 14 * tira)], 3), LATON, .8)
    l.pinta(l.elipse(RUEDA[0] - 25, yb - 12 - 14 * tira, 4.5), GOMA, .8)
    if 22 <= t < 24:
        chispas(l, 52, Y1 + 24, t, 1)
        chispas(l, 200, Y1 + 24, t, -1)
        chispas(l, 46, Y1 + 20, t + .4, -1)
    if t >= 25:
        l.pinta(l.elipse(126, Y0 + 16, 7), VERDE, 1)
    elif t >= 8:
        l.pinta(l.elipse(126, Y0 + 16, 7), GOMA, .9 if int(t * 4) % 2 else .1)
    # Pipo: en caída libre flota
    flota = escalones(t, 14, 16, 0, 1) * (1 - sua(t, 22, .16))
    y = 319 + dy - 30 * flota + (3 * math.sin(t * 5) * flota if t < 21.5 or t >= 22 else 0)
    if t < 6:
        animo = "normal"
    elif t < 24.5:
        animo = "panico" if not 21.5 <= t < 22 else "susto"
    else:
        animo = "alivio" if t < 26 else "feliz"
        y -= 12 * abs(math.sin((t - 26) * math.pi)) if t >= 26 else 0
    pipo(l, 126, y, animo, t if not 21.5 <= t < 22 else 21.5, (0, -1))
    return l


def fuera(t, cam):
    l = Lienzo(cam)
    X, Y = l.X, l.Y
    cuarto(l, PARED, C("20314f 2f4f78 4b7aa8 86b4d8"), (70, 50, 112), 408, 30)
    # planta y cuadro
    l.pinta(l.poli([(8, 440), (40, 440), (44, 404), (4, 404)]), GOMA, .6)
    for i in range(5):
        a = -2.5 + i * .47 + .05 * math.sin(t * math.pi / 2 + i)
        l.pinta(l.linea([(24, 405), (24 + 26 * math.cos(a), 405 + 30 * math.sin(a)), (24 + 40 * math.cos(a), 405 + 58 * math.sin(a))], [3, 6, 2]), VERDE, .4 + .1 * i)
    # marco y hueco
    l.pinta(l.caja(54, 150, 216, 408), METAL, .75 - (X - 54) / 500)
    l.color(l.caja(66, 164, 204, 408), HUECO)
    baja = 9 * sua(t, 1.5, .08) * (1 - .4 * sua(t, 1.58, .15)) if t < 4 else 0
    l.pinta(l.caja(70, 176 + baja, 200, 408 + baja), CABINA, np.clip(1 - (Y - 176) / 330, 0, 1))
    for x in (102, 135, 168):
        l.color(l.caja(x, 176 + baja, x + 1.2, 340 + baja), (170, 92, 30))
    l.pinta(l.caja(70, 340 + baja, 200, 345 + baja), LATON, .9, False)
    l.pinta(l.caja(70, 398 + baja, 200, 412 + baja), C("5b2a6e 86409a"), .4, False)
    l.pinta(l.caja(112, 180 + baja, 158, 186 + baja), C("ffe9a0 ffffff"), .8 if not 1.5 <= t < 4 or int(t * 12) % 2 else 0, False)
    # puertas abiertas a los costados
    for x in (66, 194):
        l.pinta(l.caja(x, 164, x + 10, 408), METAL, .5 + .3 * (X % 5 < 2))
    # indicador de piso
    l.pinta(l.caja(108, 118, 162, 144), METAL, .3)
    l.color(l.caja(112, 122, 158, 140), (30, 12, 30))
    texto(l, 135, 131, "13" if t < 1.5 or t >= 28 else "!!", 15, (255, 90, 60) if int(t * 2) % 2 == 0 else (255, 160, 90))
    # botonera
    l.pinta(l.caja(180, 262 + baja, 194, 300 + baja), METAL, .6)
    for k in range(3):
        on = k == 1 and 1 <= t < 4
        l.pinta(l.elipse(187, 270 + 11 * k + baja, 4), FUEGO if on else LATON, 1 if on else .3)
    mano = None
    if .3 < t < 1.4:
        k = sua(t, .3, .2)
        mano = (mez(158, 186, k), mez(350, 281, k))
    animo, mira = "normal", (.8, -.8)
    y = 366 + baja
    if 1.5 <= t < 4:
        animo = "susto"
        y -= 7 * math.exp(-(t - 1.6) * 4) if t > 1.6 else 0
    elif 28 <= t < 30:
        animo = "alivio"
    if t >= 28:
        mira = (mez(0, .8, sua(t, 29.8, .4)), -.8)
    pipo(l, 126, y, animo, t, mira, mano)
    return l


def escena(t, cam, interior):
    return dentro(t, cam) if interior else fuera(t, cam)
