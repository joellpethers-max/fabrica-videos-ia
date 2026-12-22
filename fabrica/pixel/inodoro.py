#!/usr/bin/env python3
"""Pixel art "por dentro": el inodoro de sifón. Imagen y sonido salen de la misma lista EVENTOS (120 BPM).

Uso: python inodoro.py CARPETA [--cuadro SEGUNDO]     (necesita numpy, scipy, Pillow y ffmpeg)
Se dibuja a 270x480 sin suavizado y se amplía x4 con vecino más cercano (1080x1920).
"""
import argparse
import math
import subprocess
import sys
from multiprocessing import Pool
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

W, H, FPS, DUR, ESC = 270, 480, 30, 32.0, 4
FUENTE = Path(__file__).resolve().parent.parent / "fuentes" / "Inter-Black.otf"

# (segundo, acción visible, efecto de sonido). Todo cae en un golpe: múltiplos de 0,5 s.
EVENTOS = [
    (0.0, "el papel cae en la taza", "papel"), (0.5, "se acumula", "papel"), (1.0, "se acumula más", "papel"),
    (1.5, "se corta la tira, cara de susto", "corte"), (2.0, "Pipo estira el brazo", "estirar"),
    (4.0, "empieza el corte transversal", "barrido"), (5.5, "corte completo", "clic"),
    (6.0, "baja la palanca", "palanca"), (6.5, "sube el brazo interior", "engranaje"),
    (7.0, "se tensa la cadena", "cadena"), (7.5, "se abre la válvula", "pop"),
    (8.0, "el agua baja del tanque", "chorro"), (8.5, "el flotador baja y abre la carga", "clic"),
    (9.0, "el agua llega al borde", "gota"), (9.5, "cae en la taza", "splash"),
    *[(10 + i / 2, "sube un escalón el agua", "gota") for i in range(23)],
    (22.0, "arranca el sifón (drop)", "drop"), (22.5, "el papel entra al conducto", "glug"),
    (23.0, "el papel sube el codo", "glug"), (23.5, "el papel cruza la cresta", "glug"),
    (24.0, "el papel cae al desagüe", "glug"), (24.5, "se cierra la válvula", "tope"),
    (25.0, "el tanque vuelve a cargar", "chorro"), (25.5, "la taza casi vacía", "glug"),
    (26.0, "entra aire y se corta el sifón", "glup"), (26.5, "burbuja", "burbuja"), (27.0, "burbuja", "burbuja"),
    (28.0, "Pipo respira aliviado", "suspiro"), (29.5, "el flotador cierra la carga", "clic"),
    (30.0, "le pica la nariz", "gota"), (30.5, "toma aire", "aire"), (31.0, "¡estornudo!", "achis"),
    (31.5, "el rollo se suelta otra vez", "papel"),
]
CARTELES = [(0.5, 2.0, ["DEMASIADO", "PAPEL"]), (6.0, 7.5, ["TIRA LA", "CADENA"]), (7.5, 9.5, ["SE ABRE", "LA VÁLVULA"]),
            (15.0, 18.0, ["EL AGUA", "SUBE"]), (22.0, 24.5, ["ARRANCA", "EL SIFÓN"]), (26.0, 28.0, ["ENTRA AIRE:", "SE CORTA"])]


# ---------- Tiempo ----------
def sua(t, a, d):
    x = min(max((t - a) / d, 0), 1)
    return x * x * (3 - 2 * x)


def mez(a, b, k):
    return a + (b - a) * k


def escalones(t, a, b, v0, v1):
    """De v0 a v1 con un salto suave en cada golpe entre a y b."""
    n = int(round((b - a) * 2))
    return v0 + (v1 - v0) * sum(sua(t, a + i / 2, .22) for i in range(n)) / n


REPOSO, TOPE, VACIO = 301, 267, 337


def estado(t):
    e = {"palanca": sua(t, 6, .1) * (1 - sua(t, 8, .4)), "cadena": sua(t, 6.5, .12) * .5 + sua(t, 7, .1) * .5}
    e["valvula"] = sua(t, 7.5, .12) * (1 - sua(t, 24.4, .1))
    e["cadena"] *= 1 - sua(t, 24.4, .1)
    if t < 22:
        n = escalones(t, 10, 14, REPOSO, 294) if t < 14 else escalones(t, 14, 21.5, 294, TOPE)
    elif t < 26:
        n = escalones(t, 22, 26, TOPE, VACIO)
    else:
        n = mez(VACIO, REPOSO, sua(t, 26.6, 2.6))
    e["taza"] = n
    e["tanque"] = escalones(t, 8, 21.5, 155, 230) if t < 22 else mez(mez(230, 236, sua(t, 22, 2)), 155, sua(t, 25, 4.5))
    e["sifon"] = 22 <= t < 26.1
    e["entra"] = 7.7 < t < 21.5  # agua del tanque hacia la taza
    e["carga"] = 8.5 <= t < 29.5
    e["corte"] = sua(t, 4, 1.5) if t < 20 else 1 - sua(t, 27.7, 1.0)
    return e


CAM = [(0, 165, 262, .86), (2, 165, 262, .88), (4, 105, 225, 1.3), (5.8, 84, 200, 1.8), (7.9, 84, 200, 1.85), (8.6, 95, 235, 1.7),
       (9.8, 150, 262, 1.32), (14, 150, 266, 1.36), (21.5, 160, 276, 1.6), (21.98, 160, 276, 1.6), (22.2, 146, 276, 1.42),
       (26, 140, 280, 1.46), (27.2, 120, 262, 1.2), (28.7, 165, 262, .86), (32, 165, 262, .86)]


def camara(t):
    for a, b in zip(CAM, CAM[1:]):
        if t <= b[0]:
            k = sua(t, a[0], b[0] - a[0])
            c = [mez(x, y, k) for x, y in zip(a[1:], b[1:])]
            break
    if 22 <= t < 26:  # sacudida en cada golpe del drop
        f = math.exp(-((t * 2) % 1) * 7) * (3 if t < 22.5 else 1.5)
        c[0] += f * math.sin(t * 90)
        c[1] += f * math.cos(t * 77)
    return c


# ---------- Dibujo ----------
BAYER = np.array([[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]]) / 16 + 1 / 32
TRAMA = np.tile(BAYER, (H // 4 + 1, W // 4 + 1))[:H, :W]
PY, PX = np.mgrid[0:H, 0:W].astype(np.float32)
C = lambda s: np.array([[int(h[i:i + 2], 16) for i in (0, 2, 4)] for h in s.split()], np.uint8)
LOZA, LOZA_C = C("8a9cc4 b4c4e4 dbe6f8 ffffff"), C("5d6c96 7d8fba a3b4da")
AGUA = C("0b57b8 1482dc 25aef2 6fe0ff")
NARANJA, ROSA = C("c2461f ee6c26 ff9a3c ffc566"), C("a8286e e0458f ff7fb4")
METAL, LATON = C("4a5170 8d97b8 dfe6f7"), C("8a5a1c d99a2e ffd96b")
GOMA, PAPEL = C("8c1f2f d63a3f ff7a62"), C("b9b4cc e6e2ee ffffff")
BORDE = np.array([22, 16, 42], np.uint8)


class Lienzo:
    def __init__(self, cam):
        self.cx, self.cy, self.s = cam
        self.a = np.zeros((H, W, 3), np.uint8)
        self.X = (PX - W / 2) / self.s + self.cx
        self.Y = (PY - H / 2) / self.s + self.cy

    def p(self, pts):
        return [((x - self.cx) * self.s + W / 2, (y - self.cy) * self.s + H / 2) for x, y in pts]

    def poli(self, pts):
        m = Image.new("1", (W, H))
        ImageDraw.Draw(m).polygon(self.p(pts), fill=1)
        return np.array(m)

    def linea(self, pts, r):
        """Trazo grueso; r = radio en unidades del mundo (o lista de radios)."""
        m = Image.new("1", (W, H))
        d = ImageDraw.Draw(m)
        q = self.p(pts)
        rs = r if isinstance(r, list) else [r] * len(q)
        for i, ((x, y), k) in enumerate(zip(q, rs)):
            k = max(k * self.s, .5)
            d.ellipse((x - k, y - k, x + k, y + k), fill=1)
            if i:
                d.line((q[i - 1], (x, y)), fill=1, width=max(1, int(round(2 * k))))
        return np.array(m)

    def elipse(self, x, y, rx, ry=None):
        ry = ry or rx
        return ((self.X - x) / rx) ** 2 + ((self.Y - y) / ry) ** 2 <= 1

    def caja(self, x0, y0, x1, y1):
        return (self.X >= x0) & (self.X < x1) & (self.Y >= y0) & (self.Y < y1)

    def pinta(self, m, rampa, v=.6, borde=True):
        """Rellena con tramado ordenado: v de 0 (oscuro) a 1 (claro), número o matriz."""
        if borde:
            g = m.copy()
            g[1:] |= m[:-1]; g[:-1] |= m[1:]; g[:, 1:] |= m[:, :-1]; g[:, :-1] |= m[:, 1:]
            self.a[g & ~m] = BORDE
        n = len(rampa)
        i = np.clip(np.floor(np.broadcast_to(v, (H, W)) * (n - 1) + TRAMA), 0, n - 1).astype(int)
        self.a[m] = rampa[i[m]]

    def color(self, m, c):
        self.a[m] = c


CURVA = lambda pts: [tuple(np.array(a) * (1 - k) ** 2 + 2 * k * (1 - k) * np.array(b) + np.array(c) * k * k)
                     for a, b, c in pts for k in np.linspace(0, 1, 9)]
R = 13
# Conducto: baja, sube hasta la cresta y cae al desagüe del piso.
CAÑO = CURVA([((176, 338), (158, 349), (143, 345)), ((143, 345), (124, 340), (118, 315)), ((118, 315), (113, 288), (96, 288)),
              ((96, 288), (77, 288), (76, 318)), ((76, 318), (76, 380), (76, 540))])
CRESTA = 22
TAZA = CURVA([((122, 255), (122, 296), (146, 322)), ((146, 322), (152, 340), (176, 351)), ((176, 351), (200, 346), (214, 318)),
              ((214, 318), (232, 290), (232, 255))])
CUERPO = [(100, 246), (244, 246), (246, 260), (240, 264)] + CURVA([((238, 266), (238, 300), (218, 330)), ((218, 330), (196, 356), (196, 402))]) + \
         [(200, 408), (54, 408), (56, 330), (52, 262), (52, 250)]
TANQUE = [(27, 128), (103, 128), (100, 252), (31, 252)]


def fondo(l, oscuro, t):
    X, Y = l.X, l.Y
    az = ((X // 26 + Y // 26) % 2 == 0)
    v = np.clip(.62 - np.abs(X - 160) / 420 - (Y - 80) / 1500, 0, 1)
    l.pinta(Y < 400, C("23798f 2f9fae 46c3c2 7be3d4"), v - .18 * az, False)
    junta = ((X % 26) < 1.3) | ((Y % 26) < 1.3)
    l.color(junta & (Y < 400), (37, 128, 146))
    piso = Y >= 400
    l.pinta(piso, C("5b2a6e 86409a b765b8 e39ad0"), .25 + .5 * (((X - (Y - 400) * .5) // 34 + (Y - 400) // 22) % 2), False)
    l.color((Y >= 392) & (Y < 400), (250, 214, 150)); l.color((Y >= 399) & (Y < 401), BORDE)
    # ventana con luna
    l.pinta(l.caja(24, 20, 88, 92), LATON, .75); l.pinta(l.caja(30, 26, 82, 86), C("151a4d 26307a 4a4fae"), (Y - 20) / 80)
    l.color(l.elipse(66, 42, 9) & ~l.elipse(62, 39, 8), (255, 244, 190))
    for x, y in ((40, 38), (47, 66), (74, 70), (36, 78)):
        if (int(t * 2) + x) % 3:
            l.color(l.caja(x, y, x + 1.6, y + 1.6), (255, 255, 255))
    l.color(l.caja(55, 26, 58, 86) | l.caja(30, 54, 82, 57), (217, 154, 46))
    # cuadro
    l.pinta(l.caja(232, 66, 290, 116), C("6d2f1e a9552c d98a45"), .7); l.color(l.caja(238, 72, 284, 110), (255, 233, 190))
    l.pinta(l.elipse(259, 91, 12, 7), ROSA, .8); l.pinta(l.poli([(249, 91), (241, 84), (241, 98)]), ROSA, .5)
    l.color(l.elipse(265, 89, 1.6), BORDE)
    if oscuro:  # el corte interno va sobre fondo oscuro
        g = l.a.astype(np.float32) @ np.array([.3, .5, .2], np.float32)
        l.a = np.clip(g[..., None] * np.array([.13, .12, .3]) + np.array([9, 7, 24]), 0, 255).astype(np.uint8)


def rollo(l, t):
    """Rollo de papel en la pared y tira que cae a la taza."""
    suelta = t < 1.5 or t >= 31.5
    if suelta:
        largo = 1 if t < 1.5 else (t - 31.5) / .5
        y1 = mez(186, REPOSO, largo)
        ys = np.linspace(186, y1, 24)
        pts = [(214 - 24 * sua(y, 200, 90) + 2.5 * math.sin(y / 13 - 4 * math.pi * t), y) for y in ys]
        l.pinta(l.linea(pts, 6.5), PAPEL, .75)
        for k in range(12):  # puntitos de corte
            y = 186 + ((k * 14 + t * 112) % 168)
            if y < y1 - 3:
                l.color(l.caja(208 - 24 * sua(y, 200, 90), y, 220 - 24 * sua(y, 200, 90), y + 1.2) & (PX % 3 < 1), (150, 144, 178))
    elif t < 2:
        l.pinta(l.linea([(214, 186), (214, 196 - 6 * sua(t, 1.5, .2))], 6.5), PAPEL, .75)
    l.pinta(l.linea([(196, 172), (232, 172)], 2.2), METAL, .7)
    l.pinta(l.elipse(214, 178, 15), PAPEL, .85 - (l.Y - 165) / 60); l.pinta(l.elipse(214, 178, 5), C("6d4a35 a9764f"), .5)
    a = -t * 4 * math.pi if suelta else 0
    l.color(l.linea([(214 + 8 * math.cos(a), 178 + 8 * math.sin(a)), (214 + 13 * math.cos(a), 178 + 13 * math.sin(a))], .8), (176, 170, 200))


def bola_papel(l, x, y, esc, t):
    for i, (dx, dy, r) in enumerate(((-15, 1, 9), (15, 1, 9), (0, 3, 11), (-8, -6, 8), (9, -7, 8), (0, -12, 7))):
        o = math.sin(t * 2 * math.pi + i) * 1
        l.pinta(l.elipse(x + dx * esc, y + dy * esc + o, r * esc, r * esc * .85), PAPEL, .95 - (l.Y - y + 12) / 45)
    l.color(l.linea([(x - 10 * esc, y - 3), (x + 9 * esc, y - 5)], .6), (170, 164, 196))


def agua(l, m, nivel, t, amp=1.2):
    """Agua con ondas, brillo en la superficie y tramado de profundidad."""
    sup = nivel + amp * np.sin(l.X / 7 + t * 2 * math.pi) + amp * .5 * np.sin(l.X / 3.3 - t * 4 * math.pi)
    g = m & (l.Y >= sup)
    l.pinta(g, AGUA, np.clip(.85 - (l.Y - nivel) / 110, .08, .8), False)
    l.color(g & (l.Y < sup + 2.2), (190, 246, 255))
    return g


def corriente(l, m, t, dirx, diry, v=130):
    """Agua en movimiento: rayas que avanzan."""
    l.pinta(m, AGUA, .55, False)
    f = l.X * dirx + l.Y * diry - t * v
    q = l.X * diry - l.Y * dirx
    l.color(m & ((f + 9 * (np.floor(q / 3) % 3)) % 27 < 9) & (np.floor(q / 1.6) % 2 == 0), (196, 246, 255))


def pipo(l, x, y, animo, t, mira=(0, 0), estira=0, pal=0):
    """Pipo: bicho naranja con turbante de toalla rosa. (x, y) = centro del cuerpo."""
    s = 1 + .035 * math.sin(t * 4 * math.pi) * (1 if animo != "susto" else 0)
    if animo == "aire":
        s = 1.12
    if animo == "panico":
        x += 1.3 * math.sin(t * 60)
    rx, ry = 29 * (2 - s), 31 * s
    for d in (-12, 12):
        l.pinta(l.elipse(x + d, y + 31, 9, 6), NARANJA, .3)
    v = np.clip(.85 - (l.X - x + 20) / 95 - (l.Y - y + 25) / 95, 0, 1)
    l.pinta(l.elipse(x, y, rx, ry), NARANJA, v)
    l.pinta(l.elipse(x - 2, y + 13, 17, 13), C("ffc566 ffe3a1"), .7, False)
    for d in (-21, 21):
        l.pinta(l.elipse(x + d * .95, y + 5, 5, 3.4), ROSA, .75, False)
    # turbante
    l.pinta(l.elipse(x + 1, y - 25 * s, 25, 11), ROSA, np.clip(.9 - (l.X - x + 20) / 60, 0, 1))
    l.pinta(l.elipse(x + 7, y - 38 * s, 12, 10), ROSA, np.clip(1 - (l.X - x) / 30, 0, 1))
    l.color(l.linea([(x - 20, y - 22 * s), (x, y - 30 * s), (x + 12, y - 34 * s)], .8), (255, 190, 216))
    # ojos
    for d in (-10, 10):
        ex, ey = x + d, y - 5
        if animo in ("feliz", "achis", "alivio"):
            u = 1 if animo != "achis" else -1
            l.color(l.linea([(ex - 5, ey + 2 * u), (ex, ey - 3 * u), (ex + 5, ey + 2 * u)], 1.2), BORDE)
        else:
            g = 9.5 if animo in ("susto", "panico") else 8
            l.pinta(l.elipse(ex, ey, g * .85, g), C("dfe6f7 ffffff"), .9)
            k = 2.6 if animo in ("susto", "panico") else 4
            l.color(l.elipse(ex + mira[0] * 3.5, ey + mira[1] * 4, k), BORDE)
            l.color(l.elipse(ex + mira[0] * 3.5 - 1.2, ey + mira[1] * 4 - 1.4, 1), (255, 255, 255))
    b = y + 11
    if animo in ("susto", "panico"):
        l.pinta(l.elipse(x, b + 2, 6, 6 + 1.5 * math.sin(t * 25)), C("5c1230 a8286e"), .3)
    elif animo == "aire":
        l.pinta(l.elipse(x, b, 3.5, 4), C("5c1230 a8286e"), .3)
    elif animo == "achis":
        l.pinta(l.elipse(x - 4, b + 1, 9, 8), C("5c1230 a8286e"), .3)
    elif animo == "feliz" or animo == "alivio":
        l.color(l.linea([(x - 7, b - 1), (x, b + 4), (x + 7, b - 1)], 1.2), BORDE)
    else:
        l.color(l.linea([(x - 5, b + 1), (x + 5, b + 1)], 1.1), BORDE)
    # brazos
    if estira:
        mano = (mez(x - 34, 123, estira), mez(y + 6, 151 + 9 * pal, estira))
        q = CURVA([((x - 24, y + 4), ((x + mano[0]) / 2, min(y, mano[1]) - 34 * estira), mano)])
        l.pinta(l.linea(q, 4), NARANJA, .65); l.pinta(l.elipse(*mano, 6.5), NARANJA, .85)
    elif animo in ("susto", "panico"):
        for d in (-1, 1):
            l.pinta(l.linea([(x + d * 26, y + 8), (x + d * 24, y + 1)], 4.5), NARANJA, .75)
    else:
        for d in (-1, 1):
            l.pinta(l.linea([(x + d * 27, y + 5), (x + d * 32, y + 15)], 4.5), NARANJA, .6)
    if animo in ("susto", "panico"):
        for i in range(3):
            k = (t * 2 + i / 3) % 1
            l.color(l.elipse(x + (-34, 33, 38)[i], y - 24 + 26 * k, 1.8, 2.8), (150, 232, 255))


def persona(l, t, e):
    if 9 <= t < 27:  # asomado detrás de la taza
        baja = 75 * (1 - sua(t, 9, .45) + sua(t, 26.3, .5)) + 18 * sua(t, 21.4, .1) * (1 - sua(t, 22, .15))
        if t < 14:
            a, m = "susto" if t >= 10 else "normal", (-.3, .9)
        elif t < 22:
            a, m = "panico", (-.2, 1)
        elif t < 25:
            a, m = "susto", (-.8, .8)
        else:
            a, m = "feliz", (0, 0)
        salto = -7 * abs(math.sin(t * 2 * math.pi)) if a == "feliz" else 0
        return pipo(l, 188, 219 - (10 * sua(t, 14, 7)) + baja + salto, a, t, m)
    x, y = 277, 366
    if t < 1.5:
        return pipo(l, x, y, "susto", t, (-1, -.4 if t < 1 else .4))
    if t < 9:
        est = sua(t, 2, .35) * (1 - sua(t, 8, .4))
        return pipo(l, x, y - 3 * math.exp(-6 * abs(t - 6)), "normal" if t > 2 else "susto", t, (-1, -.7), est, e["palanca"])
    if t < 30:
        return pipo(l, x, y - 8 * abs(math.sin((t - 28) * math.pi)) * (28.5 < t < 29.5), "alivio", t)
    if t < 30.5:
        return pipo(l, x, y, "normal", t, (0, .8))
    if t < 31:
        return pipo(l, x, y - 3, "aire", t, (0, -1))
    if t < 31.5:
        k = (t - 31) / .5
        pipo(l, x - 9 * math.exp(-6 * k), y + 4 * math.exp(-6 * k), "achis", t)
        for i in range(14):
            an = math.pi + (i - 7) * .1 + .75
            r = 34 + (50 + 9 * (i * 7 % 11)) * sua(k, 0, .8)
            l.color(l.elipse(x - 5 + r * math.cos(an), y + 10 + r * math.sin(an), 2.2 * (1.1 - k)), (225, 248, 255))
        return
    pipo(l, x, y, "susto", t, (-1, -.4))


def palanca(l, e):
    a = e["palanca"]
    l.pinta(l.linea([(100, 150), (123, 151 + 9 * a)], 3), LATON, .7); l.pinta(l.elipse(99, 150, 5), LATON, .55)


def tapa(l, claro):
    l.pinta(l.poli([(109, 246), (116, 166), (121, 163), (125, 168), (118, 246)]), claro, .5)


def fuera(t, e, cam):
    """Vista normal del baño."""
    l = Lienzo(cam)
    fondo(l, False, t)
    rollo(l, t)
    atras = 9 <= t < 27
    if atras:
        persona(l, t, e)
    l.color(l.elipse(135, 408, 95, 9) & (l.Y > 400), (70, 32, 92))
    tapa(l, LOZA)
    if t < 6 or t > 27:  # papel que asoma
        k = .5 + .5 * sum(sua(t, i / 2, .2) for i in range(3)) / 3 if t < 6 else 0
        if k and not (t < .02):
            bola_papel(l, 184, 246 - 9 * k, k * 1.15, t)
    v = np.clip(.95 - (l.X - 60) / 330 - (l.Y - 240) / 330, 0, 1)
    l.pinta(l.poli(CUERPO), LOZA, v)
    l.pinta(l.poli([(98, 243), (246, 243), (249, 249), (246, 255), (98, 255)]), LOZA, .95)
    l.pinta(l.poli(TANQUE), LOZA, np.clip(1 - (l.X - 30) / 130, 0, 1))
    l.pinta(l.poli([(22, 118), (108, 118), (108, 129), (22, 129)]), LOZA, .9)
    l.color(l.caja(36, 136, 40, 180), (255, 255, 255))
    palanca(l, e)
    if not atras:
        persona(l, t, e)
    return l


def dentro(t, e, cam):
    """Corte transversal."""
    l = Lienzo(cam)
    fondo(l, True, t)
    atras = 9 <= t < 27
    if atras:
        persona(l, t, e)
    tapa(l, LOZA_C)
    v = np.clip(.8 - (l.Y - 250) / 260, 0, 1)
    cuerpo = l.poli(CUERPO)
    l.pinta(cuerpo, LOZA_C, v)
    l.color(cuerpo & (np.floor((l.X + l.Y) / 2.2) % 6 == 0), (104, 119, 164))  # rayado de corte
    l.pinta(l.poli(TANQUE), LOZA_C, .8); l.pinta(l.poli([(22, 118), (108, 118), (108, 129), (22, 129)]), LOZA_C, .95)
    l.pinta(l.linea([(76, 404), (76, 540)], R + 5) & (l.Y > 408), LOZA_C, .3)
    HUECO, taza = np.array([16, 14, 42], np.uint8), l.poli(TAZA + [(232, 240), (122, 240)])
    tubo = l.linea(CAÑO, R)
    antes = l.linea(CAÑO[:CRESTA + 1], R)
    tanque = l.caja(36, 134, 96, 247)
    paso = l.poli([(56, 246), (78, 246), (78, 256), (113, 256), (122, 262), (122, 270), (104, 268), (56, 268)])
    borde = l.caja(232, 256, 236, 268)
    for m in (taza, tubo, tanque, paso, borde):
        g = m.copy(); g[1:] |= m[:-1]; g[:-1] |= m[1:]; g[:, 1:] |= m[:, :-1]; g[:, :-1] |= m[:, 1:]
        l.color(g, BORDE)
    for m in (taza, tubo, tanque, paso):
        l.color(m, HUECO)
    # ---- tanque
    agua(l, tanque, e["tanque"], t, 1.2 if not (21.5 <= t < 22) else 0)
    l.pinta(l.linea([(44, 246), (44, 160)], 2.6), METAL, .6)  # válvula de carga
    fy = e["tanque"] - 1
    l.pinta(l.caja(37, fy - 7, 52, fy + 7), GOMA, .75); l.color(l.caja(38, fy - 5, 51, fy - 3), (255, 190, 160))
    l.pinta(l.linea([(44, 150), (44, 156)], 5), LATON, .7)
    if e["carga"]:
        corriente(l, l.caja(53, 160, 56, max(162, e["tanque"])), t, 0, 1, 160)
        l.pinta(l.linea([(46, 158), (54, 160)], 1.6), METAL, .5)
    l.pinta(l.linea([(86, 246), (86, 146)], 3), C("2a6b58 48b083 a2f0bf"), .6)  # tubo de rebose
    val = e["valvula"]
    an = -1.1 * val
    punta = (60 + 20 * math.cos(an), 244 + 20 * math.sin(an))
    if val > .1:
        corriente(l, l.caja(58, 240, 76, 250), t, 0, 1)
    l.pinta(l.linea([(60, 244), punta], 3.2), GOMA, .8); l.pinta(l.elipse(60, 244, 3), LATON, .6)
    # brazo interior y cadena
    sube = 13 * e["cadena"] * (1 - sua(t, 8, .4))
    ex, ey = 66, 152 - sube
    l.pinta(l.linea([(98, 150), (ex, ey)], 2.2), LATON, .75)
    cx, cy = mez(60, punta[0], .75), mez(244, punta[1], .75) - 3
    flojo = 7 * (1 - sua(t, 6.5, .6)) if t < 12 else 0
    if t > 8:
        flojo = 6 * sua(t, 8, .4)
    for i in range(23):
        k = i / 22
        x, y = mez(ex, cx, k) + flojo * math.sin(k * math.pi) * math.sin(k * 9), mez(ey + 3, cy, k)
        l.pinta(l.elipse(x, y, 1.7 if i % 2 else 1.1, 1.8), METAL, .9 if i % 2 else .5, False)
    # ---- agua que baja a la taza
    if e["entra"]:
        av = sua(t, 8, 1.0) * 70 + 56
        corriente(l, paso & (l.X < av), t, 1, .15)
        if t >= 9:
            fin = mez(262, e["taza"], sua(t, 9, .5))
            f = 1 + .25 * math.exp(-((t * 2) % 1) * 4)
            for x0, x1, xd in ((123, 131, 14), (223, 231, -14)):
                desv = xd * np.clip((l.Y - 262) / 45, 0, 1) ** 1.4
                corriente(l, (l.X > x0 + desv - (f - 1) * 4) & (l.X < x1 + desv + (f - 1) * 4) & (l.Y > 262) & (l.Y < fin) & taza, t, 0, 1, 170)
    # ---- taza y conducto
    n, quieto = e["taza"], 21.5 <= t < 22
    onda = 0 if quieto else 1.3 + (1.5 if e["entra"] else 0)
    desp = tubo & ~antes
    if e["sifon"]:
        corriente(l, tubo & ~(taza & (l.Y < n)), t, -.75, .65, 260)
        agua(l, taza, n, t, 3)
        if t < 25.6:  # remolino
            for i in range(7):
                k = (t * 1.6 + i / 7) % 1
                a = k * 9 + i
                y = mez(n + 5, 340, k)
                l.color(l.elipse(177 + (32 * (1 - k) + 4) * math.cos(a), y, 2.6, 1.4) & taza, (214, 250, 255))
    else:
        agua(l, taza | antes, n, t, onda)
        if n < REPOSO - .5 and t < 22:  # hilo que rebasa la cresta
            g = (REPOSO - n) / (REPOSO - TOPE)
            q = [(x, y + (R - 2 - 8 * g) * max(0, (320 - y) / 32)) for x, y in CAÑO[CRESTA + 3:]]
            hilo = l.linea([(x + 7 * (1 - g), y) for x, y in q], 1.5 + 6.5 * g) & tubo
            corriente(l, hilo, t if not quieto else 21.5, 0, 1, 190)
        if 26.1 <= t < 27:
            corriente(l, l.linea([(76, 330 + 130 * (t - 26.1)), (76, 470)], 7) & tubo, t, 0, 1, 260)
    if 25.9 <= t < 27.6:  # aire
        for i in range(8):
            k = (t - 25.9 - i * .11) * 1.25
            if 0 < k < 1:
                x, y = punto(CAÑO, .06 + .62 * k)
                l.pinta(l.elipse(x + 4 * math.sin(i * 2.4), y + 3 * math.cos(i * 5), 3.6 - i % 3), C("bff4ff ffffff"), .8)
    # papel
    if t < 22.4:
        bola_papel(l, 177, n - 3, 1.15, t if not quieto else 21.5)
    elif t < 24.6:
        k = sum(sua(t, a, .42) * w for a, w in ((22.4, .16), (23, .2), (23.5, .2), (24, .5)))
        x, y = punto([(177, 290), (177, 325), *CAÑO], k)
        bola_papel(l, x, y, mez(1.05, .62, sua(k, .05, .15)), t)
    if 9.5 <= t < 21.5:  # salpicaduras en cada golpe
        k = (t * 2) % 1
        for i in range(8):
            d = (i - 3.5) * (1 + .5 * (int(t * 2) * (i + 3) % 5))
            l.color(l.elipse((144, 210)[i % 2] + d * k * 3.2, n - 34 * k * (1 - k) * (1 + i % 3 * .4), 1.7), (190, 246, 255))
    # aro y asiento en corte
    for x in (113, 233):
        l.pinta(l.poli([(x, 242), (x + 13, 242), (x + 14, 249), (x + 11, 254), (x, 254)]), LOZA, .8)
    palanca(l, e)
    # brillo del corte en cada golpe del drop
    if 22 <= t < 22.15:
        l.a = (l.a * .45 + 140).astype(np.uint8)
    if not atras:
        persona(l, t, e)
    return l


def punto(p, u):
    d = [math.dist(a, b) for a, b in zip(p, p[1:])]
    s = min(max(u, 0), .9999) * sum(d)
    for a, b, q in zip(p, p[1:], d):
        if q and s <= q:
            return mez(a[0], b[0], s / q), mez(a[1], b[1], s / q)
        s -= q
    return p[-1]


_f = {}


def cartel(a, t):
    for ini, fin, lin in CARTELES:
        if ini <= t < fin:
            esc = [.6, 1.15, 1.06][int((t - ini) * FPS)] if (t - ini) * FPS < 3 else 1
            tam = int(31 * esc)
            f = _f.setdefault(tam, ImageFont.truetype(str(FUENTE), tam))
            m = Image.new("1", (W, H))
            d = ImageDraw.Draw(m)
            for i, x in enumerate(lin):
                d.text((W / 2, 50 + i * 35), x, font=f, fill=1, anchor="mm")
            m = np.array(m)
            g = np.zeros_like(m)
            for dy in range(-3, 6):
                for dx in range(-3, 4):
                    g |= np.roll(m, (dy, dx), (0, 1))
            a[g] = BORDE
            a[m] = (255, 229, 60)
            a[m & (PY > 50 + 18)] = (255, 255, 255)


def cuadro(t):
    e, cam = estado(t), camara(t)
    k = e["corte"]
    if k <= 0:
        a = fuera(t, e, cam).a
    elif k >= 1:
        a = dentro(t, e, cam).a
    else:
        l, d = fuera(t, e, cam), dentro(t, e, cam)
        lim = mez(-30, H + 30, k) + np.floor(PX / 6) % 2 * 4
        m = PY < lim
        a = np.where(m[..., None], d.a, l.a)
        a[np.abs(PY - lim) < 2] = (255, 240, 150)
    cartel(a, t)
    return a


def bytes_cuadro(i):
    return cuadro(i / FPS).tobytes()


# ---------- Sonido ----------
SR = 48000


def sonido():
    from scipy.signal import butter, sosfilt
    rng = np.random.default_rng(7)
    N = int(DUR * SR)
    mus, fx = np.zeros(N + SR), np.zeros(N + SR)

    def T(d): return np.arange(int(d * SR)) / SR
    def filt(x, a, b=None, tipo="band"):
        return sosfilt(butter(2, [a, b] if tipo == "band" else a, tipo, fs=SR, output="sos"), x)
    def ruido(d, a, b): return filt(rng.standard_normal(int(d * SR)), a, b)
    def barr(f0, f1, d, k=8):  # tono que se desliza
        t = T(d)
        return np.sin(2 * np.pi * np.cumsum(f1 + (f0 - f1) * np.exp(-k * t / d)) / SR)
    def env(x, dec, at=.002):
        t = np.arange(len(x)) / SR
        return x * np.minimum(1, t / at) * np.exp(-t / dec)
    def pon(b, t, x, g=1.0):
        i = int(round(t * SR)); b[i:i + len(x)] += x[:len(b) - i] * g

    gota = lambda f=900: env(barr(f, f * 1.9, .16, -2.2), .045)
    clic = lambda: env(ruido(.05, 2500, 9000), .006) + env(np.sin(2 * np.pi * 2100 * T(.05)), .008) * .5
    metal = lambda f=620: sum(env(np.sin(2 * np.pi * f * k * T(.35)), .11 / k ** .5) / k for k in (1, 2.76, 5.4))
    bombo = lambda: env(barr(150, 46, .32, 14), .13)
    caja = lambda: env(ruido(.22, 900, 7000), .06) * 1.6
    papel = lambda: env(ruido(.3, 1800, 8000), .09, .01) * (1 + .7 * np.sign(np.sin(2 * np.pi * 34 * T(.3))))
    chorro = lambda d=.45: env(ruido(d, 350, 3200), d / 2.5, .02)
    glug = lambda f=170: env(barr(f, f * 2.3, .2, -2.5), .08, .004) * 1.5 + env(ruido(.2, 300, 1200), .05) * .5
    S = {
        "papel": lambda: papel() * .8, "corte": lambda: env(ruido(.18, 1500, 9000), .03) * 2,
        "estirar": lambda: env(barr(220, 640, .4, -2), .2, .02) * .5, "barrido": lambda: env(ruido(1.4, 600, 5000), .6, .3) * .5,
        "clic": lambda: clic() * 1.4, "palanca": lambda: metal(420) * .8 + np.pad(clic(), (0, int(.35 * SR) - int(.05 * SR))),
        "engranaje": lambda: np.concatenate([clic()] * 3) * .9, "cadena": lambda: np.concatenate([metal(1500 + 260 * i)[:2200] for i in range(5)]) * .5,
        "pop": lambda: env(barr(130, 620, .16, -3), .06) * 1.6, "chorro": lambda: chorro(.7) * 1.3, "gota": lambda: gota() * .8,
        "splash": lambda: env(ruido(.5, 700, 6000), .13) * 1.7, "drop": lambda: env(ruido(1.2, 200, 7000), .35) * 1.5,
        "glug": lambda: glug(150) * 1.1, "tope": lambda: env(barr(210, 70, .25), .07) * 1.6,
        "glup": lambda: env(barr(95, 420, .34, -2.4), .15, .004) * 2.2, "burbuja": lambda: gota(420),
        "suspiro": lambda: env(ruido(.9, 500, 2600), .3, .16) * .55, "aire": lambda: ruido(.45, 700, 3500) * np.linspace(0, .5, int(.45 * SR)) ** 1.5,
        "achis": lambda: env(ruido(.45, 1200, 9000), .1) * 2.2 + env(barr(700, 240, .45), .09) * .8,
    }
    escala = [0, 3, 5, 7, 10, 12, 15, 17]
    for i, (t, _, s) in enumerate(EVENTOS):
        x = S[s]()
        if 10 <= t < 21.5:  # la taza que se llena suena cada vez más aguda
            k = int((t - 10) * 2)
            x = gota(430 * 2 ** (escala[(k * 3) % 5] / 12 + k / 23)) * (.75 + k / 50)
        if s == "gota" and t == 21.0:
            x = gota(1500)
        pon(fx, t, x)
    # Capas: una más cada dos compases (4 s). Silencio 21,5-22. Drop 22-28. Al final, solo la primera.
    LA = 55.0
    for g in range(64):
        t = g / 2
        if 21.5 <= t < 22:
            continue
        drop = 22 <= t < 28
        if t >= 28 or t < 28:  # 1: gota en cada golpe (la única del principio y del final)
            pon(mus, t, gota(660 if g % 4 else 990), .34)
        if 4 <= t < 28:  # 2: clics de la palanca a contratiempo
            pon(mus, t + .25, clic(), .55)
            if t >= 18:
                pon(mus, t + .125, clic(), .3); pon(mus, t + .375, clic(), .3)
        if 8 <= t < 28 and g % 2:  # 3: chorro como caja
            pon(mus, t, caja() if t >= 16 else chorro(.3), .55 if not drop else .85)
        if 12 <= t < 28:  # 4: latido como bombo
            pon(mus, t, bombo(), 1.0 if not drop else 1.35)
            if not drop:
                pon(mus, t + .25, bombo(), .4)
        if 16 <= t < 28:  # 5: bajo de caño
            nota = [0, 0, 3, 5, 0, 0, 7, 5][g % 8]
            f = LA * 2 ** (nota / 12)
            for q in ((0, .25) if not drop else (0, .125, .25, .375)):
                d = .22 if not drop else .13
                x = np.tanh(2.2 * np.sin(2 * np.pi * f * T(d) + 1.6 * np.sin(2 * np.pi * f * 2 * T(d)) * np.exp(-T(d) / .06)))
                pon(mus, t + q, env(x, .12), .42 if q == 0 else .3)
        if drop:  # 6: resorte melódico
            for q, n in ((0, 0), (.25, 7), (.375, 12)):
                f = 440 * 2 ** (([0, 3, 5, 7][g // 2 % 4] + n) / 12)
                pon(mus, t + q, env(np.sin(2 * np.pi * f * T(.25) + 3 * np.exp(-T(.25) / .04) * np.sin(2 * np.pi * 2 * f * T(.25))), .07), .2)
    sub = T(3.5)  # subida antes del silencio
    pon(mus, 18, filt(rng.standard_normal(len(sub)), 900, 6000) * (sub / 3.5) ** 2 * .35)
    agua_ = ruido(DUR, 300, 2400)  # agua corriendo de fondo, solo cuando se ve
    tt = np.arange(N) / SR
    vol = np.interp(tt, [0, 7.7, 8.2, 14, 21.45, 21.5, 22, 22.02, 25.6, 26.1, 29.4, 29.5, 32], [0, 0, .12, .16, .26, 0, 0, .5, .4, .1, .06, 0, 0])
    y = mus[:N] * .62 + fx[:N] * .6 + agua_ * vol
    y[:SR] += (mus[N:] * .62 + fx[N:] * .6)  # la cola del final suena sobre el principio: loop sin corte
    a, b = int(21.5 * SR), int(22 * SR)
    y[a:b] *= np.concatenate([np.linspace(1, 0, 900), np.zeros(b - a - 900)])
    y = np.tanh(y * 1.15)
    y = y / np.abs(y).max() * .64
    v = (np.stack([y, y], 1) * 32767).astype("<i2")
    return v


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("carpeta")
    ap.add_argument("--cuadro", type=float, nargs="*")
    a = ap.parse_args()
    dst = Path(a.carpeta)
    dst.mkdir(parents=True, exist_ok=True)
    assert all((t * 2).is_integer() and 0 <= t < DUR for t, *_ in EVENTOS), "evento fuera del golpe"
    assert len(CARTELES) <= 6 and all(len(" ".join(c[2]).split()) <= 4 for c in CARTELES), "carteles"
    if a.cuadro:
        for t in a.cuadro:
            Image.fromarray(cuadro(t)).save(dst / f"c{t:05.2f}.png")
        return
    import wave
    with wave.open(str(dst / "audio.wav"), "wb") as w:
        w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes(sonido().tobytes())
    ff = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                           "-i", str(dst / "audio.wav"), "-vf", f"scale={W * ESC}:{H * ESC}:flags=neighbor,format=yuv420p", "-c:v", "libx264",
                           "-preset", "medium", "-crf", "15", "-c:a", "aac", "-b:a", "192k", "-t", str(DUR), "-movflags", "+faststart",
                           str(dst / "inodoro-borrador.mp4")], stdin=subprocess.PIPE)
    with Pool() as p:
        for b in p.imap(bytes_cuadro, range(int(DUR * FPS)), chunksize=8):
            ff.stdin.write(b)
    ff.stdin.close()
    sys.exit(ff.wait())


if __name__ == "__main__":
    main()
