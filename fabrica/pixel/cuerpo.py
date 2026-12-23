"""Cuerpo articulado de Pipo de perfil (piel o rayos X), camilla de reformer, cuadrilla de mini-Pipos y lupa.

Los videos de pilates usan esto junto con motor.py. Coordenadas del mundo: camilla con la cabeza a la izquierda y la barra de pies a la derecha.
"""
import math
from functools import lru_cache

import numpy as np

from motor import *

RIEL, TOPE, BARRA = 376, 360, (246, 326)  # altura del riel, de la tapa del carro y punta de la barra de pies
MUSLO, PIERNA, TRONCO = 41, 41, 52
HUESO = C("8f8bb8 d3cfe8 fffdf2")
MADERA = C("6b3a1c a5632f d8955a")
MUSC = C("5b1f45 a32a4a ea4a3f ff9a4d ffe27a")
MALLA = C("2b3aa8 4a63e0 8aa4ff")


def ik(a, b, l1, l2, lado=1):
    """Articulación del medio (rodilla o codo) entre a y b."""
    dx, dy = b[0] - a[0], b[1] - a[1]
    d = min(max(math.hypot(dx, dy), 1e-3), l1 + l2 - .01)
    q = (l1 * l1 - l2 * l2 + d * d) / (2 * d)
    h = math.sqrt(max(l1 * l1 - q * q, 0)) * lado
    return a[0] + dx / d * q + dy / d * h, a[1] + dy / d * q - dx / d * h


def polar(a, ang, r):
    """Punto a distancia r de a; 0 grados = derecha, 90 = arriba."""
    return a[0] + r * math.cos(math.radians(ang)), a[1] - r * math.sin(math.radians(ang))


# ---------- Cabeza y cuerpo ----------
NADA = np.array([1, 2, 3], np.uint8)


@lru_cache(64)
def _cara(animo, boca):
    s = Lienzo((135, 240, 1))
    s.a[:] = NADA
    X, Y = s.X, s.Y
    s.pinta(s.elipse(135, 240, 29, 30), NARANJA, np.clip(.85 - (X - 115) / 95 - (Y - 215) / 95, 0, 1))
    s.pinta(s.elipse(143, 251, 16, 12), C("ffc566 ffe3a1"), .7, False)
    for d in (-12, 26):
        s.pinta(s.elipse(135 + d, 246, 4.5, 3.2), ROSA, .75, False)
    s.pinta(s.elipse(134, 216, 26, 11), ROSA, np.clip(.9 - (X - 115) / 60, 0, 1))
    s.pinta(s.elipse(126, 203, 12, 10), ROSA, np.clip(1 - (X - 119) / 30, 0, 1))
    malo = animo in ("susto", "panico")
    for d in (-4, 17):
        ex, ey = 135 + d, 234
        if animo == "feliz":
            s.color(s.linea([(ex - 6, ey + 2), (ex, ey - 4), (ex + 6, ey + 2)], 1.7), BORDE)
        else:
            s.pinta(s.elipse(ex, ey, 9 if malo else 8, 11 if malo else 9), C("dfe6f7 ffffff"), .9)
            s.color(s.elipse(ex + 3, ey + (0 if malo else 1), 3 if malo else 4.5), BORDE)
            if animo == "fuerza":
                s.pinta(s.linea([(ex - 8, ey - (11 if d < 0 else 6)), (ex + 8, ey - (6 if d < 0 else 11))], 2), NARANJA, .1, False)
    if malo:
        s.pinta(s.elipse(143, 254, 7, 8 + boca), C("5c1230 a8286e"), .3)
    elif animo == "feliz":
        s.color(s.linea([(134, 250), (143, 257), (152, 250)], 1.7), BORDE)
    elif animo == "sopla":
        s.pinta(s.elipse(147, 253, 4.5, 5), C("5c1230 a8286e"), .3)
    elif animo == "fuerza":
        s.pinta(s.caja(135, 249, 151, 256), C("ffffff"), 1)
        s.color(s.caja(142, 249, 143.5, 256), BORDE)
    else:
        s.color(s.linea([(137, 253), (149, 253)], 1.6), BORDE)
    return s.a


def cabeza(l, x, y, ang, animo, t, esc=.62):
    """La cara de Pipo mirando hacia adelante, girada ang grados (−90 = acostado boca arriba)."""
    cara = _cara(animo, round(1.5 * math.sin(t * 25), 1) if animo in ("susto", "panico") else 0)
    a = math.radians(ang)
    dx, dy = (l.X - x) / esc, (l.Y - y) / esc
    u, v = math.cos(a) * dx + math.sin(a) * dy, -math.sin(a) * dx + math.cos(a) * dy
    ix, iy = np.round(135 + u).astype(int), np.round(240 + v).astype(int)
    ok = (ix >= 0) & (ix < W) & (iy >= 0) & (iy < H)
    px = cara[np.clip(iy, 0, H - 1), np.clip(ix, 0, W - 1)]
    m = ok & (px != NADA).any(-1)
    g = m.copy()
    g[1:] |= m[:-1]; g[:-1] |= m[1:]; g[:, 1:] |= m[:, :-1]; g[:, :-1] |= m[:, 1:]
    l.a[g & ~m] = BORDE
    l.a[m] = px[m]


def espina(hombro, cadera, comba):
    """Curva de la columna; comba > 0 la dobla hacia la izquierda del recorrido hombro→cadera."""
    dx, dy = cadera[0] - hombro[0], cadera[1] - hombro[1]
    d = math.hypot(dx, dy) or 1
    m = ((hombro[0] + cadera[0]) / 2 + dy / d * comba * 2, (hombro[1] + cadera[1]) / 2 - dx / d * comba * 2)
    return CURVA([(hombro, m, cadera)])


def hueso(l, a, b, r=2.6, v=.75):
    l.pinta(l.linea([a, b], r), HUESO, v)
    for x, y in (a, b):
        l.pinta(l.elipse(x, y, r * 1.7), HUESO, min(v + .15, 1))


def musculo(l, a, b, fuerza, lado, grosor=5.0):
    """Banda que se acorta, engorda y se enciende con la fuerza (0 a 1)."""
    dx, dy = b[0] - a[0], b[1] - a[1]
    d = math.hypot(dx, dy) or 1
    nx, ny = dy / d * lado, -dx / d * lado
    p, r = [], []
    for k in np.linspace(.06, .94, 9):
        w = math.sin(k * math.pi)
        o = 3.5 + w * (2 + 2.4 * fuerza)
        p.append((a[0] + dx * k + nx * o, a[1] + dy * k + ny * o))
        r.append(1 + w * grosor * (.55 + .5 * fuerza))
    l.pinta(l.linea([a, p[0], p[1]], 1.3), HUESO, .8); l.pinta(l.linea([p[-2], p[-1], b], 1.3), HUESO, .8)
    l.pinta(l.linea(p, r), MUSC, np.clip(.12 + .75 * fuerza + .12 * np.sin((l.X * nx + l.Y * ny) * 2.2), 0, 1))


def cuerpo(l, q, t, rayos=False, fuerza=None, animo="normal"):
    """Dibuja la pose q: hombro, cadera, rodilla, tobillo, punta, codo, mano, comba, cabeza=(x, y, ang)."""
    f = fuerza or {}
    esp = espina(q["hombro"], q["cadera"], q.get("comba", 0))
    pierna, brazo = [q["cadera"], q["rodilla"], q["tobillo"]], [q["hombro"], q["codo"], q["mano"]]
    cuello = [q["hombro"], q["cabeza"][:2]]
    zapato = [q["tobillo"], q["punta"]]
    n = len(esp)
    grueso = [11 + 2.5 * math.sin(math.pi * i / (n - 1)) for i in range(n)]
    if not rayos:
        v = lambda c: np.clip(.8 - (l.Y - c) / 40, .15, .95)
        l.pinta(l.linea(cuello, 5.5), NARANJA, .35)
        l.pinta(l.linea(pierna, [10.5, 7.5, 5]), NARANJA, v(q["rodilla"][1]))
        l.pinta(l.linea(zapato, 4.6), ROSA, .7)
        l.pinta(l.linea(esp, grueso), MALLA, v(esp[4][1]))
        l.pinta(l.linea([q["cadera"], tuple(mez(np.array(q["cadera"]), np.array(q["rodilla"]), .45))], [12, 9.5]), MALLA, v(q["cadera"][1]) * .9)
        cabeza(l, *q["cabeza"], animo, t)
        l.pinta(l.linea(brazo, [6, 5, 4]), NARANJA, v(q["codo"][1] - 6))
        l.pinta(l.elipse(*q["mano"], 5), NARANJA, .85)
        return
    # rayos X: silueta azul, huesos y músculos encendidos
    m = l.linea(esp, grueso) | l.linea(pierna, [11, 8, 5.5]) | l.linea(brazo, [6.5, 5.5, 4.5]) | l.linea(cuello, 5.5) | l.linea(zapato, 4.8) | l.elipse(*q["mano"], 5)
    g = m.copy()
    for _ in range(2):
        h = g.copy()
        h[1:] |= g[:-1]; h[:-1] |= g[1:]; h[:, 1:] |= g[:, :-1]; h[:, :-1] |= g[:, 1:]
        g = h
    l.color(g & ~m, (110, 190, 255))
    l.pinta(m, C("1b2468 27348c 3548b4"), .5, False)
    a, b, c = pierna
    musculo(l, a, b, f.get("cuadriceps", 0), 1, 5)
    musculo(l, a, b, f.get("isquios", 0), -1, 4.5)
    musculo(l, b, c, f.get("gemelo", 0), -1, 3.4)
    if "gluteo" in f:
        gx, gy = q["gluteo"]
        l.pinta(l.elipse(gx, gy, 9 + 2 * f["gluteo"]), MUSC, .12 + .8 * f["gluteo"])
    if "abdomen" in f:
        lado = q.get("frente", 1)
        musculo(l, esp[2], esp[-1], f["abdomen"], lado, 4.6)
    if f.get("psoas"):
        musculo(l, esp[-4], tuple(mez(np.array(a), np.array(b), .22)), f["psoas"], q.get("frente", 1), 2.6)
    # columna, costillas y pelvis
    for i in range(1, n - 1):
        x, y = esp[i]
        l.pinta(l.elipse(x, y, 3.3), GOMA if f.get("lumbar", 0) > .4 and i >= n // 2 else HUESO, .85)
    lado = q.get("frente", 1)
    for i in (1, 2, 3):
        (x0, y0), (x1, y1) = esp[i], esp[i + 1]
        d = math.hypot(x1 - x0, y1 - y0) or 1
        nx, ny = (y1 - y0) / d * lado, -(x1 - x0) / d * lado
        l.color(l.linea(CURVA([((x0, y0), (x0 + nx * 11 + 3 * ny, y0 + ny * 11 - 3 * nx), (x0 + nx * 9 + (x1 - x0), y0 + ny * 9 + (y1 - y0)))]), .8), (214, 208, 236))
    l.pinta(l.elipse(*a, 7.5, 6.5), HUESO, .7)
    hueso(l, a, b); hueso(l, b, c, 2.1); hueso(l, c, zapato[1], 1.6)
    hueso(l, brazo[0], brazo[1], 1.9); hueso(l, brazo[1], brazo[2], 1.6)
    if f.get("hombro", 0):
        l.pinta(l.elipse(*brazo[0], 6.5), MUSC, .2 + .8 * f["hombro"])
    if "cuello" in f:
        l.pinta(l.linea(cuello, 3.4), MUSC, .2 + .8 * f["cuello"])
    cabeza(l, *q["cabeza"], animo, t)


# ---------- Máquina ----------
def camilla(l, x0, t, rayos=False, tension=.3, barra=True, soga=None, largo=104):
    """Reformer de perfil. x0 = borde izquierdo del carro. soga = mano que tira de la correa."""
    X, Y = l.X, l.Y
    mad, met = (C("1c2050 2c3478 44509c"), C("39427e 6f7cc0 b9c6f2")) if rayos else (MADERA, METAL)
    for x in (16, 246):
        l.pinta(l.caja(x, RIEL + 6, x + 10, RIEL + 34), mad, .35)
    # resortes: del carro al extremo de la barra
    xr = x0 + largo - 6
    n, y = 22, RIEL - 3
    for j, dy in enumerate((0, 6)):
        z = [(mez(xr, 250, i / n), y + dy + (3.4 if i % 2 else -3.4) * (0 < i < n)) for i in range(n + 1)]
        l.color(l.linea(z, 1.8), BORDE)
        l.pinta(l.linea(z, .9), FUEGO if tension > .55 else (LATON, AGUA)[j], .5 + .5 * tension, False)
    l.pinta(l.caja(10, RIEL + 5, 262, RIEL + 14), mad, np.clip(.9 - (Y - RIEL) / 18, 0, 1))
    l.color(l.caja(12, RIEL + 5, 260, RIEL + 6.5), (190, 214, 255) if rayos else (255, 226, 170))
    # poste y polea del lado de la cabeza
    l.pinta(l.caja(14, 328, 19, RIEL + 6), met, .5)
    l.pinta(l.elipse(16.5, 326, 5.5), LATON, .8)
    if soga:
        l.color(l.linea([(16.5, 322), soga], 1.5), BORDE)
        l.color(l.linea([(16.5, 322), soga], .7), (255, 226, 150))
    # carro
    for x in (x0 + 12, x0 + largo - 14):
        l.pinta(l.elipse(x, RIEL + 1, 4.5), met, .8)
        g = -x0 / 4.5
        l.color(l.elipse(x + 2.6 * math.cos(g), RIEL + 1 + 2.6 * math.sin(g), 1.2), BORDE)
    l.pinta(l.caja(x0, TOPE + 6, x0 + largo, RIEL - 3), mad, .6)
    l.pinta(l.caja(x0 + 1, TOPE, x0 + largo - 1, TOPE + 7), C("2a2f7c 3d479f 5c69cc") if rayos else C("7a1f4e b8336f ee6a9c"), np.clip(1 - (Y - TOPE) / 9, 0, 1))
    if barra:
        l.pinta(l.linea([(252, RIEL + 6), BARRA], 2.6), met, .6)
        l.pinta(l.elipse(*BARRA, 5), C("2c2f4a 565b86 9aa2d8"), .7)
    else:  # barra bajada
        l.pinta(l.linea([(252, RIEL + 4), (266, RIEL - 14)], 2.6), met, .6)


def hombrera(l, x0, rayos=False):
    l.pinta(l.caja(x0 + 27, TOPE - 15, x0 + 33, TOPE + 1), C("39427e 6f7cc0") if rayos else C("7a1f4e b8336f ee6a9c"), .5)


# ---------- Cuadrilla y lupa ----------
def mini(l, x, y, t, i=0, pose="tira", dirx=-1, casco=ROSA):
    """Mini-Pipo obrero, apoyado en (x, y). pose: tira, frena, vuela, festeja, espera."""
    b = 1.6 * abs(math.sin(t * math.pi * 2 + i)) if pose in ("tira", "festeja") else 0
    if pose == "festeja":
        b *= 3
    inc = {"tira": 5, "frena": 6, "vuela": -3}.get(pose, 0) * dirx
    cx, cy = x + inc, y - 11 - b
    for d in (-3.5, 3.5):
        l.pinta(l.linea([(cx + d * .6, cy + 5), (x + d - (inc * .5 if pose == "frena" else 0), y - 1 - (6 if pose == "vuela" else 0))], 1.7), NARANJA, .2)
    l.pinta(l.elipse(cx, cy, 7.5, 8.5), NARANJA, np.clip(.8 - (l.X - cx + 5) / 26, .1, 1))
    l.pinta(l.elipse(cx, cy - 7, 7.5, 3.8), casco, .75)
    for d in (-2.6, 2.6):
        q = cx + d - dirx * 1.5
        if pose == "festeja":
            l.color(l.linea([(q - 1.6, cy), (q, cy - 1.8), (q + 1.6, cy)], .6), BORDE)
        else:
            l.color(l.elipse(q, cy - .5, 2.3, 3), (255, 255, 255))
            l.color(l.elipse(q - dirx * .7, cy - .3, 1.2), BORDE)
    if pose in ("vuela", "frena"):
        l.color(l.elipse(cx - dirx * 1.5, cy + 4.5, 1.8, 2), (92, 18, 48))
    m = (cx - dirx * 11, cy + 2) if pose != "festeja" else (cx + 9, cy - 9)
    l.pinta(l.linea([(cx - dirx * 4, cy + 2) if pose != "festeja" else (cx + 5, cy), m], 1.6), NARANJA, .8)
    if pose == "festeja":
        l.pinta(l.linea([(cx - 5, cy), (cx - 9, cy - 9)], 1.6), NARANJA, .8)
    return m


def cuerda(l, pts, c=(255, 214, 110), r=1.3):
    l.color(l.linea(pts, r + 1.1), BORDE)
    l.color(l.linea(pts, r), c)
    largo = sum(math.dist(a, b) for a, b in zip(pts, pts[1:]))
    for k in range(int(largo / 7)):
        l.color(l.elipse(*punto(pts, k * 7 / max(largo, 1)), r * .8), (176, 112, 40))


def lupa(l, dibujo, x, y, r, hasta, cam, c=(110, 190, 255)):
    """Círculo con otra escena, unido por una línea de puntos al lugar del cuerpo que amplía."""
    for k in np.arange(0, 1, .06):
        px, py = mez(hasta[0], x, k), mez(hasta[1], y, k)
        l.color(l.elipse(px, py, 1.3), c)
    l.color(l.elipse(*hasta, 5) & ~l.elipse(*hasta, 3.6), c)
    s = Lienzo(cam)
    s.pinta(np.ones_like(s.X, bool), C("120f34 1b1a52 28307c"), np.clip(.9 - np.hypot(s.X - x, s.Y - y) / (r * 1.3), 0, 1), False)
    dibujo(s)
    m = l.elipse(x, y, r)
    l.color(l.elipse(x, y, r + 5) & ~m, BORDE)
    l.color(l.elipse(x, y, r + 3.6) & ~l.elipse(x, y, r + .8), c)
    l.a[m] = s.a[m]


def marca(l, x, y, bien, k=1.0, r=13):
    """Tilde verde o cruz roja, con rebote según k (0 a 1)."""
    r *= k * (1 + .35 * math.sin(k * math.pi))
    if r < 2:
        return
    l.pinta(l.elipse(x, y, r), VERDE if bien else GOMA, .55)
    p = [[(-.5, 0), (-.12, .42), (.52, -.42)]] if bien else [[(-.42, -.42), (.42, .42)], [(-.42, .42), (.42, -.42)]]
    for q in p:
        l.color(l.linea([(x + a * r, y + b * r) for a, b in q], r * .17), (255, 255, 255))


def fondo_rx(l, t, p, c=(28, 34, 92)):
    """Pantalla de radiografía: cuadrícula y línea que barre con el pulso."""
    X, Y = l.X, l.Y
    l.pinta(np.ones_like(X, bool), C("08081f 0e1036 171a52"), np.clip(.75 - np.hypot(X - 135, (Y - 250) * .7) / 230, 0, 1), False)
    l.color((X % 27 < 1) | (Y % 27 < 1), c)
    b = (t / (p * 8) % 1) * 560 - 40
    l.color(np.abs(Y - b) < 1, (60, 90, 190))
    l.color((Y > b - 26) & (Y < b) & ((X + Y) % 4 < 1), (38, 54, 130))


def estudio(l, t, pared, piso, junta, p, espejo=True):
    """Sala de pilates: pared, ventana con sol, pelota, planta y piso."""
    X, Y = l.X, l.Y
    cuarto(l, pared, piso, junta, 404, 45)
    # ventana
    l.pinta(l.caja(24, 128, 118, 250), PAPEL, .8)
    v = l.caja(30, 134, 112, 244)
    l.pinta(v, C("3b8be0 6fc3f5 ffe2a8 ffb978"), np.clip((Y - 134) / 110, 0, 1), False)
    l.color(v & l.elipse(86, 172 + 2 * math.sin(t * math.pi / p / 4), 13), (255, 246, 190))
    l.pinta(v & (Y > 226 - 8 * np.sin(X / 13) - 5 * np.sin(X / 5)), VERDE, .45, False)
    for x in (70, ):
        l.pinta(l.caja(x, 134, x + 3, 244), PAPEL, .8, False)
    # estante con pelota y aros
    l.pinta(l.caja(150, 232, 252, 239), MADERA, .7)
    l.pinta(l.elipse(174, 217, 14), AGUA, np.clip(.95 - (X - 164) / 34, 0, 1))
    for x, c in ((204, ROSA), (232, LATON)):
        l.pinta(l.elipse(x, 217, 14) & ~l.elipse(x, 217, 10), c, .7)
    # planta
    l.pinta(l.poli([(232, 440), (262, 440), (257, 474), (237, 474)]), GOMA, .6)
    for i in range(6):
        a = 40 + i * 20 + 3 * math.sin(t * math.pi / p + i)
        l.pinta(l.linea([(247, 440), polar((247, 440), a, 26), polar((247, 440), a + 8 * (1 if a > 90 else -1), 42)], [3, 4, 1]), VERDE, .35 + .1 * i)
