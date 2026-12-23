"""Elephant en reformer: hombros quietos y piernas como péndulo desde la cadera. Vals lento, compás de 3 a 90 BPM."""
import math

import numpy as np

from cuerpo import *
from motor import *

IDEA = "Pilates reformer: elephant"
TITULO = "Elephant: no empujes con los hombros 🐘"
DESCRIPCION = ("En el elephant el tronco y los hombros quedan quietos: las piernas se balancean desde la cadera. Glúteos e isquios llevan el carro atrás; abdomen y flexores de cadera lo traen.\n"
               "Mostramos la versión de espalda redonda; también existe con espalda plana. Si te duele, pará y consultá a tu instructor.")
HASHTAGS = "#PorDentro #PilatesReformer #Elephant #Biomecanica #Shorts"
FUENTES = ["https://pilatesishealth.com/exercises/reformer/elephant/", "https://www.pilatesencyclopedia.com/blog/sneak-preview-of-the-reformer-repertoire",
           "https://www.pilatesanytime.com/exercise-view/6234/video/Pilates-Elephant-by-Sarah-Bertucelli"]
BPM = 90
P = 60 / BPM
DUR = 32
DROP = (36 * P, 45 * P)
CORTES = (4 * P, 5.6 * P, 44 * P, 45.2 * P)
SUBIDA = (24 * P, 35 * P)
AMBIENTE = None
SACUDIDA = .5

_e = [(0, "Pipo se va con los hombros", "estirar"), (1, "se balancea entero", "aire"), (2, "se pasa", "tic"), (3, "¡nariz contra la barra!", "golpe"), (4, "zoom", "barrido"), (5, "rayos X", "zap")]
for _c in (6, 12, 18, 36, 42):
    _e += [(_c, "tira la cuadrilla de atrás", "drop" if _c == 36 else "engranaje"), (_c + 1, "sale el carro", "tic"), (_c + 2, "llega atrás", "tic"),
           (_c + 3, "tira la de adelante", "engranaje" if _c < 42 else "corte"), (_c + 4, "vuelve el carro", "tic"), (_c + 5, "llega", "tic")]
_e += [(24, "los hombros se mueven", "tope"), (25, "se van", "estirar"), (26, "vuelven", "estirar"), (27, "se anclan", "campana"), (28, "sale solo la pierna", "engranaje"), (29, "y vuelve", "tic"),
       (30, "se levantan los talones", "resorte"), (31, "tiembla", "tic"), (32, "se resbala", "tic"), (33, "talones al piso", "campana"), (34, "se estira atrás", "estirar")]
EVENTOS = [(b * P, q, s) for b, q, s in _e]
CARTELES = [
    (1.2 * P, 3.6 * P, ["¿ASÍ LO", "HACES?"]),
    (7 * P, 11.6 * P, ["TODO DESDE", "LA CADERA"]),
    (12 * P, 14.9 * P, ["GLÚTEOS", "EMPUJAN"]),
    (15 * P, 17.9 * P, ["ABDOMEN TRAE"]),
    (24 * P, 28.6 * P, ["HOMBROS", "QUIETOS"]),
    (30 * P, 34.6 * P, ["TALONES", "ABAJO"]),
]
CAMARA = [(0, 135, 262, .97), (2.8 * P, 135, 262, .97), (4.6 * P, 175, 300, 1.7), (5 * P, 175, 300, 1.7), (7 * P, 135, 240, 1), (24 * P, 135, 240, 1), (33 * P, 138, 244, 1.06),
          (36 * P, 135, 240, 1), (44 * P, 135, 240, 1), (46 * P, 135, 262, .97), (DUR, 135, 262, .97)]


def MUSICA(k):
    """Vals de elefante: tuba en el uno, golpecitos en el dos y el tres, y silbido en el péndulo."""
    p = k.p
    base = [0, 0, 0, -5, 0, 5, 0, -5, 3, 3, 5, 5, 0, 5, -5, 0]
    mel = {2: (7, 12, 10), 3: (7, 5, 3), 4: (7, 12, 15), 5: (12, 10, 8), 6: (7, 12, 10), 7: (7, 5, 7), 12: (12, 15, 19), 13: (17, 15, 12), 14: (11, 14, 17), 15: (12, 7, 0)}
    for c in range(16):
        t0 = c * 3 * p
        k.nota(t0, base[c], p * 1.3, .5 if c < 12 else .62, "tuba")
        for g in (1, 2):
            if c == 11 and g == 2:
                break
            k.pon(t0 + g * p, "caja", .16 if c < 12 else .3)
            for n in (12, 15, 19) if base[c] in (0, 3) else (12, 16, 19):
                k.nota(t0 + g * p, base[c] + n, .3, .11)
        for g, n in enumerate(mel.get(c, ())):
            k.nota(t0 + g * p, n, p * 1.05, .12 if c < 12 else .17, "silbido")
        if 12 <= c < 15:
            k.pon(t0, "latido", 1.0)
            k.nota(t0, base[c] + 12, 3 * p, .14, "colchon")


def pendulo(b):
    return .5 - .5 * math.cos(b * math.pi / 3)


def estado(t):
    """(w, hombros, talón): péndulo de 0 (adentro) a 1 (afuera), corrimiento de hombros y talón levantado."""
    b = t / P
    if b < 6:  # mal: todo junto
        c = 1 - sua(b, 4, 1.6)
        h = (-15 * math.sin(min(b, 3) * math.pi / 2) if b < 3 else 15 * math.exp(-(b - 3) * .8)) * c
        return .45 * pendulo(b), h, sua(b, .3, .6) * c
    if 24 <= b < 27:
        return .3 * pendulo((b - 24) * 2), -16 * math.sin((b - 24) * math.pi * 2 / 3), 0
    if 30 <= b < 33:
        return pendulo(b), 1.2 * math.sin(t * 50), sua(b, 30, .4)
    if 33 <= b < 36:
        return pendulo(b), 0, 1 - sua(b, 33, .3)
    return pendulo(b), 0, 0


def pose(t):
    w, h, ta = estado(t)
    ho = (208 + h, 300 + abs(h) * .25)
    ma = (BARRA[0] - 2, BARRA[1] - 4)
    th = math.radians(mez(-5, 28, w))
    y_to = TOPE - 9 - 8 * ta
    cy = y_to - 81.7 * math.cos(th)
    cx = ho[0] - math.sqrt(max(2500 - (ho[1] - cy) ** 2, 400))
    to = (cx - 81.7 * math.sin(th), y_to)
    ro = ik((cx, cy), to, MUSLO, PIERNA, -1)
    q = dict(hombro=ho, cadera=(cx, cy), rodilla=ro, tobillo=to, punta=(to[0] + 14, TOPE - 4), codo=ik(ho, ma, 24, 24, -1), mano=ma, comba=-8,
             cabeza=(ho[0] + 2 + h * .3, ho[1] + 24, 152), gluteo=(cx - 5, cy - 2))
    return to[0] - 44, w, h, ta, q


def cadera_lupa(s, t, w, activo):
    """La cadera por dentro: el fémur cuelga como un péndulo y dos cuadrillas se turnan."""
    c = (135, 156)
    a = mez(-10, 30, w)
    fin = (c[0] - 62 * math.sin(math.radians(a)), c[1] + 62 * math.cos(math.radians(a)))
    for i in range(9):  # recorrido
        r = math.radians(mez(-10, 30, i / 8))
        s.color(s.elipse(c[0] - 74 * math.sin(r), c[1] + 74 * math.cos(r), 1.4), (90, 130, 230))
    s.pinta(s.poli([(98, 118), (172, 118), (166, 150), (150, 168), (120, 168), (104, 150)]), HUESO, np.clip(.95 - (s.Y - 118) / 90, 0, 1))
    s.pinta(s.elipse(*c, 15), C("1b2468 27348c"), .3)
    hueso(s, c, fin, 6.5)
    s.pinta(s.elipse(*c, 11), HUESO, 1)
    med = (mez(c[0], fin[0], .5), mez(c[1], fin[1], .5))
    for d, nombre in ((-1, "atras"), (1, "adelante")):
        x = 135 + d * 38
        s.pinta(s.caja(x - 19, 242, x + 19, 248), LATON, .7)
        on = activo == nombre
        ms = [mini(s, x + d * (i * 16 - 7), 242, t, i, "tira" if on else "frena" if activo else "espera", d, ROSA if d < 0 else AGUA) for i in range(2)]
        cuerda(s, [ms[0], med], (255, 214, 110) if on else (128, 110, 150), 1.4 if on else .9)
    s.color(s.elipse(*c, 3), (255, 96, 84))


def elefante(l, t, k):
    """Sombra en la pared: la pose se vuelve elefante."""
    if k <= 0:
        return
    X, Y = l.X, l.Y
    o = 5 * math.sin(t * math.pi / P)
    m = l.elipse(118, 268, 62, 44) | l.elipse(186, 250, 31, 30) | l.elipse(166 - o * .6, 254, 20 + o, 29)
    m |= l.linea(CURVA([((206, 256), (232, 270), (226, 306)), ((226, 306), (224, 326), (240 + o, 322 - o))]), 7.5)
    for x in (80, 106, 140, 160):
        m |= l.caja(x - 10, 290, x + 10, 352)
    m |= l.linea([(58, 258), (46, 278 + o), (44, 292 + o)], 2)
    m &= TRAMAS(l) < k
    l.a[m] = (l.a[m] * .42).astype(np.uint8)
    if k > .9:
        l.color(l.elipse(194, 242, 3), (255, 246, 214))


def TRAMAS(l):
    return ((np.floor(PX % 4) * 5 + np.floor(PY % 4) * 7) % 16) / 16 + .03


def dentro(t, cam):
    l = Lienzo(cam)
    b = t / P
    ts = 35 * P if 35 <= b < 36 else t
    bs = ts / P
    fondo_rx(l, ts, P)
    x0, w, h, ta, q = pose(ts)
    camilla(l, x0, ts, True, .2 + .7 * w)
    hombrera(l, x0, True)
    mal = 24 <= b < 27 or 30 <= b < 33
    sale = math.sin(bs * math.pi / 3) > 0
    activo = None if mal or bs < 6 else ("atras" if sale else "adelante")
    # huella fija de los hombros
    if not mal or b < 27:
        c = (255, 96, 84) if mal else (162, 240, 191)
        l.color((np.abs(l.X - 208) < .8) & (l.Y > 262) & (l.Y < 352) & (l.Y % 8 < 4), c)
    # arco del péndulo
    cx, cy = q["cadera"]
    for i in range(12):
        r = math.radians(mez(-6, 29, i / 11))
        l.color(l.elipse(cx - 94 * math.sin(r), cy + 94 * math.cos(r) + 14, 1.1), (90, 130, 230))
    animo = "panico" if mal else ("feliz" if b >= 36 or 27 <= b < 30 else "fuerza" if b % 3 < 1 else "normal")
    cuerpo(l, q, ts, True, {"gluteo": .95 if activo == "atras" else .15, "isquios": .85 if activo == "atras" else .15, "abdomen": .95 if activo == "adelante" else .35,
                            "cuadriceps": .4 if activo == "adelante" else .15, "gemelo": .25, "hombro": .9 if 24 <= b < 27 else .35}, animo)
    l.pinta(l.elipse(cx, cy, 5.5), FUEGO, .9)
    if ta > .4:
        x, y = q["tobillo"]
        l.color(l.linea([(x - 5, TOPE - 1), (x - 5, y + 6)], 1), (255, 96, 84))
        l.color(l.linea([(x - 12, TOPE - 1), (x + 2, TOPE - 1)], 1), (255, 96, 84))
    if 30 <= b < 36:  # lupa del pie
        def pie(s):
            y0 = 224
            s.pinta(s.caja(60, y0, 210, y0 + 14), C("2a2f7c 3d479f 5c69cc"), .7)
            ab = 34 * ta
            tal, dedo = (100, y0 - 12 - ab), (168, y0 - 7)
            tob = (112, y0 - 34 - ab)
            s.pinta(s.linea([(118, 110), tob], 14), C("1b2468 27348c"), .4, False)
            hueso(s, (118, 110), tob, 7)
            s.pinta(s.poli([(tal[0] - 11, tal[1] + 9), (tal[0] - 9, tal[1] - 9), (tob[0] + 9, tob[1] + 2), (dedo[0], dedo[1] - 6), (dedo[0] + 10, dedo[1] + 6)]), HUESO, .75)
            for i in range(2):
                if ta > .4:
                    mini(s, 84 + i * 21, y0, ts, i, "frena", 1, (LATON, AGUA)[i])
                else:
                    mini(s, 150 + i * 19, y0 - 14 + i * 3, ts, i, "festeja", 1, (LATON, AGUA)[i])
        lupa(l, pie, 135, 178, 70, q["tobillo"], cam)
    else:
        lupa(l, lambda s: cadera_lupa(s, ts, w, activo), 135, 178, 70, q["cadera"], cam)
    for ini, fin, bien in ((24, 27, False), (27, 30, True), (30, 33, False), (33, 36, True)):
        if ini <= b < fin:
            marca(l, 206, 134, bien, sua(b, ini, .3))
    if b >= 36 or 6 <= b < 24:
        texto(l, 40 if sale else 232, 292, "ATRÁS" if sale else "", 13, (255, 180, 150))
        if not sale:
            texto(l, 45, 292, "ADELANTE", 13, (150, 232, 255))
    return l


def fuera(t, cam):
    l = Lienzo(cam)
    b = t / P
    estudio(l, t, C("8a5a1c c98a34 efb95a ffe09a"), C("2a5a50 3f8272 68ae97 a0d6bd"), (178, 120, 48), P)
    elefante(l, t, sua(b, 45.1, .4) * (1 - sua(b, 47.2, .6)))
    x0, w, h, ta, q = pose(t)
    camilla(l, x0, t, False, .2 + .7 * w)
    hombrera(l, x0)
    animo = "normal" if b < 1 or b >= 47.4 else ("susto" if b < 3 else "panico" if b < 7 else "feliz")
    cuerpo(l, q, t, False, None, animo)
    if 3 <= b < 4.6:
        k = sua(b, 3, .6)
        for i in range(8):
            l.pinta(l.linea([polar((236, 318), i * 45, 10 + 14 * k), polar((236, 318), i * 45, 18 + 18 * k)], 2), FUEGO, .9)
    return l


def escena(t, cam, interior):
    return dentro(t, cam) if interior else fuera(t, cam)
