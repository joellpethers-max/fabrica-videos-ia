"""Short spine en reformer de madera: la columna es un tren de montaña rusa; tiene que bajar vagón por vagón, no chocar en el cuello."""
import math
from functools import lru_cache

import numpy as np

import taller as ta
import tejidos as tj
from taller import GRIS, NEG, ROJO, TEAL, VERDE_L
from tejidos import Placa, R
from motor import *

LIENZO = (360, 640, 3)
TITULO = "Tu columna es una montaña rusa: no choques el cuello 🎢"
DESCRIPCION = ("Si rodás de más, el peso va al cuello. Apoyate en los hombros y bajá vértebra por vértebra, como un tren.\n"
               "🐥 ¿Cuántos pollitos viajan en el tren? Contalos y dejalo en los comentarios.\n"
               "Esquema simplificado. Es un ejercicio avanzado: hacelo con un instructor y evitá rodar si tenés dolor o una lesión de cuello.")
HASHTAGS = "#PorDentro #Pilates #Reformer #Columna #Shorts"
FUENTES = ["https://www.ncbi.nlm.nih.gov/books/NBK470583/", "https://www.ncbi.nlm.nih.gov/books/NBK535373/", "https://www.pilatesanytime.com/exercise-view/6219/video/Pilates-Short-Spine-Massage-by-Amy-Havens"]
IDEA = "Short spine en reformer: la columna como tren de montaña rusa"
BPM = 150
P = .4
DUR = 80 * P
DROP = (52 * P, 68 * P)
CORTES = (-2, -1, DUR + 1, DUR + 2)
PULSO, CAJA, AMBIENTE = "tic", "golpe", None
SUBIDA = (34 * P, 51 * P)
SACUDIDA = .5
_e = [(0, "choca en el cuello", "golpe"), (1, "salta un pollito", "resorte"), (2, "se apilan", "tope"), (4, "choca otra vez", "golpe"), (5, "salta otro", "resorte"), (6, "se acerca", "barrido"),
      (8, "corte: la columna por dentro", "corte"), (10, "etiqueta: peso al cuello", "tecla"), (11, "cruje", "zap"), (12, "aprieta", "estirar"), (13, "cruje", "zap"), (15, "etiqueta: en bloque", "tecla"), (16, "cae de golpe", "golpe"), (17, "rebota", "resorte"), (18, "sube rígida", "cadena"), (20, "cae otra vez", "golpe"),
      (21, "cara de dolor", "zap"), (22, "gota", "gota"), (24, "rebobina", "cadena"), (26, "vuelven los vagones", "cadena"), (28, "apoyo en los hombros", "campana"), (30, "se separan los vagones", "clic"), (31, "clic", "clic"), (32, "clic", "clic"),
      (34, "entramos al disco", "corte"), (36, "el pollito salta en el colchón", "resorte"), (38, "aplasta y reparte", "glup"), (40, "etiqueta", "tecla"), (42, "rebota", "resorte"), (44, "reparte", "glup"), (46, "rebota", "resorte"), (48, "reparte", "glup"), (50, "carga", "motor")]
_e += [(b, "apoya un vagón", "drop" if b == 52 else "clic") for b in range(52, 67)] + [(67, "llega a la estación", "campana")]
_e += [(68, "por fuera: llegaron todos", "magia"), (70, "festejan", "campana"), (72, "cara feliz", "pop"), (73, "pregunta", "tecla"), (75, "sube otra vez", "cadena"), (76, "sube", "cadena"), (77, "sube", "cadena"), (78, "se pasa de largo", "barrido"), (79, "va al choque", "soplido")]
EVENTOS = [(b * P, q, s) for b, q, s in _e]
CARTELES = [(.3 * P, 6.2 * P, ["¡CHOQUE EN", "EL CUELLO!"]), (10 * P, 14.4 * P, ["PESO", "AL CUELLO"]), (15 * P, 20.9 * P, ["COLUMNA", "EN BLOQUE"]),
            (40 * P, 50.9 * P, ["DISCO:", "COLCHÓN DE AGUA"]), (54 * P, 67.9 * P, ["VAGÓN", "POR VAGÓN"]), (72 * P, 75 * P + .04, ["¿CUÁNTOS", "POLLITOS HAY?"])]
G, LEJOS = (126, 350, 1.22), (150, 322, .9)
_c = [(0, *G), (5.4, *G), (7, 118, 392, 2.2), (8, 116, 394, 2.5), (8.01, 122, 388, 2.4), (14, 118, 390, 2.7), (15, 150, 380, 1.9), (21, 152, 382, 1.9), (21.01, 180, 320, 1), (24, 180, 320, 1), (24.01, *G), (27.9, *G),
      (27.91, 140, 378, 2.0), (32, 142, 376, 2.3), (34, 138, 372, 8), (34.01, 180, 320, 1), (52, 180, 320, 1), (52.01, 160, 378, 2.0), (68, 176, 386, 2.0), (68.01, *LEJOS), (72, *LEJOS), (72.01, 180, 320, 1), (75, 180, 320, 1), (75.01, *G), (80, *G)]
CAMARA = [(b * P, x, y, z) for b, x, y, z in _c]
N = 12
VAG = [5.5 + 7.35 * i for i in range(N)]
S0 = (118, 431)


@lru_cache(1)
def SALA():
    return ta.estudio("4a3418 6a4c22 8e6a30 b08a44 cfaa62", "3a2812", "3a1c6a 7a3a94 c85c8c f08a70 ffc078 ffeaa8", "fff0b0 fffdf0", 91, "2c1a2e 472a44 68405e 8c5a7c b07c9e")


def MUSICA(k):
    p = k.p
    raiz = (0, 0, -4, -2, 0, 3, -4, -5)
    for g in range(80):
        t = g * p
        if g == 51:
            continue
        r, drop, micro = raiz[g // 4 % 8] + 2, 52 <= g < 72, 34 <= g < 51
        k.nota(t, r + (12 if g % 2 else 0), .2, .5 if drop else .34, "tuba" if not micro else "bajo")
        k.pon(t, "caja" if g % 2 else "latido", (.5 if g % 2 else 1.0) if drop else .4)
        k.pon(t + p / 2, "tic", .5 if drop or not micro else .25)       # chucu-chucu
        k.pon(t + p * .75, "tic", .3 if drop else .12)
        esc = (0, 3, 5, 7, 10, 12, 15, 17)
        i = g * 2
        if drop:         # baja un escalón por vagón
            for j in (0, 1):
                k.nota(t + j * p / 2, r + 12 + esc[max(0, 7 - (g - 52) // 2 % 8)] + 12 * j, .2, .24)
        else:
            for j in (0, 1):
                k.nota(t + j * p / 2, r + 12 + esc[(i + j) % 8 if g % 16 < 8 else 7 - (i + j) % 8], .2, .13)
        if g % 8 == 0:
            k.nota(t, r + 12, (8 if g != 48 else 3) * p, .10, "colchon")


# ---------- La rueda de la columna ----------
CUELLO = (-12, 14, 103, 188, 188)          # desde dónde se despega, largo de la curva, rumbo del tronco, del muslo y de la pierna
ARRIBA = (16, 40, 100, 172, 74)
ABAJO = (100, 40, 100, 122, 28)
LISTO = (100, 40, 100, 62, 60)
BLOQUE_A, BLOQUE_B = (-12, 4, 88, 150, 90), (-12, 4, 6, 96, 40)
_mz = lambda a, b, k: tuple(mez(x, y, k) for x, y in zip(a, b))


def pose(b):
    w = math.sin(b * math.pi / 2)
    if b < 14.5:
        return _mz(CUELLO, (-12, 14, 99, 180, 184), .5 - .5 * math.cos(b * math.pi / 2))
    if b < 24:
        if b < 15.4:
            return _mz(CUELLO, BLOQUE_A, sua(b, 14.5, .9))
        if b < 18:
            k = min(max(b - 15.4, 0) / .6, 1) ** 2
            return _mz(BLOQUE_A, BLOQUE_B, k - (.10 * math.sin((b - 16) * math.pi) if 16 < b < 17 else 0))
        k = 1 - sua(b, 18, 1.2) + min(max(b - 19.4, 0) / .6, 1) ** 2
        return _mz(BLOQUE_A, BLOQUE_B, k)
    if b < 28:
        return _mz(CUELLO, ARRIBA, sua(b, 24, 3))
    if b < 52:
        return _mz(ARRIBA, (20, 40, 97, 168, 78), .5 - .5 * w)
    if b < 68:
        k = (math.floor(b - 52) + sua(b % 1, 0, .55)) / 16
        return _mz(ARRIBA, ABAJO, k)
    if b < 75:
        return _mz(ABAJO, LISTO, sua(b, 68, 2))
    return _mz(LISTO, CUELLO, sua(b, 75, 4.6))


def esqueleto(b):
    s0, lar, tr, mu, pi_ = pose(b)

    def rumbo(s):
        h = tr * np.clip((s - s0) / lar, 0, 1)
        return np.where(s < 100, h, np.where(s < 178, mu, pi_))
    return ta.eje_ang(*S0, rumbo), s0


def malo(b):
    return b < 24 or b > 78.4


def pila(b):
    """Cuánto se amontonan los vagones contra el cuello."""
    if b < 14.5:
        return .55 + .45 * abs(math.cos(b * math.pi / 4)) ** .5
    if b < 24:
        return 1 - sua(b, 14.5, .8)
    if b < 28:
        return 0
    return sua(b, 77.6, 2.4)


def vagones(b):
    k = pila(b)
    return [mez(s, -1 + 4.3 * i, k) for i, s in enumerate(VAG)]


@lru_cache(8)
def _vagon(c):
    p = Placa(-6, -4, 6, 7, 6, 95)
    q = p.forma([(-4.6, -2.4), (4.6, -2.4), (4.2, 3.4), (-4.2, 3.4)])
    p.pon(q, R(ta.AUTOS[c]), np.clip(p.luz(q, 4), 0, 1), .7)
    p.pon(q & (np.abs(p.Y + .2) < .5), R("fff4c0"), 0, 0)
    for x in (-2.4, 2.4):
        p.pon(p.elipse_(x, 4.1, 1.7, 1.7), R("14141e 5a5e78"), .2, .4); p.pon(p.elipse_(x, 4.1, .6, .6), R("f0f4ff"), 0, 0)
    return p


def tren(l, ej, b, dentro=False):
    """Vía y vagones sobre la columna, cada uno con su pollito."""
    vv = -9.4
    if not dentro:            # ventana de rayos X: el túnel de la vía
        q = [tj.lugar(ej, s, vv + .6) for s in np.linspace(-2, 90, 50)]
        l.color(l.linea(q, 8.4), NEG); l.color(l.linea(q, 7.4), (24, 34, 74))
        for s in np.arange(0, 90, 3.4):
            l.color(l.linea([tj.lugar(ej, s, vv - 5.6), tj.lugar(ej, s, vv - 2.8)], .55), (176, 112, 56))
        for o in (-5.1, -3.5):
            l.color(l.linea([tj.lugar(ej, s, vv + o) for s in np.linspace(-2, 90, 50)], .4), (214, 224, 244))
    k = pila(b)
    for i, s in enumerate(vagones(b)):
        a = ta.rumbo_en(ej, max(s, 1))
        sal = 0
        if k > .7 and i in (3, 6, 9):           # salen despedidos con el choque
            f = (b % 4) / 4
            sal = 30 * math.sin(min(f * 1.4, 1) * math.pi) * (1 + .2 * (i % 2))
        o = 1.3 * math.sin(b * math.pi * 2 + i) * (k > .3)
        festeja = 52 <= b < 75 or 28 <= b < 34
        c = tj.lugar(ej, s, vv + 5.0 + o + sal)
        ta.rigida(l, ta.pollito(int((festeja and (int(b * 2) + i) % 2 == 0) or sal > 2), malo(b)), *c, a + (300 * (b % 4) / 4 if sal > 2 else 0), .35 if not dentro else .31)
        c = tj.lugar(ej, s, vv + (0 if not dentro else 1.4) + o)
        ta.rigida(l, _vagon(i % 5), *c, a + (8 * math.sin(i * 2) * k), .82 if not dentro else .5)


@lru_cache(1)
def _marco():
    return ta.bastidor("madera", -30, 354, True)


@lru_cache(1)
def _carro():
    return ta.carro("madera")


def soga(l, F, oscuro=False):
    a, z = np.array(F), np.array([-21, 382.5])
    s = np.linspace(0, 1, 40)
    q = [tuple(x) for x in a + np.outer(s, z - a) + np.outer(np.sin(s * math.pi) * 5, [0, 1])]
    l.color(l.linea(q, 2), NEG)
    m = l.linea(q, 1.1)
    l.color(m, (52, 78, 100) if oscuro else (238, 214, 166))
    if not oscuro:
        l.color(m & (np.hypot(l.X - a[0], l.Y - a[1]) % 5 < 1.6), (112, 82, 54))


def maquina(l, oscuro=False):
    k = dict(tono=ta.noche) if oscuro else {}
    tj.pega(l, "fondo", _marco, **k)
    ta.resortes(l, 226, 344, 4, oscuro)
    with ta.corrido(l, 12):
        tj.pega(l, "fondo", _carro, **k)


def _pies(l, ej, dentro):
    F = tj.lugar(ej, 254, 0)
    g = ta.rumbo_en(ej, 252)
    u = np.array([math.cos(math.radians(g)), math.sin(math.radians(g))])
    tj.pega(l, "pie", (dentro,), *F, g - 90 + 38)
    o = np.array(F) + u * 6
    n = np.array([-u[1], u[0]])
    if not dentro:
        l.pinta(l.linea([tuple(o - n * 8), tuple(o + n * 8)], 3.2), C("5a2f16 a8344c f07a86"), .55)
    return tuple(o + u * 5)


def exterior(t, cam):
    l = Lienzo(cam)
    b = t / P
    ej, s0 = esqueleto(b)
    mal = malo(b)
    golpe = math.exp(-(b % 4) * 1.6) if b < 8 else 0
    tj.pega(l, "fondo", SALA)
    maquina(l)
    F = _pies(l, ej, False)
    soga(l, F)
    ta.lamina(l, ej, "piel")
    hx = S0[0] - 32 + (math.sin(t * 40) if mal else 0)
    tj.pega(l, "cara", ("dolor" if mal else "foco" if b < 68 or b > 75 else "feliz", 0), hx - 2 * golpe, 420 - 1.5 * golpe, -84 + (7 * golpe if mal else 3 * math.sin(b * math.pi / 4)), .88)
    ta.lamina(l, ta.eje_libre([(S0[0] + 6, 432), (S0[0] + 28, 438), (S0[0] + 50, 440.5), (S0[0] + 74, 441), (S0[0] + 94, 441)], 108), "brazo")
    if mal:
        x, y = S0[0] - 5, 428
        z = l.elipse(x, y, 13, 12) & (l.a.astype(int) @ [1, 0, -1] > 40)
        ta.rojo(l, z, .4 + .5 * golpe)
    tren(l, ej, b)
    if mal and b < 24:
        ta.punzada(l, S0[0] - 4, 426, b / 2, .9)
        ta.gotas(l, 92, 402, b)
    if 68 <= b < 72:
        k = sua(b, 70, .8)
        for i in range(12):
            q = ta.tj_polar((150, 380), i * 30 + 10, 40 + 80 * k)
            ta.chispa(l, *q, 9 * (1.1 - k) * (b >= 70), (VERDE_L, (255, 214, 90), (255, 134, 184))[i % 3])
    ta.polvo(l, t, (255, 236, 190), 30, 5)
    return l


@lru_cache(1)
def _cervical():
    """Las siete vértebras del cuello, entre el hombro y la cabeza."""
    p = Placa(-32, -14, 8, 12, 6, 96)
    piel = p.forma([(6, -12), (-10, -11), (-28, -10), (-28, 8), (-10, 9), (6, 10)])
    p.pon(piel, tj.PIEL_C, .7, .8)
    p.pon(p.forma([(6, -9.4), (-10, -8.6), (-27, -8), (-27, 5.6), (-10, 6.8), (6, 8)]), tj.MUSCULO2, .3 + .2 * p.ruido(1.5), .4)
    p.fibras(p.forma([(5, -8), (-10, -7), (-26, -6), (-26, -2), (-10, -2), (5, -1)]), (5, -5), (-26, -4), paso=.6, luz=2)
    for i in range(7):
        x = 2.4 - 4.2 * i
        y = 3.4 - .4 * math.sin(i / 6 * math.pi) * 6
        p.pon(p.elipse_(x - 2.1, y, .7, 2.3), tj.DISCO, .8, .3)
        p.esponja(p.forma([(x - 1.6, y - 2.4), (x + 1.6, y - 2.4), (x + 1.6, y + 2.4), (x - 1.6, y + 2.4)]), .9, i, .5)
        p.pon(p.tubo([(x, y + 2.6), (x + 1, y + 4.6)], .6), tj.HUESO_C, .7, .3)
    return p


def interior(t, cam):
    b = t / P
    ej, s0 = esqueleto(b)
    mal = malo(b)
    gol = math.exp(-(b - 16) * 2) if 16 <= b < 18 else math.exp(-(b - 20) * 2) if 20 <= b < 21 else 0
    if gol:
        cam = (cam[0], cam[1] + 3 * gol * math.sin(t * 80), cam[2])
    l = Lienzo(cam)
    ta.fondo_corte(l, t)
    maquina(l, True)
    cue = mal and b < 14.5
    apr = .5 + .5 * math.sin(b * math.pi / 2) if cue else 0
    tj.pega(l, "cara", ("dolor" if mal else "alivio", 0), S0[0] - 33, 419, -84, .88, tono=lambda c: c * [.34, .40, .55] + [8, 16, 34])
    F = _pies(l, ej, True)
    soga(l, F, True)
    ta.lamina(l, ej, "dentro")
    ta.muestra(l, _cervical(), (l.X - S0[0]) * (1 + .12 * apr), l.Y - 431)
    if cue:
        w = np.clip(1.3 - np.hypot((l.X - S0[0] + 9) / 15, (l.Y - 432) / 10), 0, 1)
        z = w > 0
        ta.rojo(l, z, (.45 + .55 * apr) * w[z])
        for i in range(4):
            ta.chispa(l, S0[0] + 1 - 7 * i, 433, 1.5 + 4 * apr * (.6 + .4 * math.sin(t * 30 + i)), (255, 92, 60))
        ta.flecha(l, S0[0] + 52, 372 + 5 * apr, 246, 34, "8a1c1c ff5a46 ffc0a8")
    tren(l, ej, b, True)
    if 14.5 < b < 21:            # rígida como una tabla
        q = [tj.lugar(ej, 4, -23), tj.lugar(ej, 96, -23)] if gol < .02 else [tj.lugar(ej, 4, 24), tj.lugar(ej, 96, 24)]
        l.color(l.linea(q, 2.2), NEG); l.color(l.linea(q, 1.2), ROJO)
        if gol:
            for i in range(9):
                x = 126 + 13 * i
                l.color(l.linea([(x, 450), (x + (i - 4) * 2, 450 + 5 + 9 * (1 - gol))], 1.1 * gol + .1), (255, 226, 92))
    if b >= 28:             # la parte que ya apoyó queda encendida
        toca = s0 + 6
        for i, s in enumerate(VAG):
            if s < toca:
                x, y = tj.lugar(ej, s, -19.5)
                nuevo = max(0, 1 - (toca - s) / 8)
                l.color(l.caja(x - 2.9, y - .4, x + 2.9, y + 2), NEG); l.color(l.caja(x - 2.4, y, x + 2.4, y + 1.5), VERDE_L)
                if b >= 52 and nuevo > 0:
                    ta.chispa(l, x, y - 1, 8 * nuevo, (214, 255, 216))
        if b >= 52:
            x, y = tj.lugar(ej, min(s0 + 26, 94), -27)
            ta.flecha(l, x + 3, y - 9, -78, 22)
    return l


# ---------- El disco: un colchón de agua ----------
@lru_cache(1)
def _cuerpo_v():
    """Cuerpo de una vértebra, cara de contacto en y = 0, hacia abajo el hueso."""
    p = Placa(-150, -4, 150, 260, 3, 97)
    q = p.forma([(-132, 2), (-60, 0), (0, 1.4), (60, 0), (132, 2), (126, 30), (110, 90), (116, 160), (130, 250), (-130, 250), (-116, 160), (-110, 90), (-126, 30)])
    p.esponja(q, 9, 5, 4.5)
    b = q & (p.Y < 11)
    p.pon(b, tj.DISCO, np.clip(.95 - p.Y / 16, 0, 1), .8)
    return p


def _salto(b):
    """Compresión del disco, inclinación y altura del pollito que salta."""
    if b < 36:
        return .08, 0, 70 * (1 - ((b - 34) / 2) ** 2) if b > 34 else 70
    f = ((b - 36) % 4) / 4 if b < 50 else .5
    if f < .4:                   # aplastado: el agua reparte
        c = math.sin(f / .4 * math.pi) ** .8
        return .08 + .8 * c, 0, -10 * c
    u = (f - .4) / .6
    return .08 - .12 * math.sin(min(u * 3, 1) * math.pi) * (1 - u), 0, 92 * math.sin(u * math.pi)


def disco(t, cam):
    l = Lienzo((180, 320, 1))
    b = t / P
    c, _, h = _salto(b)
    l.pinta(np.ones((H, W), bool), C("120a26 1c1038 2a184c"), np.clip(.7 - np.hypot(PX - 180, PY - 330) / 520 + .1 * np.sin(PX / 23 + 2 * np.sin(PY / 31)), 0, 1), False)
    alto = 124 * (1 - .30 * c)
    y1 = 420                     # cara de la vértebra de abajo
    y0 = y1 - alto
    ix = .055 * math.sin((b - 36) * math.pi / 4) * c
    sup = y0 + (PX - 180) * ix
    # anillo de fibras, en capas cruzadas, que se abomba
    f = np.clip((PY - sup) / (y1 - sup), 0, 1)
    an = 128 + (10 + 26 * c) * np.sin(f * math.pi)
    u = (PX - 180) / an
    dis = (PY > sup - 6) & (PY < y1 + 6) & (np.abs(u) < 1)
    capa = np.abs(u) * 11
    n = np.floor(capa)
    hilo = np.sin((PY * np.where(n % 2, 1, -1) * .55 + PX * .5))
    l.pinta(dis, C("1d4a66 2f7394 58a6c0 9ad8e2 e0fafa"), np.clip(.48 + .2 * hilo + .3 * (np.abs(capa % 1 - .5) < .3) - .18 * np.abs(u) - .25 * (PX > 180) * np.abs(u), 0, 1))
    l.color(dis & (np.abs(capa % 1) < .07), (18, 50, 78))
    # núcleo de gel
    r = np.sqrt((u / (.50 + .12 * c)) ** 2 + ((f - .5) / .43) ** 2)
    gel = dis & (r < 1)
    l.color(dis & (r < 1.06), (14, 40, 84))
    ola = np.sin(PX / 13 + 2 * np.sin(PY / 11 + t * 3) + t * 2.4) * np.sin(PY / 9 - t * 2)
    l.pinta(gel, C("0c3c8c 1668c4 2f9cec 7cd4ff d8f8ff"), np.clip(.78 - .5 * r + .22 * ola + .15 * c, 0, 1))
    rg = np.random.default_rng(3)
    for i in range(26):               # agua
        a, d = rg.uniform(0, 6.28), rg.uniform(.1, .82)
        a += t * rg.uniform(-.6, .6)
        x = 180 + math.cos(a) * d * (.5 + .12 * c) * (138 + 26 * c)
        y = (y0 + y1) / 2 + math.sin(a) * d * .42 * alto
        z = rg.uniform(1.6, 4)
        l.color(l.elipse(x, y, z), (180, 238, 255)); l.color(l.elipse(x - z * .3, y - z * .3, z * .4), (255, 255, 255))
    if c > .3:                       # la presión sale pareja hacia todos lados
        for a in (0, 38, 142, 180, 218, 322):
            q = (180 + 44 * math.cos(math.radians(a)), (y0 + y1) / 2 - 18 * math.sin(math.radians(a)))
            ta.flecha(l, *q, a, 14 + (34 if a in (0, 180) else 12) * c, "1c7a68 6ef0d8 d6fff4")
    ta.muestra(l, _cuerpo_v(), PX - 180, PY - y1)
    ta.muestra(l, _cuerpo_v(), PX - 180, (sup - PY) * (1 + .02 * c))
    y = sup[0, 180] - 122           # el pollito salta sobre la vértebra
    cx = 232
    corte = PY < y                   # la vértebra de arriba se ve cortada: ahí está parado
    l2 = np.clip(l.a * .22 + np.array([10, 6, 24]), 0, 255).astype(np.uint8)
    l.a = np.where(corte[..., None], l2, l.a)
    l.color((np.abs(PY - y) < 2.4) & (np.abs(PX - 180) < 118), NEG)
    l.color((np.abs(PY - y) < 1.2) & (np.abs(PX - 180) < 116), (255, 244, 216))
    ta.rigida(l, ta.pollito(int(h > 8)), cx, y - 27 - max(h, 0) + (4 if h < 0 else 0), 6 * math.sin(b * 2), 2.4)
    if h < 0:
        for sg in (-1, 1):
            for i in range(3):
                l.color(l.linea([(cx + sg * (36 + 9 * i), y - 5 - 5 * i), (cx + sg * (48 + 11 * i), y - 9 - 9 * i)], 1.6), (255, 226, 92))
    ta.polvo(l, t, (200, 230, 255), 18, 6)
    return l


def feliz(t, cam):
    l = ta.retrato(t, t / P, "feliz", SALA)
    for i in range(7):               # el tren cruza por delante
        x = -40 + 210 * (t - 72 * P) / (3 * P) + 58 * i - 150
        y = 604 + 3 * math.sin(t * 14 + i)
        ta.rigida(l, ta.pollito((int(t * 5) + i) % 2), x, y - 26, 0, 1.5)
        ta.rigida(l, _vagon(i % 5), x, y, 0, 5.2)
        l.color(l.linea([(x + 23, y + 6), (x + 35, y + 6)], 2), NEG)
    return l


_m = ta.Montaje(P, [(0, 8, "fuera"), (8, 21, "dentro"), (21, 24, "dolor"), (24, 27.9, "fuera"), (27.9, 34, "dentro"), (34, 52, "disco"), (52, 68, "dentro"), (68, 72, "fuera"), (72, 75, "feliz"), (75, 80, "fuera")], _c,
                {"fuera": exterior, "dentro": interior, "disco": disco, "dolor": lambda t, c: ta.retrato(t, t / P, "dolor", SALA), "feliz": feliz},
                [(8, 21, "ANATOMÍA"), (27.9, 51.98, "FISIOLOGÍA"), (51.98, 72, "BIOMECÁNICA")], (24, 27.4), 51,
                [(112, ROJO, None), (500, ROJO, lambda t: (S0[0] - 10, 432)), (500, ROJO, None), (510, TEAL, None), (510, VERDE_L, None), (470, VERDE_L, None)])
escena, cartel = _m.escena, _m.cartel
