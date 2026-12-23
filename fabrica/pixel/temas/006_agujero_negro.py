"""Agujero negro: la fuerza tira más de los pies que de la cabeza y Pipo se vuelve un fideo."""
import math

import numpy as np

from motor import *

IDEA = "Un agujero negro tragándose una estrella"
TITULO = "¿Qué pasa si caés en un agujero negro? 🕳️"
DESCRIPCION = ("La gravedad tira mucho más fuerte de tus pies que de tu cabeza y te estira: los científicos lo llaman espaguetización. Desde lejos te verían frenar, ponerte rojo y apagarte.\n"
               "Es una representación: en uno chico te estirás antes de cruzar el borde; en uno gigante, después.")
HASHTAGS = "#PorDentro #AgujeroNegro #Espacio #Ciencia #Shorts"
FUENTES = ["https://science.nasa.gov/universe/what-happens-when-something-gets-too-close-to-a-black-hole/", "https://en.wikipedia.org/wiki/Spaghettification",
           "https://imagine.gsfc.nasa.gov/educators/blackholes/imagine/page8.html"]
DUR = 32
DROP = (22, 28)
CORTES = (4, 5.5, 27.5, 28.5)
PULSO, CAJA = "laser", "soplido"
SUBIDA = (14, 21.5)
AMBIENTE = (40, 260, [0, 4, 14, 21.4, 21.5, 22, 22.1, 25, 28, 32], [.06, .1, .2, .5, 0, 0, .7, .25, .06, .06])

EVENTOS = [
    (0.0, "Pipo come fideos en la nave", "papel"),
    (0.5, "el fideo se mueve solo", "resorte"),
    (1.0, "alarma roja", "zap"),
    (1.5, "algo tira de Pipo", "tope"),
    (2.0, "zoom a la ventana", "barrido"),
    (4.0, "salimos al espacio", "soplido"),
    (6.0, "cae una piedra", "pop"),
    (6.5, "se acerca", "tic"),
    (7.0, "se estira", "estirar"),
    (7.5, "desaparece", "glup"),
    (8.0, "flecha chica en la cabeza", "tecla"),
    (9.0, "flecha enorme en los pies", "tope"),
    (10.0, "Pipo se estira un poco", "estirar"),
    (11.0, "se estira más", "estirar"),
    (12.0, "se estira más", "estirar"),
    (13.0, "se estira más", "estirar"),
    (14.0, "cae hacia el borde", "barrido"),
] + [(14.5 + i / 2, "se afina y el disco gira más rápido", "burbuja") for i in range(13)] + [
    (21.0, "ya es un fideo", "resorte"),
    (22.0, "¡lo chupa!", "drop"),
    (22.5, "la luz se dobla", "laser"),
    (23.0, "la luz cae", "laser"),
    (23.5, "la luz cae", "laser"),
    (24.0, "su imagen queda congelada", "campana"),
    (25.0, "se pone roja", "metal"),
    (25.5, "más roja", "metal"),
    (26.0, "se apaga", "suspiro"),
    (26.5, "desaparece", "pop"),
    (27.0, "brilla el anillo", "magia"),
    (27.5, "volvemos a la nave", "corte"),
    (29.0, "Pipo estaba imaginando", "burbuja"),
    (30.0, "mira el fideo", "tic"),
    (31.0, "sigue comiendo", "glup"),
]
CARTELES = [
    (2.2, 4.2, ["¿Y SI", "TE CAÉS?"]),
    (8.5, 10.4, ["TIRA MÁS", "ABAJO"]),
    (15.0, 17.0, ["COMO UN", "FIDEO"]),
    (22.4, 23.9, ["NI LA LUZ", "ESCAPA"]),
    (24.4, 26.8, ["DE LEJOS:", "CONGELADO"]),
]
CAMARA = [(0, 135, 262, .95), (1.9, 135, 262, .95), (3.6, 110, 215, 1.7), (4.4, 110, 215, 1.7), (5.6, 135, 246, 1), (14, 135, 246, 1), (21.5, 135, 262, 1.1),
          (22.5, 135, 246, 1), (27.5, 135, 246, 1), (28.8, 135, 262, .95), (32, 135, 262, .95)]

DISCO = C("3a0d2e 8c1f3c e0482a ffa53a fff0a8 ffffff")
NOCHE = C("07061a 0e0b2c 1a1244 2c1a5e")
BASURA = np.array([1, 2, 3], np.uint8)
HX, HY, HR = 135, 408, 46


def cielo(l, t, x0=HX, y0=HY, fuerza=1.0):
    """Estrellas, nebulosa y luz que se curva cerca del agujero."""
    X, Y = l.X, l.Y
    dx, dy = X - x0, Y - y0
    d = np.hypot(dx, dy) + 1
    k = 1 - fuerza * (HR * 1.3 / d) ** 2  # lente: el fondo se corre hacia afuera
    u, v = x0 + dx * k, y0 + dy * k
    neb = .5 + .28 * np.sin(u / 41 + 1.3 * np.sin(v / 37)) + .22 * np.sin(v / 53 - u / 80)
    l.pinta(np.ones_like(X, bool), NOCHE, np.clip(neb, 0, 1), False)
    cu, cv = np.floor(u / 15), np.floor(v / 15)
    h = np.abs(np.sin(cu * 12.9898 + cv * 78.233) * 43758.5453) % 1
    hx, hy = 3 + 9 * ((h * 97) % 1), 3 + 9 * ((h * 57) % 1)
    q = np.abs(u - cu * 15 - hx) + np.abs(v - cv * 15 - hy)
    tit = np.sin(t * math.pi * 1 + h * 40) > -.7
    l.color((h > .62) & (q < 1.1) & tit, (190, 200, 255))
    l.color((h > .93) & (q < 2.1) & tit, (255, 246, 214))


def agujero(l, t, x, y, r, giro, brillo=1.0, delante=None):
    """Disco de gas inclinado, halo curvado y sombra negra. delante: 'atras' o 'adelante' para dibujar por partes."""
    X, Y = l.X, l.Y
    dx, dy = X - x, Y - y
    d = np.hypot(dx, dy)
    e = np.hypot(dx, dy / .24)
    an = np.arctan2(dy / .24, dx)
    veta = .16 * np.sin(e / 3.1 - giro * 2) + .13 * np.sin(an * 3 + giro * 2 + e / 14)
    luz = np.clip((1.22 - (e - r * 1.25) / (r * 1.75)) * (.72 - .22 * np.cos(an)) * brillo + veta, 0, 1)
    anillo = (e > r * 1.25) & (e < r * 2.75 + 3 * np.sin(an * 7 + giro))
    if delante != "adelante":
        l.pinta(anillo, DISCO, luz, False)
        halo = (d > r * 1.02) & (d < r * 1.5)
        l.pinta(halo, DISCO, np.clip((1.25 - (d - r) / (r * .55)) * brillo * (.8 - .2 * dx / r) + .1 * np.sin(an * 5 + giro * 2), 0, 1), False)
        l.color(d < r * 1.06, (5, 3, 12))
        l.color((d < r * 1.09) & (d > r * 1.02), (255, 244, 196))
    if delante != "atras":
        l.pinta(anillo & (dy > 0), DISCO, luz, False)


def deforma(l, x, y, ancho, alto, animo, t, tinte=None, opaco=1.0, onda=0.0, mira=(0, 1), mano=None):
    """Dibuja a Pipo aparte y lo pega estirado: ancho y alto son escalas; onda lo hace serpentear."""
    s = Lienzo((135, 240, 1))
    s.a[:] = BASURA
    pipo(s, 135, 240, animo, t, mira, mano)
    aro = s.elipse(135, 227, 41, 43) & ~s.elipse(135, 227, 38.5, 40.5)
    s.color(aro, (205, 246, 255))
    s.color(s.linea(CURVA([((104, 214), (109, 196), (123, 191))]), 1.4), (255, 255, 255))
    v = (l.Y - y) / alto
    # más fino abajo: los pies sienten más fuerza
    fino = ancho * np.clip(1 - .4 * np.clip((v + 40) / 80, 0, 1) * (1 - ancho), .12, 1)
    u = (l.X - x - onda * np.sin(l.Y / 17 + t * 9)) / fino
    ix, iy = np.round(135 + u).astype(int), np.round(240 + v).astype(int)
    ok = (ix >= 0) & (ix < W) & (iy >= 0) & (iy < H)
    px = s.a[np.clip(iy, 0, H - 1), np.clip(ix, 0, W - 1)]
    m = ok & (px != BASURA).any(-1)
    if tinte is not None:
        g = px.astype(np.float32) @ np.array([.35, .5, .15], np.float32) / 255
        rojo = g[..., None] * np.array([255, 60, 40]) + np.array([18, 0, 6])
        px = np.clip(px * (1 - tinte) + rojo * tinte, 0, 255).astype(np.uint8)
    if opaco < 1:
        m &= TRAMA_L(l) < opaco
    l.a[m] = px[m]


def TRAMA_L(l):
    """Trama 4x4 para desvanecer sin transparencias."""
    i, j = np.floor(PX % 4), np.floor(PY % 4)
    return ((i * 5 + j * 7 + 3 * ((i + j) % 2)) % 16) / 16 + .03


def flecha(l, x, y, largo, g, c):
    l.pinta(l.poli([(x - g, y), (x + g, y), (x + g, y + largo), (x + g * 2.4, y + largo), (x, y + largo + g * 2.6), (x - g * 2.4, y + largo), (x - g, y + largo)]), c, .8)


def dentro(t, cam):
    l = Lienzo(cam)
    X, Y = l.X, l.Y
    ts = 21.5 if 21.5 <= t < 22 else t
    cielo(l, ts)
    vel = ts * 1.1 + (0 if ts < 14 else .22 * (ts - 14) ** 2)
    r = HR + 3 * sua(t, 22, .15) * math.exp(-max(t - 22, 0) * 1.5)
    brillo = 1 + (.25 * abs(math.sin((t - 27) * math.pi * 2)) if t >= 27 else 0)
    agujero(l, ts, HX, HY, r, vel, brillo)
    # líneas de caída
    n = 10
    for i in range(n):
        k = (ts * (.5 + .05 * max(ts - 14, 0) * .5) + i * .37) % 1
        a = math.tau * i / n + .3
        d = mez(250, 60, k * k)
        x, y = HX + d * math.cos(a - k * .8), HY + d * math.sin(a - k * .8)
        x2, y2 = HX + (d + 14 + 20 * k) * math.cos(a - k * .8 + .06), HY + (d + 14 + 20 * k) * math.sin(a - k * .8 + .06)
        l.color(l.linea([(x, y), (x2, y2)], .7), (110, 100, 210))
    # piedra de ejemplo
    if 6 <= t < 7.8:
        k = escalones(t, 6, 7.5, 0, 1)
        y = mez(120, 352, k)
        st = 1 + 2.6 * k * k
        l.pinta(l.elipse(212 - 62 * k, y, 13 / st ** .6, 12 * st), C("4a3a5e 8a7298 c9b4d0"), np.clip(.9 - (X - 212 + 62 * k + 10) / 26, 0, 1))
    if t < 22:  # Pipo cae
        e = escalones(t, 10, 14, 0, .42) + escalones(t, 14, 21.5, 0, .58)
        alto = 1 + 1.75 * e
        ancho = 1 - .56 * e
        y = 201 + 33 * e + 3 * math.sin(ts * math.pi)
        animo = "normal" if t < 8 else ("susto" if t < 14 or 21.5 <= t else "panico")
        temb = 1.4 * e * math.sin(ts * 55)
        if 8 <= t < 14:
            arriba, abajo = sua(t, 8, .2), sua(t, 9, .2)
            pul = 1 + .12 * math.sin(t * 4 * math.pi)
            for d in (-1, 1):
                if arriba:
                    flecha(l, HX + d * 64, y - 52 * alto, 15 * arriba * pul, 3.2, AGUA)
                if abajo:
                    flecha(l, HX + d * 64, y + 6 * alto, 50 * abajo * pul, 7.5, FUEGO)
        deforma(l, HX + temb, y, ancho, alto, animo, ts, onda=2.5 * e)
    elif t < 24:  # lo chupa
        k = sua(t, 22, .9)
        deforma(l, HX, mez(232, 372, k), mez(.44, .1, k), mez(2.75, .9, k), "panico", t, onda=7 * (1 - k), opaco=1 if t < 22.9 else 0)
    else:  # imagen congelada que se apaga
        rojo = .35 + .65 * escalones(t, 24.5, 26, 0, 1)
        op = 1 - .5 * sua(t, 26, .3) - .6 * sua(t, 26.5, .3)
        if op > .02:
            deforma(l, HX, 282, .5, 1.5, "susto", 24, tinte=rojo, opaco=op)
    # tapa de adelante del disco: lo que cae pasa por detrás
    agujero(l, ts, HX, HY, r, vel, brillo, "adelante")
    if 22.4 <= t < 24:  # rayos de luz que se doblan y caen
        for i, (h, d) in enumerate(((22.5, -1), (23.0, 1), (23.5, -1))):
            k = (t - h) / .5
            if 0 <= k < 1:
                q = CURVA([((HX + d * 160, 190), (HX + d * 95, 300), (HX + d * 30, HY - 24))])
                n = int(1 + 8 * k)
                l.pinta(l.linea(q[max(0, n - 4):n + 1], 2.2), C("ffe45c ffffff"), .9, False)
    if 22 <= t < 22.7:
        q = (t - 22) * 330
        l.color(np.abs(np.hypot(X - HX, Y - HY) - q) < 3, (255, 214, 140))
    return l


def fuera(t, cam):
    l = Lienzo(cam)
    X, Y = l.X, l.Y
    alarma = 1 <= t < 4 and int(t * 4) % 2 == 0
    pared = C("5a2740 8a3a52 b85a68 e08a86") if alarma else C("2d3a5e 45588a 6a80b8 9cb2e0")
    l.pinta(np.ones_like(X, bool), pared, np.clip(.85 - (Y - 20) / 520, 0, 1), False)
    l.color((X % 68 < 1.6) | (Y % 84 < 1.6), (44, 54, 92) if not alarma else (92, 34, 58))
    l.color((((X % 68) - 6) ** 2 + ((Y % 84) - 6) ** 2) < 5, (150, 168, 214))
    # ventana redonda con el agujero negro
    vx, vy = 110, 205
    l.pinta(l.elipse(vx, vy, 92), METAL, np.clip(.95 - (Y - 115) / 210, .1, 1))
    for i in range(10):
        a = i * math.tau / 10
        l.pinta(l.elipse(vx + 86 * math.cos(a), vy + 86 * math.sin(a), 3.2), LATON, .8)
    vidrio = l.elipse(vx, vy, 79)
    s = Lienzo(cam)
    cielo(s, t, vx, vy, .5)
    agujero(s, t, vx, vy, 23, t * math.pi / 4)
    l.a[vidrio] = s.a[vidrio]
    l.color(l.elipse(vx, vy, 81) & ~vidrio, BORDE)
    l.color(l.linea(CURVA([((52, 178), (62, 150), (88, 138))]), 1.6), (210, 226, 255))
    # tablero
    l.pinta(l.poli([(-20, 352), (300, 352), (300, 520), (-20, 520)]), C("1b2140 2b3560 46558c"), np.clip(.9 - (Y - 352) / 140, 0, 1))
    l.pinta(l.caja(-20, 346, 300, 354), METAL, .8)
    for i in range(14):
        on = (i * 5 + int(t * 2)) % 4 != 0
        l.pinta(l.caja(12 + (i % 7) * 18, 372 + (i // 7) * 18, 24 + (i % 7) * 18, 382 + (i // 7) * 18), (GOMA if alarma else (VERDE, LATON, AGUA)[i % 3]), .9 if on else .1)
    l.pinta(l.caja(12, 412, 134, 462), PAPEL, .1)
    l.color(l.caja(16, 416, 130, 458), (10, 34, 44))
    l.color(l.caja(16, 416, 130, 458) & (np.abs(Y - 437 - 12 * np.sin(X / 6 - t * 2 * math.pi) * np.sin(X / 23)) < 1.3), (255, 96, 84) if 1 <= t < 4 else (110, 240, 170))
    # Pipo con su plato
    tira = 11 * sua(t, 1.5, .15) if t < 4 else 0
    px, py = 212 - tira, 344
    raro = 1 <= t < 4
    pipo(l, px, py, "susto" if raro else ("feliz" if 28 <= t < 30 else "normal"), t, (-1, -.6) if raro else (-.6, .9))
    bx, by = 196 - tira, 392
    l.pinta(l.elipse(bx, by - 8, 28, 8), C("e0a23a ffd76b fff0b0"), .6 + .3 * np.sin(X * 1.1 + Y))
    l.pinta((l.elipse(bx, by - 8, 31, 25)) & (Y > by - 7), LOZA, np.clip(.95 - (X - bx + 30) / 80, 0, 1))
    # el fideo: cuelga, y con la gravedad apunta a la ventana
    k = sua(t, .5, .4) if t < 4 else 0
    w = 3 * math.sin(t * 2 * math.pi)
    fin = (mez(bx - 24, 132, k), mez(by + 10 + w, 236 + w, k))
    l.pinta(l.linea(CURVA([((bx - 12, by - 12), (mez(bx - 30, 168, k), mez(by - 26, 300, k)), fin)]), 2.4), C("e0a23a ffd76b fff0b0"), .8)
    return l


def escena(t, cam, interior):
    return dentro(t, cam) if interior else fuera(t, cam)
