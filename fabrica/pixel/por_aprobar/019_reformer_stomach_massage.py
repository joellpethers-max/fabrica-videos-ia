"""Stomach massage en reformer de aluminio: el segundo corazón está en la pantorrilla y bombea cuando el talón baja y sube."""
import math
from functools import lru_cache

import numpy as np

import taller as ta
import tejidos as tj
from taller import GRIS, NEG, ROJO, TEAL, VERDE_L
from tejidos import Placa, R
from motor import *

LIENZO = (360, 640, 3)
TITULO = "Tenés un segundo corazón… y está en tu pierna 🫀"
DESCRIPCION = ("Stomach massage: cuando el talón baja y sube, la pantorrilla aprieta las venas y empuja la sangre hacia arriba. Con el talón quieto, bombea menos.\n"
               "Esquema simplificado: \"segundo corazón\" es una forma de decir, la pantorrilla ayuda al corazón pero no lo reemplaza. Si tenés hinchazón o dolor en la pierna, consultá a un profesional.")
HASHTAGS = "#PorDentro #Pilates #Reformer #Circulacion #Shorts"
FUENTES = ["https://openstax.org/books/anatomy-and-physiology-2e/pages/20-2-blood-flow-blood-pressure-and-resistance", "https://pmc.ncbi.nlm.nih.gov/articles/PMC7510250/", "https://pmc.ncbi.nlm.nih.gov/articles/PMC5366896/"]
IDEA = "Stomach massage: la pantorrilla como segundo corazón"
BPM = 80
P = .75
DUR = 44 * P
DROP = (29 * P, 37 * P)
CORTES = (-2, -1, DUR + 1, DUR + 2)
PULSO, CAJA, AMBIENTE = "latido", "golpe", None
SUBIDA = (19 * P, 28 * P)
SACUDIDA = .5
_e = [(0, "laten dos corazones", "latido"), (1, "empuja", "estirar"), (2, "uno se apaga", "latido"), (3, "vuelve", "soplido"), (4, "se acerca la cámara", "barrido"),
      (5, "corte: la pierna por dentro", "corte"), (6, "etiqueta", "tecla"), (7, "la sangre se frena", "gota"), (8, "late flojo", "latido"), (9, "etiqueta: lento", "tecla"), (10, "la sangre se frena", "gota"), (11, "late flojo", "latido"),
      (12, "cara de esfuerzo", "suspiro"), (13, "gota", "gota"), (14, "rebobina", "cadena"), (15, "vuelve atrás", "cadena"), (16, "se enciende la pantorrilla", "laser"), (17, "sube el talón", "latido"), (18, "se acerca", "barrido"),
      (19, "entramos a la vena", "corte"), (20, "aprieta", "glug"), (21, "suelta", "aire"), (22, "aprieta", "glug"), (23, "suelta", "aire"), (24, "aprieta", "glug"), (25, "suelta", "aire"), (26, "aprieta", "glug"), (27, "sube", "burbuja"),
      (29, "empuja con las piernas", "drop"), (30, "baja el talón", "estirar"), (31, "sube el talón: bombea", "glug"), (32, "vuelve", "soplido"), (33, "empuja", "latido"), (34, "baja el talón", "estirar"), (35, "sube el talón: bombea", "glug"), (36, "vuelve", "soplido"),
      (37, "por fuera: laten los dos", "magia"), (38, "baja el talón", "estirar"), (39, "bombea", "glug"), (40, "cara feliz", "pop"), (41, "campana", "campana"), (42, "otra vez", "barrido"), (43, "talón quieto", "tope")]
EVENTOS = [(b * P, q, s) for b, q, s in _e]
CARTELES = [(.15 * P, 3.9 * P, ["¡TENÉS", "DOS CORAZONES!"]), (6 * P, 8.9 * P, ["TALÓN QUIETO:", "BOMBEA MENOS"]), (9 * P, 11.9 * P, ["LA SANGRE", "SUBE LENTO"]),
            (21 * P, 27.9 * P, ["APRIETA", "Y SUBE"]), (30 * P, 36.9 * P, ["TALÓN BAJA,", "TALÓN SUBE"]), (40.1 * P, 42.1 * P, ["¿MOVISTE", "EL TALÓN?"])]
G = (192, 352, 1.3)
_c = [(0, *G), (3.4, *G), (4.4, 196, 366, 1.65), (5, 198, 368, 1.7), (5.01, 172, 392, 1.6), (9, 190, 394, 1.8), (12, 196, 396, 1.9), (12.01, 180, 320, 1), (14, 180, 320, 1), (14.01, *G), (15.9, *G),
      (15.91, 186, 394, 1.6), (18, 206, 398, 2.0), (19, 214, 402, 7), (19.01, 180, 320, 1), (29, 180, 320, 1), (29.01, 180, 392, 1.45), (37, 180, 390, 1.5), (37.01, *G), (40, *G), (40.01, 180, 320, 1), (42, 180, 320, 1), (42.01, *G), (44, *G)]
CAMARA = [(b * P, x, y, z) for b, x, y, z in _c]


@lru_cache(1)
def SALA():
    return ta.estudio("1c4438 2a5e4c 3c7c64 549a7e 78b89a", "123228", "e88a6a f4a878 ffc48c ffdca8 fff0cc fffae4", "fff6d0 fffdf0", 71, "3a2430 5a3a48 7a5464 9c7484 c09aa6")


def MUSICA(k):
    p = k.p
    ac = [(0, 3, 7), (-4, 0, 3), (3, 7, 10), (-2, 2, 5)]
    for g in range(44):
        t = g * p
        if g == 28:
            continue
        c, drop = ac[g // 4 % 4], 29 <= g < 40
        k.pon(t, "latido", 1.2 if drop else .8)          # el corazón: tum-tum
        k.pon(t + .27 * p, "latido", .7 if drop else .45)
        if drop:
            k.pon(t + .5 * p, "latido", .8)              # el segundo corazón contesta
            k.pon(t + .5 * p, "tic", .5)
        k.nota(t, c[0] - 3, .7 * p, .42 if drop else .28, "bajo")
        if g % 2 and (drop or 19 <= g < 28):
            k.pon(t, "caja", .45 if drop else .25)
        n = 4 if drop else 2
        for j in range(n):
            k.nota(t + j * p / n, c[(g + j) % 3] + 9 + 12 * (j % 2), .3, .19 if drop else .12)
        if g % 4 == 0:
            for x in c:
                k.nota(t, x + 9, (4 if g != 24 else 3.6) * p, .10, "colchon")


# ---------- Movimiento ----------
BARRA = (286, 404)


def malo(b):
    return b < 14.6 or b >= 42


def pose(b):
    """(cuánto estira 0-1, talón: -1 abajo, 1 arriba, cuánto aprieta la pantorrilla)."""
    if malo(b):
        return .5 - .5 * math.cos(b * math.pi / 2), 0.0, 0.0
    if b < 29:
        e = mez(.5 - .5 * math.cos(b * math.pi / 2), 1, sua(b, 14.6, 1.2))
        k = sua(b, 15.9, .6) * -math.cos((b - 16) * math.pi)
        return e, k, max(k, 0)
    f = (b - 29) % 4
    e = sua(f, 0, .9) - sua(f, 3, .95)
    k = -sua(f, 1, .55) + 2 * sua(f, 2, .4) - sua(f, 3, .7)
    return e, k, max(k, 0) * (1 if f < 3 else .6)


def esqueleto(b):
    e, tal, ap = pose(b)
    dx = 6 - 78 * e
    C_ = (188 + dx, 421)
    S = (C_[0] + 14 + 5 * e, 333)
    an = -66 + (26 * tal if tal > 0 else 24 * tal) + 10 * e
    r = math.radians(an)
    bx, by = 25, 12          # la bola del pie queda siempre en la barra
    T = (BARRA[0] - 4 - (bx * math.cos(r) - by * math.sin(r)), BARRA[1] - (bx * math.sin(r) + by * math.cos(r)))
    K = ta.rodilla(C_, T)
    return dict(ej=tj.eje(S, C_, K, T, -13), S=S, C=C_, K=K, T=T, an=an, dx=dx, e=e, tal=tal, ap=ap)


@lru_cache(1)
def _marco():
    return ta.bastidor("aluminio", -60, 340)


@lru_cache(1)
def _carro():
    return ta.carro("aluminio")


def maquina(l, dx, oscuro=False):
    k = dict(tono=ta.noche) if oscuro else {}
    tj.pega(l, "fondo", _marco, **k)
    ta.resortes(l, 214 + dx, 326, 3, oscuro)
    with ta.corrido(l, dx):
        tj.pega(l, "fondo", _carro, **k)
    ta.barra_pies(l, "aluminio", oscuro=oscuro)


def brazo(l, h):
    S, C_ = h["S"], h["C"]
    ta.lamina(l, ta.eje_libre([(S[0] - 2, S[1] + 4), (S[0] - 4, S[1] + 52), (C_[0] + 19, 440)], 108), "brazo")


CORAZON = (38, 5)
_late = lambda b: math.exp(-(b % 1) * 5) + .6 * math.exp(-((b - .27) % 1) * 7)
VENA_S = [(246, -2), (230, -4), (212, -5.5), (194, -5), (176, -5), (156, -3), (134, 2), (112, 6), (98, 7), (82, 4), (64, 3), (48, 4), (38, 5)]


@lru_cache(1)
def _corazon():
    """Corazón con sus vasos; (0, 0) = centro."""
    p = Placa(-16, -20, 16, 18, 8, 45)
    p.conducto([(2, -6), (3, -14), (-3, -17), (-7, -12)], 2.6, tj.ARTERIA)
    p.conducto([(-6, -4), (-7, -16)], 2.1, tj.VENA)
    q = p.forma([(-9, -5), (-4, -9), (1, -7), (6, -9), (10, -4), (8, 5), (2, 13), (-4, 9), (-9, 3)])
    p.fibras(q, (-7, -7), (3, 13), R("5a0a18 9c1828 d8343c ff6a5c ffb09c"), paso=1, curvo=4, luz=6, semilla=3)
    p.conducto([(2, -7), (0, 0), (2, 9)], .8, R("7c5a08 e0a820 ffe487"))
    p.conducto([(0, 0), (-5, 4)], .6, tj.VENA)
    return p


def corazones(l, ej, b, ap, vivo, z=1.0):
    """El de verdad en el pecho y, como un eco, el de la pantorrilla."""
    k = 1 + .16 * _late(b)
    x, y = tj.lugar(ej, *CORAZON)
    g = ta.rumbo_en(ej, CORAZON[0]) - 90
    ta.rigida(l, _corazon(), x, y, g, .86 * k * z)
    x, y = tj.lugar(ej, 205, -5)
    g = ta.rumbo_en(ej, 205) + 90
    if vivo:
        ta.rigida(l, _corazon(), x, y, g, (.86 if z == 1 else .74) * z * (1 + .30 * ap + .10 * _late(b)))
    else:
        ta.rigida(l, _corazon(), x, y, g, .60 * z, f=.45)


def ventana(l, ej, s0, s1, c):
    """Ventana de rayos X entre dos alturas del cuerpo."""
    a0 = l.a.copy()
    m, i, s, v = ta.lamina(l, ej, "dentro")
    f = m & (s > s0) & (s < s1)
    l.a = np.where(f[..., None], l.a, a0)
    for x in (s0, s1):
        q = [tj.lugar(ej, x, v) for v in np.linspace(-float(tj.ATRAS(x)) - 1, float(tj.ADEL(x)) + 1, 8)]
        l.color(l.linea(q, 1.5), NEG); l.color(l.linea(q, .8), c)


def sangre(l, ej, b, vel, n=15, r=1.0):
    """Glóbulos que suben por la vena, del pie al corazón."""
    q = [tj.lugar(ej, s, v) for s, v in VENA_S]
    q = [tuple(z) for z in tj.curva(q, False, 6)]
    l.color(l.linea(q, 2.9 * r), NEG); l.color(l.linea(q, 2.2 * r), (62, 70, 176)); l.color(l.linea(q, .8 * r), (120, 132, 232))
    for j in range(n):
        x, y = q[int(((vel + j / n) % 1) * (len(q) - 1))]
        l.color(l.elipse(x, y, 2.3 * r, 1.9 * r), (150, 20, 40)); l.color(l.elipse(x - .4, y - .4, 1.4 * r, 1.0 * r), (240, 84, 92))


def caudal(b):
    """Recorrido acumulado de la sangre: de a empujones cuando aprieta la pantorrilla."""
    if malo(b):
        return b * .02
    if b < 29:
        x = b - 16.4
        return .04 * b + .16 * (math.floor(x / 2) + sua(x / 2 % 1, 0, .4))
    x = b - 31
    return .04 * b + .34 * (math.floor(x / 4) + sua(x / 4 % 1, 0, .22))


def exterior(t, cam):
    l = Lienzo(cam)
    b = t / P
    h = esqueleto(b)
    ej, S = h["ej"], h["S"]
    mal = malo(b)
    tj.pega(l, "fondo", SALA)
    maquina(l, h["dx"])
    tj.pega(l, "pie", (False,), *h["T"], h["an"])
    ta.lamina(l, ej, "piel")
    ventana(l, ej, 22, 56, ROJO if mal else TEAL)
    ventana(l, ej, 184, 232, ROJO if mal else TEAL)
    vivo = not mal or b < 1.6 or b > 43.6
    an = "dolor" if mal else "foco" if b < 38 else "feliz"
    tj.pega(l, "cara", (an, 0), S[0] + 6, S[1] - 30, 4 + 3 * math.sin(b * math.pi / 2), .88)
    brazo(l, h)
    if mal:
        ta.gotas(l, S[0] + 6, S[1] - 58, b)
    corazones(l, ej, b, h["ap"] if not mal else .5 * _late(b), vivo, 1.22)
    if vivo:
        for q, c in ((CORAZON, (255, 120, 130)), ((205, -5), (255, 120, 130) if mal else TEAL)):
            x, y = tj.lugar(ej, *q)
            k = (b if q == CORAZON else b + .5) % 1
            for g in range(0, 360, 45):
                u = math.cos(math.radians(g)), math.sin(math.radians(g))
                l.color(l.linea([(x + u[0] * (24 + 14 * k), y + u[1] * (24 + 14 * k)), (x + u[0] * (30 + 18 * k), y + u[1] * (30 + 18 * k))], 1.3 * (1 - k)), c)
    ta.polvo(l, t, (220, 255, 230), 28, 5)
    return l


def interior(t, cam):
    b = t / P
    h = esqueleto(b)
    ej, S = h["ej"], h["S"]
    mal, ap = malo(b), h["ap"]
    l = Lienzo(cam)
    ta.fondo_corte(l, t)
    maquina(l, h["dx"], True)
    tj.pega(l, "cara", ("dolor" if mal else "foco", 0), S[0] + 6, S[1] - 30, 4, .88, tono=lambda c: c * [.34, .40, .55] + [8, 16, 34])
    tj.pega(l, "pie", (True,), *h["T"], h["an"])
    M, i, s, v = ta.lamina(l, ej, "dentro", lambda s, v: np.where(v < 0, v / (1 + .30 * ap * np.exp(-((s - 203) / 14) ** 2)), v))
    gem = M & (i == 10)
    if mal:
        ta.apaga(l, gem)
        z = M & (s > 226) & (v < 2)
        ta.brillo(l, z, .5 + .2 * math.sin(b * 3), (10, 10, 90), 0)
    else:
        ta.brillo(l, gem, ap)
        on = np.clip(np.sin(s * .5 + b * 9) * 2 - 1, 0, 1)
        ta.brillo(l, gem, ap * on[gem], (20, 80, 66), 0)
    sangre(l, ej, b, caudal(b))
    if mal:
        q = h["T"][0] - 6, h["T"][1] + 28                 # el tobillo, trabado
        for g, c in ((2.2, NEG), (1.2, ROJO)):
            l.color(l.linea([(q[0] - 7, q[1] - 7), (q[0] + 7, q[1] + 7)], g) | l.linea([(q[0] - 7, q[1] + 7), (q[0] + 7, q[1] - 7)], g), c)
    else:
        a, z = tj.lugar(ej, 226, -17), tj.lugar(ej, 184, -20)
        if ap > .15:
            ta.flecha(l, *a, math.degrees(math.atan2(a[1] - z[1], z[0] - a[0])), 16 + 28 * ap)
        elif h["tal"] < -.3:
            ta.flecha(l, h["T"][0] - 4, h["T"][1] + 20, -60, 24)
    corazones(l, ej, b, ap, not mal)
    return l


# ---------- La vena por dentro, con sus compuertas ----------
@lru_cache(1)
def _musculos():
    """Mitad derecha del músculo que rodea la vena; x = 0 es el borde que aprieta."""
    p = Placa(-4, -20, 200, 660, 3, 63)
    X, Y = p.X, p.Y
    q = X > 0
    p.fibras(q, (60, -20), (60, 660), R("4a1226 7c2038 b23a4c dc6a68 ffa894"), paso=4.4, curvo=2, luz=26, semilla=4)
    for x in (44, 88, 132):
        p.pon(q & (np.abs(X - x - 5 * np.sin(Y / 50 + x)) < 1.8), tj.TENDON, .5, 1)
    p.pon(q & (X < 6), tj.TENDON, np.clip(1 - X / 7, 0, 1), 1.4)
    return p


VALV = (170, 370, 570)


def aprieta(b):
    f = (b - 20) % 2
    if b < 20 or b >= 28:
        return 0 if b < 20 else .1
    return sua(f, 0, .45) - sua(f, .95, .6)


def vena(t, cam):
    l = Lienzo((180, 320, 1))
    b = t / P
    k = aprieta(b)
    f = (b - 20) % 2
    pan = 62 * k * np.exp(-((PY - 372) / 150) ** 2) - 6        # la panza del músculo, a la altura del tramo del medio
    d = np.abs(PX - 180)
    borde = 108 - pan
    vaso_ = borde - 9
    l.a[:] = (24, 10, 40)
    lado = np.where(PX > 180, 1, -1)
    ta.muestra(l, _musculos(), d - borde, PY + lado * 7)
    act = k * np.exp(-((PY - 372) / 170) ** 2)
    z = d > borde
    ta.brillo(l, z, act[z], (74, 40, 10), .25)
    par = (d <= borde) & (d > vaso_ - 7)              # pared de la vena
    l.pinta(par, C("231f57 38379a 5b63cf 90a0f2"), np.clip((d - vaso_ + 7) / 16 * .8 + .1 * np.sin(PY / 6), 0, 1), False)
    luz = d <= vaso_ - 7
    l.pinta(luz, C("2a0a28 4a1238 6c1c44"), np.clip(1 - d / 110 + .1 * np.sin(PY / 18 + PX / 30 + t * 3), 0, 1), False)
    # sangre: sube de a empujones; en reposo entra desde abajo
    av = .15 * b + (math.floor((b - 20) / 2) + sua(f, .05, .6) if b >= 20 else 0)
    rg = np.random.default_rng(12)
    for j in range(64):
        x0, y0, fr = rg.uniform(-1, 1), rg.uniform(0, 760), rg.uniform(.85, 1.15)
        y = (y0 - av * 190 * (1 if fr else 1)) % 760 - 60
        i = min(max(int(y), 0), H - 1)
        an = float(vaso_[i, 0]) - 20
        cuello = min(abs(y - v) for v in VALV)
        an *= .45 + .55 * min(cuello / 60, 1)
        x = 180 + x0 * an
        a = t * 1.5 + j
        r = 11
        e = 5.5 + 3 * abs(math.sin(a))
        l.color(l.elipse(x, y, r + 1.4, e + 1.4), NEG)
        l.pinta(l.elipse(x, y, r, e), C("7a0c20 b01c30 e0404a ff8a80"), np.clip(.8 - (PY - y + 5) / 14, 0, 1), False)
        l.color(l.elipse(x, y + .6, r * .45, e * .4), (150, 22, 44))
    # válvulas: la de arriba se abre al apretar; la de abajo se cierra para que nada vuelva
    abre = (.95 * sua(f, 0, .3) - .95 * sua(f, .9, .3) if 20 <= b < 28 else .3, 0, 0)
    ab = [k and abre[0], abre[0] * .9, (1 - sua(f, 0, .22) + sua(f, 1.0, .4)) * .9 if 20 <= b < 28 else .5]
    for v, a in zip(VALV, ab):
        an = float(vaso_[min(v, H - 1), 0]) - 6
        for sg in (-1, 1):
            p0 = (180 + sg * an, v + 26)
            p2 = (180 + sg * mez(2, an - 16, a), v - 20 - 14 * a)
            p1 = (180 + sg * mez(an * .55, an - 6, a), v + 14)
            q = CURVA([(p0, p1, p2)])
            l.color(l.linea(q, [6.4 - .35 * n for n in range(len(q))]), NEG)
            l.color(l.linea(q, [4.8 - .32 * n for n in range(len(q))]), (240, 214, 236) if a > .4 else (134, 245, 200))
            l.color(l.linea([(x - sg, y - 1) for x, y in q], 1), (255, 255, 255))
    if k > .2:
        for sg in (-1, 1):
            ta.flecha(l, 180 + sg * 172, 372, 180 if sg > 0 else 0, 30 + 28 * k, "8a5a08 ffc23a fff0a0")
        ta.flecha(l, 180, 300, 90, 44 + 40 * k)
    ta.polvo(l, t, (255, 220, 230), 16, -14)
    return l


_m = ta.Montaje(P, [(0, 5, "fuera"), (5, 12, "dentro"), (12, 14, "dolor"), (14, 15.9, "fuera"), (15.9, 19, "dentro"), (19, 29, "vena"), (29, 37, "dentro"), (37, 40, "fuera"), (40, 42, "feliz"), (42, 44, "fuera")], _c,
                {"fuera": exterior, "dentro": interior, "vena": vena, "dolor": lambda t, c: ta.retrato(t, t / P, "dolor", SALA), "feliz": lambda t, c: ta.retrato(t, t / P, "feliz", SALA)},
                [(5, 12, "ANATOMÍA"), (15.9, 28.98, "FISIOLOGÍA"), (28.98, 40, "BIOMECÁNICA")], (14, 15.6), 28,
                [(116, ROJO, None), (516, ROJO, lambda t: esqueleto(t / P)["T"]), (516, (140, 156, 255), lambda t: tj.lugar(esqueleto(t / P)["ej"], 218, -4)),
                 (524, TEAL, None), (524, VERDE_L, None), (520, VERDE_L, None)])
escena, cartel = _m.escena, _m.cartel
