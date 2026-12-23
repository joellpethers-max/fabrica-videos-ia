"""Primeros planos anatómicos para los videos de ejercicio: huesos y músculos con nombre, sarcómero, nervios y vectores de fuerza."""
import math

import numpy as np
from PIL import ImageFont

import motor as _motor
from cuerpo import *
from motor import *

PIEL = C("141a4e 1b2468 27348c")
TENDON = C("a99fc0 ded6ea fffaf2")
APAGADO = C("3a1838 6a2348 97324f")
CARNE = C("6a1838 a82a42 dd4a42 ff8a52 ffd98a")
PULMON = C("8a2f63 c94f86 f58fb4 ffc9dc")
VERDE_T, ROJO_T, NARANJA_T, CELESTE_T = (162, 240, 191), (255, 96, 84), (255, 178, 46), (150, 232, 255)


def fijo(l):
    """Mismo dibujo, pero en coordenadas de pantalla (no lo mueve la cámara)."""
    s = Lienzo((135, 240, 1))
    s.a = l.a
    return s


def _ancho(s, tam):
    return _motor._f.setdefault(("w", tam), ImageFont.truetype(str(_motor.FUENTE), tam)).getlength(s)


def capitulo(l, n, nombre, k=1.0):
    """Ficha con la capa que se está viendo: 1 anatomía, 2 fisiología, 3 biomecánica."""
    if k <= 0:
        return
    s = fijo(l)
    w = (_ancho(nombre, 12) + 34) / 2 * k
    y = 121
    s.pinta(s.linea([(135 - w + 8, y), (135 + w - 8, y)], 9), (AGUA, ROSA, LATON)[n - 1], .15)
    if k > .9:
        s.color(s.elipse(135 - w + 9, y, 7.5), (255, 255, 255))
        texto(s, 135 - w + 9, y, str(n), 12, (22, 16, 42))
        texto(s, 135 + 9, y, nombre, 12)


def etiqueta(l, nombre, punto_, lugar, k=1.0, c=CELESTE_T):
    """Nombre con una línea hasta la estructura."""
    if k <= 0:
        return
    x, y = lugar
    l.color(l.linea([lugar, (mez(x, punto_[0], k), mez(y, punto_[1], k))], .8), c)
    if k > .9:
        l.color(l.elipse(*punto_, 3.4), BORDE)
        l.color(l.elipse(*punto_, 2.3), c)
    w = _ancho(nombre, 11) / 2 + 5
    l.color(l.caja(x - w - 1, y - 9, x + w + 1, y + 9), c)
    l.color(l.caja(x - w, y - 8, x + w, y + 8), (14, 14, 48))
    texto(l, x, y, nombre, 11, c)


def flecha(l, a, ang, largo, c, g=2.6):
    if largo < 4:
        return
    b = polar(a, ang, largo)
    pts = [polar(b, ang, g * 3.4), polar(b, ang + 90, g * 2.6), polar(b, ang - 90, g * 2.6)]
    l.color(l.linea([a, b], g + 1.2) | l.poli([polar(b, ang, g * 4.4), polar(b, ang + 100, g * 3.6), polar(b, ang - 100, g * 3.6)]), BORDE)
    l.color(l.linea([a, b], g), c)
    l.color(l.poli(pts), c)


def _luz(l, a, b, r, base=.95):
    d = math.dist(a, b) or 1
    nx, ny = (b[1] - a[1]) / d, -(b[0] - a[0]) / d
    if ny > 0:
        nx, ny = -nx, -ny
    p = ((l.X - a[0]) * nx + (l.Y - a[1]) * ny) / r
    return p, np.clip(base - .5 * np.abs(p - .35), 0, 1)


def hueso_largo(l, a, b, r, cabezas=(1.7, 1.9)):
    """Hueso con caña fina, extremos anchos y sombra redonda."""
    ks = (0, .06, .16, .32, .5, .68, .84, .94, 1)
    rs = (cabezas[0], cabezas[0] * .95, 1.15, .92, .85, .92, 1.15, cabezas[1] * .95, cabezas[1])
    pts = [(mez(a[0], b[0], k), mez(a[1], b[1], k)) for k in ks]
    l.pinta(l.linea(pts, [r * q for q in rs]), HUESO, _luz(l, a, b, r)[1])


def vientre(l, a, m, b, grosor, act, k=1.0, opaco=1.0, tend=2.2):
    """Músculo con forma de huso: tendones claros en las puntas, fibras y color según la activación."""
    if k <= 0:
        return
    q = CURVA([(a, m, b)])
    n = len(q)
    tr = _trama(opaco)
    l.pinta(l.linea(q, tend) & tr, TENDON, .8, opaco >= 1)
    g = grosor * (.86 + .3 * act) * k
    rs = [max(g * math.sin(math.pi * min(max((i / (n - 1) - .07) / .86, 0), 1)) ** .75, .6) for i in range(n)]
    p, _ = _luz(l, a, b, g)
    o = ((m[0] + (a[0] + b[0]) / 2) / 2, (m[1] + (a[1] + b[1]) / 2) / 2)
    d = math.dist(a, b) or 1
    ux, uy = (b[0] - a[0]) / d, (b[1] - a[1]) / d
    u = ((l.X - o[0]) * ux + (l.Y - o[1]) * uy) / (d / 2)
    v0 = (l.X - o[0]) * uy - (l.Y - o[1]) * ux
    comba = ((m[0] - (a[0] + b[0]) / 2) * uy - (m[1] - (a[1] + b[1]) / 2) * ux) / 2
    w = (v0 + comba * u * u) / g  # posición dentro del vientre, de -1 a 1
    fib = np.sin(w * (5 + grosor * .35)) * .13
    l.pinta(l.linea(q[1:-1], rs[1:-1]) & tr, CARNE if act > .3 else APAGADO, np.clip(.32 + .5 * act + fib - .28 * np.abs(w) ** 2, 0, 1), opaco >= 1)


def _trama(op):
    if op >= 1:
        return np.ones((480, 270), bool)
    return (((np.floor(PX) % 4) * 5 + (np.floor(PY) % 4) * 7 + 3 * ((np.floor(PX) + np.floor(PY)) % 2)) % 16) / 16 + .03 < op


def silueta(l, pts, rs, c=(110, 190, 255)):
    m = l.linea(pts, rs)
    l.color(l.linea(pts, [r + 1.6 for r in rs]) & ~m, c)
    l.pinta(m, PIEL, .45, False)


def impulso(l, pts, t, p, c, activo=True):
    """Nervio con una chispa que viaja en cada golpe."""
    q = CURVA([pts]) if len(pts) == 3 else pts
    l.color(l.linea(q, 2.4), BORDE)
    l.color(l.linea(q, 1.3), (232, 214, 120) if activo else (96, 90, 130))
    if activo:
        for d in (0, .5):
            x, y = punto(q, (t / p + d) % 1)
            l.color(l.elipse(x, y, 5), c)
            l.color(l.elipse(x, y, 2.6), (255, 255, 255))


def fibra(l, cx, cy, corto, act, t, p, z=1.0, calcio=1.0, frena=False):
    """Un sarcómero: la miosina (mini-Pipos remeros) tira de la actina; la titina es el resorte. corto: 0 largo, 1 acortado."""
    X, Y = l.X, l.Y
    L, G = mez(112, 80, corto) * z, 50 * z  # media distancia entre discos Z y media miosina
    alto = 62 * z
    # filamentos finos: van de cada disco Z hacia el centro y se deslizan enteros
    for i in range(4):
        y = cy + (-45 + 30 * i) * z
        for d in (-1, 1):
            xz, xp = cx + d * L, cx + d * (L - 72 * z)
            a, b = min(xz, xp), max(xz, xp)
            m = l.caja(a, y - 2.6 * z, b, y + 2.6 * z)
            l.color(l.caja(a - 1, y - 3.6 * z, b + 1, y + 3.6 * z), BORDE)
            l.pinta(m, AGUA, .55 + .4 * np.sin((X - xz) / (2.2 * z)), False)
            l.pinta(l.caja(min(xz, xz + d * 40 * z), y - 2 * z, max(xz, xz + d * 40 * z), y + 2 * z), AGUA, .15, False)
            if calcio > 0:  # el calcio destapa la actina
                for j in range(5):
                    u = (j / 5 + .1) * 66 * z
                    if (j * 3 + i) % 5 / 5 < calcio:
                        l.color(l.elipse(xz - d * u, y - 3.5 * z + math.sin(t * 5 + j + i) * z, 2.1 * z), (255, 229, 60))
    # miosina y cabezas
    for i in range(3):
        y = cy + (-30 + 30 * i) * z
        for d in (-1, 1):  # titina
            xa, xb = cx + d * G, cx + d * L
            n = 14
            r = [(mez(xa, xb, j / n), y + (3.6 * z if j % 2 else -3.6 * z) * (0 < j < n)) for j in range(n + 1)]
            l.color(l.linea(r, .9 * z), (226, 214, 255) if frena else (128, 108, 200))
        l.pinta(l.caja(cx - G, y - 4 * z, cx + G, y + 4 * z), ROSA, np.clip(.9 - np.abs(Y - y + 1) / (6 * z), 0, 1))
        for d in (-1, 1):
            for j in range(4):
                xb = cx + d * (14 + 11 * j) * z
                s = -1 if (i + j) % 2 else 1
                f = (t / p + j * .27 + i * .4) % 1
                agarra = act > .3 and f < .65
                # golpe de remo: la cabeza se inclina hacia el centro
                inc = mez(6, -6, f / .65) if agarra else mez(-6, 6, (f - .65) / .35)
                if frena:
                    inc = mez(-3, 9, f / .65) if agarra else 2
                hx = xb + d * inc * z
                hy = y + s * (10.2 if agarra else 7.4) * z
                l.color(l.linea([(xb, y + s * 4 * z), (hx, hy)], 1.5 * z), (224, 69, 143))
                l.pinta(l.elipse(hx, hy, 3.9 * z), NARANJA, .85 if agarra else .35)
                if z > .8:
                    for q in (-1.4, 1.4):
                        l.color(l.elipse(hx + q, hy - .4, .8), BORDE)
    for d in (-1, 1):  # discos Z
        n = 12
        r = [(cx + d * L + (3 * z if j % 2 else -3 * z), cy - alto + 2 * alto * j / n) for j in range(n + 1)]
        l.color(l.linea(r, 3.2 * z), BORDE)
        l.color(l.linea(r, 2 * z), VERDE_T)
    return L


def fondo_fibra(l, t, corto):
    """Interior de una fibra muscular: bandas rojas que se acercan al acortarse."""
    X, Y = l.X, l.Y
    paso = mez(56, 40, corto)
    v = .35 + .22 * np.sin((X - 135) / paso * 2 * math.pi) + .1 * np.sin(Y / 9 + np.sin(X / 40))
    l.pinta(np.ones_like(X, bool), C("16081f 34102f 5a1a3a 7c2742"), np.clip(v - np.abs(Y - 250) / 700, 0, 1), False)


def ventana(l, dibujo, x0, y0, x1, y1, cam, c=(110, 190, 255)):
    """Recuadro en pantalla con otra escena (el cuerpo haciendo el ejercicio)."""
    d = dibujo((cam[0] + (135 - (x0 + x1) / 2) / cam[2], cam[1] + (240 - (y0 + y1) / 2) / cam[2], cam[2]))
    m = (PX >= x0) & (PX < x1) & (PY >= y0) & (PY < y1)
    g = (PX >= x0 - 3) & (PX < x1 + 3) & (PY >= y0 - 3) & (PY < y1 + 3)
    l.a[g] = BORDE
    l.a[(PX >= x0 - 2) & (PX < x1 + 2) & (PY >= y0 - 2) & (PY < y1 + 2)] = c
    l.a[m] = d.a[m]


def entra(l, otra, t, ini, dur, x, y):
    """Transición: la escena `otra` se abre en círculo desde (x, y)."""
    k = sua(t, ini, dur)
    if k < 1:
        d = np.hypot(PX - x, PY - y)
        m = d > k * 420
        l.a[m] = otra.a[m]
        l.a[np.abs(d - k * 420) < 2.5] = (255, 240, 150)


def vertebra(l, x, y, s, inc=0.0, roja=False):
    """Vértebra de perfil con la apófisis hacia abajo (persona boca arriba)."""
    r = GOMA if roja else HUESO
    R = lambda a, b: (x + a * math.cos(inc) - b * math.sin(inc), y + a * math.sin(inc) + b * math.cos(inc))
    l.pinta(l.poli([R(-.3 * s, .4 * s), R(.35 * s, .4 * s), R(.62 * s, 1.35 * s), R(.18 * s, 1.4 * s)]), r, .45)
    l.pinta(l.poli([R(-.5 * s, -.55 * s), R(.5 * s, -.55 * s), R(.42 * s, 0), R(.5 * s, .55 * s), R(-.5 * s, .55 * s), R(-.42 * s, 0)]), r, np.clip(.95 - (l.Y - y + s * .5) / (1.8 * s), 0, 1))
