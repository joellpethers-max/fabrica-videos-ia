"""Círculos con los pies en las correas, reformer de madera: que baile la pelvis o que gire solo el fémur."""
import math
from functools import lru_cache

import numpy as np

import taller as ta
import tejidos as tj
from taller import GRIS, NEG, ROJO, TEAL, VERDE_L
from tejidos import Placa, R
from motor import *

LIENZO = (360, 640, 3)
TITULO = "Círculos en reformer: ¿gira la pierna o baila la pelvis? 🦴"
DESCRIPCION = ("Si la pelvis se balancea, el círculo sale de la cintura. Con la pelvis quieta, el fémur gira dentro de la cadera y los aductores controlan la pierna.\n"
               "Esquema simplificado: también trabajan abdominales y glúteos. Hacé el círculo solo tan grande como puedas controlar. Si duele, frená y consultá a un profesional.")
HASHTAGS = "#PorDentro #Pilates #Reformer #Biomecánica #Shorts"
FUENTES = ["https://www.ncbi.nlm.nih.gov/books/NBK534842/", "https://pmc.ncbi.nlm.nih.gov/articles/PMC4416892", "https://pmc.ncbi.nlm.nih.gov/articles/PMC4658013"]
IDEA = "Feet in straps: círculos de piernas en reformer de madera"
BPM = 100  # un círculo cada cuatro golpes: gira como una calesita
P = .6
DUR = 54 * P
DROP = (34 * P, 44 * P)
CORTES = (-2, -1, DUR + 1, DUR + 2)
PULSO, CAJA, AMBIENTE = "tic", "caja", None
SUBIDA = (24 * P, 33 * P)
SACUDIDA = .35
_e = [(0, "arranca el círculo", "soplido"), (1, "cruje la cintura", "zap"), (2, "se inclina", "resorte"), (3, "cruje", "zap"), (4, "otra vuelta", "soplido"), (5, "se acerca", "barrido"),
      (6, "corte: pelvis de frente", "corte"), (7, "se inclina a un lado", "tope"), (8, "etiqueta", "tecla"), (9, "se inclina al otro", "tope"), (10, "vuelta", "soplido"), (11, "aductores", "tecla"), (12, "tiemblan", "motor"), (13, "se inclina", "tope"), (14, "chispa", "zap"), (15, "se inclina", "tope"),
      (16, "cara de dolor", "golpe"), (17, "gotas", "gota"), (18, "rebobina", "cadena"), (19, "vuelve atrás", "cadena"), (20, "pelvis firme", "campana"),
      (21, "entramos a la cadera", "corte"), (22, "la bola gira", "engranaje"), (23, "gira", "engranaje"), (24, "entre los cartílagos", "burbuja"), (25, "se desliza", "estirar"), (26, "etiqueta: líquido", "tecla"), (27, "vuelve", "estirar"), (28, "burbujas", "burbuja"),
      (29, "se desliza", "estirar"), (30, "brilla", "laser"), (31, "vuelve", "estirar"), (32, "más suave", "magia")]
_e += [(b, q, s) for b, q, s in ((34, "la pelvis queda quieta", "drop"), (35, "abre", "soplido"), (36, "abajo", "glup"), (37, "los aductores cierran", "estirar"), (38, "otro círculo", "campana"), (39, "abre", "soplido"), (40, "abajo", "glup"), (41, "cierran", "estirar"), (42, "otro círculo", "campana"), (43, "abre", "soplido"))]
_e += [(44, "por fuera: círculo limpio", "barrido"), (45, "traza", "laser"), (46, "traza", "laser"), (47, "completo", "magia"), (48, "cara feliz", "pop"), (49, "guiño", "campana"), (50, "se agranda", "resorte"), (51, "baila todo otra vez", "zap"), (52, "ay", "tope"), (53, "vuelve a empezar", "soplido")]
EVENTOS = [(b * P, q, s) for b, q, s in _e]
CARTELES = [(.2 * P, 4.8 * P, ["¿CÍRCULOS?", "¡BAILA TODO!"]), (8 * P, 10.9 * P, ["LA PELVIS", "SE BALANCEA"]), (11 * P, 15.9 * P, ["ADUCTORES", "SIN CONTROL"]),
            (26 * P, 32.9 * P, ["LÍQUIDO", "QUE LUBRICA"]), (35 * P, 43.9 * P, ["PELVIS QUIETA,", "FÉMUR GIRA"])]
O = (180, 260)   # centro del sacro en los cortes de frente
G = (178, 326, .97)
CAD = (O[0] + ta.ACETABULO[0], O[1] + ta.ACETABULO[1])
_c = [(0, *G), (4.6, *G), (5.5, 196, 400, 2.6), (6, 196, 402, 2.8), (6.01, 180, 338, 1.62), (10, 180, 336, 1.66), (11, 184, 344, 1.9), (16, 184, 344, 1.95), (16.01, 180, 320, 1), (18, 180, 320, 1), (18.01, *G), (20.9, *G),
      (21, CAD[0] + 6, CAD[1] + 24, 3.6), (23, CAD[0], CAD[1] + 4, 4.4), (24, CAD[0], CAD[1] - 12, 9), (24.01, 180, 320, 1), (34, 180, 320, 1), (34.01, 180, 338, 1.7), (44, 180, 338, 1.6), (44.01, *G), (48, *G), (48.01, 180, 320, 1), (50, 180, 320, 1), (50.01, *G), (54, *G)]
CAMARA = [(b * P, x, y, z) for b, x, y, z in _c]


@lru_cache(1)
def SALA():
    return ta.estudio("4a1f22 65302c 834538 a35f49 c2805f", "3d1a1e", "1b2a5c 34509a 6f86c8 c9a3c4 ffc59a ffe6b0", "ffe0a0 fff8dc", 47, "2f1d16 4a2e20 69442e 8a5e40 ab7c56")


def MUSICA(k):
    p = k.p
    ac = [(0, 4, 7), (-3, 0, 4), (-7, -3, 0), (-5, -1, 2)]
    for g in range(54):
        t = g * p
        if g == 33:
            continue
        c, drop, micro = ac[g // 4 % 4], 34 <= g < 48, 21 <= g < 33
        n = g % 4
        if n in (0, 2):
            k.nota(t, c[0] if n == 0 else c[2], .55, .5 if drop else .36, "tuba")
            k.pon(t, "latido", 1.0 if drop else .5)
        else:
            for x in c:
                k.nota(t, x + 12, .2, .2 if drop else .14)
            k.pon(t, "caja" if drop else "tic", .45)
        mel = (c[2], c[0] + 12, c[1] + 12, c[2] + 12, c[1] + 12, c[0] + 12, c[2], c[1])
        for j in (0, 1):   # melodía que sube y baja, como el círculo
            k.nota(t + j * p / 2, mel[(n * 2 + j) % 8] + 12 + (12 if micro else 0), .4, .22 if drop else .13)
        if g % 4 == 0:
            for x in c:
                k.nota(t, x + 12, (4 if g != 32 else 1) * p, .10, "colchon")


def pose(b):
    """Fase del círculo (vueltas) y error (0-1)."""
    if b < 18:
        return b / 4, 1
    if b < 21:
        return .5 - 1.5 * sua(b, 18, 2.4), 1 - sua(b, 19, 1.3)
    if b < 34:
        return (b - 21) / 4, 0
    if b < 50:
        return (b - 34) / 4, 0
    return (b - 50) / 4, max(sua(b, 50, .8), 0)


# ---------- Por fuera ----------
def costado(b):
    f, mal = pose(b)
    a = 2 * math.pi * f
    S = (92, 430 - 1.5 * mal * math.sin(a + 2))
    C_ = (192 + 3 * mal * math.sin(a), 421 - mal * (6 + 5 * math.sin(a + .6)))
    ab = math.radians(17 - 13 * math.cos(a))
    th = math.radians(60 + (13 + 5 * mal) * math.sin(a))
    L = 153 * math.cos(ab) ** .7
    F = (C_[0] + L * math.cos(th), C_[1] - L * math.sin(th))
    K = (C_[0] + L * .507 * math.cos(th) - 1.5 * math.sin(th), C_[1] - L * .507 * math.sin(th) - 1.5 * math.cos(th))
    return S, C_, K, F, math.degrees(th), a, mal


@lru_cache(1)
def _marco():
    return ta.bastidor("madera", -8, 354, True)


@lru_cache(1)
def _carro():
    return ta.carro("madera")


def soga(l, F, u, fondo=False):
    c = (150, 118, 84) if fondo else (238, 214, 166)
    a = np.array(F) + np.array(u) * 11
    z = np.array([1, 382.5])
    s = np.linspace(0, 1, 40)
    q = a + np.outer(s, z - a) + np.outer(np.sin(s * math.pi) * 5, [0, 1])
    l.color(l.linea([tuple(x) for x in q], 2.0), NEG)
    m = l.linea([tuple(x) for x in q], 1.1)
    l.color(m, c)
    d = np.hypot(l.X - a[0], l.Y - a[1])
    l.color(m & (d % 5 < 1.6), (112, 82, 54))


def exterior(t, cam):
    l = Lienzo(cam)
    b = t / P
    S, C_, K, F, th, a, mal = costado(b)
    malo = mal > .5
    u = (math.cos(math.radians(th)), -math.sin(math.radians(th)))
    tj.pega(l, "fondo", SALA)
    l.color(l.linea([(1, 382), (1, 440), (60, 470)], 1.2), (112, 82, 54))
    tj.pega(l, "fondo", _marco)
    ta.resortes(l, 214, 344, 4)
    tj.pega(l, "fondo", _carro)
    # pierna del fondo
    q = (F[0] - 7, F[1] + 4)
    soga(l, q, u, True)
    tj.pega(l, "pie", (False,), *q, -90 - th + 42, tono=lambda c: c * .62)
    m, *_ = ta.lamina(l, tj.eje(S, C_, (K[0] - 5, K[1] + 3), q, 1), "piel")
    l.a[m] = (l.a[m] * .66).astype(np.uint8)
    if 45 <= b < 48:   # el recorrido del pie, limpio
        n = 60
        pts = [costado(44 + 4 * i / n)[3] for i in range(int(n * min((b - 45) / 1.9, 1)) + 1)]
        if len(pts) > 1:
            pts = [(x + 22 * u[0] * .5, y + 22 * u[1] * .5) for x, y in pts]
            l.color(l.linea(pts, 3), NEG); l.color(l.linea(pts, 1.7), VERDE_L)
    tj.pega(l, "pie", (False,), *F, -90 - th + 42)
    ej = tj.eje(S, C_, K, F, 1.5 + 5 * mal)
    ta.lamina(l, ej, "piel")
    # correa en el pie
    o = np.array(F) + np.array(u) * 6
    n_ = np.array([-u[1], u[0]])
    l.pinta(l.linea([tuple(o - n_ * 8), tuple(o + n_ * 8)], 3.2), C("5a2f16 a8344c f07a86"), .55)
    soga(l, F, u)
    if malo:
        k = .45 + .4 * abs(math.sin(a))
        x, y = C_[0] - 22, C_[1] + 4
        z = l.elipse(x, y, 20, 13)
        w = np.clip(1.25 - np.hypot((l.X - x) / 20, (l.Y - y) / 13), 0, 1)[z]
        ta.rojo(l, z, k * w)
        ta.punzada(l, x, y, b / 2, .9)
        for sg in (-1, 1):   # la pelvis va y viene
            for i in range(3):
                q = [ta.tj_polar((C_[0] - 2, C_[1]), 90 + sg * g, 32 + 5 * i) for g in range(16, 40, 4)]
                l.color(l.linea(q, .9), (255, 236, 150) if (math.sin(a) > 0) == (sg > 0) else (170, 120, 96))
    an = "dolor" if malo else "foco" if b < 44 else "feliz"
    tj.pega(l, "cara", (an, 0), 60 + (math.sin(t * 40) if malo else 0), 420 - 2 * mal, -84 + 3 * math.sin(b * math.pi / 2) + 4 * mal * math.sin(a), .9)
    ta.lamina(l, ta.eje_libre([(98, S[1] + 1), (120, 438), (142, 440.5), (166, 441), (186, 441)], 108), "brazo")
    if malo:
        ta.gotas(l, 66, 404, b)
    if 47 <= b < 48:
        for i in range(8):
            ta.chispa(l, *ta.tj_polar(F, i * 45 + 20, 26 + 34 * sua(b, 47, .4)), 7 * (1.2 - sua(b, 47, .6)) + 1, VERDE_L)
    ta.polvo(l, t, (255, 226, 190), 30, 5)
    return l


# ---------- De frente, por dentro ----------
@lru_cache(1)
def _hueso():
    """Solo el fémur, para que la bola quede delante de la pelvis."""
    p = Placa(-46, -24, 50, 196, 5, 15)
    b = p.poli(tj.curva([(4, -6), (13, -1), (20, -9), (26, -4), (24, 10), (15, 26), (9, 60), (7, 110), (10, 150), (16, 168), (13, 182), (-12, 182), (-15, 168), (-6, 150), (-4, 110), (0, 60), (3, 28), (-1, 12), (-5, 7)]))
    p.esponja(b, 2.5, 50, 1.8)
    q = p.elipse_(0, 0, 11.8, 11.8)
    p.pon(q, tj.DISCO, np.clip(p.luz(q, 3) + .2, 0, 1), .9)      # cartílago
    p.esponja(p.elipse_(0, 0, 9.8, 9.8), 2.2, 51, .9)
    p.rgb = p.rgb * np.clip((195 - p.Y) / 26, 0, 1)[..., None]
    return p


def _pierna(l, placa, x, y, ang, k, espejo, f=1.0):
    c, s = math.cos(math.radians(ang)), math.sin(math.radians(ang))
    dx, dy = l.X - x, l.Y - y
    if espejo:
        dx = -dx
    X, Y = c * dx - s * dy, s * dx + c * dy
    return ta.muestra(l, placa, X, np.where(Y > 14, 14 + (Y - 14) / k, Y), f)


def frente(b):
    f, mal = pose(b)
    a = 2 * math.pi * f
    giro = mal * 8.5 * math.sin(a)
    cx, cy = O[0] + mal * 5 * math.sin(a + .5), O[1] + mal * 3 * math.cos(2 * a)
    g = math.radians(giro)
    gl = lambda x, y: (cx + x * math.cos(g) - y * math.sin(g), cy + x * math.sin(g) + y * math.cos(g))
    piernas = []
    for s in (1, -1):
        h = gl(s * ta.ACETABULO[0], ta.ACETABULO[1])
        ang = 15 - 12 * math.cos(a) + mal * (s * 6 * math.sin(a * 1 + .8) + 2 * math.sin(a * 5))
        k = .97 + .10 * math.sin(a)       # sube y baja: se ve más corta o más larga
        r = math.radians(ang)
        lug = lambda x, y, h=h, s=s, r=r, k=k: (h[0] + s * (math.cos(r) * x + math.sin(r) * (y if y < 14 else 14 + (y - 14) * k)),
                                               h[1] - math.sin(r) * x + math.cos(r) * (y if y < 14 else 14 + (y - 14) * k))
        piernas.append((s, h, ang, k, lug))
    return a, mal, giro, (cx, cy), gl, piernas


def interior(t, cam):
    l = Lienzo(cam)
    b = t / P
    a, mal, giro, c0, gl, piernas = frente(b)
    malo = mal > .5
    ta.fondo_corte(l, t)
    base = l.a.copy()
    for s, h, ang, k, lug in piernas:
        _pierna(l, ta.muslo_frente(), *h, ang, k, s < 0)
    ta.rigida(l, ta.pelvis_frente(), *c0, giro)
    cierra = max(0, -math.sin(a)) if not malo else 0      # vuelve hacia el centro: trabajan los aductores
    act = .25 + .75 * cierra
    tiembla = 1.2 * math.sin(t * 60) if malo else 0
    for s, h, ang, k, lug in piernas:
        ms = [ta.huso(l, gl(s * (60 - 7 * i), -34 - 3 * i), lug(22, -5), 6.5, 0, .5 if not malo else 0, s * -2) for i in range(2)]   # glúteo medio
        ad = [ta.huso(l, gl(s * x, y), lug(x2, y2), w, tp, act if not malo else 0, -s * (cv + tiembla * i))
              for i, (x, y, x2, y2, w, tp, cv) in enumerate(((27, 55, -2, 148, 10, 1, 4), (18, 46, 0, 62, 6.5, 0, 0), (10, 40, -2, 104, 8.5, 0, 2)))]
        for m in ad:
            if malo:
                ta.apaga(l, m)
                if b >= 11:
                    ta.rojo(l, m, .28 + .22 * math.sin(t * 24))
        _pierna(l, _hueso(), *h, ang, k, s < 0)
        if not malo and b >= 34:   # orden que recorre los aductores
            for i in range(2):
                r = (b * .9 + i / 2) % 1
                p0, p1 = gl(s * 10, 40), lug(-2, 104)
                ta.chispa(l, mez(p0[0], p1[0], r), mez(p0[1], p1[1], r), 1 + 4 * math.sin(r * math.pi) * act)
    if malo:
        for i in (-1, 1):   # la cintura paga
            x, y = gl(i * 6, -14)
            z = l.elipse(x, y, 20, 13)
            w = np.clip(1.2 - np.hypot((l.X - x) / 20, (l.Y - y) / 13), 0, 1)[z]
            ta.rojo(l, z, (.4 + .5 * abs(math.sin(a))) * w)
    # nivel: ¿está derecha la pelvis?
    if b < 21 or b >= 34:
        col = ROJO if malo else VERDE_L
        p0, p1 = gl(-86, -46), gl(86, -46)
        l.color(l.linea([p0, p1], 2.2), NEG); l.color(l.linea([p0, p1], 1.1), col)
        for q in (p0, p1):
            l.color(l.elipse(*q, 4.6), NEG); l.color(l.elipse(*q, 3.4), col)
        m_ = gl(0, -46)
        l.color(l.caja(m_[0] - 17, m_[1] - 6, m_[0] + 17, m_[1] + 6), NEG); l.color(l.caja(m_[0] - 15.5, m_[1] - 4.5, m_[0] + 15.5, m_[1] + 4.5), (26, 46, 40) if not malo else (60, 16, 20))
        bx = m_[0] - max(-10, min(10, giro * 1.3))
        l.color(l.elipse(bx, m_[1], 4.6, 3.6), col); l.color(l.elipse(bx - 1.4, m_[1] - 1.2, 1.2, .9), (255, 255, 255))
        for x in (-6, 6):
            l.color(l.caja(m_[0] + x - .5, m_[1] - 4.5, m_[0] + x + .5, m_[1] + 4.5), (230, 236, 246))
    if 21 <= b < 24 or b >= 34:   # la bola gira dentro de la cadera
        for s, h, ang, k, lug in piernas:
            r0 = 19.5
            g0 = 60 + math.degrees(a) * -s
            arco = [ta.tj_polar(h, g0 + s * i * 9, r0) for i in range(12)]
            l.color(l.linea(arco, 2.0), NEG); l.color(l.linea(arco, 1.1), TEAL)
            q = np.array(arco[0]); w = np.array(arco[0]) - np.array(arco[1]); w = w / np.hypot(*w); n = np.array([-w[1], w[0]])
            l.color(l.poli([tuple(q + w * 7), tuple(q + n * 4.6), tuple(q - n * 4.6)]), TEAL)
    if b >= 34:   # recorrido de las rodillas
        for s, h, ang, k, lug in piernas:
            pts = []
            for i in range(41):
                _, _, _, _, _, pp = frente(34 + i / 10)
                pts.append(next(z for z in pp if z[0] == s)[4](0, 172))
            for i in range(0, 40, 2):
                l.color(l.linea(pts[i:i + 2], 1.1), VERDE_L)
            l.color(l.elipse(*lug(0, 172), 5), NEG); l.color(l.elipse(*lug(0, 172), 3.6), VERDE_L)
    v = np.clip(np.minimum((l.Y - (O[1] - 122)) / 34, ((O[1] + 206) - l.Y) / 34), 0, 1)[..., None]     # los bordes se pierden en la sombra
    l.a = (l.a * v + base * (1 - v)).astype(np.uint8)
    return l


# ---------- Entre los dos cartílagos ----------
@lru_cache(2)
def _cartilago(sem):
    """Cartílago desplegado: x a lo largo, y = profundidad desde la superficie lisa."""
    p = Placa(-190, -4, 560, 330, 2, 60 + sem)
    X, Y = p.X, p.Y
    n1, n2 = p.ruido(14, 1), p.ruido(1.2, 2)
    m = Y > 0
    fib = np.sin((X + 26 * np.clip(1 - Y / 40, 0, 1) * np.sin(Y / 9) + 14 * n1) * .9)
    p.pon(m, R("24558a 3f86b4 6fb8d4 a6e0ea dcfaf8 ffffff"), np.clip(.74 - Y / 230 + .07 * fib + .10 * (n2 - .5) + .10 * (n1 - .5), 0, 1), 1.2)
    p.pon(m & (Y < 7), R("8fd4e4 d4f8f6 ffffff"), np.clip(1 - Y / 8, 0, 1), 0)
    rg = np.random.default_rng(sem)
    for prof, n, rx, ry in ((18, 26, 7.5, 3.2), (46, 20, 6.2, 5.2), (82, 17, 6, 6.4), (116, 15, 6, 6.4)):     # células: chatas arriba, en columna abajo
        for i in range(n):
            x, y = -180 + 740 * (i + rg.uniform(.2, .8)) / n, prof + rg.uniform(-9, 9)
            for j in range(1 if prof < 60 else 2):
                q = p.elipse_(x + j * 1.5, y + j * 12.5, rx + 3, ry + 3)
                p.pon(q, R("1f4c80 2f6f9e"), .4, .5)
                q = p.elipse_(x + j * 1.5, y + j * 12.5, rx, ry)
                p.pon(q, R("5a2f7c 9254b0 c48ad4 f0c8f2"), np.clip(p.luz(q, 5) + .1, 0, 1), .8)
                p.pon(p.elipse_(x + j * 1.5 - 1, y + j * 12.5, rx * .38, ry * .42), R("35164e"), 0, 0)
    li = 142 + 5 * np.sin(X / 17) + 3 * np.sin(X / 7)
    p.pon((Y > li) & (Y < li + 5), R("1c3a66"), 0, 0)
    p.esponja(Y > li + 4, 13, 7 + sem, 5)
    return p


def _sup(x, arriba, gap):
    c = 318 + 46 * ((x - 180) / 180) ** 2
    return c - gap / 2 if arriba else c + gap / 2


def liquido(t, cam):
    l = Lienzo((180, 320, 1))
    b = t / P
    gap = 74 + 5 * math.sin(b * math.pi / 2)
    dx = 70 * math.sin((b - 24) * math.pi / 2)            # la bola se desliza; el techo queda quieto
    y0, y1 = _sup(PX, True, gap), _sup(PX, False, gap)
    f = np.clip((PY - y0) / (y1 - y0), 0, 1)
    l.pinta(np.ones((H, W), bool), C("0a2a52 0f4474 176a98 2a96b8 56c4d0"), np.clip(.42 + .28 * np.sin((PX - dx * f) / 19 + 3 * np.sin(PY / 16 + t)) * np.sin(PY / 11 - t * 1.4) + .2 * (1 - np.abs(f - .5) * 2), 0, 1))
    rg = np.random.default_rng(9)
    for i in range(20):   # hialurónico: hebras largas que se ondulan con la corriente
        x, h = rg.uniform(-60, 420), rg.uniform(.16, .84)
        q = []
        for j in range(16):
            xx = x + dx * h + (j - 7) * 5.2
            yy = _sup(xx, True, gap) + gap * (h + .09 * math.sin(j * .9 + t * 2 + i) )
            q.append((xx, yy))
        l.color(l.linea(q, 2.2), (10, 40, 74)); l.color(l.linea(q, 1.1), ((255, 214, 120), (255, 176, 206), (190, 255, 220))[i % 3])
    for i in range(44):   # gotitas que viajan con la corriente
        x, h = rg.uniform(-80, 440), rg.uniform(.1, .9)
        xx = x + dx * h
        yy = _sup(xx, True, gap) + gap * h + 1.5 * math.sin(t * 3 + i)
        r = rg.uniform(1.6, 3.6)
        l.color(l.elipse(xx, yy, r + 1), (12, 58, 98)); l.color(l.elipse(xx, yy, r), (150, 236, 240)); l.color(l.elipse(xx - r * .3, yy - r * .3, r * .4), (255, 255, 255))
    ta.muestra(l, _cartilago(1), PX, y0 - PY)
    ta.muestra(l, _cartilago(2), PX - dx, PY - y1)
    for i in range(38):   # lubricina: cepillo pegado a cada superficie
        for arriba in (True, False):
            x = -90 + i * 14 + (0 if arriba else dx)
            y = _sup(x, arriba, gap)
            v = -8 * math.cos((b - 24) * math.pi / 2)
            q = [(x, y), (x + v * .5 * (1 if arriba else -1), y + (6 if arriba else -6)), (x + v * (1 if arriba else -1), y + (11 if arriba else -11))]
            l.color(l.linea(q, 1.7), (12, 40, 74)); l.color(l.linea(q, .8), (190, 255, 226))
    if b >= 30:
        g = np.exp(-((f - .5) / .3) ** 2) * (np.sin(PX / 16 - t * 9) > .4) * (PY > y0) * (PY < y1) * .35
        l.a = np.clip(l.a + g[..., None] * np.array(TEAL), 0, 255).astype(np.uint8)
    v = math.cos((b - 24) * math.pi / 2)
    if abs(v) > .3:
        ta.flecha(l, 180 - 24 * (1 if v > 0 else -1), 440, 0 if v > 0 else 180, 30 + 18 * abs(v), "1c7a68 6ef0d8 d6fff4")
    ta.polvo(l, t, (220, 250, 255), 18, 0)
    return l


_m = ta.Montaje(P, [(0, 6, "fuera"), (6, 16, "dentro"), (16, 18, "dolor"), (18, 20.9, "fuera"), (20.9, 24, "dentro"), (24, 34, "liquido"), (34, 44, "dentro"), (44, 48, "fuera"), (48, 50, "feliz"), (50, 54, "fuera")], _c,
                {"fuera": exterior, "dentro": interior, "liquido": liquido, "dolor": lambda t, c: ta.retrato(t, t / P, "dolor", SALA), "feliz": lambda t, c: ta.retrato(t, t / P, "feliz", SALA)},
                [(6, 16, "ANATOMÍA"), (20.9, 33.98, "FISIOLOGÍA"), (33.98, 48, "BIOMECÁNICA")], (18, 20.4), 33,
                [(128, ROJO, None), (500, ROJO, lambda t: frente(t / P)[4](52, -26)), (500, GRIS, lambda t: (lambda f: (mez(f[4](10, 40)[0], f[5][0][4](-2, 104)[0], .5), mez(f[4](10, 40)[1], f[5][0][4](-2, 104)[1], .5)))(frente(t / P))),
                 (500, TEAL, None), (500, VERDE_L, None)])
escena, cartel = _m.escena, _m.cartel
