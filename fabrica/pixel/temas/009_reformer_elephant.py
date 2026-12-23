"""Elephant en reformer: anatomía de la cadera, el reflejo que afloja al músculo contrario y el fémur como péndulo. Vals lento, compás de 3 a 90 BPM."""
import math

import numpy as np

from anatomia import *
from cuerpo import *
from motor import *

IDEA = "Pilates reformer: elephant"
TITULO = "Elephant: no empujes con los hombros 🐘"
DESCRIPCION = ("En el elephant el tronco y los hombros quedan quietos: las piernas se balancean desde la cadera. Glúteos e isquios lo llevan atrás; al volver el resorte ayuda, con flexores y abdomen controlando. Cuando un músculo tira, la médula manda a aflojar al contrario.\n"
               "Esquema simplificado. Mostramos la versión de espalda redonda; también existe con espalda plana. Si te duele, pará y consultá a tu instructor.")
HASHTAGS = "#PorDentro #PilatesReformer #Elephant #Biomecanica #Shorts"
FUENTES = ["https://pilatesishealth.com/exercises/reformer/elephant/", "https://www.pilatesencyclopedia.com/blog/sneak-preview-of-the-reformer-repertoire",
           "https://www.wikipedia.org/wiki/Reflexive_antagonism", "https://pmc.ncbi.nlm.nih.gov/articles/PMC1180047", "https://www.ncbi.nlm.nih.gov/books/NBK535418/",
           "https://www.pilatesanytime.com/exercise-view/6234/video/Pilates-Elephant-by-Sarah-Bertucelli"]
BPM = 90
P = 60 / BPM
DUR = 44
DROP = (54 * P, 63 * P)
CORTES = (4 * P, 5.6 * P, 62 * P, 63.2 * P)
SUBIDA = (42 * P, 53 * P)
Q = 18  # golpes (6 compases) que ocupan anatomía y fisiología
AMBIENTE = None
SACUDIDA = .5

_e = [(0, "Pipo se va con los hombros", "estirar"), (1, "se balancea entero", "aire"), (2, "se pasa", "tic"), (3, "¡nariz contra la barra!", "golpe"), (4, "zoom", "barrido"), (5, "rayos X", "zap")]
for _c in (6, 12, 18, 36, 42):
    _e += [(_c, "tira la cuadrilla de atrás", "drop" if _c == 36 else "engranaje"), (_c + 1, "sale el carro", "tic"), (_c + 2, "llega atrás", "tic"),
           (_c + 3, "tira la de adelante", "engranaje" if _c < 42 else "corte"), (_c + 4, "vuelve el carro", "tic"), (_c + 5, "llega", "tic")]
_e += [(24, "los hombros se mueven", "tope"), (25, "se van", "estirar"), (26, "vuelven", "estirar"), (27, "se anclan", "campana"), (28, "sale solo la pierna", "engranaje"), (29, "y vuelve", "tic"),
       (30, "se levantan los talones", "resorte"), (31, "tiembla", "tic"), (32, "se resbala", "tic"), (33, "talones al piso", "campana"), (34, "se estira atrás", "estirar")]
_n = [(12, "cabeza del fémur en su copa", "tecla"), (13, "gira", "tic"), (14, "crece el glúteo mayor", "estirar"), (15, "gira", "tic"), (16, "crecen los isquiotibiales", "estirar"), (17, "gira", "tic"),
      (18, "crece el psoas ilíaco", "estirar"), (19, "gira", "tic"), (20, "crece el recto femoral", "estirar"), (21, "todo se mueve", "engranaje"), (22, "gira", "tic"), (23, "gira", "tic"),
      (24, "entra la médula", "zap"), (25, "chispa al glúteo", "laser"), (26, "chispa", "laser"), (27, "cambia la orden", "zap"), (28, "chispa al psoas", "laser"), (29, "chispa", "laser"),
      (30, "cambia la orden", "zap"), (31, "chispa", "laser"), (32, "chispa", "laser"), (33, "cambia la orden", "zap"), (34, "chispa", "laser"), (35, "chispa", "laser")]
# el cuerpo entero: 0-12 igual, 36-42 fuerzas, 42-54 errores, 54-66 todo junto
EVENTOS = sorted([(b * P, q, s) for b, q, s in _n] + [((b if b < 12 else b + 24 if b < 18 else b + Q) * P, q, s) for b, q, s in _e if not 18 <= b < 24])
CARTELES = [
    (1.2 * P, 3.6 * P, ["¿ASÍ LO", "HACES?"]),
    (7 * P, 11.6 * P, ["TODO DESDE", "LA CADERA"]),
    (24.5 * P, 35.6 * P, ["UNO TIRA,", "OTRO AFLOJA"]),
    (36.5 * P, 41.6 * P, ["RESORTE FRENA", "O AYUDA"]),
    (42 * P, 46.6 * P, ["HOMBROS", "QUIETOS"]),
    (48 * P, 52.6 * P, ["TALONES", "ABAJO"]),
]
CAMARA = [(0, 135, 262, .97), (2.8 * P, 135, 262, .97), (4.6 * P, 175, 300, 1.7), (5 * P, 175, 300, 1.7), (7 * P, 135, 240, 1), (42 * P, 135, 240, 1), (51 * P, 138, 244, 1.06),
          (54 * P, 135, 240, 1), (62 * P, 135, 240, 1), (64 * P, 135, 262, .97), (DUR, 135, 262, .97)]


def MUSICA(k):
    """Vals de elefante: tuba en el uno, golpecitos en el dos y el tres, y silbido en el péndulo."""
    p = k.p
    base = [0, 0, 0, -5, 0, 5, 0, -5, 3, 3, 5, 5, 0, 5, -5, 0]
    mel = {2: (7, 12, 10), 3: (7, 5, 3), 4: (7, 12, 15), 5: (12, 10, 8), 6: (7, 12, 10), 7: (7, 5, 7), 12: (12, 15, 19), 13: (17, 15, 12), 14: (11, 14, 17), 15: (12, 7, 0)}
    for n_ in range(22):
        t0 = n_ * 3 * p
        if 4 <= n_ < 12:  # anatomía y nervios: el vals queda en puntas de pie
            r = (0, 0, 5, 0, 0, 3, 0, -5)[n_ - 4]
            k.nota(t0, r, p * 1.6, .42, "tuba")
            k.nota(t0, r + 12, 3 * p, .2, "colchon")
            for g in range(3):
                k.nota(t0 + g * p, r + 12 + (0, 7, 12)[g if n_ % 2 else 2 - g], .4, .2)
                if n_ >= 8:
                    k.nota(t0 + (g + .5) * p, r + 24 + (3, 7, 10)[g], .15, .11)
                    k.pon(t0 + g * p, "latido", .45)
            continue
        c = n_ if n_ < 4 else n_ - 8 if n_ < 14 else n_ - 6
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


def cadera(l, t, w, act, capa, h=(128, 222), largo=150):
    """Primer plano de la cadera con el tronco inclinado: pelvis, fémur y los músculos de adelante y de atrás."""
    u, f = (.87, .5), (-.5, .87)
    R = lambda a, b: (h[0] + u[0] * a + f[0] * b, h[1] + u[1] * a + f[1] * b)
    a = -90 - mez(-5, 28, w)
    k = polar(h, a, largo)
    pie = polar(k, a, 120)
    ade = lambda q, d: polar(q, a + 90, d)   # hacia el frente del muslo
    atr = lambda q, d: polar(q, a - 90, d)
    silueta(l, [R(170, -4), R(90, -6), R(14, -8), polar(h, a, 40), k, pie], [52, 50, 50, 46, 30, 26])
    for i in range(6):  # sacro y lumbares
        x, y = R(44 + i * 19, -34 + 4 * math.sin(i))
        vertebra(l, x, y, 13, math.atan2(u[1], u[0]) + math.pi)
    # profundos primero
    vientre(l, R(-16, -30), atr(polar(h, a, 78), 50), atr(polar(k, a, 14), 12), 17, act["isquios"], capa("isquios"))
    il = [(-16, -6), (-24, -26), (-8, -34), (14, -26), (34, -40), (64, -36), (78, -8), (66, 24), (40, 20), (14, 24), (-14, 26), (-22, 12)]
    l.pinta(l.poli([R(*q) for q in il]), HUESO, np.clip(.98 - (l.Y - h[1] + 50) / 150, 0, 1))
    l.pinta(l.elipse(*R(-14, 8), 7, 6), PIEL, .3)
    l.pinta(l.elipse(*h, 19), C("5a5684 8f8bb8"), .6)  # acetábulo
    vientre(l, R(118, -22), R(44, 20), ade(polar(h, a, 34), 5), 13, act["psoas"], capa("psoas"))
    hueso_largo(l, k, pie, 8.5, (2, 1))
    hueso_largo(l, polar(h, a, 6), k, 9.5, (1.3, 2))
    l.pinta(l.elipse(*h, 15), HUESO, np.clip(1.05 - np.hypot(l.X - h[0] + 5, l.Y - h[1] + 5) / 26, 0, 1))
    ro = ade(k, 19)
    vientre(l, R(36, 20), ade(polar(h, a, 74), 46), ro, 12, act["recto"], capa("recto"))
    l.pinta(l.elipse(*ro, 9), HUESO, .9)
    vientre(l, R(58, -40), R(-52, -66), atr(polar(h, a, 50), 7), 21, act["gluteo"], capa("gluteo"))
    return R, a, k


def anatomia(t):
    l = Lienzo((135, 240, 1))
    b = t / P
    fondo_rx(l, t, P)
    ini = {"gluteo": 14, "isquios": 16, "psoas": 18, "recto": 20}
    act = {n: (.3 + .6 * math.exp(-((b - i) % 2) * 1.5) if b >= i else 0) for n, i in ini.items()}
    R, a, k = cadera(l, t, pendulo(b), act, lambda n: sua(b, ini[n], .5))
    h = (128, 222)
    for i, f, nom, pt, lug, c in ((12, 15, "CABEZA DEL FÉMUR", h, (76, 156), CELESTE_T), (13, 16, "PELVIS", R(58, 0), (222, 172), CELESTE_T), (14, 24, "GLÚTEO MAYOR", R(-6, -46), (64, 150), NARANJA_T),
                                  (16, 24, "ISQUIOTIBIALES", polar(polar(h, a, 84), a - 90, 27), (54, 420), NARANJA_T), (18, 24, "PSOAS ILÍACO", R(70, 1), (212, 172), NARANJA_T),
                                  (20, 24, "RECTO FEMORAL", polar(polar(h, a, 88), a + 90, 28), (212, 400), NARANJA_T)):
        if i <= b < f:
            etiqueta(l, nom, pt, lug, sua(b, i, .3), c)
    capitulo(l, 1, "ANATOMÍA", sua(b, 12, .4))
    return l


def reflejo(t):
    """La médula enciende a un músculo y apaga al contrario."""
    l = Lienzo((135, 240, 1))
    b = t / P
    fondo_rx(l, t, P)
    atras = b % 6 < 3
    k = sua(b % 3, 0, .35)
    on, off = mez(.15, 1, k), mez(1, .1, k)
    ga, ps = (on, off) if atras else (off, on)
    h = (128, 288)
    R, a, _ = cadera(l, t, pendulo(b), {"gluteo": ga, "isquios": ga, "psoas": ps, "recto": ps}, lambda n: 1.0, h, 130)
    # corte de la médula con su mariposa gris
    l.pinta(l.elipse(135, 168, 42, 25), C("c9a24a e8cf86 fff3c4"), np.clip(1 - (l.Y - 146) / 60, 0, 1))
    for d in (-1, 1):
        l.pinta(l.elipse(135 + d * 15, 160, 8, 12) | l.elipse(135 + d * 13, 178, 6, 9) | l.caja(128, 164, 142, 172), C("a85a78 d98aa4"), .6, False)
    gl, pz = R(-10, -46), R(66, 0)
    for d, fin, viva in ((-1, gl, atras), (1, pz, not atras)):
        impulso(l, ((135 + d * 16, 168), (135 + d * 88, 176), fin), t, P, VERDE_T, viva)
        x, y = 135 + d * 62, 172
        l.pinta(l.elipse(x, y, 11), VERDE if viva else GOMA, .55)
        l.color(l.caja(x - 6, y - 1.5, x + 6, y + 1.5) | (l.caja(x - 1.5, y - 6, x + 1.5, y + 6) if viva else l.caja(0, 0, 0, 0)), (255, 255, 255))
    etiqueta(l, "MÉDULA", (135, 150), (135, 143), 1, (255, 229, 60))
    etiqueta(l, "TIRA" if atras else "AFLOJA", polar(polar(h, a, 74), a - 90, 27), (46, 400), 1, VERDE_T if atras else (150, 140, 180))
    etiqueta(l, "AFLOJA" if atras else "TIRA", polar(polar(h, a, 74), a + 90, 26), (220, 400), 1, (150, 140, 180) if atras else VERDE_T)
    capitulo(l, 2, "FISIOLOGÍA")
    return l


def dentro(t, cam):
    b = t / P
    if 12 <= b < 24:
        return anatomia(t)
    if 24 <= b < 36:
        l = reflejo(t)
        if b < 25:
            entra(l, anatomia(23.99 * P), t, 24 * P, .8 * P, 128, 222)
        return l
    if 36 <= b < 42:
        tv = t - 24 * P
        l = completo(tv, cam)
        x0, w, _, _, q = pose(tv)
        sale = b < 39
        x = x0 + 40
        flecha(l, (x + (30 if sale else 0), RIEL + 30), 180 if sale else 0, 34, VERDE_T, 3)  # hacia dónde va el carro
        texto(l, x + 14, RIEL + 47, "CARRO", 11, VERDE_T)
        flecha(l, (214, RIEL + 30), 0, 14 + 16 * w, NARANJA_T, 3)  # el resorte siempre tira hacia la barra
        texto(l, 226, RIEL + 47, "RESORTE", 11, NARANJA_T)
        texto(l, 60, 316, "FRENA" if sale else "AYUDA", 20, ROJO_T if sale else VERDE_T)
        capitulo(l, 3, "BIOMECÁNICA", sua(b, 36, .4) * (1 - sua(b, 38, .3)))
        return l
    return completo(t - Q * P if b >= 42 else t, cam)


def completo(t, cam):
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
    t = t - Q * P if t > 30 * P else t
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
