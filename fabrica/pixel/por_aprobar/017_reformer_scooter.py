"""Scooter en reformer con torre: el glúteo es la central eléctrica de la ciudad; si empuja la espalda, se corta la luz."""
import copy
import math
from functools import lru_cache

import numpy as np

import taller as ta
import tejidos as tj
from taller import GRIS, NEG, ROJO, TEAL, VERDE_L
from tejidos import Placa, R
from motor import *

LIENZO = (360, 640, 3)
TITULO = "¡Cortaste la luz! ⚡ Tu glúteo es la central eléctrica"
DESCRIPCION = ("Scooter en reformer: si empujás balanceando la espalda, el glúteo trabaja menos. Tronco quieto y que empuje la cadera.\n"
               "Esquema simplificado: también empujan isquiotibiales y cuádriceps, y el glúteo nunca se apaga del todo. Si duele, frená y consultá a un profesional.")
HASHTAGS = "#PorDentro #Pilates #Reformer #Gluteos #Shorts"
FUENTES = ["https://www.ncbi.nlm.nih.gov/books/NBK538193/", "https://www.ncbi.nlm.nih.gov/books/NBK532884/", "https://www.ncbi.nlm.nih.gov/books/NBK557825/"]
IDEA = "Scooter: el glúteo como central eléctrica de la ciudad"
BPM = 100
P = .6
DUR = 54 * P
DROP = (34 * P, 44 * P)
CORTES = (-2, -1, DUR + 1, DUR + 2)
PULSO, CAJA, AMBIENTE = "motor", "golpe", None
SUBIDA = (22 * P, 33 * P)
SACUDIDA = .5
_e = [(0, "empuja con la espalda", "estirar"), (1, "titila la luz", "zap"), (2, "titila", "zap"), (3, "se corta la luz", "golpe"), (4, "se apaga la ciudad", "barrido"), (5, "a oscuras", "suspiro"),
      (6, "corte: la cadera por dentro", "corte"), (7, "etiqueta", "tecla"), (8, "se arquea", "zap"), (9, "se balancea", "resorte"), (10, "etiqueta: apagado", "tecla"), (11, "la chispa se apaga", "gota"), (12, "se arquea", "zap"), (13, "la chispa se apaga", "gota"),
      (14, "cara de dolor", "golpe"), (15, "gota", "gota"), (16, "rebobina", "cadena"), (17, "vuelve atrás", "cadena"), (18, "tronco quieto", "tope"), (19, "se enciende el glúteo", "laser"), (20, "corre la chispa", "laser"), (21, "se acerca", "barrido"),
      (22, "entramos al nervio", "corte"), (23, "sale la orden", "burbuja"), (24, "llega otra", "zap"), (25, "etiqueta", "tecla"), (26, "llega otra", "zap"), (27, "cruza", "burbuja"), (28, "más rápido", "zap"), (29, "cruza", "burbuja"), (30, "más", "zap"), (31, "más", "zap"), (32, "todo encendido", "magia"),
      (34, "vuelve la luz", "drop"), (35, "empuja la cadera", "estirar"), (36, "vuelve", "soplido"), (37, "empuja", "estirar"), (38, "otro barrio", "clic"), (39, "empuja", "estirar"), (40, "otro barrio", "clic"), (41, "empuja", "estirar"), (42, "vuelve toda la ciudad", "magia"), (43, "fuegos artificiales", "pop"),
      (44, "la ciudad encendida", "magia"), (45, "empuja", "estirar"), (46, "vuelve", "soplido"), (47, "empuja", "estirar"), (48, "cara feliz", "pop"), (49, "campana", "campana"), (50, "otra vez", "barrido"), (51, "se balancea", "resorte"), (52, "titila", "zap"), (53, "titila más", "zap")]
EVENTOS = [(b * P, q, s) for b, q, s in _e]
CARTELES = [(2.9 * P, 5.9 * P, ["¡CORTASTE", "LA LUZ!"]), (7 * P, 9.9 * P, ["EMPUJA", "LA ESPALDA"]), (10 * P, 13.9 * P, ["GLÚTEO", "APAGADO"]),
            (25 * P, 32.9 * P, ["EL NERVIO", "ENCIENDE"]), (35 * P, 40.9 * P, ["CADERA EMPUJA,", "TRONCO QUIETO"]), (48 * P, 50.1 * P, ["¡VOLVIÓ", "LA LUZ!"])]
G = (152, 330, 1.02)
_c = [(0, *G), (2.6, *G), (3.4, 160, 336, 1.14), (4, 160, 336, 1.16), (4.01, 180, 320, 1), (6, 180, 320, 1), (6.01, 170, 366, 1.5), (10, 160, 368, 1.7), (14, 148, 370, 2.0), (14.01, 180, 320, 1), (16, 180, 320, 1), (16.01, *G), (18.9, *G),
      (18.91, 188, 350, 1.55), (20.4, 176, 354, 1.75), (21.2, 146, 362, 2.4), (22, 138, 362, 7), (22.01, 180, 320, 1), (34, 180, 320, 1), (34.01, 160, 372, 1.38), (37.99, 158, 372, 1.45), (38, 132, 362, 2.35), (41, 130, 362, 2.6), (41.01, 180, 320, 1), (44, 180, 320, 1), (44.01, *G), (48, *G), (48.01, 180, 320, 1), (50, 180, 320, 1), (50.01, *G), (54, *G)]
CAMARA = [(b * P, x, y, z) for b, x, y, z in _c]


# ---------- La ciudad que se ve por la ventana ----------
@lru_cache(1)
def SALA_ON():
    return ta.estudio("26304e 34426a 465888 5c70a6 7a8ec0", "1a2038", "060b26 0c1540 182660 2c3f86 46589e", "dfe8ff ffffff", 33, "2a2238 40344e 584a68 766486 9886a4")


@lru_cache(1)
def _ventanas():
    return (np.abs(SALA_ON().rgb - np.array([255, 207, 110])).max(-1) < 3)


@lru_cache(1)
def SALA_OFF():
    p = copy.copy(SALA_ON())
    p.rgb = p.rgb.copy()
    p.rgb[_ventanas()] = (30, 32, 62)
    return p


def luz(b):
    """Cuánta ciudad está encendida (0-1), con titileo cuando falla."""
    tit = lambda a: a * (.45 if math.sin(b * 23) * math.sin(b * 7.3) > .25 else 1)
    if b < 3:
        return tit(.8 - .12 * b)
    if b < 19:
        return 0
    if b < 34:
        return .12 * sua(b, 19, 2)
    if b < 50:
        return min(1, .12 + .11 * (math.floor(b - 34) + sua(b % 1, 0, .3)))
    if b < 51.5:
        return 1 - .2 * (b - 50) / 1.5
    return .8 if b > 53.9 else tit(.8)


_EDIF = [(28, 24, 58), (53, 18, 92), (72, 15, 44), (90, 26, 76), (117, 20, 104), (138, 8, 50), (149, 22, 84), (172, 17, 58), (190, 16, 98)]


def sala(l, b):
    """La sala y, por la ventana, los edificios que se prenden o se apagan."""
    p = luz(b)
    tj.pega(l, "fondo", SALA_OFF)
    l.a = (l.a * (.34 + .66 * p)).astype(np.uint8)
    v = (l.X > 28) & (l.X < 206) & (l.Y > 176) & (l.Y < 322) & (np.abs(l.X - 87) > 3) & (np.abs(l.X - 146) > 3)
    on = np.zeros((H, W), bool)
    for x, a, h in _EDIF:
        z = v & (l.X > x) & (l.X < x + a) & (l.Y > 322 - h)
        l.color(z, (18, 22, 50)); l.color(z & (l.X < x + 1.6), (44, 50, 92))
        u, w = np.floor((l.X - x - 2) / 5.4), np.floor((l.Y - 322 + h - 4) / 8)
        c = z & ((l.X - x - 2) % 5.4 < 3.4) & ((l.Y - 322 + h - 4) % 8 < 5) & (l.X < x + a - 2) & (l.X > x + 2) & (l.Y > 326 - h)
        s = np.sin(u * 12.9 + w * 78.2 + x) * 43758.5
        l.color(c, (32, 38, 74))
        on |= c & (s - np.floor(s) < p)
    l.a[on] = (255, 226, 128)
    l.a = np.clip(l.a + tj.gaussian_filter(on.astype(np.float32), 8)[..., None] * np.array([210, 140, 50]), 0, 255).astype(np.uint8)


@lru_cache(1)
def _barrio():
    """Siluetas de la ciudad para el corte por dentro: (máscara de edificios, máscara de ventanas, sorteo de cada ventana)."""
    e, w = np.zeros((H, W), bool), np.zeros((H, W), bool)
    rg, x = np.random.default_rng(5), -4
    while x < W:
        a, h = int(rg.integers(22, 44)), int(rg.integers(50, 128))
        z = (PX >= x) & (PX < x + a) & (PY > 236 - h) & (PY < 240)
        e |= z
        w |= z & ((PX - x) % 9 > 3) & ((PX - x) % 9 < 8) & ((PY - 236 + h) % 13 > 5) & (PX < x + a - 3) & (PY < 232)
        x += a + 2
    s = np.sin(np.floor(PX / 9) * 12.9 + np.floor(PY / 13) * 78.2) * 43758.5
    return e, w, s - np.floor(s)


def barrio(l, b):
    e, w, s = _barrio()
    p = luz(b)
    l.a[e] = (16, 22, 46)
    l.a[w] = (28, 34, 62)
    on = w & (s < p)
    l.a[on] = (255, 214, 116)
    l.a = np.clip(l.a + tj.gaussian_filter(on.astype(np.float32), 6)[..., None] * np.array([150, 100, 34]), 0, 255).astype(np.uint8)
    k = np.clip((PY - 205) / 35, 0, 1)[e][:, None]
    l.a[e] = (l.a[e] * (1 - k) + np.array([6, 14, 24]) * k).astype(np.uint8)


def MUSICA(k):
    p = k.p
    ac = [(0, 3, 7), (0, 3, 8), (-2, 3, 7), (-4, 0, 5)]
    for g in range(54):
        t = g * p
        if g == 33:
            continue
        c, drop = ac[g // 4 % 4], 34 <= g < 48
        negro = 3 <= g < 16              # sin luz: casi nada
        if not negro:
            for j in range(4 if drop else 2):
                n = 4 if drop else 2
                k.nota(t + j * p / n, c[0] - 5 + (12 if j % 2 else 0), .18, .5 if drop else .32, "bajo")
        elif g % 2 == 0:
            k.nota(t, c[0] - 5, 1.6 * p, .3, "bajo")
        k.pon(t, "latido", 1.1 if drop else .5)
        if g % 2 and not negro:
            k.pon(t, "caja", .55 if drop else .25)
        if drop or 22 <= g < 33:
            for j in range(4 if drop or g >= 28 else 2):
                n = 4 if drop or g >= 28 else 2
                k.nota(t + j * p / n, c[(g + j) % 3] + 7 + 12 * (j % 2), .16, .2 if drop else .13)
            k.pon(t + p / 2, "tic", .4)
        if g % 4 == 0 and (not negro or g % 8 == 0):
            for x in c:
                k.nota(t, x + 7, (4 if g != 32 else 1) * p, .10 if drop else .07, "colchon")


# ---------- Movimiento ----------
def malo(b):
    if b < 16:
        return 1.0
    return 1 - sua(b, 16.2, 2) if b < 50 else sua(b, 50.2, 3.4)


def empuje(b):
    return .5 - .5 * math.cos(b * math.pi)


def esqueleto(b):
    m, e = malo(b), empuje(b)
    dx = -8 - 64 * e * mez(1, .34, m)
    C_ = (152 + m * (4 + 12 * e), 364 - m * 3 * e)
    S = (236 + m * (4 + 12 * e), 315 + m * (4 + 17 * e))
    T = (92 + dx, 421)
    K = ta.rodilla(C_, T)
    return dict(ej=tj.eje(S, C_, K, T, 2 + m * (5 + 7 * e)), S=S, C=C_, T=T, dx=dx, m=m, e=e, cab=(S[0] + 30, S[1] - 15 + 6 * m * e, 34 + 10 * m * e + 2 * (1 - m) * math.sin(b * math.pi / 2)))


@lru_cache(1)
def _marco():
    return ta.bastidor("torre", -60, 340)


@lru_cache(1)
def _torre():
    """Los dos postes de la torre, con argollas y resortes colgados."""
    p = Placa(-64, 60, 0, 500, 3, 23)
    al, ne = (R(q) for q in ta.MAT["torre"])
    for x in (-52, -22):
        q = (np.abs(p.X - x) < 3.4) & (p.Y > 110) & (p.Y < 486)
        p.pon(q, al, np.clip(.9 - (p.X - x + 3) / 8, 0, 1), .9)
        for y in range(140, 470, 34):
            p.pon(p.elipse_(x, y, 2, 2), ne, .5, .4)
    p.pon((p.X > -58) & (p.X < -16) & (np.abs(p.Y - 110) < 4), al, np.clip(.9 - (p.Y - 106) / 9, 0, 1), .9)
    for y in (174, 242):
        q = p.tubo([(-22, y), (-14 + 4, y + 20), (-12, y + 58)], 2.6)
        p.pon(q, R("7c5a08 e0a820 ffe487"), .5 + .5 * np.sin(p.Y * 2.4), .8)
    return p


def maquina(l, dx, oscuro=False):
    k = dict(tono=ta.noche) if oscuro else {}
    if not oscuro:
        tj.pega(l, "fondo", _torre)
    tj.pega(l, "fondo", _marco, **k)
    ta.resortes(l, 214 + dx, 326, 3, oscuro)
    with ta.corrido(l, dx):
        tj.pega(l, "fondo", _carro, **k)
    ta.barra_pies(l, "torre", oscuro=oscuro)


@lru_cache(1)
def _carro():
    return ta.carro("torre")


def apoyo(l, h, cual, f):
    """La pierna que queda parada en el piso, del otro lado del reformer."""
    C_ = h["C"][0] + 2, h["C"][1]
    T = (172, 514)
    a0 = l.a.copy()
    tj.pega(l, "pie", (cual == "dentro",), *T, 0)
    m, i, s, v = ta.lamina(l, tj.eje(h["S"], C_, ta.rodilla(C_, T), T, 0), cual)
    pie = (l.a != a0).any(-1) & ~m
    ok = (m & (s > 98)) | pie
    l.a = np.where(ok[..., None], (l.a * f).astype(np.uint8), a0)


def brazo(l, S, cual="brazo"):
    man = (286, 404)
    cod = ((S[0] + man[0]) / 2 - 7, (S[1] + man[1]) / 2 + 7)
    ta.lamina(l, ta.eje_libre([(S[0] - 1, S[1] + 2), cod, man], 108), cual)


def exterior(t, cam):
    l = Lienzo(cam)
    b = t / P
    h = esqueleto(b)
    m, S = h["m"], h["S"]
    sala(l, b)
    apoyo(l, h, "piel", .72)
    maquina(l, h["dx"])
    ta.sombra(l, h["T"][0] + 34, 448, 50)
    tj.pega(l, "pie", (False,), *h["T"], 40)
    M, i, s, v = ta.lamina(l, h["ej"], "piel")
    x, y = tj.lugar(h["ej"], 106, -10)
    if m > .5:
        z = l.elipse(*tj.lugar(h["ej"], 78, -8), 20, 12) & M
        ta.rojo(l, z, .35 + .4 * h["e"])
        ta.punzada(l, *tj.lugar(h["ej"], 78, -12), b / 2, .8)
    elif b >= 44:             # el glúteo, encendido como una lamparita
        z = M & (np.hypot(l.X - x, l.Y - y) < 22)
        w = np.clip(1.15 - np.hypot(l.X - x, l.Y - y)[z] / 22, 0, 1)
        k = (w * (.35 + .5 * h["e"]))[:, None]
        l.a[z] = np.clip(l.a[z] * (1 - k) + np.array([255, 196, 70]) * k, 0, 255).astype(np.uint8)
    an = "dolor" if m > .5 else "foco" if b < 46 else "feliz"
    ta.cuello(l, h["ej"], h["cab"])
    tj.pega(l, "cara", (an, 0), h["cab"][0] + (.8 * math.sin(t * 40) if m > .9 else 0), *h["cab"][1:], .88)
    brazo(l, S)
    if m > .5:
        ta.gotas(l, S[0] + 34, S[1] - 34, b)
    ta.reflejo(l)
    ta.polvo(l, t, (180, 200, 255), 26, 5)
    return l


@lru_cache(1)
def _torres():
    """Ciudad en primer plano: (color de cada píxel, ventanas, sorteo, manzana)."""
    a = np.zeros((H, W, 3), np.uint8)
    k = np.clip(PY / 420, 0, 1)[..., None]
    a[:] = np.array([5, 8, 30]) * (1 - k) + np.array([50, 44, 104]) * k
    rg = np.random.default_rng(17)
    for _ in range(90):
        x, y = rg.integers(0, W), rg.integers(0, 230)
        a[y, x] = (200, 210, 255) if rg.random() < .6 else (120, 130, 190)
    lu = np.hypot(PX - 280, PY - 178)
    a[lu < 70] = np.clip(a[lu < 70] + (np.clip(1 - lu[lu < 70] / 70, 0, 1)[:, None] ** 2 * 80), 0, 255)
    a[lu < 30] = (236, 240, 255)
    for x, y, r in ((272, 170, 6), (290, 186, 8), (284, 164, 3)):
        a[np.hypot(PX - x, PY - y) < r] = (204, 212, 240)
    v, so, orden = np.zeros((H, W), bool), np.ones((H, W)), np.zeros((H, W))
    for capa, (c, anc, alt, vw, vh) in enumerate((((40, 40, 92), (20, 34), (150, 260), 5, 7), ((26, 28, 70), (30, 48), (110, 210), 7, 10), ((14, 17, 46), (44, 66), (70, 150), 10, 14))):
        x = -10
        base = 470 + 8 * capa
        while x < W:
            w, h = int(rg.integers(*anc)), int(rg.integers(*alt))
            z = (PX >= x) & (PX < x + w) & (PY >= base - h) & (PY < base)
            a[z] = c
            a[z & (PX < x + 2)] = tuple(q + 26 for q in c)
            a[(np.abs(PX - x - w // 2) < 1) & (PY >= base - h - 16) & (PY < base - h)] = c
            v[z] = False
            ve = z & ((PX - x) % vw > 1) & ((PX - x) % vw < vw - 1) & ((PY - base + h) % vh > 2) & ((PY - base + h) % vh < vh - 1) & (PX < x + w - 2)
            v |= ve
            s = np.sin(np.floor((PX - x) / vw) * 12.9 + np.floor((PY - base + h) / vh) * 78.2 + x) * 43758.5
            so[z] = (s - np.floor(s))[z]
            orden[z] = (x + w / 2) / W
            x += w + int(rg.integers(-4, 4))
    return a, v, so, orden


def ciudad(t, cam):
    """Toda la ciudad: se apaga manzana por manzana y después vuelve, y en una ventana está Pipo."""
    b = t / P
    l = Lienzo((180, 320, 1))
    a, v, so, orden = _torres()
    l.a = a.copy()
    if b < 10:
        k = (b - 4) / 1.5
        on = v & (orden > k * 1.15) & (so < .85)
    else:
        k = (b - 41) / 2.2
        on = v & (np.abs(orden - .5) * 2 < k * 1.25) & (so < .45 + .5 * k)
    l.a[v] = (24, 28, 60)
    l.a[on] = np.where(so[on][:, None] > .7, (255, 196, 110), (255, 232, 140))
    l.a = np.clip(l.a + tj.gaussian_filter(on.astype(np.float32), 9)[..., None] * np.array([190, 120, 50]), 0, 255).astype(np.uint8)
    # el edificio de Pipo
    ok = b > 10
    l.pinta(l.caja(112, 300, 248, 486), C("0c1030 1a2050 2c3474"), np.clip(1 - (PX - 112) / 150, 0, 1))
    for y in (312, 452):
        for x in range(122, 240, 20):
            enc = ok and k > .2 or (not ok and k < .5)
            l.color(l.caja(x, y, x + 12, y + 14), (255, 226, 130) if enc else (28, 32, 66))
    l.color(l.caja(126, 336, 234, 444), (180, 190, 220)); l.color(l.caja(130, 340, 230, 440), (70, 84, 150) if ok else (22, 26, 58))
    if ok:
        l.a[l.caja(130, 340, 230, 440)] = (255, 214, 130)
    tj.pega(l, "cara", ("feliz" if ok else "dolor", 0), 180, 402 + 2 * math.sin(b * math.pi), 4 * math.sin(b * math.pi / 2), 1.25, tono=None if ok else (lambda c: c * [.5, .52, .75]))
    l.color(l.caja(126, 440, 234, 446), (180, 190, 220))
    # río: la ciudad reflejada
    n = H - 488
    yy = np.arange(n)
    for j in yy:
        d = int(3 * math.sin(j * .55 + t * 4) * (1 + j / 60))
        l.a[488 + j] = np.roll(l.a[max(486 - int(j * 1.5), 0)], d, 0) * (.62 - .35 * j / n) + np.array([4, 8, 26])
    if ok:                  # fuegos artificiales
        for i, (x, y, c) in enumerate(((70, 130, (255, 134, 184)), (190, 96, (134, 245, 150)), (120, 200, (255, 214, 90)), (300, 90, (110, 240, 216)))):
            f = (b - 41.5 - .45 * i) / 1.3
            if 0 < f < 1:
                for g in range(18):
                    u = math.radians(g * 20)
                    r = 62 * (1 - (1 - f) ** 2.4)
                    l.color(l.elipse(x + r * math.cos(u), y + r * math.sin(u) + 22 * f * f, 2.6 * (1 - f) + .4), c)
                    l.color(l.elipse(x + r * .6 * math.cos(u + .2), y + r * .6 * math.sin(u + .2) + 18 * f * f, 1.8 * (1 - f) + .3), (255, 255, 255))
    ta.polvo(l, t, (150, 160, 220), 14, 3)
    return l


def interior(t, cam):
    b = t / P
    h = esqueleto(b)
    ej, m, e = h["ej"], h["m"], h["e"]
    l = Lienzo(cam)
    ta.fondo_corte(l, t)
    barrio(l, b)
    maquina(l, h["dx"], True)
    apoyo(l, h, "piel", .22)
    mal = m > .5
    act = 0 if mal else sua(b, 18.9, 1.2) * (.35 + .65 * (e if b >= 34 else .6 + .4 * math.sin(b * math.pi * 2)))
    ta.lamina(l, ta.eje_libre([(h["S"][0] - 1, h["S"][1] + 2), ((h["S"][0] + 286) / 2 - 7, (h["S"][1] + 404) / 2 + 7), (286, 404)], 108), "brazo_d")
    cab = h["cab"]
    ta.cabeza_rx(l, ej, cab, "dolor" if mal else "foco", .3 if mal else .5 + .5 * math.exp(-(b % 2) * 2))
    tj.pega(l, "pie", (True,), *h["T"], 40)
    M, i, s, v = ta.lamina(l, ej, "dentro", lambda s, v: np.where(v < 0, v / (1 + (.18 * act - .06 * mal) * np.exp(-((s - 107) / 13) ** 2)), v))
    glu, isq = M & (i == 3), M & (i == 8)
    ta.aura(l, M, (200, 40, 40) if mal else (210, 150, 50), .5 if mal else .3 + .5 * act)
    if mal:
        ta.apaga(l, glu)
        for j, (x, y) in enumerate(tj.LUMBARES):
            c = tj.lugar(ej, x, y - 4.6)
            z = l.elipse(*c, 6.5, 6.5) & M
            ta.rojo(l, z, (.3 + .7 * e) * np.clip(1.2 - np.hypot(l.X - c[0], l.Y - c[1]) / 6.5, 0, 1)[z])
            ta.chispa(l, *tj.lugar(ej, x + 2, y - 7), 1 + 3.6 * e, (255, 92, 60))
        x, y = tj.lugar(ej, 34, -34)          # el tronco se balancea
        ta.flecha(l, x - 8 * (1 - e), y - 12, -38, 34, "8a1c1c ff5a46 ffc0a8")
        k = (b % 2) / 2                  # la orden sale débil y se pierde por el camino
        ta.senal(l, ta.ruta(ej, cab, [(12, -12), *tj.NERVIO_GLUTEO]), k * .75, (120, 140, 160), .8 * (1 - k) + .1)
    else:
        onda = np.clip(np.sin(s * .55 - t * 11) * 2 - 1, 0, 1)
        ta.brillo(l, glu, act, (90, 62, 6), .35)
        ta.brillo(l, glu, act * onda[glu], (60, 60, 20), .1)
        ta.brillo(l, isq, .45 * act)
        k = ((b + .7) % 2) / 2           # cerebro, médula y glúteo: todo por dentro
        ta.senal(l, ta.ruta(ej, cab, [(12, -12), *tj.NERVIO_GLUTEO]), min(k * 2.4, 1), (255, 226, 110), 1.1)
        for r in tj.RAMAS:
            ta.corre(l, ej, r, min(max(k * 2.4 - .85, 0) * 2, 1), .5, (255, 226, 110), .8)
        if b >= 34:
            q = [tj.lugar(ej, x, -13.5) for x in np.linspace(20, 78, 12)]      # el tronco, derecho como una regla
            l.color(l.linea(q, 1.8), NEG); l.color(l.linea(q, 1.0), VERDE_L)
            if (b % 2) < 1:
                ta.flecha(l, h["T"][0] - 8, h["T"][1] - 26, 180, 30)
    return l


# ---------- La unión del nervio con el músculo ----------
@lru_cache(1)
def _union():
    p = Placa(-10, -10, 370, 650, 3, 61)
    X, Y = p.X, p.Y
    p.pon(np.ones(X.shape, bool), R("0c0a20 151236 221c50"), np.clip(.5 + .6 * p.ruido(12) - .2, 0, 1), 0)
    # músculo: membrana con pliegues y fibras con sus franjas
    bor = 372 + 5 * np.sin(X / 17)
    pl = np.abs(((X + 6) % 40) - 20) < 5.5
    mus = (Y > bor) & ~(pl & (Y < bor + 46) & (np.abs(X - 180) < 142))
    p.pon(mus, R("4a1226 7c2038 b23a4c dc6a68"), np.clip(.5 + .3 * np.sin(Y / 9 + .5 * np.sin(X / 30)) + .3 * (p.ruido(2) - .5), 0, 1), 2.4)
    for y in range(452, 650, 34):
        q = mus & (np.abs(Y - y - 4 * np.sin(X / 40)) < 12)
        p.fibras(q, (0, y), (360, y), R("5a162a 902a40 c84c58 ee8478 ffb49c"), paso=2.2, luz=9, semilla=y)
        p.pon(q & (np.abs((X + y) % 46 - 23) < 2.2), R("f4d8e8"), 0, 0)
    # terminal del nervio
    q = p.forma([(150, -20), (210, -20), (214, 70), (232, 130), (290, 170), (322, 230), (318, 296), (270, 322), (180, 328), (90, 322), (42, 296), (38, 230), (70, 170), (128, 130), (146, 70)])
    p.pon(q, R("7a5410 c8922a f4cc62 ffeaa4"), np.clip(p.luz(q, 26) * 1.1, 0, 1), 2.2)
    d = tj._mengua(q, 21)
    p.term = q
    p.pon(d, R("4a3a6a 6a5690 9078b4"), np.clip(.4 + .35 * p.ruido(8) + .3 * p.luz(q, 60), 0, 1), 1)
    for x, y, a in ((96, 236, .5), (266, 232, -.5), (180, 168, 1.4)):         # mitocondrias
        c, s = math.cos(a), math.sin(a)
        u, w = (X - x) * c + (Y - y) * s, -(X - x) * s + (Y - y) * c
        m = (u / 30) ** 2 + (w / 14) ** 2 < 1
        p.pon(m, R("7a2414 c84c28 f48a4c ffc08a"), p.luz(m, 12), 1.2)
        p.pon(m & ((u / 26) ** 2 + (w / 10.5) ** 2 < 1) & (np.abs(w - 6 * np.sign(np.sin(u * .55))) > 4.4), R("ffd8a0 ffecc8"), .5, 0)
    for i in range(9):              # receptores
        x = 34 + 36.5 * i
        y = 372 + 5 * math.sin(x / 17)
        for s in (-1, 1):
            m = p.forma([(x + s * 2, y - 9), (x + s * 9, y - 10), (x + s * 10, y + 10), (x + s * 3, y + 11)])
            p.pon(m, R("14604e 28a07c 6ee6b4"), p.luz(m, 5), 1)
    return p


def sinapsis(t, cam):
    l = Lienzo((180, 320, 1))
    b = t / P
    ta.muestra(l, _union(), PX, PY)
    dur = 2 if b < 28 else 1             # cada orden: baja, suelta, cruza y enciende
    f = ((b - 22) % dur) / dur
    if b >= 33:
        f = .95
    y0 = -40 + 420 * min(f / .32, 1)
    if f < .4:
        u = _union()
        z = (np.abs(PY - y0) < 34) & u.term[((PY - u.y0) * u.e).astype(int), ((PX - u.x0) * u.e).astype(int)]
        w = np.clip(1 - np.abs(PY - y0) / 34, 0, 1)[z]
        l.a[z] = np.clip(l.a[z] + w[:, None] * np.array([190, 170, 60]), 0, 255).astype(np.uint8)
    rg = np.random.default_rng(3)
    for i in range(15):             # vesículas con el mensajero adentro
        x, y = 66 + 16.4 * i, 300 - 30 * (i % 3) - 6 * math.sin(i * 2.1)
        baja = i % 3 == 0
        k = sua(f, .26, .10) - sua(f, .75, .2) if baja else 0
        y += 14 * k + 2 * math.sin(t * 4 + i)
        l.color(l.elipse(x, y, 13.5, 13.5), NEG)
        l.pinta(l.elipse(x, y, 12, 12), C("1c6a8a 3cb0cc a0f0f4"), np.clip(.8 - (PX - x + PY - y + 8) / 30, 0, 1), False)
        for j in range(5):
            if k < .5:
                a = j * 1.257 + t
                l.color(l.elipse(x + 5.4 * math.cos(a), y + 5.4 * math.sin(a), 2.4, 2.4), (255, 240, 130))
    if .32 < f < .85:             # el mensajero cruza
        k = (f - .32) / .4
        for i in range(46):
            x = 60 + 244 * rg.random()
            q = min(max(k * (1 + .5 * rg.random()) - .2 * rg.random(), 0), 1)
            x += 6 * math.sin(t * 9 + i)
            y = mez(326, 366, q)
            if q > 0:
                l.color(l.elipse(x, y, 3.4, 3.4), NEG); l.color(l.elipse(x, y, 2.6, 2.6), (255, 240, 130))
    pr = math.exp(-(f - .62) * 5) if f > .62 else 0
    if b >= 32:
        pr = max(pr, .75)
    if pr:                       # el músculo se enciende
        z = PY > 366
        ola = np.clip(1 - np.abs(PY[z] - 366 - 330 * min((f - .62) * 3.4, 1)) / 120, 0, 1) if b < 32 else 1.0
        l.a[z] = np.clip(l.a[z] * (1 + .35 * pr) + (np.broadcast_to(ola, z.sum())[:, None] * np.array([120, 84, 20])) * pr, 0, 255).astype(np.uint8)
        for i in range(9):
            x = 34 + 36.5 * i
            ta.chispa(l, x, 372 + 5 * math.sin(x / 17), 15 * pr, (255, 236, 130))
    ta.polvo(l, t, (200, 210, 255), 20, 8)
    return l


_m = ta.Montaje(P, [(0, 4, "fuera"), (4, 6, "ciudad"), (6, 14, "dentro"), (14, 16, "dolor"), (16, 18.9, "fuera"), (18.9, 22, "dentro"), (22, 34, "sinapsis"), (34, 41, "dentro"), (41, 44, "ciudad"), (44, 48, "fuera"), (48, 50, "feliz"), (50, 54, "fuera")], _c,
                {"fuera": ta.pulido(exterior), "dentro": ta.pulido(interior, .7), "sinapsis": ta.pulido(sinapsis), "ciudad": ta.pulido(ciudad, .7), "dolor": lambda t, c: ta.retrato(t, t / P, "dolor", SALA_OFF), "feliz": lambda t, c: ta.retrato(t, t / P, "feliz", SALA_ON)},
                [(6, 14, "ANATOMÍA"), (18.9, 33.98, "FISIOLOGÍA"), (33.98, 48, "BIOMECÁNICA")], (16, 18.4), 33,
                [(116, ROJO, None), (510, ROJO, lambda t: tj.lugar(esqueleto(t / P)["ej"], 74, -9)), (510, GRIS, lambda t: tj.lugar(esqueleto(t / P)["ej"], 108, -12)),
                 (520, TEAL, None), (520, VERDE_L, None), (520, (255, 220, 110), None)])
escena, cartel = _m.escena, _m.cartel
