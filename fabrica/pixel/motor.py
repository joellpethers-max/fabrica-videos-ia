"""Motor de los videos "por dentro" en pixel art: dibujo, personaje, carteles, sonido y controles.

Un tema es un módulo de temas/ con: TITULO, DESCRIPCION, HASHTAGS, FUENTES, DUR, EVENTOS, CARTELES, CAMARA, CORTES, DROP
y la función escena(t, cam, interior) -> Lienzo. Imagen y sonido salen de la misma lista EVENTOS.
Cada tema elige su ritmo: BPM (120 si no se dice), DUR, DROP y, si quiere, su propia MUSICA(k) en lugar del arreglo de base.
LIENZO = (360, 640, 3) en el tema sube la resolución (por defecto 270x480 x4).
Uso: python motor.py temas/001_inodoro.py CARPETA [--cuadros 0 1.5 ...]   (numpy, scipy, Pillow y ffmpeg)
"""
import argparse
import importlib.util
import json
import math
import re
import subprocess
import sys
from multiprocessing import get_context
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

__all__ = ["W", "H", "PX", "PY", "sua", "mez", "escalones", "Lienzo", "C", "CURVA", "punto", "agua", "corriente", "pipo", "cuarto", "texto",
           "oscurecer", "rayado", "LOZA", "LOZA_C", "AGUA", "NARANJA", "ROSA", "METAL", "LATON", "GOMA", "PAPEL", "VERDE",
           "FUEGO", "VIOLETA", "BORDE", "HUECO"]
W, H, FPS, ESC, SR = 270, 480, 30, 4, 48000
FUENTE = Path(__file__).resolve().parent.parent / "fuentes" / "Inter-Black.otf"


# ---------- Tiempo ----------
def sua(t, a, d):
    x = min(max((t - a) / d, 0), 1)
    return x * x * (3 - 2 * x)


def mez(a, b, k):
    return a + (b - a) * k


def escalones(t, a, b, v0, v1, p=.5):
    """De v0 a v1 con un salto suave en cada golpe entre a y b."""
    n = int(round((b - a) / p))
    return v0 + (v1 - v0) * sum(sua(t, a + i * p, .22) for i in range(n)) / n


def golpe_s(m):
    """Segundos que dura un golpe del tema."""
    return 60 / getattr(m, "BPM", 120)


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
VERDE, FUEGO, VIOLETA = C("2a6b58 48b083 a2f0bf"), C("b3261a f2641f ffb52e fff3a8"), C("3b2a8c 6c4fd6 a98bff e2d6ff")
HUECO = np.array([16, 14, 42], np.uint8)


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
        i = np.clip(np.floor(np.broadcast_to(v, (H, W))[m] * (n - 1) + TRAMA[m]), 0, n - 1).astype(int)
        self.a[m] = rampa[i]

    def color(self, m, c):
        self.a[m] = c


CURVA = lambda pts: [tuple(np.array(a) * (1 - k) ** 2 + 2 * k * (1 - k) * np.array(b) + np.array(c) * k * k)
                     for a, b, c in pts for k in np.linspace(0, 1, 9)]


def punto(p, u):
    d = [math.dist(a, b) for a, b in zip(p, p[1:])]
    s = min(max(u, 0), .9999) * sum(d)
    for a, b, q in zip(p, p[1:], d):
        if q and s <= q:
            return mez(a[0], b[0], s / q), mez(a[1], b[1], s / q)
        s -= q
    return p[-1]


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


def pipo(l, x, y, animo, t, mira=(0, 0), mano=None):
    """Pipo: bicho naranja con turbante de toalla rosa. (x, y) = centro del cuerpo (mide ~58x80).
    mano = punto del mundo que toca con un brazo largo y elástico."""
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
    if mano:
        lado = -24 if mano[0] < x else 24
        q = CURVA([((x + lado, y + 4), ((x + mano[0]) / 2, min(y, mano[1]) - min(34, math.dist((x, y), mano) / 4)), mano)])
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


def cuarto(l, pared=C("23798f 2f9fae 46c3c2 7be3d4"), piso=C("5b2a6e 86409a b765b8 e39ad0"), junta=(37, 128, 146), y_piso=400, baldosa=26):
    """Habitación con pared de baldosas y piso a cuadros en perspectiva."""
    X, Y = l.X, l.Y
    az = ((X // baldosa + Y // baldosa) % 2 == 0)
    v = np.clip(.62 - np.abs(X - 160) / 420 - (Y - 80) / 1500, 0, 1)
    l.pinta(Y < y_piso, pared, v - .18 * az, False)
    l.color((((X % baldosa) < 1.3) | ((Y % baldosa) < 1.3)) & (Y < y_piso), junta)
    l.pinta(Y >= y_piso, piso, .25 + .5 * (((X - (Y - y_piso) * .5) // 34 + (Y - y_piso) // 22) % 2), False)
    l.color((Y >= y_piso - 8) & (Y < y_piso), (250, 214, 150))
    l.color((Y >= y_piso - 1) & (Y < y_piso + 1), BORDE)


def texto(l, x, y, s, tam=12, c=(255, 255, 255)):
    """Palabra corta dentro de la escena (bloques, pantallas), centrada en (x, y). No reemplaza a los carteles."""
    n = max(6, int(round(tam * l.s)))
    m = Image.new("1", (W, H))
    ImageDraw.Draw(m).text(l.p([(x, y)])[0], s, font=_f.setdefault(n, ImageFont.truetype(str(FUENTE), n)), fill=1, anchor="mm")
    l.color(np.array(m), c)


def oscurecer(l):
    """Convierte lo ya dibujado en el fondo oscuro de los cortes internos."""
    g = l.a.astype(np.float32) @ np.array([.3, .5, .2], np.float32)
    l.a = np.clip(g[..., None] * np.array([.13, .12, .3]) + np.array([9, 7, 24]), 0, 255).astype(np.uint8)


def rayado(l, m, c=(104, 119, 164)):
    """Rayado diagonal: material cortado."""
    l.color(m & (np.floor((l.X + l.Y) / 2.2) % 6 == 0), c)


# ---------- Montaje del cuadro ----------
_f = {}


def _cartel(a, t, carteles):
    for ini, fin, lin in carteles:
        if ini <= t < fin:
            esc = [.6, 1.15, 1.06][int((t - ini) * FPS)] if (t - ini) * FPS < 3 else 1
            ancho = max(_f.setdefault(31, ImageFont.truetype(str(FUENTE), 31)).getlength(x) for x in lin)
            tam = int(31 * esc * min(1, 216 / ancho))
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
            a[m & (PY > 68)] = (255, 255, 255)


def _camara(m, t):
    c = list(m.CAMARA[-1][1:])
    for a, b in zip(m.CAMARA, m.CAMARA[1:]):
        if t <= b[0]:
            k = sua(t, a[0], max(b[0] - a[0], 1e-6))
            c = [mez(x, y, k) for x, y in zip(a[1:], b[1:])]
            break
    if m.DROP[0] <= t < m.DROP[1] - 2:  # sacudida en cada golpe del drop
        p = golpe_s(m)
        f = math.exp(-(((t - m.DROP[0]) / p) % 1) * 7) * (3 if t < m.DROP[0] + p else 1.5) * getattr(m, "SACUDIDA", 1)
        c[0] += f * math.sin(t * 90)
        c[1] += f * math.cos(t * 77)
    return c


def cuadro(m, t):
    cam = _camara(m, t)
    a0, a1, c0, c1 = m.CORTES  # el corte interno se abre entre a0-a1 y se cierra entre c0-c1
    k = sua(t, a0, a1 - a0) if t < (a1 + c0) / 2 else 1 - sua(t, c0, c1 - c0)
    if k <= 0:
        a = m.escena(t, cam, False).a
    elif k >= 1:
        a = m.escena(t, cam, True).a
    else:
        lim = mez(-30, H + 30, k) + np.floor(PX / 6) % 2 * 4
        a = np.where((PY < lim)[..., None], m.escena(t, cam, True).a, m.escena(t, cam, False).a)
        a[np.abs(PY - lim) < 2] = (255, 240, 150)
    if m.DROP[0] <= t < m.DROP[0] + .15 and getattr(m, "DESTELLO", True):
        a = (a * .45 + 140).astype(np.uint8)
    getattr(m, "cartel", _cartel)(a, t, m.CARTELES)
    return a


# ---------- Sonido ----------
def _sonidos():
    from scipy.signal import butter, sosfilt
    rng = np.random.default_rng(7)

    def T(d): return np.arange(int(d * SR)) / SR
    def ruido(d, a, b): return sosfilt(butter(2, [a, b], "band", fs=SR, output="sos"), rng.standard_normal(int(d * SR)))
    def barr(f0, f1, d, k=8): return np.sin(2 * np.pi * np.cumsum(f1 + (f0 - f1) * np.exp(-k * T(d) / d)) / SR)
    def env(x, dec, at=.002):
        t = np.arange(len(x)) / SR
        return x * np.minimum(1, t / at) * np.exp(-t / dec)
    def suma(*xs):
        y = np.zeros(max(map(len, xs)))
        for x in xs:
            y[:len(x)] += x
        return y
    gota = lambda f=900: env(barr(f, f * 1.9, .16, -2.2), .045)
    clic = lambda: env(ruido(.05, 2500, 9000), .006) + env(np.sin(2 * np.pi * 2100 * T(.05)), .008) * .5
    metal = lambda f=620: sum(env(np.sin(2 * np.pi * f * k * T(.35)), .11 / k ** .5) / k for k in (1, 2.76, 5.4))
    glug = lambda f=170: env(barr(f, f * 2.3, .2, -2.5), .08, .004) * 1.5 + env(ruido(.2, 300, 1200), .05) * .5
    chorro = lambda d=.45: env(ruido(d, 350, 3200), d / 2.5, .02)
    fm = lambda f, d=.25, i=3.0: env(np.sin(2 * np.pi * f * T(d) + i * np.exp(-T(d) / .04) * np.sin(4 * np.pi * f * T(d))), .07)
    S = {
        "papel": lambda: env(ruido(.3, 1800, 8000), .09, .01) * (1 + .7 * np.sign(np.sin(2 * np.pi * 34 * T(.3)))) * .8,
        "corte": lambda: env(ruido(.18, 1500, 9000), .03) * 2, "estirar": lambda: env(barr(220, 640, .4, -2), .2, .02) * .5,
        "barrido": lambda: env(ruido(1.4, 600, 5000), .6, .3) * .5, "clic": lambda: clic() * 1.4,
        "palanca": lambda: suma(metal(420) * .8, clic()), "engranaje": lambda: np.concatenate([clic()] * 3) * .9,
        "cadena": lambda: np.concatenate([metal(1500 + 260 * i)[:2200] for i in range(5)]) * .5,
        "pop": lambda: env(barr(130, 620, .16, -3), .06) * 1.6, "chorro": lambda: chorro(.7) * 1.3, "gota": lambda: gota() * .8,
        "splash": lambda: env(ruido(.5, 700, 6000), .13) * 1.7, "drop": lambda: env(ruido(1.2, 200, 7000), .35) * 1.5,
        "glug": lambda: glug(150) * 1.1, "tope": lambda: env(barr(210, 70, .25), .07) * 1.6,
        "glup": lambda: env(barr(95, 420, .34, -2.4), .15, .004) * 2.2, "burbuja": lambda: gota(420),
        "suspiro": lambda: env(ruido(.9, 500, 2600), .3, .16) * .55, "aire": lambda: ruido(.45, 700, 3500) * np.linspace(0, .5, int(.45 * SR)) ** 1.5,
        "achis": lambda: env(ruido(.45, 1200, 9000), .1) * 2.2 + env(barr(700, 240, .45), .09) * .8,
        "metal": lambda: metal(620), "campana": lambda: metal(1180) * .9, "resorte": lambda: env(barr(300, 900, .35, 4) * np.sin(2 * np.pi * 28 * T(.35)), .13) * 1.4,
        "zap": lambda: env(np.sign(barr(1800, 160, .18, 5)) * .5 + ruido(.18, 2000, 9000), .05) * 1.1, "laser": lambda: env(barr(2400, 300, .25, 6), .08) * .8,
        "tecla": lambda: suma(clic(), env(barr(320, 180, .08), .02)), "tic": lambda: env(np.sin(2 * np.pi * 3100 * T(.04)), .008),
        "motor": lambda: env(np.sign(np.sin(2 * np.pi * 70 * T(.5))) * .4 + ruido(.5, 100, 900), .2, .03) * .9,
        "latido": lambda: env(barr(150, 46, .32, 14), .13) * 1.5, "magia": lambda: suma(*[np.pad(fm(880 * 2 ** (n / 12)), (i * 1500, 0)) for i, n in enumerate((0, 4, 7, 12))]) * .7,
        "soplido": lambda: env(ruido(.7, 400, 2200), .25, .08) * 1.1, "fuego": lambda: env(ruido(.6, 150, 1800), .2, .03) * 1.6,
        "golpe": lambda: suma(env(barr(180, 50, .3, 12), .1), env(ruido(.1, 400, 3000), .02)) * 1.6,
        "caja": lambda: env(ruido(.22, 900, 7000), .06) * 1.6,
    }
    return S, dict(T=T, ruido=ruido, barr=barr, env=env, gota=gota, clic=clic, chorro=chorro, metal=metal, fm=fm, rng=rng)


SONIDOS = ("papel corte estirar barrido clic palanca engranaje cadena pop chorro gota splash drop glug tope glup burbuja suspiro aire achis "
           "metal campana resorte zap laser tecla tic motor latido magia soplido fuego golpe caja").split()
PULSOS, CAJAS = ("gota", "tic", "metal", "laser", "tecla"), ("chorro", "caja", "metal", "soplido", "zap")


def sonido(m):
    S, u = _sonidos()
    T, env, gota, clic, fm = u["T"], u["env"], u["gota"], u["clic"], u["fm"]
    N = int(m.DUR * SR)
    d0, d1 = m.DROP
    p = golpe_s(m)
    sil = d0 - p
    sem = sum(map(ord, m.TITULO)) % 7  # cada tema suena en otro tono
    mus, fx = np.zeros(N + SR), np.zeros(N + SR)

    def pon(b, t, x, g=1.0):
        i = int(round(t * SR))
        b[i:i + len(x)] += x[:max(len(b) - i, 0)] * g
    escala = [0, 3, 5, 7, 10]
    s0, s1 = getattr(m, "SUBIDA", (d0 - 12, sil))
    for t, _, s in m.EVENTOS:
        x = S[s]()
        if s0 <= t < s1 and s in ("gota", "tic", "burbuja"):  # la tensión sube de tono
            k = int((t - s0) / p + .01)
            x = gota(430 * 2 ** (escala[(k * 3) % 5] / 12 + k * p / (s1 - s0))) * (.75 + k / 50)
        pon(fx, t, x)
    pulso, caja = getattr(m, "PULSO", "gota"), getattr(m, "CAJA", "chorro")
    capa = lambda n: 4 * p * round(d0 * n / 11 / (4 * p))  # cuándo entra cada capa (compases de 2 s)
    golpe = lambda f: gota(f) if pulso == "gota" else S[pulso]() * .7
    LA = 55.0 * 2 ** (sem / 12)
    notas = [[0, 0, 3, 5, 0, 0, 7, 5], [0, 0, 0, 3, 5, 5, 3, 7], [0, 7, 5, 3, 0, 7, 10, 7]][sem % 3]
    if hasattr(m, "MUSICA"):
        def nota(t, n, d=.4, g=.4, tipo="pluck"):
            """Nota a n semitonos de la tónica: bajo, tuba, pluck, silbido o colchon."""
            f, x = LA * 2 ** (n / 12), T(d)
            if tipo == "bajo":
                x = env(np.tanh(2.2 * np.sin(2 * np.pi * f * x + 1.6 * np.sin(4 * np.pi * f * x) * np.exp(-x / .06))), d * .6)
            elif tipo == "tuba":
                x = np.tanh(1.8 * sum(np.sin(2 * np.pi * f * h * x) / h for h in (1, 2, 3))) * np.minimum(1, x / .03) * np.exp(-x / (d * .7))
            elif tipo == "silbido":
                x = np.sin(2 * np.pi * f * 8 * x + .25 * np.sin(2 * np.pi * 5.5 * x) * np.minimum(1, x / .2) * 4) * np.minimum(1, x / .05) * np.minimum(1, (d - x) / .08)
            elif tipo == "colchon":
                x = sum(np.sin(2 * np.pi * f * 4 * q * x) for q in (.997, 1, 1.004)) / 3 * np.sin(np.pi * x / d) ** .7
            else:
                x = fm(f * 8, d)
            pon(mus, t, x, g)
        m.MUSICA(type("K", (), dict(nota=staticmethod(nota), p=p, sil=sil, pon=staticmethod(lambda t, s, g=1.0: pon(mus, t, S[s](), g)))))
    for g in range(0 if hasattr(m, "MUSICA") else int(round(m.DUR / p))):
        t = g * p
        if sil - .01 <= t < d0 - .01:
            continue
        drop = d0 <= t < d1
        pon(mus, t, golpe(660 if g % 4 else 990), .34)
        if t >= d1:
            continue
        if t >= capa(2):
            pon(mus, t + p / 2, clic(), .55)
            if t >= capa(9):
                pon(mus, t + p / 4, clic(), .3)
                pon(mus, t + p * .75, clic(), .3)
        if t >= capa(4) and g % 2:
            pon(mus, t, S["caja"]() if t >= capa(8) and caja == "chorro" else S[caja]() * .8, .85 if drop else .55)
        if t >= capa(6):
            pon(mus, t, S["latido"]() / 1.5, 1.35 if drop else 1.0)
            if not drop:
                pon(mus, t + p / 2, S["latido"]() / 1.5, .4)
        if t >= capa(8):
            f = LA * 2 ** (notas[g % 8] / 12)
            for q in ((0, p / 4, p / 2, p * .75) if drop else (0, p / 2)):
                x = T(.13 if drop else .22)
                x = np.tanh(2.2 * np.sin(2 * np.pi * f * x + 1.6 * np.sin(4 * np.pi * f * x) * np.exp(-x / .06)))
                pon(mus, t + q, env(x, .12), .42 if q == 0 else .3)
        if drop:
            for q, n in ((0, 0), (p / 2, 7), (p * .75, 12)):
                pon(mus, t + q, fm(LA * 8 * 2 ** (([0, 3, 5, 7][(g // 2 + sem) % 4] + n) / 12)), .2)
    pon(mus, sil - 3.5, u["ruido"](3.5, 900, 6000) * (T(3.5) / 3.5) ** 2 * .35)
    y = mus[:N] * .62 + fx[:N] * .6
    y[:SR] += mus[N:] * .62 + fx[N:] * .6  # la cola del final suena sobre el principio: loop sin corte
    if getattr(m, "AMBIENTE", None):
        lo, hi, ts, vs = m.AMBIENTE
        y += u["ruido"](m.DUR, lo, hi)[:N] * np.interp(np.arange(N) / SR, ts, vs)
    a, b = int(sil * SR), int(d0 * SR)
    y[a:b] *= np.concatenate([np.linspace(1, 0, 900), np.zeros(b - a - 900)])
    y = np.tanh(y * 1.15)
    y = y / np.abs(y).max() * .64
    if hasattr(m, "VOZ"):
        y = _con_voz(m, y)
    return (np.stack([y, y], 1) * 32767).astype("<i2")


def _con_voz(m, y):
    """Voz explicativa (voces/NNN/, la hace voz.py): la música y los efectos bajan mientras habla."""
    from scipy.ndimage import uniform_filter1d
    from scipy.signal import butter, sosfilt
    carpeta = Path(__file__).resolve().parent / "voces" / Path(m.__file__).name[:3]
    v = np.zeros(len(y))
    for i, (t0, t1, _) in enumerate(m.VOZ):
        ruta = carpeta / f"{i:02d}.mp3"
        leer = lambda f: np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-i", str(ruta), *f, "-f", "f32le", "-ac", "1", "-ar", str(SR), "-"], capture_output=True, check=True).stdout, np.float32)
        x = leer([])
        apuro = len(x) / SR / (t1 - t0)
        if apuro > 1.17:
            raise RuntimeError(f"la frase {i} de {m.IDEA} no entra: {apuro:.2f}")
        if apuro > 1:
            x = leer(["-af", f"atempo={apuro + .003:.4f}"])
        a = int(t0 * SR)
        x = x[:len(y) - a]
        v[a:a + len(x)] += x / np.sqrt(np.mean(x[np.abs(x) > .02] ** 2)) * .20  # todas las frases al mismo volumen
    v = sosfilt(butter(2, 90, "high", fs=SR, output="sos"), v)
    v = np.tanh(v * 1.3) / 1.3
    n = int(.12 * SR)
    habla = uniform_filter1d((uniform_filter1d(np.abs(v), n) > .008).astype(float), 2 * n)
    y = y * (1 - .72 * np.clip(habla, 0, 1)) + v
    return y / max(1, np.abs(y).max() / .92)


# ---------- Tema: cargar, controlar y renderizar ----------
def cargar(ruta):
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    sys.modules.setdefault("motor", sys.modules[__name__])
    global FPS
    c = re.search(r"^CUADROS = (\d+)", Path(ruta).read_text(encoding="utf-8"), re.M)
    FPS = int(c.group(1)) if c else 30  # los viajes 3D van a 60 por segundo
    q = re.search(r"^LIENZO = \((\d+), (\d+), (\d+)\)", Path(ruta).read_text(encoding="utf-8"), re.M)
    if q:  # el tema pide más resolución: ancho, alto y aumento
        global W, H, ESC, PX, PY, TRAMA
        W, H, ESC = map(int, q.groups())
        TRAMA = np.tile(BAYER, (H // 4 + 1, W // 4 + 1))[:H, :W]
        PY, PX = np.mgrid[0:H, 0:W].astype(np.float32)
    sp = importlib.util.spec_from_file_location("tema", ruta)
    m = importlib.util.module_from_spec(sp)
    sp.loader.exec_module(m)
    return m


def controlar(m):
    """Reglas del formato. Devuelve la lista de fallos."""
    f = []
    p = golpe_s(m)
    medio = .5 if p == .5 else p / 2  # con tempo propio se permiten medios golpes
    if not 24 <= m.DUR <= 60 or abs(m.DUR / p - round(m.DUR / p)) > 1e-3 or abs(m.DUR * FPS - round(m.DUR * FPS)) > 1e-3:
        f.append("DUR debe estar entre 24 y 60 s y ser un número entero de golpes y de cuadros")
    for t, _, s in m.EVENTOS:
        if abs(t / medio - round(t / medio)) > 1e-3 or not 0 <= t < m.DUR:
            f.append(f"evento en {t}: debe caer en el golpe ({medio:.3f} s) y ser menor que DUR")
        if s not in SONIDOS:
            f.append(f"sonido desconocido: {s}")
        if m.DROP[0] - p + 1e-3 < t < m.DROP[0] - 1e-3 or abs(t - m.DROP[0] + p) < 1e-3:
            f.append(f"evento en {t}: ahí va el silencio antes del drop")
    if not any(abs(t - m.DROP[0]) < 1e-3 for t, *_ in m.EVENTOS):
        f.append("falta un evento justo en DROP[0]")
    if len(m.EVENTOS) < m.DUR * .9:
        f.append("muy pocos eventos: tiene que pasar algo casi en cada golpe")
    voz = getattr(m, "VOZ", [])
    for (a, b, t), sig in zip(voz, [*voz[1:], (m.DUR,)]):
        if b > sig[0] + 1e-6 or a < 0:
            f.append(f"la voz se pisa con la frase siguiente: {t}")
    if len(m.CARTELES) > 6:
        f.append("más de 6 carteles")
    for a, b, lin in m.CARTELES:
        if len(" ".join(lin).split()) > 4 or len(lin) > 2:
            f.append(f"cartel de más de 4 palabras o 2 líneas: {lin}")
        if max(map(len, lin)) > 15:
            f.append(f"línea de cartel de más de 15 letras: {lin}")
        if b - a < 1.2:
            f.append(f"cartel de menos de 1,2 s: {lin}")
    if m.CAMARA[0][1:] != m.CAMARA[-1][1:] or m.CAMARA[0][0] != 0 or m.CAMARA[-1][0] != m.DUR:
        f.append("la cámara debe ir de 0 a DUR y terminar igual que empieza (loop)")
    if f:
        return f
    dif = lambda a, b: float(np.abs(a.astype(int) - b.astype(int)).mean())
    loop = dif(cuadro(m, 0), cuadro(m, m.DUR - 1 / FPS))
    if loop > 6:
        f.append(f"el loop salta: el último cuadro no enlaza con el primero (diferencia {loop:.1f}, máximo 6)")
    quieto = [t for t in range(1, int(m.DUR) - 1) if dif(cuadro(m, t + .05), cuadro(m, t + .55)) < .25 and not m.DROP[0] - 1 <= t < m.DROP[0]]
    if len(quieto) > 3:
        f.append(f"imagen casi quieta en los segundos {quieto}")
    return f


_m = None


def _inicio(ruta):
    global _m
    _m = cargar(ruta)


def _bytes(i):
    return cuadro(_m, i / FPS).tobytes()


def renderizar(ruta, carpeta, nombre):
    import wave
    m = cargar(ruta)
    dst = Path(carpeta)
    wav, mp4 = dst / f"{nombre}.wav", dst / f"{nombre}.mp4"
    with wave.open(str(wav), "wb") as w:
        w.setnchannels(2)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes(sonido(m).tobytes())
    ff = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                           "-i", str(wav), "-vf", f"scale={W * ESC}:{H * ESC}:flags=neighbor,format=yuv420p", "-c:v", "libx264",
                           "-preset", "medium", "-crf", "15", *(["-maxrate", f"{12 if FPS == 30 else 16}M", "-bufsize", "32M"] if W > 270 else []), "-c:a", "aac", "-aac_coder", "fast", "-b:a", "256k", "-t", str(m.DUR), "-movflags", "+faststart",
                           str(mp4)], stdin=subprocess.PIPE)
    with get_context("fork").Pool(initializer=_inicio, initargs=(ruta,)) as p:  # Python 3.14 cambió el arranque por defecto y perdía la resolución del tema
        for b in p.imap(_bytes, range(int(m.DUR * FPS)), chunksize=8):
            ff.stdin.write(b)
    ff.stdin.close()
    if ff.wait():
        raise RuntimeError("ffmpeg falló")
    wav.unlink()
    (dst / f"{nombre}.json").write_text(json.dumps({"titulo": m.TITULO, "descripcion": m.DESCRIPCION + "\n\n" + m.HASHTAGS},
                                                   ensure_ascii=False, indent=2), encoding="utf-8")
    return mp4


def hoja(m, destino, n=16):
    """Hoja de n fotogramas repartidos, para revisarla de un vistazo."""
    fs = [Image.fromarray(cuadro(m, (i + .6) * m.DUR / n)) for i in range(n)]
    im = Image.new("RGB", (n // 2 * (W + 4), 2 * (H + 4)))
    for i, f in enumerate(fs):
        im.paste(f, (i % (n // 2) * (W + 4), i // (n // 2) * (H + 4)))
    im.save(destino, quality=88)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("tema")
    ap.add_argument("carpeta")
    ap.add_argument("--cuadros", type=float, nargs="*")
    ap.add_argument("--probar", action="store_true", help="solo controles y hoja de fotogramas")
    a = ap.parse_args()
    dst = Path(a.carpeta)
    dst.mkdir(parents=True, exist_ok=True)
    m, nombre = cargar(a.tema), Path(a.tema).stem
    if a.cuadros:
        for t in a.cuadros:
            Image.fromarray(cuadro(m, t)).save(dst / f"c{t:05.2f}.png")
        return
    hoja(m, dst / f"{nombre}.jpg")
    fallos = controlar(m)
    if fallos:
        print("FALLOS:\n- " + "\n- ".join(fallos))
        sys.exit(2)
    if not a.probar:
        print("LISTO:", renderizar(a.tema, dst, nombre))


if __name__ == "__main__":
    main()
