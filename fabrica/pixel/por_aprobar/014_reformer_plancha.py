"""Plancha (long stretch) en reformer: el cuerpo es un puente con tránsito; si la cadera se hunde, los autos se caen."""
import math
from functools import lru_cache

import numpy as np

import taller as ta
import tejidos as tj
from taller import GRIS, NEG, ROJO, TEAL, VERDE_L
from tejidos import Placa, R
from motor import *

LIENZO = (360, 640, 3)
TITULO = "Tu plancha es un puente: ¿aguanta el tránsito? 🌉"
DESCRIPCION = ("Si la cadera se hunde, la zona lumbar se arquea y los autos se caen. Con el abdomen firme, el puente se sostiene: el músculo tira sin acortarse.\n"
               "🐥 Hay un pollito escondido. ¿En qué segundo lo viste?\n"
               "Esquema simplificado: también sostienen glúteos, piernas y hombros. Si duele, frená y consultá a un profesional.")
HASHTAGS = "#PorDentro #Pilates #Reformer #Plancha #Shorts"
FUENTES = ["https://www.ncbi.nlm.nih.gov/books/NBK537140/", "https://pmc.ncbi.nlm.nih.gov/articles/PMC12155697", "https://pmc.ncbi.nlm.nih.gov/articles/PMC6222157"]
IDEA = "Plancha (long stretch): el cuerpo como puente con autos"
BPM = 90
P = 60 / 90
DUR = 48 * P
DROP = (32 * P, 40 * P)
CORTES = (-2, -1, DUR + 1, DUR + 2)
PULSO, CAJA, AMBIENTE = "motor", "golpe", None
SUBIDA = (21 * P, 31 * P)
SACUDIDA = .5
_e = [(0, "el puente se hunde", "estirar"), (1, "patinan los autos", "resorte"), (2, "chocan", "golpe"), (3, "cae uno", "soplido"), (4, "se acerca la cámara", "barrido"),
      (5, "corte: la cintura por dentro", "corte"), (6, "se hunde", "estirar"), (7, "etiqueta", "tecla"), (8, "crujen las vértebras", "zap"), (9, "se hunde más", "tope"), (10, "abdomen apagado", "tecla"), (11, "chispa que se apaga", "gota"), (12, "cruje", "zap"), (13, "se apaga", "gota"),
      (14, "cara de dolor", "golpe"), (15, "gota", "gota"), (16, "rebobina", "cadena"), (17, "suben los autos", "cadena"), (18, "se enciende el abdomen", "laser"), (19, "se tensa el cable", "estirar"), (20, "puente firme", "campana"),
      (21, "entramos al músculo", "corte"), (22, "agarran", "clic"), (23, "tiran", "estirar"), (24, "etiqueta", "tecla"), (25, "tiran", "estirar"), (26, "agarran", "clic"), (27, "tiran", "estirar"), (28, "agarran", "clic"), (29, "tiran más", "estirar"), (30, "aguantan", "motor"),
      (32, "pasa el tránsito", "drop"), (33, "bocina", "campana"), (34, "pasa el colectivo", "motor"), (35, "firme", "tope"), (36, "pasa el camión", "motor"), (37, "firme", "tope"), (38, "bocina", "campana"), (39, "saltan", "resorte"),
      (40, "por fuera: puente entero", "magia"), (41, "saltan", "resorte"), (42, "cara feliz", "pop"), (43, "pregunta", "campana"), (44, "otra vez afuera", "barrido"), (45, "tiembla", "resorte"), (46, "empieza a hundirse", "estirar"), (47, "patinan", "tope")]
EVENTOS = [(b * P, q, s) for b, q, s in _e]
CARTELES = [(.15 * P, 3.9 * P, ["¿PLANCHA?", "¡SE CAE TODO!"]), (7 * P, 9.9 * P, ["LA CINTURA", "SE HUNDE"]), (10 * P, 13.9 * P, ["ABDOMEN", "APAGADO"]),
            (24 * P, 30.9 * P, ["TIRAN", "SIN ACORTARSE"]), (33 * P, 39.9 * P, ["ABDOMEN FIRME,", "PUENTE FIRME"]), (42.1 * P, 44 * P, ["¿VISTE", "AL POLLITO?"])]
G = (159, 330, .9)
_c = [(0, *G), (3.4, *G), (4.4, 160, 384, 2.2), (5, 160, 386, 2.5), (5.01, 172, 382, 2.0), (9, 178, 386, 2.5), (14, 182, 388, 2.6), (14.01, 180, 320, 1), (16, 180, 320, 1), (16.01, *G), (17.9, *G),
      (17.91, 172, 372, 1.8), (20, 184, 376, 2.3), (21, 190, 384, 7), (21.01, 180, 320, 1), (32, 180, 320, 1), (32.01, 168, 366, 1.75), (40, 172, 368, 1.65), (40.01, *G), (42, *G), (42.01, 180, 320, 1), (44, 180, 320, 1), (44.01, *G), (48, *G)]
CAMARA = [(b * P, x, y, z) for b, x, y, z in _c]


@lru_cache(1)
def SALA():
    return ta.estudio("12384a 1b5064 286c80 38889a 56a8b4", "0f2f3e", "173a7a 2f6cb8 5fa8dc a4dcec ffe9b8 ffd08a", "fff0b0 fffdf0", 58, "3e2a4a 5c3f68 7c5888 9c78a6 bea0c6")


def MUSICA(k):
    p = k.p
    raiz = (0, 0, 8, 10)
    for g in range(48):
        t = g * p
        if g == 31:
            continue
        r, drop = raiz[g // 4 % 4] - 2, 32 <= g < 42
        k.pon(t, "latido", 1.1 if drop else .6)
        if g % 2:
            k.pon(t, "caja", .5 if drop or g < 5 else .3)
        for j, n in enumerate((0, 0, 7, 0) if not drop else (0, 12, 7, 12)):     # motor en marcha
            k.nota(t + j * p / 4, r + n, .15, .42 if j == 0 else .25, "bajo")
        for j in range(4 if drop else 2):
            q = j / (4 if drop else 2)
            k.nota(t + q * p, r + 12 + (0, 3, 7, 10, 12, 10, 7, 3)[(g * 2 + j) % 8], .2, .2 if drop else .12)
        if drop:
            k.pon(t + p / 2, "tic", .5)
        if g % 8 == 0:
            k.nota(t, r + 12, 7 * p, .11, "colchon")


def pose(b):
    """Cuánto se hunde (0-1) y corrimiento del carro."""
    ola = -8 + 8 * math.cos(b * math.pi / 2)
    if b < 14:
        m = .3 + .7 * sua(b, 0, 2.6) + (.05 * math.sin(b * 9) if b > 3 else 0)
        return m, -66 + ola * .5
    if b < 21:
        return 1 - sua(b, 16.2, 3.2), -66
    if b < 44:
        return .02 * math.sin(b * 6), -66 + ola
    return .3 * sua(b, 44.5, 3), -66 + ola * mez(1, .5, sua(b, 44, 3))


def esqueleto(b):
    m, dx = pose(b)
    T = (95 + dx, 411)
    S = (T[0] + 243, 350 - 3 * m)
    C_ = (T[0] + 147, 374 + 37 * m)
    K = (T[0] + 73, 393 + 13 * m)
    return tj.eje(S, C_, K, T, 7 * m), S, C_, T, m, dx


@lru_cache(1)
def _camino():
    s = np.arange(-6, 262.)
    return s, tj.gaussian_filter(np.interp(s, tj._S, tj._ATRAS), 7) + 2.6


def calle(ej, s, h=0.0):
    """Punto a h por encima de la calle que corre por la espalda."""
    x, y = _camino()
    if s < 0:       # al final hay una rampa: salen volando por encima de la cabeza
        x0, y0 = calle(ej, 0, h)
        q = -s
        return x0 + q, y0 - q * 1.15 + q * q * .0125
    return tj.lugar(ej, min(s, 254), -float(np.interp(s, x, y)) - h)


FLOTA = [(0, 0), (1, 1), (0, 3), (2, 2), (0, 4)]
INI = (205, 142, 78)


def flota(b):
    """[(tipo, color, s, extra)]; extra = (dx, dy, giro) para los que se caen."""
    if b < 16 or b >= 44:
        r = []
        for i, s0 in enumerate(INI):
            ex = None
            if b >= 44:
                s = s0 + 21 * (48 - b)
            else:
                s = mez(s0, (142, 104, 68)[i], sua(b, 0, 2.2)) + (1.6 * math.sin(b * 11 + i) if b > 2 else 0)
                f = b - (3, 99, 1.6)[i]
                if f > 0:
                    ex = (-18 * f, -34 * f + 62 * f * f, -170 * f)
            r.append((*FLOTA[i], s, ex))
        return r
    if b < 21:
        k = sua(b, 16, 2.6)
        r = [(*FLOTA[i], mez((142, 104, 68)[i], INI[i], k), (0, -60 * math.sin(k * math.pi) if i != 1 else 0, 360 * k if i != 1 else 0)) for i in range(3)]
        return r
    return [(*FLOTA[i], 262 - (b * 34 + i * 88) % 440, None) for i in range(5)]


def transito(l, b, ej, borde=True):
    x, y = _camino()
    for w, c in ((3.6, NEG), (2.4, (62, 66, 92))):
        l.color(l.linea([calle(ej, s, -1.2) for s in np.linspace(2, 246, 60)], w), c)
    for s in range(8, 244, 14):
        l.color(l.linea([calle(ej, s, -.4), calle(ej, s + 6, -.4)], .7), (255, 226, 120))
    for tipo, col, s, ex in flota(b):
        if s < -170:
            continue
        p0 = calle(ej, s)
        q0, q1 = calle(ej, s + 7), calle(ej, s - 7)
        a = math.degrees(math.atan2(q1[1] - q0[1], q1[0] - q0[0]))
        if ex:
            p0, a = (p0[0] + ex[0], p0[1] + ex[1]), a + ex[2]
        ta.rigida(l, ta.auto(tipo, col), p0[0], p0[1] - .4, a, .74)
        if not ex and (s < 0):
            for i in range(3):
                l.color(l.elipse(p0[0] - 20 - 6 * i, p0[1] - 4 + 3 * math.sin(b * 9 + i), 2.6 - .6 * i, 2.2 - .5 * i), (240, 246, 255))


def puente(l, ej, m, frente):
    """Torres y cables del puente colgante."""
    alto = 52
    s1, s2 = 24, 214
    pts = []
    for s in np.linspace(s1, s2, 41):
        u = (s - s1) / (s2 - s1)
        pts.append(calle(ej, s, 5 + (alto - 5) * (2 * u - 1) ** 2))
    ro = R("7a1c14 c23c22 f4693a ffa674")
    if not frente:
        l.color(l.linea(pts, 1.9), NEG); l.color(l.linea(pts, 1.0), (244, 105, 58))
        for i in range(2, 39, 3):
            s = s1 + (s2 - s1) * i / 40
            q = [pts[i], calle(ej, s)]
            if m > .5 and i % 2:      # con el puente hundido, los tensores se cortan
                q = [pts[i], (pts[i][0] + 3 * math.sin(i), pts[i][1] + 9)]
            l.color(l.linea(q, .55), (255, 206, 150))
        for s in (s1, s2):
            a, z = calle(ej, s, -2), calle(ej, s, alto + 4)
            l.pinta(l.linea([a, z], 3.4), ro.astype(np.uint8), np.clip(.8 - (l.X - a[0] + 3) / 9, 0, 1))
            for h in (18, 36, 50):
                c = calle(ej, s, h)
                l.pinta(l.caja(c[0] - 6, c[1] - 1.4, c[0] + 6, c[1] + 1.4), ro.astype(np.uint8), .75)


@lru_cache(1)
def _marco():
    return ta.bastidor("aluminio", -56, 340)


def barra(l, oscuro=False):
    c = (60, 86, 108) if oscuro else (205, 214, 228)
    for q in ([(286, 437), (318, 486)],):
        l.color(l.linea(q, 4.2), NEG); l.color(l.linea(q, 2.8), c)
    l.color(l.elipse(286, 436, 7, 7), NEG); l.color(l.elipse(286, 436, 5.6, 5.6), (34, 60, 78) if oscuro else (58, 64, 86)); l.color(l.elipse(284.6, 434.4, 2, 2), c)


def maquina(l, dx, oscuro=False):
    k = dict(tono=ta.noche) if oscuro else {}
    tj.pega(l, "fondo", _marco, **k)
    ta.resortes(l, 214 + dx, 326, 3, oscuro)
    with ta.corrido(l, dx):
        tj.pega(l, "fondo", ta.carro, **k)


def exterior(t, cam):
    l = Lienzo(cam)
    b = t / P
    ej, S, C_, T, m, dx = esqueleto(b)
    malo = m > .5
    tj.pega(l, "fondo", SALA)
    # el pollito escondido: espía atrás de la planta
    if 16 <= b < 21 or 40 <= b < 42:
        ta.rigida(l, ta.pollito(), 312, 448 - 5 * math.sin(b * math.pi) ** 2, 0, .62, True)
    maquina(l, dx)
    barra(l)
    puente(l, ej, m, False)
    tj.pega(l, "pie", (False,), *T, 80)
    ta.lamina(l, ej, "piel")
    if malo:
        x, y = tj.lugar(ej, 78, -8)
        z = l.elipse(x, y, 21, 12)
        ta.rojo(l, z, (.5 + .4 * math.sin(b * 6)) * np.clip(1.25 - np.hypot((l.X - x) / 21, (l.Y - y) / 12), 0, 1)[z])
        ta.punzada(l, x, y + 4, b / 2, .9)
    transito(l, b, ej)
    an = "dolor" if m > .25 and (b < 16 or b > 45.5) else "foco" if b < 40 else "feliz"
    tj.pega(l, "cara", (an, 0), S[0] + 30 + (math.sin(t * 40) if malo else 0), S[1] + 8 + 5 * m, 80 + 3 * math.sin(b * math.pi / 2) + 14 * m, .86)
    mano = (287, 440)
    codo = (mez(S[0], mano[0], .5) - 5, mez(S[1], mano[1], .5))
    ta.lamina(l, ta.eje_libre([(S[0] - 1, S[1] + 2), codo, mano], 108), "brazo")
    l.color(l.elipse(286, 438, 5, 3.6), (252, 160, 84))
    if malo:
        ta.gotas(l, S[0] + 34, S[1] - 6, b)
        if b < 14:
            for tipo, col, s, ex in flota(b):
                if ex and 0 < ex[1] < 60:
                    ta.chispa(l, *calle(ej, s, -ex[1]), 5, (255, 210, 90))
    ta.polvo(l, t, (220, 246, 255), 30, 5)
    return l


def interior(t, cam):
    b = t / P
    ej, S, C_, T, m, dx = esqueleto(b)
    malo = m > .5
    if b >= 32:       # tiembla la calle con cada camión, pero el puente no
        cam = (cam[0], cam[1] + .5 * math.exp(-(b % 1) * 6) * math.sin(t * 90), cam[2])
    l = Lienzo(cam)
    ta.fondo_corte(l, t)
    maquina(l, dx, True)
    barra(l, True)
    act = 0 if malo else sua(b, 17.9, 1.4) * (.6 + .4 * math.exp(-(b % 1) * 2))
    M, i, s, v = ta.lamina(l, ej, "dentro", lambda s, v: np.where(v > 0, v * (1 + .10 * act * np.exp(-((s - 66) / 24) ** 2)), v))
    rec = M & (i == 6)
    if malo:
        ta.apaga(l, rec)
        for j, (x, y) in enumerate(tj.LUMBARES):
            c = tj.lugar(ej, x, y - 4.6)
            z = l.elipse(*c, 6.5, 6.5) & M
            w = np.clip(1.2 - np.hypot(l.X - c[0], l.Y - c[1]) / 6.5, 0, 1)[z]
            ta.rojo(l, z, (.55 + .45 * math.sin(b * 6 + j)) * w)
            ta.chispa(l, *tj.lugar(ej, x + 2, y - 7), 1 + 3.4 * math.exp(-((b + j * .2) % 1) * 3), (255, 92, 60))
        q0 = tj.lugar(ej, 108, 20)
        ta.flecha(l, q0[0], q0[1], -90, 17, "8a1c1c ff5a46 ffc0a8")
    else:
        ta.brillo(l, rec, act)
        ta.brillo(l, M & (i == 3), .4 * act)
        # el recto, tirante como el cable de un puente
        q = [tj.lugar(ej, x, float(np.interp(x, [28, 44, 62, 80, 98], [14.2, 15.4, 13.8, 14, 11.6]))) for x in np.linspace(28, 98, 30)]
        l.color(l.linea(q, 1.7), NEG); l.color(l.linea(q, 1.0), TEAL)
        for j in range(4):
            r = (b * .8 + j / 4) % 1
            ta.chispa(l, *tj.lugar(ej, 28 + 70 * r, 14), 1 + 4 * math.sin(r * math.pi) * act)
        if b >= 32:
            ta.tension(l, tj.lugar(ej, 36, 27), tj.lugar(ej, 94, 25), False, VERDE_L)
    transito(l, b, ej)
    return l


# ---------- Dentro del músculo: cabezas de miosina que agarran y tiran ----------
FILAS = (110, 250, 390, 530)


@lru_cache(1)
def _sarcomero():
    p = Placa(-20, -20, 380, 680, 3, 90)
    X, Y = p.X, p.Y
    p.pon(np.ones(X.shape, bool), R("1a0818 2c0e24 401632"), np.clip(.5 + .5 * p.ruido(9), 0, 1), 0)
    for y0 in FILAS:
        for sg in (-1, 1):          # actina: dos collares de cuentas trenzados, sujetos al disco Z
            for lado in (0, 1):
                for f in (0, 1):
                    for i in range(24):
                        x = 14 + i * 6.4 if lado == 0 else 346 - i * 6.4
                        if (x > 150 and lado == 0) or (x < 210 and lado == 1):
                            continue
                        y = y0 + sg * 47 + 3.6 * math.sin(i * .62 + f * math.pi)
                        q = p.elipse_(x, y, 4.5, 4.5)
                        p.pon(q, R("1c4c7a 2f86b8 6cc8e8 d0f6ff") if f else R("16406e 2872a6 56b0da b8ecfa"), np.clip(p.luz(q, 4) + .05, 0, 1), .6)
            for lado in (0, 1):
                p.conducto([(14 + 5 * k if lado == 0 else 346 - 5 * k, y0 + sg * 47 + 2.6 * math.sin(k * .8)) for k in range(27)], 1.0, R("b8860c ffd65a fff2b0"))
        q = p.forma([(52, y0), (66, y0 - 9), (180, y0 - 10.5), (294, y0 - 9), (308, y0), (294, y0 + 9), (180, y0 + 10.5), (66, y0 + 9)])
        p.fibras(q, (52, y0), (308, y0), R("4a1226 7c2038 b23a4c dc6a68 ffa894"), paso=2.6, luz=9, semilla=y0)
        for x0, x1 in ((14, 54), (306, 346)):       # titina
            p.conducto([(x0 + (x1 - x0) * k / 16, y0 + 4 * (-1) ** k * (0 < k < 16)) for k in range(17)], 1.1, R("3c7a3a 7cc85e d4f6a0"))
    for x in (8, 352):              # discos Z
        z = np.abs(X - x - 3.4 * np.sign(np.sin(Y / 7))) < 6
        p.pon(z, R("5c4a86 8f7cc0 c8b8ee f4eeff"), np.clip(.5 + .5 * np.sin(Y / 3.5), 0, 1), 1.2)
    return p


def sarcomero(t, cam):
    l = Lienzo((180, 320, 1))
    b = t / P
    f = sua(b, 22, 2) * (.75 + .25 * sua(b, 28, 2))
    te = 1.2 * f * np.sin(PY * .7 + t * 60) * (np.abs(PX - 180) > 160)       # el disco Z vibra, pero no se mueve
    ta.muestra(l, _sarcomero(), PX + te, PY)
    for j, y0 in enumerate(FILAS):
        for lado in (-1, 1):
            for n in range(5):
                x0 = 180 + lado * (38 + 21 * n)
                for sg in (-1, 1):
                    fase = (b * .5 + n * .23 + j * .31 + (sg > 0) * .5 + (lado > 0) * .13) % 1
                    if b < 22:
                        fase = .95
                    agarra = fase < .72
                    k = min(fase / .5, 1) if agarra else 1 - (fase - .72) / .28
                    # agarrada, la cabeza hace fuerza hacia el centro; suelta, vuelve a armarse
                    xc = x0 + lado * mez(12, 5, k)
                    yc = y0 + sg * (39.5 if agarra else 39.5 - 9 * math.sin((fase - .72) / .28 * math.pi))
                    a, m_ = (x0 - lado * 5, y0 + sg * 9), (x0 + lado * 2, y0 + sg * 22)
                    l.color(l.linea([a, m_, (xc, yc - sg * 5)], 3.1), NEG); l.color(l.linea([a, m_, (xc, yc - sg * 5)], 2), (240, 132, 104))
                    e = l.elipse(xc, yc - sg * 4, 7.4, 5.6)
                    l.color(l.elipse(xc, yc - sg * 4, 8.8, 7), NEG)
                    l.color(e, (255, 196, 92) if agarra else (214, 92, 88))
                    l.color(l.elipse(xc - 2, yc - sg * 4 - 2, 2.4, 1.6), (255, 240, 200))
                    if agarra and fase < .16 and b >= 22:
                        ta.chispa(l, xc, yc, 9 * (1 - fase / .16) + 1, (255, 236, 130))
    for y in (180, 460):            # tiran de los dos lados y el largo no cambia
        ta.flecha(l, 34 + 3 * math.sin(t * 20) * f, y, 0, 26 + 22 * f, "8a5a08 ffc23a fff0a0")
        ta.flecha(l, 326 - 3 * math.sin(t * 20) * f, y, 180, 26 + 22 * f, "8a5a08 ffc23a fff0a0")
    ta.polvo(l, t, (255, 220, 190), 18, 8)
    return l


def feliz(t, cam):
    l = ta.retrato(t, t / P, "feliz", SALA)
    k = sua(t / P, 42.2, .5)
    ta.rigida(l, ta.pollito(1), 196, 200 - 32 * k + 4 * math.sin(t * 9), 0, 2.0 * k + .05)     # asoma del turbante
    return l


_m = ta.Montaje(P, [(0, 5, "fuera"), (5, 14, "dentro"), (14, 16, "dolor"), (16, 17.9, "fuera"), (17.9, 21, "dentro"), (21, 32, "sarcomero"), (32, 40, "dentro"), (40, 42, "fuera"), (42, 44, "feliz"), (44, 48, "fuera")], _c,
                {"fuera": exterior, "dentro": interior, "sarcomero": sarcomero, "dolor": lambda t, c: ta.retrato(t, t / P, "dolor", SALA), "feliz": feliz},
                [(5, 14, "ANATOMÍA"), (17.9, 31.98, "FISIOLOGÍA"), (31.98, 42, "BIOMECÁNICA")], (16, 17.6), 31,
                [(120, ROJO, None), (490, ROJO, lambda t: tj.lugar(esqueleto(t / P)[0], 74, -6)), (490, GRIS, lambda t: tj.lugar(esqueleto(t / P)[0], 70, 13)),
                 (300, TEAL, None), (500, VERDE_L, None), (520, VERDE_L, None)])
escena, cartel = _m.escena, _m.cartel
