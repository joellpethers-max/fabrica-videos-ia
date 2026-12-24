"""Chest expansion en reformer con torre: tirar con el cuello o con el dorsal, y qué pasa con el oxígeno al respirar."""
import math
from functools import lru_cache

import numpy as np

import taller as ta
import tejidos as tj
from taller import GRIS, NEG, ROJO, TEAL, VERDE_L
from tejidos import Placa, R
from motor import *

LIENZO = (360, 640, 3)
TITULO = "¿Brazos atrás y te duele el cuello? Mirá esto 🫁"
DESCRIPCION = ("Si el hombro sube y la cabeza se adelanta, el trapecio trabaja de más. Con el cuello largo, el dorsal lleva el brazo hacia atrás y el omóplato acompaña.\n"
               "Esquema simplificado: también ayudan el deltoides posterior, el redondo mayor y el tríceps. Si duele, frená y consultá a un profesional.")
HASHTAGS = "#PorDentro #Pilates #Reformer #Biomecánica #Shorts"
FUENTES = ["https://www.ncbi.nlm.nih.gov/books/NBK448120/", "https://pubmed.ncbi.nlm.nih.gov/23672321/", "https://www.ncbi.nlm.nih.gov/books/NBK545177/",
           "https://fitwill.app/exercise/10855/pilates-machine-chest-expansion/"]
IDEA = "Chest expansion en reformer con torre"
BPM = 72  # al compás de la respiración
P = 60 / BPM
DUR = 40 * P
DROP = (26 * P, 32 * P)
CORTES = (-2, -1, DUR + 1, DUR + 2)
PULSO, CAJA, AMBIENTE = "gota", "soplido", None
SUBIDA = (15 * P, 25 * P)
SACUDIDA = .35
_e = [(0, "tira con el cuello", "golpe"), (.5, "cruje", "zap"), (1, "vuelve", "soplido"), (2, "tira otra vez", "golpe"), (2.5, "cruje", "zap"), (3, "se acerca al cuello", "barrido"),
      (4, "corte: hombro por dentro", "corte"), (5, "etiqueta: trapecio", "tecla"), (6, "tira el trapecio", "estirar"), (6.5, "chispa roja", "zap"), (7, "vuelve", "soplido"), (8, "el omóplato trepa", "estirar"), (8.5, "etiqueta", "tecla"),
      (9, "vuelve", "soplido"), (10, "trepa otra vez", "estirar"), (10.5, "chispa roja", "zap"), (11, "vuelve", "soplido"), (12, "cara de dolor", "golpe"), (13, "rebobina", "cadena"), (14, "cuello largo", "campana"),
      (15, "el tórax por dentro: inhala", "aire"), (16, "las costillas se abren", "estirar"), (17, "se llena", "aire"), (18, "entramos al alvéolo", "corte"), (19, "entra oxígeno", "burbuja"), (19.5, "más oxígeno", "burbuja"),
      (20, "cruza la pared", "gota"), (20.5, "cruza", "gota"), (21, "el glóbulo se enciende", "campana"), (21.5, "cruza", "gota"), (22, "cruza", "gota"), (22.5, "cruza", "gota"), (23, "otro se enciende", "campana"), (23.5, "cruza", "gota"),
      (24, "todos encendidos", "magia"), (26, "el dorsal lleva el brazo atrás", "drop"), (27, "sostiene", "latido"), (28, "vuelve despacio", "soplido"), (29, "tira el dorsal", "estirar"), (30, "sostiene", "latido"), (31, "vuelve", "soplido"),
      (32, "por fuera: oreja", "tecla"), (33, "hombro", "tecla"), (34, "cadera: alineados", "campana"), (35, "cara de alivio", "pop"), (36, "sopla", "suspiro"), (37, "se distrae y adelanta la cabeza", "resorte"), (38, "sube los hombros", "estirar"), (39, "ay", "tope")]
EVENTOS = [(b * P, q, s) for b, q, s in _e]
CARTELES = [(.15 * P, 2.9 * P, ["¿TIRÁS?", "¡MI CUELLO!"]), (5 * P, 7.9 * P, ["TRAPECIO", "SE CARGA"]), (8.5 * P, 11.9 * P, ["EL OMÓPLATO", "TREPA"]), (19 * P, 24.9 * P, ["OXÍGENO", "A LA SANGRE"]),
            (26.6 * P, 31.9 * P, ["DORSAL TIRA,", "OMÓPLATO BAJA"]), (34 * P, 35 * P + .4, ["CUELLO LARGO"])]
G = (182, 322, 1)
_c = [(0, *G), (2.6, *G), (3.6, 168, 262, 2.4), (4, 168, 262, 2.5), (4.01, 166, 278, 2.5), (8, 164, 280, 2.7), (12, 160, 288, 2.9), (12.01, 180, 320, 1), (13, 180, 320, 1), (13.01, *G), (14.6, *G),
      (14.61, 168, 292, 2.2), (17.4, 168, 290, 2.5), (18, 170, 290, 5), (18.01, 180, 320, 1), (26, 180, 320, 1), (26.01, 160, 296, 2.35), (32, 160, 298, 2.4), (32.01, *G), (35.5, 182, 318, 1.04), (35.51, 180, 320, 1), (37, 180, 320, 1), (37.01, *G), (40, *G)]
CAMARA = [(b * P, x, y, z) for b, x, y, z in _c]


@lru_cache(1)
def SALA():
    return ta.estudio("33402b 455639 5b6f48 74895a 90a473", "2f3b28", "4f9fd6 7cc0e6 a9dcee d6eee2 fbe9c0 ffd9a0", "fff0b8 fffdf0", 33, "4d3a26 745838 957449 b7935f d8b57f")


def MUSICA(k):
    p = k.p
    ac = [(0, 4, 7), (-3, 0, 4), (5, 9, 12), (-5, -1, 2)]
    for g in range(40):
        t = g * p
        if g == 25:
            continue
        c, drop, micro = ac[g // 4 % 4], 26 <= g < 32, 18 <= g < 25
        if g % 4 == 0:
            for n in c:
                k.nota(t, n + 12, (4 if g != 24 else 1) * p, .17, "colchon")
        if g % 2 == 0:
            k.nota(t, c[0], 1.8 * p, .5 if drop else .32, "bajo")
        k.pon(t, "latido", .9 if drop else .5 if micro else .35)
        arp = c + (c[0] + 12, c[1] + 12, c[2])
        for j in range(3):   # tresillos: mece como la respiración
            k.nota(t + j * p / 3, arp[(g * 3 + j) % 6] + (24 if micro else 12), .5, .11 if micro else .16)
        if drop:
            k.pon(t + p / 2, "tic", .5)


def pose(b):
    """Brazo (grados: + adelante, − atrás), error (0-1), aire en los pulmones."""
    ola = lambda x: sua(x % 2, 0, .8) - sua(x % 2, 1, .95)
    if b < 13:
        return 40 - 74 * ola(b), 1, .3
    if b < 14.6:
        k = sua(b, 13, 1.3)
        return mez(40, 34, k), 1 - k, .3
    if b < 26:
        return 34, 0, .2 + .8 * sua(b, 15, 2.4)
    if b < 32:
        q = (b - 26) % 3
        return 34 - 46 * (sua(q, 0, .8) - sua(q, 1.9, 1.05)), 0, 1 - .6 * sua(q, 0, 1.5)
    if b < 37:
        return 34 - 46 * (sua(b, 32, .9) - sua(b, 35, 1)), 0, .5
    return 34 + 6 * sua(b, 37, .6), sua(b, 37, 1.6), .3


def esqueleto(b):
    a, mal, aire = pose(b)
    tira = max(0, (40 - a) / 74) * mal
    C_, K, T = (148, 359), (152, 437), (77, 440)
    S = (150 + 9 * mal + 3 * tira, 260 + 3 * mal)
    om = (S[0] + 1 + 3 * mal, S[1] + 9 - 8 * mal - 5 * tira)          # hombro del brazo
    nuca = (S[0] + 2 + 10 * mal + 4 * tira, S[1] - 30 + 4 * mal)
    cab = (S[0] + 7 + 17 * mal + 5 * tira, S[1] - 47 + 9 * mal + 2 * tira)
    ang = math.radians(90 - a)
    codo = (om[0] + 50 * math.cos(ang), om[1] + 50 * math.sin(ang))
    mano = (codo[0] + 48 * math.cos(ang), codo[1] + 48 * math.sin(ang))
    return dict(S=S, C=C_, K=K, T=T, om=om, nuca=nuca, cab=cab, codo=codo, mano=mano, a=a, mal=mal, tira=tira, aire=aire, atras=max(0, (34 - a) / 46) if mal < .5 else 0)


@lru_cache(1)
def torre():
    p = Placa(262, 90, 362, 490, 3, 8)
    X, Y = p.X, p.Y
    met, tel = (R(q) for q in ta.MAT["torre"])
    for x in (338, 300):
        q = (X > x) & (X < x + 8) & (Y > 108) & (Y < 484)
        p.pon(q, met, np.clip(1 - (X - x) / 9, 0, 1), .9)
        for y in range(124, 480, 22):
            p.pon(p.elipse_(x + 4, y, 1.4, 1.4), R("2a3040"), 0, 0)
    for y in (108, 246, 400):
        p.pon((X > 296) & (X < 350) & (Y > y) & (Y < y + 9), met, np.clip(1 - (Y - y) / 10, 0, 1), .9)
    q = p.elipse_(300, 250, 6.5, 6.5)
    p.pon(q, tel, p.luz(q, 6), .9); p.pon(p.elipse_(300, 250, 2.2, 2.2), met, .8, .4)
    return p


@lru_cache(1)
def _marco():
    return ta.bastidor("torre", 2, 354)


@lru_cache(1)
def _carro():
    return ta.carro("torre", False)


def maquina(l, e, oscuro=False):
    k = dict(tono=ta.noche) if oscuro else {}
    tj.pega(l, "fondo", torre, **k)
    tj.pega(l, "fondo", _marco, **k)
    ta.resortes(l, 214, 336, 3, oscuro)
    tj.pega(l, "fondo", _carro, **k)
    # resorte de la torre a la mano
    a, b = np.array(e["mano"]), np.array([300, 250.])
    d = np.hypot(*(b - a)); u = (b - a) / d; n = np.array([-u[1], u[0]])
    s = np.linspace(0, 1, 91)
    q = a + u * 12 + np.outer(s, u * (d - 18)) + np.outer(np.sin(s * math.pi * 2 * 22) * 3.4, n)
    q = [tuple(z) for z in q]
    l.color(l.linea(q, 1.9), NEG)
    l.color(l.linea(q, 1.0), (52, 78, 100) if oscuro else (255, 210, 92))
    l.color(l.linea([tuple(a), tuple(a + u * 14)], 1.8), (52, 78, 100) if oscuro else (92, 184, 172))


def _cuerpo(e):
    return tj.eje(e["S"], e["C"], e["K"], e["T"], -1.5 * (1 - e["mal"]) + 3 * e["mal"])


def exterior(t, cam):
    l = Lienzo(cam)
    b = t / P
    e = esqueleto(b)
    mal = e["mal"] > .5
    tj.pega(l, "fondo", SALA)
    maquina(l, e)
    v = np.clip(.75 - (l.X - e["nuca"][0] + 8) / 26, 0, 1)
    l.pinta(l.linea([e["S"], e["nuca"], (e["cab"][0] - 3, e["cab"][1] + 10)], [11, 8.5, 9]), tj.PIEL_P.astype(np.uint8), v)
    ej = _cuerpo(e)
    tj.pega(l, "pie", (False,), 77, 440, 90 + 14)
    ta.lamina(l, ej, "piel")
    if mal:   # cuello encendido
        k = .35 + .65 * e["tira"]
        cx, cy = e["nuca"][0] - 4, e["nuca"][1] + 12
        z = l.elipse(cx, cy, 15, 17) & (l.a.astype(int) @ [1, 0, -1] > 60)
        ta.rojo(l, z, k)
        ta.punzada(l, cx, cy, b / 2, .9)
    an = "dolor" if mal else "foco" if b < 32 else "alivio"
    tj.pega(l, "cara", (an, int(b % 4 > 3.8 and not mal)), e["cab"][0] + (.9 * math.sin(t * 40) if mal else 0), e["cab"][1], 7 * e["mal"] + 1.5 * math.sin(b * math.pi / 2), .88)
    ta.lamina(l, ta.eje_libre([e["om"], e["codo"], e["mano"]], 108), "brazo")
    m = np.array(e["mano"])
    l.pinta(l.linea([tuple(m + [-1, -7]), tuple(m + [1, 7])], 3), C("14161f 3a4056 5b6480"), .6)
    if mal:
        ta.gotas(l, e["cab"][0], e["cab"][1] - 20, b)
    if 32 <= b < 35.6:   # oreja, hombro, cadera
        pts = [(e["cab"][0] - 11, e["cab"][1] + 6), e["om"], (e["C"][0] + 1, e["C"][1])]
        n = 1 + int(b >= 33) + int(b >= 34)
        if n > 1:
            k = sua(b, 31 + n, .3)
            q = pts[:n - 1] + [(mez(pts[n - 2][0], pts[n - 1][0], k), mez(pts[n - 2][1], pts[n - 1][1], k))]
            l.color(l.linea(q, 3), NEG); l.color(l.linea(q, 1.6), VERDE_L)
        for i, (x, y) in enumerate(pts[:n]):
            r = 5 + 5 * math.exp(-max(b - 32 - i, 0) * 4)
            l.color(l.elipse(x, y, r + 1.6), NEG); l.color(l.elipse(x, y, r), VERDE_L); l.color(l.elipse(x, y, r * .5), (255, 255, 255))
    ta.polvo(l, t, (255, 250, 210), 30, 5)
    return l


def _omoplato(e, ej):
    """Centro y giro del omóplato: trepa con el error, baja y va hacia la columna cuando tira el dorsal."""
    x, y = e["om"][0] - 8.5 - 2 * e["mal"] - 3 * e["atras"], e["om"][1] + 7 - 3 * e["tira"] + 5 * e["atras"]
    return x, y, 4 + 14 * e["mal"] + 10 * e["tira"] - 6 * e["atras"]


def _tronco(e):
    return ta.eje_libre([e["nuca"], e["S"], (mez(e["S"][0], e["C"][0], .5) - 1.5, mez(e["S"][1], e["C"][1], .5)), e["C"], e["K"]], 214, suave=1)


def interior(t, cam):
    l = Lienzo(cam)
    b = t / P
    e = esqueleto(b)
    mal = e["mal"] > .5
    ta.fondo_corte(l, t)
    maquina(l, e, True)
    ej = _tronco(e)
    f = .14 * e["aire"]
    act = .25 + .75 * e["atras"]

    def bulto(s, v):   # el tórax se abre al inhalar; el dorsal engorda al tirar
        return v / (1 + (f + .10 * e["atras"]) * np.exp(-((s - 72) / 22) ** 2))
    tj.pega(l, "cara", ("dolor" if mal else "foco", 0), *e["cab"], 7 * e["mal"], .88, tono=lambda c: c * [.34, .40, .55] + [8, 16, 34])
    m, i, s, v = ta.lamina(l, ej, "lateral", bulto)
    dor = m & (i == 3)
    if mal:
        ta.apaga(l, dor)
    elif b >= 26:
        ta.brillo(l, dor, act * (.5 + .5 * math.exp(-(b % 1) * 2)))
        on = np.clip(np.sin((s[dor] - v[dor]) * .32 + t * 9) * 2 - 1, 0, 1)
        ta.brillo(l, dor, on * act, (24, 76, 68), .05)
    elif b < 18:
        z = m & (s > 44) & (s < 104) & ((i == 1) | (i == 8))
        ta.brillo(l, z, .7 * e["aire"], (20, 60, 70), .1)
    # omóplato y trapecio
    x, y, g = _omoplato(e, ej)
    ta.rigida(l, ta.escapula(), x, y, g, .9)
    acro = (e["om"][0] - 4, e["om"][1] - 7)
    k = .25 + .75 * e["tira"] if mal else 0
    nu = tj.lugar(ej, 3, -6)
    q = ta.huso(l, (nu[0], nu[1] - 4), acro, 3.6 + 1.6 * k, 0, 0, 1.5)
    q2 = ta.huso(l, tj.lugar(ej, 24, -9), (acro[0] - 3, acro[1] + 3), 3.6 + 1.4 * k, 0, 0, 0)
    q3 = ta.huso(l, tj.lugar(ej, 74, -17), (x - 5, y - 6), 5, 0, .9 * e["atras"], 1)
    if mal:
        ta.rojo(l, q | q2, k)
        ta.brillo(l, q | q2, .6 * k, (70, 20, 0))
    # tendón del dorsal al húmero, y brazo
    ang = math.radians(90 - e["a"])
    hum = (e["om"][0] + 17 * math.cos(ang), e["om"][1] + 17 * math.sin(ang))
    ta.huso(l, tj.lugar(ej, 64, 2), hum, 7, 0, act if b >= 26 else 0, 0)
    mb, ib, sb, vb = ta.lamina(l, ta.eje_libre([e["om"], e["codo"], e["mano"]], 108), "brazo_d")
    if e["atras"]:
        ta.brillo(l, mb & (ib == 9) & (vb < 0), .8 * e["atras"])
    if mal:
        for j in range(3):
            c = (mez(nu[0], acro[0], .25 + .25 * j) - 4, mez(nu[1], acro[1], .25 + .25 * j))
            ta.chispa(l, *c, 1.5 + 4 * k * (.7 + .3 * math.sin(t * 30 + j)), (255, 92, 60))
        if b >= 8:
            ta.flecha(l, x - 27, y + 12, 90, 24 + 7 * e["tira"], "8a1c1c ff5a46 ffc0a8")
    elif b >= 26:
        ta.flecha(l, x - 30, y - 12, -90, 24 + 7 * e["atras"])
        a0, a1 = tj.lugar(ej, 72, 3), tj.lugar(ej, 112, -9)
        for j in range(3):   # la orden recorre el abanico hacia el brazo
            r = (b * 1.2 + j / 3) % 1
            c = (mez(a1[0], a0[0], r), mez(a1[1], a0[1], r))
            ta.chispa(l, *c, 1 + 3.4 * math.sin(r * math.pi) * act)
    elif 15 <= b < 18:   # costillas que se abren
        for sg, vv in ((1, 27), (-1, -29)):
            c = tj.lugar(ej, 74, vv * (1 + f))
            ta.flecha(l, *c, 0 if sg > 0 else 180, 12 + 14 * e["aire"], "1c7a68 6ef0d8 d6fff4")
    return l


# ---------- Dentro del pulmón: alvéolos y capilar ----------
_ALV = [(82, 150, 92), (262, 128, 96), (180, 262, 86)]
_CAP = [(-30, 318), (40, 292), (84, 330), (130, 380), (186, 392), (246, 366), (290, 300), (340, 262), (400, 282)]


@lru_cache(1)
def _pulmon():
    p = Placa(-20, -40, 380, 680, 2, 31)
    X, Y = p.X, p.Y
    b, c, z = p.celdas(np.ones(X.shape, bool), 11, 5)
    p.pon(np.ones(X.shape, bool), R("2a0c22 47163a 6b2550 8c3a66"), np.clip(.35 + .4 * (c - .5) + .28 * z - .5 * (b < .12), 0, 1), 0)
    for x, y, r in ((20, 470, 70), (150, 540, 84), (318, 500, 90), (350, 640, 60), (40, 640, 74)) + tuple(_ALV):   # racimos
        an = np.arctan2(Y - y, X - x)
        d = np.hypot(X - x, Y - y) + 2.4 * np.sin(an * 9 + x)
        m = d < r
        cel = np.abs((an / (2 * math.pi) * round(r / 5.4)) % 1 - .5) * 2
        p.pon(m, R("7a2a52 b04a74 dd7c98 f6adb8 ffd6d2"), np.clip(.45 + .5 * (r - d) / 11 - .3 * (cel < .16) - .006 * (Y - y), 0, 1), 1)
        nuc = m & (cel > .62) & (np.abs(r - d - 5) < 2.4)
        p.pon(nuc, R("6b2a6e 9a4a9c"), .5, 0)
        g = d < r - 10
        fondo = (x, y, r) in _ALV
        p.pon(g, R("0c1c3a 123158 1b4a78 2a6c9c") if fondo else R("3c1434 57204a 74305e"), np.clip(.75 - d / r + .12 * np.sin(an * 5 + d / 9), 0, 1), 1)
    for a, q in ((0, _ALV[2]),):   # los sacos se comunican
        pass
    p.pon(p.elipse_(172, 176, 26, 40), R("123158 1b4a78"), .4, 0)
    return p


@lru_cache(1)
def _vaso():
    p = Placa(-40, 220, 410, 480, 2, 32)
    m = p.tubo(_CAP, 27)
    p.pon(m, R("5a1030 8c1c40 c03a58 e86a78 ffa8a4"), np.clip(p.luz(m, 9) * 1.1, 0, 1), 1.2)
    n = p.tubo(_CAP, 21.5)
    p.pon(n, R("3a0818 560d22 74142c"), np.clip(.2 + .8 * p.ruido(5), 0, 1), .8)
    return p


@lru_cache(12)
def _globulo(n):
    """Glóbulo rojo con n oxígenos (0-4)."""
    p = Placa(-18, -18, 18, 18, 3, 33)
    m = p.elipse_(0, 0, 15, 12.5)
    ram = R("4a0a20 6e1230 8e2040 aa3854") if n < 2 else R("7a0c14 b81e1e e8392e ff7a5a ffb494") if n > 3 else R("620b1a 931828 c02c38 de5a54")
    d = np.hypot(p.X / 15, p.Y / 12.5)
    p.pon(m, ram, np.clip(.25 + .75 * np.exp(-((d - .72) / .24) ** 2) - .15 * (p.Y / 12), 0, 1), .9)
    for i in range(n):
        x, y = ((-6, -3), (5, -5), (-3, 5), (7, 4))[i]
        p.pon(p.elipse_(x, y, 2.6, 2.6), R("37b8c8 9ff6ee ffffff"), np.clip(.7 - (p.Y - y) / 5, 0, 1), .6)
    return p


def alveolo(t, cam):
    l = Lienzo((180, 320, 1))
    b = t / P
    r_ = .5 - .5 * math.cos((b - 18) * math.pi / 3.5)     # respiración
    X, Y = PX.copy(), PY.copy()
    for x, y, r in _ALV:   # cada saco se infla
        w = np.exp(-(((PX - x) ** 2 + (PY - y) ** 2) / (r * 1.25) ** 2) ** 2)
        X -= (PX - x) * w * .07 * r_
        Y -= (PY - y) * w * .07 * r_
    ta.muestra(l, _pulmon(), X, Y)
    ta.muestra(l, _vaso(), PX, PY + 2 * np.sin(PX / 40 + t * 3))
    cap = tj.curva(_CAP, False).tolist()
    for i in range(9):   # glóbulos que pasan: entran oscuros y salen brillantes
        u = (b * .085 + i / 9) % 1
        x, y = punto(cap, u)
        n = int(np.clip((u - .22) / .11, 0, 4)) if b >= 20 else 0
        n = 4 if b >= 24 and u > .15 else n
        ta.rigida(l, _globulo(n), x, y + 2.5 * math.sin(t * 4 + i * 2), 24 * math.sin(t * 1.6 + i * 1.9), 1.0)
    rg = np.random.default_rng(4)
    for i in range(46):   # oxígeno flotando en los sacos
        x, y, r = _ALV[i % 3]
        a, d = rg.uniform(0, 6.28), rg.uniform(.1, .8) * (r - 18)
        a += t * rg.uniform(-.7, .7)
        if b < 19 and i > 14 or b < 19.5 and i > 28:
            continue
        q = (x + d * math.cos(a), y + d * math.sin(a * 1.1))
        l.color(l.elipse(*q, 4.4), NEG); l.color(l.elipse(*q, 3.3), (70, 200, 214)); l.color(l.elipse(q[0] - 1, q[1] - 1, 1.3), (255, 255, 255))
    if b >= 20:   # cruce: del saco al glóbulo
        for i in range(10):
            f = (b * 1.0 + i * .5) % 5 / 1.6 if i < 5 else ((b + .25) + (i - 5) * .5 + 2.5) % 5 / 1.6
            if 0 <= f < 1:
                x0, y0 = ((84, 210), (150, 322), (214, 324), (280, 200), (118, 300))[i % 5]
                x1, y1 = ((74, 306), (138, 384), (212, 384), (300, 292), (108, 360))[i % 5]
                q = [(mez(x0, x1, max(f - .05 * j, 0)), mez(y0, y1, max(f - .05 * j, 0))) for j in range(6)]
                l.color(l.linea(q, [2.6 - .35 * j for j in range(6)]), TEAL)
                ta.chispa(l, *q[0], 9)
    ta.polvo(l, t, (200, 240, 255), 20, -12)
    return l


_m = ta.Montaje(P, [(0, 4, "fuera"), (4, 12, "dentro"), (12, 13, "dolor"), (13, 14.6, "fuera"), (14.6, 18, "dentro"), (18, 26, "alveolo"), (26, 32, "dentro"), (32, 35.5, "fuera"), (35.5, 37, "alivio"), (37, 40, "fuera")], _c,
                {"fuera": exterior, "dentro": interior, "alveolo": alveolo, "dolor": lambda t, c: ta.retrato(t, t / P, "dolor", SALA), "alivio": lambda t, c: ta.retrato(t, t / P, "alivio", SALA, True)},
                [(4, 12, "ANATOMÍA"), (14.6, 25.98, "FISIOLOGÍA"), (25.98, 35.5, "BIOMECÁNICA")], (13, 14.4), 25,
                [(128, ROJO, None), (490, ROJO, lambda t: (lambda e: (mez(e["nuca"][0], e["om"][0], .5) - 7, mez(e["nuca"][1], e["om"][1], .4)))(esqueleto(t / P))),
                 (490, ROJO, lambda t: (lambda o: (o[0] - 6, o[1] - 2))(_omoplato(esqueleto(t / P), None))), (500, TEAL, None), (490, VERDE_L, None), (500, VERDE_L, None)])
escena, cartel = _m.escena, _m.cartel
