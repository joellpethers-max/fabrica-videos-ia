"""Side splits en reformer plegable, con un escáner que vuelve transparentes las piernas: que el carro te gane o frenarlo de ida y de vuelta."""
import math
from functools import lru_cache

import numpy as np

import taller as ta
import tejidos as tj
from taller import GRIS, NEG, ROJO, TEAL, VERDE_L
from tejidos import Placa, R
from motor import *

LIENZO = (360, 640, 3)
TITULO = "Side splits con rayos X: ¿frenás vos o el resorte? 🦵"
DESCRIPCION = ("Si el carro vuelve de golpe, el resorte hizo el trabajo. Frenalo vos: aductores y glúteo medio controlan la ida y la vuelta.\n"
               "Esquema simplificado: según el resorte y la apertura cambia cuál trabaja más. Abrí solo hasta donde puedas controlar. Si duele, frená y consultá a un profesional.")
HASHTAGS = "#PorDentro #Pilates #Reformer #SideSplits #Shorts"
FUENTES = ["https://www.ncbi.nlm.nih.gov/books/NBK534842/", "https://www.ncbi.nlm.nih.gov/books/NBK11021/", "https://pmc.ncbi.nlm.nih.gov/articles/PMC4112781"]
IDEA = "Side splits en reformer plegable con escáner"
BPM = 80
P = .75
DUR = 44 * P
DROP = (29 * P, 37 * P)
CORTES = (-2, -1, DUR + 1, DUR + 2)
PULSO, CAJA, AMBIENTE = "latido", "golpe", None
SUBIDA = (19 * P, 28 * P)
SACUDIDA = .4
_e = [(0, "se abre", "estirar"), (1, "el escáner barre", "laser"), (2, "se va", "estirar"), (3, "el carro vuelve de golpe", "golpe"), (4, "se acerca la cámara", "barrido"),
      (5, "corte: la cadera por dentro", "corte"), (6, "etiqueta", "tecla"), (7, "vuelve de golpe", "golpe"), (8, "se abre", "estirar"), (9, "etiqueta: sin freno", "tecla"), (10, "tironea", "zap"), (11, "vuelve de golpe", "golpe"),
      (12, "cara de dolor", "zap"), (13, "gota", "gota"), (14, "rebobina", "cadena"), (15, "vuelve atrás", "cadena"), (16, "se encienden los músculos", "laser"), (17, "sostiene", "tope"), (18, "se acerca", "barrido"),
      (19, "entramos al músculo", "corte"), (20, "se enciende un grupo", "clic"), (21, "más carga", "estirar"), (22, "otro grupo", "clic"), (23, "más carga", "estirar"), (24, "otro grupo", "clic"), (25, "más carga", "estirar"), (26, "otro grupo", "clic"), (27, "todos", "magia"),
      (29, "abre frenando", "drop"), (30, "sigue", "estirar"), (31, "sostiene", "campana"), (32, "vuelve despacio", "soplido"), (33, "abre frenando", "estirar"), (34, "sigue", "latido"), (35, "vuelve despacio", "soplido"), (36, "suave", "campana"),
      (37, "por fuera, con el escáner", "laser"), (38, "abre", "estirar"), (39, "vuelve despacio", "soplido"), (40, "cara feliz", "pop"), (41, "etiqueta", "campana"), (42, "otra vez", "barrido"), (43, "se le escapa el carro", "golpe")]
EVENTOS = [(b * P, q, s) for b, q, s in _e]
CARTELES = [(.2 * P, 3.8 * P, ["¿SIDE SPLITS?", "¡SIN CONTROL!"]), (6 * P, 8.8 * P, ["VUELVE", "DE GOLPE"]), (9 * P, 11.9 * P, ["CADERA", "SIN FRENO"]),
            (21 * P, 27.9 * P, ["MÁS CARGA,", "MÁS FIBRAS"]), (30 * P, 36.9 * P, ["FRENÁS", "IDA Y VUELTA"]), (40.2 * P, 42 * P, ["LENTO", "Y PAREJO"])]
O = (180, 260)
G = (164, 292, .9)
_c = [(0, *G), (3.4, *G), (4.4, 186, 300, 1.9), (5, 186, 302, 2.1), (5.01, 180, 338, 1.55), (12, 180, 334, 1.7), (12.01, 180, 320, 1), (14, 180, 320, 1), (14.01, *G), (15.9, *G),
      (15.91, 180, 338, 1.55), (18, 196, 336, 1.9), (19, 212, 344, 7), (19.01, 180, 320, 1), (29, 180, 320, 1), (29.01, 180, 338, 1.5), (37, 180, 336, 1.6), (37.01, *G), (38.4, 182, 298, 1.25), (39.6, 182, 298, 1.25), (40, 182, 298, 1.25), (40.01, 180, 320, 1), (42, 180, 320, 1), (42.01, *G), (44, *G)]
CAMARA = [(b * P, x, y, z) for b, x, y, z in _c]


@lru_cache(1)
def SALA():
    return ta.estudio("2c3346 3c465e 505c78 687694 8492ae", "232a3a", "1e3a66 3f6da4 78a4cc b4cfdc f0ddc4 ffcf9a", "fff0c0 fffdf0", 64, "4a3524 6c4e34 8e6a48 b08862 cfa880")


def MUSICA(k):
    p = k.p
    ac = [(0, 3, 7), (-4, 0, 3), (-2, 2, 5), (-5, -1, 2)]
    for g in range(44):
        t = g * p
        if g == 28:
            continue
        c, drop, micro = ac[g // 4 % 4], 29 <= g < 40, 19 <= g < 28
        k.nota(t, c[0], .6 * p, .5 if drop else .34, "bajo")
        k.nota(t + .5 * p, c[0], .35 * p, .3 if drop else .2, "bajo")
        k.pon(t, "latido", 1.0 if drop else .5)
        if g % 2:
            k.pon(t, "caja", .45 if drop else .25)
        n = min(4, 1 + (g - 19) // 2) if micro else 4 if drop else 2        # más fibras, más notas
        for j in range(n):
            k.nota(t + j * p / n, c[(g + j) % 3] + 12 + 12 * (j % 2), .3, .2 if drop else .14)
        if g % 4 == 0:
            for x in c:
                k.nota(t, x + 12, (4 if g != 24 else 3.6) * p, .10, "colchon")


# ---------- Movimiento ----------
def apertura(b):
    """Cuánto está abierto (0-1), si está sin control, y cuánto cierra o abre."""
    if b < 14:
        q = b % 4
        k = sua(q, 0, 2.5) if q < 2.7 else 1 - min((q - 2.7) / .3, 1) ** 2 + (.10 * math.sin((q - 3) * math.pi / .6) if 3 < q < 3.6 else 0)
        return k, True
    if b < 19:
        return .55 * sua(b, 14.4, 2), False
    if b < 29:
        return .55, False
    if b < 42:
        return .5 - .5 * math.cos((b - 29) * math.pi / 2), False
    return (.35 * sua(b, 42, 1) - .35 * min(max(b - 42.8, 0) / .2, 1) ** 2), b > 42.7


XR = 258


def esqueleto(b):
    k, mal = apertura(b)
    w = 62 + 92 * k
    xl = XR - w
    a = math.asin((w / 2 - 17.8) / 156)
    tir = math.exp(-(b % 4 - 3) * 3) if mal and b < 14 and b % 4 >= 3 else math.exp(-(b - 43) * 3) if b >= 43 else 0
    C_ = ((xl + XR) / 2 + (5 * math.sin((b % 4) * math.pi / 1.5) * k if mal else 0) + 6 * tir * math.sin(b * 22), 434 - 156 * math.cos(a))
    return dict(k=k, mal=mal, xl=xl, C=C_, a=math.degrees(a), tir=tir, dx=xl - 208)


# ---------- Por fuera ----------
_TS = [-6, 0, 5, 12, 22, 40, 62, 75, 90, 100, 108, 116]
_TN = tj.PchipInterpolator(_TS, [7, 8, 15, 24, 24, 21, 17, 18, 24, 29, 24, 9])
_PS = [-6, 0, 20, 45, 72, 80, 98, 120, 150, 160]
_PN = tj.PchipInterpolator(_PS, [14, 15.4, 15.6, 13, 9.4, 9.2, 10.8, 8.2, 5.2, 5.6])


@lru_cache(1)
def _tronco():
    p = Placa(tj.S0, -tj.V1, tj.S1, tj.V1, tj.E, 88)
    X, Y = p.X, p.Y
    an = _TN(np.clip(X, -6, 116))
    m = (np.abs(Y) < an) & (X < 116)
    v = .2 + .7 * np.sqrt(np.clip(1 - ((Y / an + .28) / 1.3) ** 2, 0, 1)) + .1 * (p.ruido(6) - .5)
    p.pon(m, tj.PIEL_P, np.clip(v, 0, 1), .9)
    ropa = m & (X > 6 + .012 * Y ** 2 - .4 * np.abs(Y) * (np.abs(Y) > 9))
    pl = np.sin(X * .34 + 8 * p.ruido(7, 2) + np.abs(Y) * .2)
    p.pon(ropa, tj.ROPA, np.clip(v * .95 - .04 - .2 * (pl < -.93) + .1 * (pl > .95), 0, 1), .5)
    for s in (-1, 1):
        p.pon(p.tubo([(16, s * 23), (40, s * 15), (62, s * 11.6), (84, s * 18), (100, s * 27)], 1.3) & ropa, tj.TOALLA, np.clip(v, 0, 1), .3)
    p.pon(p.tubo([(24, -18), (30, -9), (27, 0), (30, 9), (24, 18)], .5) & ropa, tj.ROPA, 0, 0)
    p.pon(p.tubo([(88, -20), (96, -8), (108, 0), (96, 8), (88, 20)], .4) & ropa, tj.ROPA, 0, 0)
    return p


@lru_cache(1)
def _pierna():
    p = Placa(tj.S0, -tj.V1, tj.S1, tj.V1, tj.E, 89)
    X, Y = p.X, p.Y
    an = _PN(np.clip(X, -6, 160))
    m = (np.abs(Y) < an) & (X < 160)
    v = .18 + .7 * np.sqrt(np.clip(1 - ((Y / an + .26) / 1.3) ** 2, 0, 1)) + .1 * (p.ruido(5) - .5)
    p.pon(m, tj.PIEL_P, np.clip(v, 0, 1), .9)
    q = p.elipse_(77, 0, 7, 6) & m
    p.pon(q, tj.PIEL_P, np.clip(v + .10, 0, 1), 0)
    for c in ([(70, -6), (76, -7.4), (84, -5)], [(70, 6), (77, 7.4), (84, 5)], [(98, 1), (120, 1.6), (142, 1)], [(48, 2), (60, 3)]):
        p.pon(p.tubo(c, .36) & m, tj.PIEL_P, .22, 0)
    ropa = m & (X < 44 + 1.4 * np.sin(Y / 3))
    pl = np.sin(X * .3 + 8 * p.ruido(7, 5))
    p.pon(ropa, tj.ROPA, np.clip(v * .95 - .04 - .2 * (pl < -.94), 0, 1), .4)
    p.pon(ropa & (X > 40 + 1.4 * np.sin(Y / 3)), tj.TOALLA, np.clip(v + .05, 0, 1), .3)
    return p


tj.LAMINAS.update(tronco_f=_tronco, pierna_f=_pierna)


@lru_cache(1)
def _marco():
    p = ta.bastidor("plegable", -104, 354)
    for x in (120, 236):
        for r, c in ((8, "3a1c5a 5c3290 8450c4 b48cec"), (3, "c4c9d4 ffffff")):
            q = p.elipse_(x, 492, r, r)
            p.pon(q, R(c), p.luz(q, r), .8)
    return p


@lru_cache(1)
def _plataforma():
    p = Placa(228, 438, 322, 492, 3, 12)
    X, Y = p.X, p.Y
    al, ne = (R(q) for q in ta.MAT["plegable"])
    for x in (240, 302):
        p.pon((X > x) & (X < x + 8) & (Y > 456) & (Y < 486), al, np.clip(1 - (X - x) / 9, 0, 1), .9)
    q = p.forma([(234, 448), (240, 446), (308, 446), (314, 448), (314, 457), (308, 459), (240, 459), (234, 457)])
    p.pon(q, ne, np.clip(1.05 - (Y - 445) / 15, 0, 1), .9)
    p.pon(q & (np.abs(Y - 452) < .5) & (X % 5 < 3), ne, 1, 0)
    return p


@lru_cache(1)
def _carro():
    return ta.carro("plegable", False)


def maquina(l, dx):
    tj.pega(l, "fondo", _marco)
    ta.resortes(l, 214 + dx, 344, 2)
    with ta.corrido(l, dx):
        tj.pega(l, "fondo", _carro)
    tj.pega(l, "fondo", _plataforma)


def cadera(l, e, act, golpe, b):
    """Pelvis y muslos de frente, en coordenadas propias. act = cuánto trabajan los músculos (0 = apagados)."""
    gl = lambda x, y: (O[0] + x, O[1] + y)
    ang = e["a"] + 3
    r = math.radians(ang)
    lados = []
    for s in (1, -1):
        h = gl(s * ta.ACETABULO[0], ta.ACETABULO[1])
        lados.append((s, h, lambda x, y, h=h, s=s: (h[0] + s * (math.cos(r) * x + math.sin(r) * y), h[1] - math.sin(r) * x + math.cos(r) * y)))
    for s, h, lug in lados:
        ta.pierna_frente(l, ta.muslo_frente(), *h, ang, 1, s < 0)
    ta.rigida(l, ta.pelvis_frente(), *O, 0)
    for s, h, lug in lados:
        ms = [ta.huso(l, gl(s * (60 - 7 * i), -34 - 3 * i), lug(22, -5), 7.5, 0, act, s * -2) for i in range(2)]
        ad = [ta.huso(l, gl(s * x, y), lug(x2, y2), w * (1 - .18 * e["k"]), tp, act, -s * cv)
              for x, y, x2, y2, w, tp, cv in ((27, 55, -2, 148, 10.5, 1, 4), (18, 46, 0, 62, 7, 0, 0), (10, 40, -2, 104, 9, 0, 2))]
        if not act:
            for m in ms + ad:
                ta.apaga(l, m)
            for m in ad:
                ta.rojo(l, m, .16 + .7 * golpe)
        else:
            on = np.clip(np.sin(l.Y * .22 + b * 7) * 2 - 1, 0, 1)
            for m in ms + ad:
                ta.brillo(l, m, .7 * act * on[m], (20, 70, 60), .05)
        ta.pierna_frente(l, ta.hueso_frente(), *h, ang, 1, s < 0)
    return gl, lados


def exterior(t, cam):
    l = Lienzo(cam)
    b = t / P
    e = esqueleto(b)
    C_, mal = e["C"], e["mal"]
    tj.pega(l, "fondo", SALA)
    maquina(l, e["dx"])
    M = np.zeros((H, W), bool)
    for s, x in ((-1, e["xl"]), (1, XR)):
        ta.rigida(l, tj.pie(False), x, 437.5, 0, .64, s < 0)
        j = (C_[0] + s * 17.8, C_[1])
        g = -90 + s * e["a"]
        m, *_ = ta.lamina(l, ta.eje_ang(*j, lambda q, g=g: np.full(q.shape, g)), "pierna_f")
        M |= m
    ej = ta.eje_ang(C_[0], C_[1] - 100, lambda q: np.full(q.shape, -90.))
    m, *_ = ta.lamina(l, ej, "tronco_f")
    M |= m
    for s in (-1, 1):       # brazos abiertos, para el equilibrio
        S = (C_[0] + s * 19, C_[1] - 87)
        u = 7 * math.sin(b * math.pi / 2 + (s > 0) * (2.4 if mal else 0)) * (1.8 if mal else .5) - 14 * e["tir"] * s
        ta.lamina(l, ta.eje_libre([S, (S[0] + s * 49, S[1] + 5 - u * .5), (S[0] + s * 98, S[1] + 1 - u)], 108), "brazo")
    an = "dolor" if mal or b >= 43 else "foco" if b < 40 else "feliz"
    tj.pega(l, "cara", (an, 0), C_[0] + 1 + (math.sin(t * 40) if e["tir"] > .2 else 0), C_[1] - 127, 5 * math.sin(b * math.pi / 2) * (1 if mal else .4), .88)
    if mal:
        ta.gotas(l, C_[0], C_[1] - 148, b)
    # el escáner: la zona se vuelve transparente
    x0, x1, y0, y1 = C_[0] - 78, C_[0] + 78, C_[1] - 34, C_[1] + 84
    marco = l.caja(x0, y0, x1, y1)
    a0 = l.a.copy()
    l.a[:] = (8, 20, 34)
    with ta.escalado(l, C_[0], C_[1], O[0], O[1] + 14, .415):
        cadera(l, e, 0 if mal else .55 + .45 * abs(math.sin((b - 29) * math.pi / 2)), e["tir"], b)
    l.a = np.where((M & marco)[..., None], l.a, np.where(marco[..., None], (a0 * .55 + np.array([4, 26, 34])).astype(np.uint8), a0))
    c = ROJO if mal else TEAL
    for x, sx in ((x0, 1), (x1, -1)):
        for y, sy in ((y0, 1), (y1, -1)):
            for q in ([(x, y), (x + sx * 17, y)], [(x, y), (x, y + sy * 17)]):
                l.color(l.linea(q, 2), NEG)
            for q in ([(x, y), (x + sx * 17, y)], [(x, y), (x, y + sy * 17)]):
                l.color(l.linea(q, 1.1), c)
    y = mez(y0 + 3, y1 - 3, .5 - .5 * math.cos(b * math.pi / 2))
    z = l.caja(x0, y - 9, x1, y + 9)
    w = np.clip(1 - np.abs(l.Y[z] - y) / 9, 0, 1)[:, None] ** 2
    l.a[z] = np.clip(l.a[z] + np.array(c) * .5 * w, 0, 255).astype(np.uint8)
    l.color(l.caja(x0, y - .7, x1, y + .7), (236, 255, 252))
    if e["tir"] > .15:          # el carro golpea contra el tope
        x = 224 + e["dx"]
        for a in range(-60, 61, 30):
            u = math.cos(math.radians(a)), math.sin(math.radians(a))
            r = 6 + 12 * (1 - e["tir"])
            l.color(l.linea([(x + u[0] * r, 464 + u[1] * r), (x + u[0] * (r + 7), 464 + u[1] * (r + 7))], 1.2), (255, 226, 92))
    ta.polvo(l, t, (230, 240, 255), 30, 5)
    return l


def interior(t, cam):
    b = t / P
    e = esqueleto(b)
    if e["tir"]:
        cam = (cam[0] + 3 * e["tir"] * math.sin(t * 70), cam[1], cam[2])
    l = Lienzo(cam)
    ta.fondo_corte(l, t)
    act = 0 if e["mal"] else sua(b, 15.9, 1) * (.6 + .4 * math.exp(-(b % 1) * 2))
    gl, lados = cadera(l, e, act, e["tir"], b)
    vel = apertura(b + .1)[0] - apertura(b - .1)[0]
    for s, h, lug in lados:
        p = lug(40, 128)
        if e["mal"]:
            if vel < -.02:
                ta.flecha(l, p[0] + s * 26, p[1], 180 if s > 0 else 0, 34, "8a1c1c ff5a46 ffc0a8")
        elif b >= 29:
            if abs(vel) > .02:            # hacia dónde va la pierna
                f = 1 if vel > 0 else -1
                ta.flecha(l, p[0] + (0 if f > 0 else s * 24), p[1], (0 if s > 0 else 180) if f > 0 else (180 if s > 0 else 0), 14 + 60 * abs(vel))
            for i in range(3):            # los dos lados de la cadera, trabajando a la vez
                r = (b * .8 + i / 3) % 1
                p0, p1 = gl(s * 10, 40), lug(-2, 104)
                ta.chispa(l, mez(p0[0], p1[0], r), mez(p0[1], p1[1], r), 1 + 4 * math.sin(r * math.pi))
                p0, p1 = gl(s * 56, -34), lug(22, -5)
                ta.chispa(l, mez(p0[0], p1[0], r), mez(p0[1], p1[1], r), 1 + 3 * math.sin(r * math.pi), VERDE_L)
    return l


# ---------- Dentro del músculo, cortado de través: grupos de fibras que se suman ----------
@lru_cache(1)
def _corte():
    p = Placa(-10, -10, 370, 650, 3, 98)
    X, Y = p.X, p.Y
    todo = np.ones(X.shape, bool)
    B, T, Z = p.celdas(todo, 150, 4)               # fascículos
    p.pon(todo, tj.TENDON, np.clip(.35 + .3 * np.sin(X / 5 + 3 * p.ruido(9)) + .2 * p.ruido(3), 0, 1), 0)
    f = B > .10
    b, u, z = p.celdas(f, 27, 9)                    # fibras
    m = f & (b > .13)
    p.pon(f, R("4a1a2e 7a3448"), .5, 1.4)
    p.pon(m, R("4a1624 6e2434 8e3644 a85058"), np.clip(.45 + .45 * z + .16 * (p.ruido(1.1, 3) - .5) + .3 * (b - .5), 0, 1), .7)
    puntos = (np.sin(X * 2.4) * np.sin(Y * 2.4) > .45) & m          # miofibrillas
    p.rgb[puntos] *= .86
    rg = np.random.default_rng(8)
    ys, xs = np.nonzero(f & (b < .10) & (b > .02))
    for i in rg.choice(len(ys), 120, replace=False):
        x, y = X[ys[i], xs[i]], Y[ys[i], xs[i]]
        if i % 3:
            p.pon(p.elipse_(x, y, 2.5, 2.5), tj.ARTERIA, np.clip(.8 - (Y - y) / 6 - .3, 0, 1), .7)          # capilares
        else:
            p.pon(p.elipse_(x, y, 3.4, 1.8), R("3a1c66 7048b4 a884e0"), .5, .6)                                # núcleos
    ys, xs = np.nonzero(B < .035)
    for i in rg.choice(len(ys), 16, replace=False):
        x, y = X[ys[i], xs[i]], Y[ys[i], xs[i]]
        q = p.elipse_(x, y, 6, 6)
        p.pon(q, R(("5a0a16 9c1420 dc2c2c ff6a55", "231f57 38379a 5b63cf 90a0f2", "8a6420 c99b38 f1cd68 fff0b0")[i % 3]), p.luz(q, 4), .9)
    p.unidad, p.fibra, p.brd = u, m, b
    return p


def carga(b):
    k = 0
    for i, g in enumerate((20, 22, 24, 26)):
        k += .25 * sua(b, g - .4, .8)
    return k


def fibras(t, cam):
    l = Lienzo((180, 320, 1))
    b = t / P
    p = _corte()
    c = carga(b)
    z = 1 + .06 * c
    X, Y = (PX - 180) / z + 180, (PY - 320) / z + 320
    ta.muestra(l, p, X, Y)
    ix, iy = np.clip(((X - p.x0) * p.e).astype(int), 0, p.w - 1), np.clip(((Y - p.y0) * p.e).astype(int), 0, p.h - 1)
    u, m, br = p.unidad[iy, ix], p.fibra[iy, ix], p.brd[iy, ix]
    lim = .12 + .80 * c          # cada unidad motora tiene su umbral: con más carga entran más
    on = m & (u < lim)
    puls = .62 + .38 * np.sin(t * 9 + u[on] * 40)
    nuevo = np.exp(-(lim - u[on]) * 16) * (c > .02)
    k = np.clip(br[on] * 1.2, 0, 1)
    ro = np.array([255, 120, 74]) * (.55 + .5 * k)[:, None] * puls[:, None] + np.array([255, 236, 170]) * (.55 * nuevo)[:, None]
    l.a[on] = np.clip(l.a[on] * .55 + ro * .72, 0, 255).astype(np.uint8)
    # medidor de carga
    x0, y0, y1 = 322, 130, 420
    l.color(l.caja(x0 - 3, y0 - 3, x0 + 17, y1 + 3), NEG); l.color(l.caja(x0 - 1, y0 - 1, x0 + 15, y1 + 1), (210, 222, 240)); l.color(l.caja(x0 + 1, y0 + 1, x0 + 13, y1 - 1), (16, 20, 40))
    h = y1 - 1 - (y1 - y0 - 2) * (.08 + .90 * c)
    l.pinta(l.caja(x0 + 1, h, x0 + 13, y1 - 1), C("b0481c ffb13a fff0a0"), np.clip(.4 + .5 * np.sin(PY / 5 - t * 8), 0, 1), False)
    for y in range(y0 + 72, y1, 72):
        l.color(l.caja(x0 + 7, y, x0 + 13, y + 2), (210, 222, 240))
    ta.polvo(l, t, (255, 220, 200), 18, 6)
    return l


_m = ta.Montaje(P, [(0, 5, "fuera"), (5, 12, "dentro"), (12, 14, "dolor"), (14, 15.9, "fuera"), (15.9, 19, "dentro"), (19, 29, "fibras"), (29, 37, "dentro"), (37, 40, "fuera"), (40, 42, "feliz"), (42, 44, "fuera")], _c,
                {"fuera": exterior, "dentro": interior, "fibras": fibras, "dolor": lambda t, c: ta.retrato(t, t / P, "dolor", SALA), "feliz": lambda t, c: ta.retrato(t, t / P, "feliz", SALA)},
                [(5, 12, "ANATOMÍA"), (15.9, 28.98, "FISIOLOGÍA"), (28.98, 40, "BIOMECÁNICA")], (14, 15.6), 28,
                [(106, ROJO, None), (500, ROJO, None), (500, GRIS, lambda t: (O[0] + 73, O[1] + 96)), (490, TEAL, None), (500, VERDE_L, None), (520, VERDE_L, None)])
escena, cartel = _m.escena, _m.cartel
