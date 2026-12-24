"""Saltos con tabla (jumpboard) en el reformer: caer con la rodilla dura o usar el cuádriceps y el tendón como resorte."""
import math
from functools import lru_cache

import numpy as np

import taller as ta
import tejidos as tj
from taller import GRIS, NEG, ROJO, TEAL, VERDE_L
from tejidos import Placa, R
from motor import *

LIENZO = (360, 640, 3)
TITULO = "¿Caés duro al saltar? Mirá tu rodilla por dentro 🦵"
DESCRIPCION = ("Caer con la rodilla casi estirada aumenta el golpe. Al doblarla, el cuádriceps frena y el tendón guarda energía para el próximo salto.\n"
               "Esquema simplificado: también amortiguan el tobillo y la cadera. Si duele, frená y consultá a un profesional.")
HASHTAGS = "#PorDentro #Pilates #Reformer #Biomecánica #Shorts"
FUENTES = ["https://pmc.ncbi.nlm.nih.gov/articles/PMC2936657", "https://pmc.ncbi.nlm.nih.gov/articles/PMC4167636", "https://pubmed.ncbi.nlm.nih.gov/21602566", "https://pmc.ncbi.nlm.nih.gov/articles/PMC3676159"]
IDEA = "Saltos con tabla (jumpboard) en reformer"
BPM = 120  # rebote: un salto cada dos golpes
P = .5
DUR = 64 * P
DROP = (44 * P, 54 * P)
CORTES = (-2, -1, DUR + 1, DUR + 2)
PULSO, CAJA, AMBIENTE = "tecla", "golpe", None
SUBIDA = (30 * P, 43 * P)
SACUDIDA = .6
_e = [(0, "cae duro", "golpe"), (1, "vuela", "resorte"), (2, "cae duro", "golpe"), (3, "vuela", "resorte"), (4, "cae duro", "golpe"), (5, "se acerca la cámara", "barrido"),
      (6, "corte: la rodilla por dentro", "corte"), (7, "vibra el hueso", "tope"), (8, "golpe directo", "golpe"), (9, "etiqueta", "tecla"), (10, "otro golpe", "golpe"), (11, "vibra", "tope"), (12, "otro golpe", "golpe"),
      (13, "sube al muslo", "soplido"), (14, "etiqueta del cuádriceps", "tecla"), (15, "chispa que se apaga", "gota"), (16, "otro golpe", "golpe"), (17, "se apaga", "gota"),
      (18, "cara de dolor", "golpe"), (19, "gotas", "gota"), (20, "rebobina", "cadena"), (21, "vuelve atrás", "cadena"), (22, "listo", "tope"),
      (23, "salta en cámara lenta", "resorte"), (24, "apoya la punta", "tecla"), (25, "el cuádriceps frena", "estirar"), (26, "se alarga frenando", "estirar"), (27, "chispa", "laser"), (28, "frena del todo", "tope"), (29, "se acerca al tendón", "barrido"),
      (30, "entramos al tendón", "corte"), (31, "fibras onduladas", "burbuja"), (32, "se estira", "estirar"), (33, "se enciende", "laser"), (34, "vuelve", "resorte"), (35, "tic", "tic"), (36, "se estira más", "estirar"), (37, "se enciende", "laser"),
      (38, "vuelve", "resorte"), (39, "tic", "tic"), (40, "se estira al máximo", "estirar"), (41, "guarda", "laser"), (42, "carga", "motor")]
_e += [(b, "cae blando y el tendón devuelve", "drop" if b == 44 else "glup") for b in range(44, 54, 2)] + [(b, "sale disparado", "resorte") for b in range(45, 54, 2)]
_e += [(54, "por fuera: salto limpio", "glup"), (55, "vuela", "resorte"), (56, "cae blando", "glup"), (57, "tilde", "magia"), (58, "cara feliz", "pop"), (59, "sopla", "suspiro"),
       (60, "se agranda", "resorte"), (61, "vuela altísimo", "aire"), (62, "cae duro otra vez", "golpe"), (63, "vuela", "resorte")]
EVENTOS = [(b * P, q, s) for b, q, s in _e]
CARTELES = [(.2 * P, 4.8 * P, ["¿SALTÁS?", "¡MI RODILLA!"]), (8.6 * P, 12.9 * P, ["GOLPE DIRECTO", "AL HUESO"]), (14 * P, 17.9 * P, ["CUÁDRICEPS", "SIN FRENAR"]),
            (24.6 * P, 28.9 * P, ["EL CUÁDRICEPS", "FRENA"]), (32 * P, 42.9 * P, ["TENDÓN:", "TU RESORTE"]), (45 * P, 53.9 * P, ["FRENA, GUARDA", "Y SALTA"])]
G, K_ = (160, 330, .88), (283, 398)
_c = [(0, *G), (4.6, *G), (5.4, 262, 392, 2.2), (6, 262, 392, 2.4), (6.01, 262, 396, 3.1), (12.6, 258, 394, 3.3), (13.6, 214, 398, 3.0), (18, 210, 398, 3.1), (18.01, 180, 320, 1), (20, 180, 320, 1), (20.01, *G), (22.9, *G),
      (23, 236, 396, 2.3), (28.6, 236, 392, 2.5), (30, 262, 370, 6), (30.01, 180, 320, 1), (44, 180, 320, 1), (44.01, 226, 394, 2.15), (54, 226, 394, 2.3), (54.01, *G), (58, *G), (58.01, 180, 320, 1), (60, 180, 320, 1), (60.01, *G), (64, *G)]
CAMARA = [(b * P, x, y, z) for b, x, y, z in _c]
SALA = lambda: ta.estudio("2b2350 382e68 473b80 574b98 6a5fb0", "2a224c", "2c1b55 52307e 9a3f8e e0607e ff9a6a ffd08a", "ffb05a ffe9b8", 21, "3a2030 57304a 7a4664 9c6280 bd86a0")


def MUSICA(k):
    p = k.p
    raiz = (0, 0, 5, 3)
    for g in range(64):
        t = g * p
        if g == 43:
            continue
        r, dentro, drop = raiz[g // 8 % 4], 6 <= g < 18 or 23 <= g < 43, 44 <= g < 58
        if g % 2 == 0:
            k.pon(t, "latido", 1.1 if drop else .7)
            k.nota(t, r, .3, .5 if drop else .36, "bajo")
        else:
            k.pon(t, "caja" if drop or g < 6 else "tic", .5)
            k.nota(t, r + 12, .16, .3 if drop else .2, "bajo")
        for j in range(4 if drop or 36 <= g < 43 else 2):
            q = j * p / (4 if drop or 36 <= g < 43 else 2)
            k.nota(t + q, r + 12 + (0, 7, 12, 10)[(g * 2 + j) % 4], .18, .2 if drop else .12)
        if drop or not dentro:
            k.pon(t + p / 2, "tic", .5)
        if g % 8 == 0:
            k.nota(t, r + 12, 8 * p * (1 if g != 40 else .35), .12, "colchon")


def ciclo(b, duro, periodo=2.0):
    """Posición del carro (dx), si el pie toca la tabla y cuánto frena el cuádriceps, a lo largo de un salto."""
    u = (b / periodo) % 1
    if duro:   # cae casi estirado y rebota corto
        if u < .3:
            return -37 + 3 * math.sin(u / .3 * math.pi), True, .1
        v = (u - .3) / .7
        return -37 - 15 * math.sin(v * math.pi), False, .05
    if u < .36:
        k = math.sin(u / .36 * math.pi / 2)
        return -38 + 46 * k, True, .35 + .65 * k
    if u < .62:
        k = (u - .36) / .26
        return 8 - 46 * k * k * (3 - 2 * k), True, 1 - .5 * k
    v = (u - .62) / .38
    return -38 - 15 * math.sin(v * math.pi), False, .15


def pose(b):
    if b < 20:
        return ciclo(b, True) + (True,)
    if b < 22.4:
        k = sua(b, 20, 2)
        return mez(ciclo(20, True)[0], -30, k), True, .1, b < 21.4
    if b < 24:
        return -38 - 15 * math.sin(sua(b, 22.6, 1.4) * math.pi), not 22.6 < b < 24, .15, False
    if b < 30:
        k = 1 - math.exp(-(b - 24) * .75)
        return -38 + 46 * k, True, .4 + .6 * k, False
    if b < 44:
        return 8, True, .9, False
    if b < 60:
        return ciclo(b - 44, False) + (False,)
    if b < 62:   # el último salto, exagerado
        v = (b - 60) / 2
        return (-38 + 46 * math.sin(v / .3 * math.pi) if v < .3 else -38 - 17 * math.sin((v - .3) / .7 * math.pi)), v < .3, .3, False
    return ciclo(b, True) + (True,)


def esqueleto(b):
    dx, toca, act, malo = pose(b)
    S, H_ = (92 + dx, 430), (192 + dx, 421)
    if toca:
        F, ang = (305, 398), -90
    else:       # en el aire: la pierna sigue al cuerpo y la punta se estira
        k = min((-38 - dx) / 15, 1)
        F, ang = (305 - 13 * k + (dx + 38) * .25, 398), -90 + 26 * k
    d = math.dist(H_, F)
    if d > 153.4:
        F = (H_[0] + (F[0] - H_[0]) * 153.4 / d, H_[1] + (F[1] - H_[1]) * 153.4 / d)
        d = 153.4
    q = (78 ** 2 - 76 ** 2 + d * d) / (2 * d)
    z = math.sqrt(max(78 ** 2 - q * q, 0))
    ux, uy = (F[0] - H_[0]) / d, (F[1] - H_[1]) / d
    return tj.eje(S, H_, (H_[0] + ux * q + uy * z, H_[1] + uy * q - ux * z), F, 1.5), F, ang, dx, toca, act, malo


@lru_cache(1)
def tabla():
    """Tabla de salto acolchada, vertical, en la punta del reformer."""
    p = Placa(300, 320, 372, 490, 3, 8)
    X, Y = p.X, p.Y
    met, tel = R(ta.MAT["aluminio"][0]), R("5c1440 98265f d64a86 ff83ac ffb7cd")
    p.pon(p.poli([(330, 400), (336, 400), (356, 484), (346, 484)]), met, np.clip(1 - (X - 330) / 30, 0, 1), .9)
    p.pon((X > 326) & (X < 333) & (Y > 330) & (Y < 484), met, np.clip(1 - (X - 326) / 8, 0, 1), .9)
    q = p.forma([(319, 334), (323, 329), (328, 333), (328.6, 400), (328, 468), (323, 473), (319, 467), (318.4, 400)])
    p.pon(q, tel, np.clip(p.luz(q, 5) + .05 + .08 * (p.ruido(1) - .5), 0, 1), .9)
    p.pon(q & (np.abs(X - 323.6) < .5) & (Y % 5 < 3), tel, 1, 0)
    for y in (366, 434):
        p.pon(q & (np.abs(Y - y) < .6), tel, .05, 0)
    return p


def maquina(l, dx, oscuro=False):
    k = dict(tono=ta.noche) if oscuro else {}
    ta.tj.pega(l, "fondo", _marco, **k)
    ta.resortes(l, 214 + dx, 336, 3, oscuro)
    with ta.corrido(l, dx):
        tj.pega(l, "fondo", ta.carro, **k)
    tj.pega(l, "fondo", tabla, **k)


@lru_cache(1)
def _marco():
    return ta.bastidor("aluminio", -46, 358)


def brazo(l):
    ta.lamina(l, ta.eje_libre([(98, 431), (120, 438), (142, 440.5), (166, 441), (186, 441)], 108), "brazo")


def golpe(l, b, x, y, k):
    """Onda del impacto sobre la tabla."""
    r = 8 + 34 * k
    m = (np.abs(np.hypot((l.X - x) * 1.6, l.Y - y) - r) < 2.6 * (1 - k)) & (l.X < 318)
    l.color(m, (255, 236, 150))
    for i in range(5):
        a = 110 + i * 35
        q = ta.tj_polar((x, y), a, 10 + 30 * k)
        l.color(l.elipse(*q, 2.6 * (1 - k) + .4), (255, 250, 220))


def exterior(t, cam):
    l = Lienzo(cam)
    b = t / P
    ej, F, ang, dx, toca, act, malo = esqueleto(b)
    tj.pega(l, "fondo", SALA_)
    maquina(l, dx)
    tj.pega(l, "pie", (False,), *F, ang)
    ta.lamina(l, ej, "piel")
    if malo:
        k = math.exp(-(b % 2) * 1.5)
        x, y = tj.lugar(ej, 177, 0)
        z = l.elipse(x, y, 15 + 4 * k, 13 + 4 * k)
        m = z & (l.a.astype(int) @ [1, 0, -1] > 40)
        ta.rojo(l, m, .35 + .65 * k)
        ta.punzada(l, x, y, b / 2, .9)
    u = (b % 2) / .9
    if u < 1 and (b < 6 or b >= 54) and toca:
        golpe(l, b, 316, 398, u)
    an = "dolor" if malo else "foco" if b < 54 else "feliz"
    with ta.corrido(l, dx):
        tj.pega(l, "cara", (an, 0), 60 + (math.sin(t * 40) if malo else 0), 420, -84 + 3 * math.sin(b * math.pi), .9)
        brazo(l)
        if malo:
            ta.gotas(l, 66, 404, b)
    if not toca:   # líneas de velocidad
        for i in range(5):
            y = 372 + i * 13
            l.color(l.caja(228 + dx + i % 2 * 12, y, 250 + dx + i % 2 * 12, y + 1.3), (255, 255, 255))
    if 57 <= b < 58:
        k = sua(b, 57, .3)
        for i in range(8):
            q = ta.tj_polar((180, 360), i * 45 + 20, 40 + 50 * k)
            ta.chispa(l, *q, 6 * (1.2 - k) + 1, VERDE_L)
    ta.polvo(l, t, (240, 210, 255), 30, 5)
    return l


@lru_cache(1)
def SALA_():
    return SALA()


def interior(t, cam):
    b = t / P
    ej, F, ang, dx, toca, act, malo = esqueleto(b)
    if malo and toca:   # el hueso tiembla con el golpe
        f = math.exp(-(b % 2) * 5) * 1.8
        cam = (cam[0] + f * math.sin(t * 95), cam[1] + f * math.cos(t * 80), cam[2])
    l = Lienzo(cam)
    ta.fondo_corte(l, t)
    maquina(l, dx, True)
    tj.pega(l, "pie", (True,), *F, ang)
    f = .16 * act

    def bulto(s, v):
        z = np.exp(-((s - 142) / 20) ** 2)
        return np.where(v > 0, v / (1 + f * z), v)
    m, i, s, v = ta.lamina(l, ej, "dentro", bulto)
    qua = m & (i == 9)
    if malo:
        ta.apaga(l, qua)
        k = math.exp(-(b % 2) * 1.4)
        z = m & (((s - 178.6) / 9) ** 2 + ((v + .5) / 9) ** 2 < 1)
        w = (1 - ((s - 178.6) / 9) ** 2 - ((v + .5) / 9) ** 2)[z].clip(0, 1) ** .6
        ta.rojo(l, z, (.3 + .7 * k) * w)
        # la onda del golpe sube por la tibia y el fémur
        d = (b % 2)
        if d < .9:
            c = 250 - 150 * d / .9
            h = m & (i == 1) & (np.abs(s - c) < 5)
            l.a[h] = np.clip(l.a[h] * .4 + [160, 150, 120], 0, 255).astype(np.uint8)
        for q in (-4.4, 0, 4.4):
            ta.chispa(l, *tj.lugar(ej, 178.6, q), 1.2 + 4 * k, (255, 92, 60))
    else:
        onda = np.clip(np.sin(s[qua] * .5 + t * 12) * 2 - 1, 0, 1)
        ta.brillo(l, qua, act * (.45 + .55 * math.exp(-(b % 1) * 2)))
        ta.brillo(l, qua, onda * act, (20, 66, 60), .05)
        ten = m & (((s > 166) & (s < 172)) | ((s > 177) & (s < 190))) & (v > 5) & (l.a.min(-1) > 120)
        ta.brillo(l, ten, act, (-40, 30, 20), 0)
        if toca:   # el tendón, tirante
            for a0, a1 in ((166, 172), (178, 188)):
                q = [tj.lugar(ej, z, 9.2 - .35 * max(z - 180, 0)) for z in np.linspace(a0, a1, 5)]
                l.color(l.linea(q, .5 + .5 * act), TEAL)
    if 44 <= b < 54 or 24 <= b < 30:
        u = (b % 2) / 2 if b >= 44 else .1
        frena = u < .36
        if u < .62:   # al frenar se alarga; al saltar se acorta
            k = 6 * math.sin(min(u / .3, 1) * math.pi / 2)
            ta.tension(l, tj.lugar(ej, 122 - k * frena, 27), tj.lugar(ej, 158 + k * frena, 25), frena, (255, 150, 84) if frena else VERDE_L)
    return l


# ---------- Dentro del tendón: colágeno ondulado que se estira ----------
@lru_cache(1)
def _colageno():
    p = Placa(-60, -60, 420, 760, 2, 23)
    X, Y = p.X, p.Y
    p.pon(np.ones(X.shape, bool), R("0c1230 16204a"), p.ruido(4), 0)
    n1, n2 = p.ruido(10, 1), p.ruido(1.1, 2)
    paso = 34
    for i in range(-1, 14):
        cx = -60 + (i + .5) * paso
        u = (X - cx) / (paso / 2 - 2)
        m = np.abs(u) < 1
        red = np.sqrt(np.clip(1 - u ** 2, 0, 1))
        hilo = np.abs((u * 4.5 + .5 * n1 * 3) % 1 - .5) * 2
        banda = np.abs((Y / 9 + i * .31) % 1 - .5) * 2      # bandas del colágeno
        v = .10 + .58 * red + .20 * (hilo - .5) + .10 * (banda > .55) + .14 * (n2 - .5) - .16 * (u > .5) - .3 * (hilo < .1)
        p.pon(m, R("3a4274 6a76a8 9ba8d0 c8d3ee eef4ff ffffff"), np.clip(v, 0, 1), 1)
        rg = np.random.default_rng(i + 70)
        for y in np.arange(-40, 760, 96):   # células del tendón, finitas entre los haces
            y += rg.uniform(-30, 30)
            q = p.elipse_(cx + paso / 2, y, 3.2, 15)
            p.pon(q, R("43206a 7540a4 ae78d6 e2c4f6"), np.clip(p.luz(q, 3.4), 0, 1), .7)
            p.pon(p.elipse_(cx + paso / 2, y, 1.3, 5), R("2c1248"), 0, 0)
    return p


def tirones(b):
    """Estiramiento del tendón: tres tirones, cada uno más fuerte; el último queda cargado."""
    if b < 32:
        return .04 * math.sin(b * math.pi)
    for ini, f in ((32, .5), (36, .75)):
        if ini <= b < ini + 4:
            return f * sua(b, ini, 1.5) if b < ini + 2 else f * (1 - sua(b, ini + 2, .3)) - .10 * math.exp(-(b - ini - 2) * 2.5) * math.sin((b - ini - 2) * 9)
    return sua(b, 40, 2) + .015 * math.sin(b * 40)


def tendon(t, cam):
    l = Lienzo((180, 320, 1))
    b = t / P
    e = tirones(b)
    y = (PY - 320) / (1 + .22 * e) + 320
    onda = 13 * max(1 - e, 0) * np.sin(y / 27 + .5 * np.sin(PX / 60))   # el rizo se plancha al estirarse
    m = ta.muestra(l, _colageno(), (PX - 180) * (1 + .12 * e) + 180 + onda, y, .80 + .22 * max(e, 0))
    if e > .05:   # energía guardada
        g = np.clip(np.sin(PY / 24 - t * 9 + np.floor((PX + onda) / 34) * 1.7) * 2.2 - 1.2, 0, 1) * min(e, 1)
        l.a = np.clip(l.a * (1 - .30 * g[..., None]) + np.array(TEAL) * .42 * g[..., None], 0, 255).astype(np.uint8)
    # medidor de energía
    x0, y0, y1 = 322, 130, 420
    l.color(l.caja(x0 - 3, y0 - 3, x0 + 17, y1 + 3), NEG); l.color(l.caja(x0 - 1, y0 - 1, x0 + 15, y1 + 1), (210, 222, 240)); l.color(l.caja(x0 + 1, y0 + 1, x0 + 13, y1 - 1), (16, 20, 40))
    h = y1 - 1 - (y1 - y0 - 2) * max(min(e, 1), .02)
    q = l.caja(x0 + 1, h, x0 + 13, y1 - 1)
    l.pinta(q, C("1c7a68 6ef0d8 d6fff4") if e < .9 else C("b0481c ffb13a fff0a0"), np.clip(.4 + .5 * np.sin(PY / 5 - t * 8), 0, 1), False)
    for y in range(y0 + 40, y1, 48):
        l.color(l.caja(x0 + 9, y, x0 + 13, y + 2), (210, 222, 240))
    s = (b - 34) % 4   # al soltar, sale disparada
    if b >= 34 and s < .7 and b < 40:
        for i in range(12):
            q = ta.tj_polar((180, 300), i * 30 + 8, 30 + 230 * s)
            ta.chispa(l, *q, 11 * (1 - s) + 1)
    for sg, yy in ((1, 118), (-1, 408)):   # quién tira
        k = 6 * max(e, 0)
        ta.flecha(l, 180, yy + 16 * (sg > 0) - sg * k, 90 if sg > 0 else -90, 34, "1c7a68 6ef0d8 d6fff4")
    ta.polvo(l, t, (190, 220, 255), 24, 10)
    return l


_m = ta.Montaje(P, [(0, 6, "fuera"), (6, 18, "dentro"), (18, 20, "dolor"), (20, 22.9, "fuera"), (22.9, 30, "dentro"), (30, 44, "tendon"), (44, 54, "dentro"), (54, 58, "fuera"), (58, 60, "feliz"), (60, 64, "fuera")], _c,
                {"fuera": exterior, "dentro": interior, "tendon": tendon, "dolor": lambda t, c: ta.retrato(t, t / P, "dolor", SALA_), "feliz": lambda t, c: ta.retrato(t, t / P, "feliz", SALA_)},
                [(6, 18, "ANATOMÍA"), (22.9, 43.98, "FISIOLOGÍA"), (43.98, 58, "BIOMECÁNICA")], (20, 22.4), 43,
                [(150, ROJO, None), (478, ROJO, lambda t: tj.lugar(esqueleto(t / P)[0], 178.6, 0)), (478, GRIS, lambda t: tj.lugar(esqueleto(t / P)[0], 140, 10)),
                 (478, TEAL, lambda t: tj.lugar(esqueleto(t / P)[0], 140, 11)), (488, TEAL, None), (488, VERDE_L, None)])
escena, cartel = _m.escena, _m.cartel
