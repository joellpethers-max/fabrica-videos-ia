"""Footwork en reformer: anatomía del muslo, sarcómero que empuja y frena, y la rótula como palanca. Compás de 4 a 96 BPM."""
import math

import numpy as np

from anatomia import *
from cuerpo import *
from motor import *

IDEA = "Pilates reformer: footwork"
TITULO = "Footwork: tu error está en la VUELTA 🦵"
DESCRIPCION = ("El cuádriceps se acorta para empujar (concéntrica) y se alarga frenando para volver (excéntrica), con ayuda de la titina. La rótula le da más palanca. Si soltás, el carro choca.\n"
               "Esquema simplificado. Las cuentas son una guía: tu instructor puede marcarte otro ritmo. Si te duele, pará y consultá.")
HASHTAGS = "#PorDentro #PilatesReformer #Pilates #Biomecanica #Shorts"
FUENTES = ["https://www.clucklabs.com/exercises/pilates-reformer-footwork/", "https://www.dcpilates.net/blogs/mastering-footwork-on-the-reformer/",
           "https://www.ncbi.nlm.nih.gov/books/NBK537140/", "https://pmc.ncbi.nlm.nih.gov/articles/PMC6189250", "https://pubmed.ncbi.nlm.nih.gov/30137819/",
           "https://inspiredacademy.com.au/repertoire/reformer-pilates-parallel-toes/"]
BPM = 96
P = 60 / BPM
DUR = 42.5
DROP = (52 * P, 64 * P)
CORTES = (5 * P, 6.8 * P, 63 * P, 64 * P)
SUBIDA = (44 * P, 51 * P)
Q = 20  # golpes que ocupan las escenas de anatomía, fisiología y palanca
AMBIENTE = None

_e = [(0, "Pipo empuja de golpe", "soplido"), (1, "el resorte lo devuelve", "resorte"), (2, "¡choca contra el tope!", "golpe"), (3, "queda temblando", "metal"),
      (4, "zoom a la pierna", "barrido"), (5, "se encienden los rayos X", "zap"), (7, "llega la cuadrilla", "pop")]
for _c in (8, 12, 16, 20, 32, 36, 40):  # una repetición: empuja en 1, vuelve en 3
    _e += [(_c, "la cuadrilla tira y el carro sale", "drop" if _c == 32 else "soplido"), (_c + 1, "frena: 1", "engranaje"), (_c + 2, "frena: 2", "engranaje"), (_c + 3, "frena: 3", "engranaje")]
_e += [(24, "traba la rodilla", "tope"), (25, "tiembla", "tic"), (26, "la afloja", "campana"), (27, "vuelve", "engranaje"),
       (28, "levanta la pelvis", "tope"), (29, "se arquea", "tic"), (30, "la apoya", "campana"),
       (43, "el carro llega suave", "clic"), (44, "volvemos a la sala", "corte"), (45, "Pipo contento", "magia"), (47, "toma aire", "aire")]
_n = [(8, "aparece la rótula", "tecla"), (9, "se dobla la rodilla", "tic"), (10, "crecen los vastos", "estirar"), (11, "late", "tic"), (12, "crece el recto femoral", "estirar"), (13, "late", "tic"),
      (14, "tendón rotuliano", "tecla"), (15, "se estira", "tic"), (16, "crecen los isquiotibiales", "estirar"), (17, "late", "tic"), (18, "crece el glúteo mayor", "estirar"), (19, "late", "latido"),
      (20, "entramos a la fibra", "soplido"), (21, "llega la orden del nervio", "zap"), (22, "sale el calcio", "burbuja"), (23, "se destapa la actina", "burbuja")]
_n += [(24 + i, "los remeros tiran: se acorta", "engranaje") for i in range(4)] + [(28 + i, "agarran mientras se alarga", "resorte" if i % 2 else "tope") for i in range(6)]
_n += [(34, "empuja", "engranaje"), (35, "frena", "tope"), (36, "palanca corta sin rótula", "metal"), (37, "se mide", "tecla"), (38, "aparece la rótula: más palanca", "campana"), (39, "se mide", "tecla"),
       (40, "tira el cuádriceps", "palanca"), (41, "responde el resorte", "resorte"), (42, "gira la rodilla", "engranaje"), (43, "vuelve", "engranaje")]
EVENTOS = [(b * P, q, s) for b, q, s in _n] + [((b if b < 8 else b + Q) * P, q, s) for b, q, s in _e if b != 31 and not (b == 43 and s == "engranaje") and not 8 <= b < 24]
CARTELES = [
    (2.2 * P, 5 * P, ["¿POR QUÉ", "CHOCA?"]),
    (24 * P, 27.7 * P, ["SE ACORTA:", "EMPUJA"]),
    (28 * P, 33.8 * P, ["SE ALARGA:", "FRENA"]),
    (37.5 * P, 43.6 * P, ["LA RÓTULA", "DA PALANCA"]),
    (44 * P, 47.6 * P, ["NO TRABES", "LA RODILLA"]),
    (48 * P, 50.8 * P, ["PELVIS QUIETA"]),
]
CAMARA = [(0, 135, 262, .97), (3.8 * P, 135, 262, .97), (5.5 * P, 190, 325, 1.7), (6 * P, 190, 325, 1.7), (7.4 * P, 135, 240, 1), (44 * P, 135, 240, 1), (50 * P, 137, 244, 1.05),
          (52 * P, 135, 240, 1), (63 * P, 135, 240, 1), (64.5 * P, 135, 262, .97), (DUR, 135, 262, .97)]
BIEN = (8, 12, 16, 20, 32, 36, 40)


def MUSICA(k):
    """Canto de trabajo: golpe grave al empujar y tres notas que bajan al frenar. Adentro de la fibra la música se vacía y late."""
    p, linea = k.p, [0, 0, 5, 3, 0, 0, -2, -5, 0, 0, 3, 5, 0, 0, 3, 5, 0]
    for c in range(17):
        t0, r = c * 4 * p, linea[c]
        if c < 2:
            if c:
                k.nota(t0, r, 4 * p, .3, "bajo")
            for g in range(4):
                k.pon(t0 + g * p, "tic", .5)
            continue
        if c == 16:
            for i, n in enumerate((0, 7, 12)):
                k.nota(t0 + i * p, n, .5, .25)
            continue
        if c < 5:  # anatomía: cada pieza suma una nota
            k.nota(t0, r, p * 1.9, .5, "bajo")
            k.nota(t0 + 2 * p, r + 7, p * 1.9, .4, "bajo")
            for g in range(4):
                k.nota(t0 + g * p, r + 12 + (0, 7, 3, 10)[g], .4, .2)
                k.pon(t0 + (g + .5) * p, "tic", .5)
            continue
        if c < 9:  # fisiología: latido y colchón
            k.nota(t0, 0, 4 * p, .3, "colchon")
            k.nota(t0, 7, 4 * p, .16, "colchon")
            for g in range(4):
                k.pon(t0 + g * p, "latido", .75)
                k.pon(t0 + (g + .35) * p, "latido", .3)
                if c != 5:
                    k.nota(t0 + g * p, (0, 3, 7, 12)[g] if c == 6 else (12, 8, 5, 3)[g], .35, .24)
            continue
        fuerte = c >= 13
        k.pon(t0, "golpe", .75 if fuerte else .5)
        k.nota(t0, r, p * .95, .62, "bajo")
        for g in range(1, 4):
            if c == 12 and g == 3:
                break
            k.nota(t0 + g * p, r + (12, 10, 7, 5)[g], p * .8, .3, "bajo")
            k.pon(t0 + g * p, "caja", .5 if g == 2 else .18)
            k.pon(t0 + (g + .5) * p, "tic", .6)
            if fuerte:
                k.nota(t0 + g * p, r + (0, 12, 10, 7)[g], .4, .26)
                k.nota(t0 + (g + .5) * p, r + (0, 7, 5, 3)[g], .3, .16)
        if fuerte:
            k.pon(t0 + 2.5 * p, "latido", .7)
            k.nota(t0, r + 12, 3.8 * p, .12, "colchon")


def estado(t):
    """(e, traba, pelvis): extensión de 0 a 1, rodilla trabada y pelvis levantada."""
    b = t / P
    if b < 4:
        return (sua(b, 0, .9) if b < 1.3 else 1 - sua(b, 1.3, .7)), 0, 0
    for c in BIEN:
        if c <= b < c + 4:
            q = b - c
            return (sua(q, 0, .8) if q < 1 else 1 - sum(sua(q, 1 + i, .85) for i in range(3)) / 3), 0, 0
    if 24 <= b < 28:
        return (sua(b, 24, .5) if b < 27 else 1 - sua(b, 27, .9)), sua(b, 24.3, .3) * (1 - sua(b, 26, .3)), 0
    if 28 <= b < 32:
        return 0, 0, sua(b, 28, .3) * (1 - sua(b, 30, .3))
    return 0, 0, 0


def pose(t, e_=None):
    e, traba, pel = estado(t)
    e = e if e_ is None else e_
    b = t / P
    x0 = mez(109, 66 - 2 * traba, e)
    if 2 <= b < 3.2:
        x0 += 5 * math.exp(-(b - 2) * 4) * math.sin((b - 2) * 40)
    ho, ca = (x0 + 42, TOPE - 12), (x0 + 94, TOPE - 11 - 13 * pel)
    to, pu = (238, 333), (244, 317)
    ro = ik(ca, to, MUSLO, PIERNA)
    if traba:
        ro = (ro[0], mez(ro[1], (ca[1] + to[1]) / 2 + 7, traba))
    q = dict(hombro=ho, cadera=ca, rodilla=ro, tobillo=to, punta=pu, codo=(x0 + 62, TOPE - 7), mano=(x0 + 82, TOPE - 5), comba=1 + 8 * pel, cabeza=(x0 + 19, TOPE - 19, -90),
             gluteo=(ca[0] - 2, ca[1] + 6))
    return x0, e, q


def rodilla_lupa(s, t, e, traba):
    """La rodilla por dentro: la cuadrilla tira de la cuerda (cuádriceps) que pasa sobre la rótula."""
    b = t / P
    k = (158, 176)
    ang = mez(-72, 17, e) + 24 * traba
    c, d = polar(k, 207, 92), polar(k, ang, 92)
    s.pinta(s.linea([c, k], [21, 17]), C("1b2468 27348c"), .4, False)
    s.pinta(s.linea([k, d], [17, 14]), C("1b2468 27348c"), .4, False)
    hueso(s, k, d, 6.5)
    hueso(s, c, k, 7.5)
    s.pinta(s.elipse(*k, 11), HUESO, .9)
    med = math.radians((207 + ang) / 2)
    rot = (k[0] + 17 * math.cos(med), k[1] - 17 * math.sin(med))
    ins = polar(polar(k, ang, 26), ang + 90, 9)
    empuja = any(q <= b < q + 1 for q in BIEN) or 24 <= b < 26
    frena = any(q + 1 <= b < q + 4 for q in BIEN) or 27 <= b < 28
    pos = "tira" if empuja else "frena" if frena else "espera"
    manos = []
    for i in range(3):
        r = 28 + i * 19 + 9 * e
        x, y = polar(polar(k, 207, r), 117, 9)
        manos.append(mini(s, x, y, t, i, pos, -1, (ROSA, LATON, AGUA)[i]))
    cuerda(s, [manos[2], manos[0], rot, ins], (255, 120, 90) if frena else (255, 214, 110))
    s.pinta(s.elipse(*rot, 7.5, 8), HUESO, 1)
    if traba > .3:
        for i in range(6):
            a = i * 60 + t * 200
            s.color(s.linea([polar(k, a, 15), polar(k, a, 21 + 3 * math.sin(t * 40))], 1.4), (255, 96, 84))
    # flecha del resorte
    if frena or empuja:
        x, y = polar(k, ang, 47)
        s1 = -1 if frena else 1
        a2 = ang + 90 * s1
        p1, p2 = polar((x, y), a2, 12), polar((x, y), a2, 27)
        col = (255, 178, 46) if frena else (162, 240, 191)
        s.color(s.linea([p1, p2], 1.8), col)
        s.color(s.poli([polar(p2, a2, 8), polar(p2, a2 + 90, 6), polar(p2, a2 - 90, 6)]), col)


def muslo(l, t, e, act, capa, rotula=1.0, opaco=1.0):
    """Primer plano: pelvis, fémur, rótula, tibia y los músculos que mueven la rodilla."""
    h = (50, 350)
    a1, a2 = mez(60, 17, e), -mez(38, 12, e)
    k = polar(h, a1, 148)
    to = polar(k, a2, 150)
    silueta(l, [(-30, 356), h, polar(h, a1, 74), k, polar(k, a2, 60), to], [54, 54, 45, 31, 29, 20])
    med = (a1 + 180 + a2) / 2
    ro = polar(k, med, 25)
    tub = polar(polar(k, a2, 32), a2 + 90, 12)
    atras = lambda q, ang, d: polar(q, ang - 90, d)
    # músculos de atrás
    vientre(l, (50, 382), atras(polar(h, a1, 84), a1, 46), atras(polar(k, a2, 26), a2, 11), 17, act.get("isquios", .1), capa("isquios"), opaco)
    vientre(l, atras(polar(k, a1, -12), a1, 12), atras(polar(k, a2, 50), a2, 30), polar(to, a2, -6), 11, act.get("isquios", .1) * .8, capa("isquios"), opaco)
    # huesos
    l.pinta(l.poli([(2, 316), (24, 306), (48, 318), (68, 340), (66, 366), (56, 388), (36, 388), (22, 372), (0, 356)]), HUESO, np.clip(.95 - (l.Y - 306) / 120, 0, 1))
    l.pinta(l.elipse(44, 376, 6, 5), PIEL, .3)
    pe = atras(polar(k, a2, 16), a2, 15)
    hueso_largo(l, pe, atras(to, a2, 9), 3.2)
    hueso_largo(l, k, to, 8, (2.1, 1.5))
    hueso_largo(l, h, k, 9, (1.5, 2))
    l.pinta(l.elipse(*h, 14.5), HUESO, .95)
    l.color(l.elipse(*k, 17) & ~l.elipse(*k, 15.4), (143, 139, 184))
    # cuádriceps
    vientre(l, polar(h, a1, 30), polar(polar(h, a1, 84), a1 + 90, 38), ro, 15, act.get("cuadriceps", .1), capa("vastos"), opaco)
    vientre(l, (36, 318), polar(polar(h, a1, 70), a1 + 90, 64), ro, 13, act.get("cuadriceps", .1), capa("recto"), opaco)
    vientre(l, (2, 362), (42, 418), atras(polar(h, a1, 52), a1, 6), 20, act.get("gluteo", .1), capa("gluteo"), opaco)
    if rotula > .1:
        l.pinta(l.linea([ro, tub], 3.6), TENDON, .85)
        l.pinta(l.elipse(*ro, 11 * rotula, 11 * rotula), HUESO, np.clip(1 - (l.Y - ro[1] + 8) / 40, 0, 1))
    return h, k, to, ro, tub, a1, a2


def anatomia(t):
    l = Lienzo((135, 240, 1))
    b = t / P
    fondo_rx(l, t, P)
    e = .2 - .2 * math.cos((b - 8) * math.pi / 6)
    inicio = {"vastos": 10, "recto": 12, "isquios": 16, "gluteo": 18}
    late = lambda n: .35 + .55 * math.exp(-((b - inicio[n]) % 2) * 1.6) if b >= inicio[n] else 0
    h, k, to, ro, tub, a1, a2 = muslo(l, t, e, {"cuadriceps": max(late("vastos"), late("recto")), "isquios": late("isquios"), "gluteo": late("gluteo")}, lambda n: sua(b, inicio[n], .5))
    for ini, fin, nom, pt, lug, c in ((8, 14, "RÓTULA", ro, (222, 172), CELESTE_T), (8.5, 12, "FÉMUR", polar(h, a1, 66), (52, 190), CELESTE_T), (10, 20, "VASTOS", polar(polar(h, a1, 92), a1 + 90, 20), (124, 150), NARANJA_T),
                                      (12, 20, "RECTO FEMORAL", polar(polar(h, a1, 66), a1 + 90, 34), (62, 184), NARANJA_T), (14, 20, "TENDÓN ROTULIANO", polar(tub, a2 + 90, 3), (200, 196), CELESTE_T),
                                      (16, 20, "ISQUIOTIBIALES", polar(polar(h, a1, 84), a1 - 90, 25), (196, 398), NARANJA_T), (18, 20, "GLÚTEO MAYOR", (40, 387), (70, 440), NARANJA_T)):
        if ini <= b < fin:
            etiqueta(l, nom, pt, lug, sua(b, ini, .3), c)
    capitulo(l, 1, "ANATOMÍA", sua(b, 8, .4))
    return l


def corto(b):
    """Cuánto está acortado el sarcómero en cada golpe."""
    if b < 28:
        return escalones(b, 24, 28, 0, 1, 1)
    if b < 34:
        return 1 - escalones(b, 28, 34, 0, 1, 1)
    return sua(b, 34, .8) - sua(b, 35, .9)


def fisiologia(t):
    l = Lienzo((135, 240, 1))
    b = t / P
    c = corto(b)
    frena = 28 <= b < 34 or b >= 35
    fondo_fibra(l, t, c)
    act = sua(b, 23, .5)
    if b < 24:  # la orden del nervio
        impulso(l, ((8, 150), (60, 150), (108, 186)), t, P, CELESTE_T, b >= 21)
        l.pinta(l.elipse(112, 190, 9, 6), LATON, .7)
        etiqueta(l, "NERVIO", (52, 157), (46, 178), sua(b, 21, .3))
    L = fibra(l, 135, 262, c, act, t, P, 1, sua(b, 22, 1.4), frena)
    if b < 24:
        etiqueta(l, "CALCIO", (135 - L + 14, 214), (208, 178), sua(b, 22, .3), (255, 229, 60))
    elif b < 28:
        etiqueta(l, "MIOSINA", (135, 262), (135, 168), 1, (255, 150, 200))
        etiqueta(l, "ACTINA", (135 - L + 18, 217), (44, 182), 1)
        for d in (-1, 1):
            flecha(l, (135 + d * (L + 14), 262), 90 + 90 * d, 12 + 5 * math.exp(-(b % 1) * 4), VERDE_T, 3)
    else:
        etiqueta(l, "TITINA", (135 + 50 + (L - 50) / 2, 232), (218, 180), 1, (226, 214, 255))
        etiqueta(l, "AGARRE", (135 - 25, 222), (60, 180), 1, NARANJA_T)
        if b < 34 or b >= 35:
            for d in (-1, 1):
                flecha(l, (135 + d * (L + 2), 335), 90 - 90 * d, 10 + 5 * math.exp(-(b % 1) * 4), ROJO_T, 3)
    capitulo(l, 2, "FISIOLOGÍA", sua(b, 20.6, .4))
    q = "EXCÉNTRICA" if frena else "CONCÉNTRICA"
    if b >= 24:
        texto(l, 135, 347, q, 15, ROJO_T if frena else VERDE_T)

    def chico(cam):
        s = Lienzo(cam)
        fondo_rx(s, 0, P)
        x0, _, qz = pose(0, c * .95)
        camilla(s, x0, t, True, .2 + .7 * c)
        hombrera(s, x0, True)
        cuerpo(s, qz, t, True, {"cuadriceps": .2 + .8 * act, "gluteo": .6 * act}, "fuerza" if b >= 24 and not frena else "normal")
        return s
    ventana(l, chico, 45, 364, 225, 446, (140, 338, .7))
    return l


def palanca(t):
    l = Lienzo((135, 240, 1))
    b = t / P
    fondo_rx(l, t, P)
    e = .25 if b < 40 else .25 + .45 * (sua(b, 40, 1) - sua(b, 41.2, 2.6))
    r = sua(b, 38, .35)
    h, k, to, ro, tub, a1, a2 = muslo(l, t, e, {"cuadriceps": .9 if b >= 40 else .5}, lambda n: 1.0 if n in ("vastos", "recto") else 0, r, .4)
    # línea por donde tira el tendón y distancia al eje de la rodilla
    med = (a1 + 180 + a2) / 2
    dist = mez(13, 33, r)
    pt = polar(k, med, dist)
    c = VERDE_T if r > .5 else ROJO_T
    q1, q2 = polar(pt, med + 90, 60), polar(pt, med - 90, 60)
    l.color(l.linea([q1, q2], 1) & ((l.X + l.Y) % 6 < 3.5), (255, 229, 60))
    l.color(l.linea([k, pt], 3.6), BORDE)
    l.color(l.linea([k, pt], 2.4), c)
    l.color(l.elipse(*k, 5), BORDE); l.color(l.elipse(*k, 3.6), (255, 255, 255))
    etiqueta(l, "EJE", k, (150, 330), 1)
    etiqueta(l, "PALANCA LARGA" if r > .5 else "SIN RÓTULA", polar(k, med, dist * .6), (206, 166) if r > .5 else (200, 172), 1, c)
    if b >= 40:
        x = polar(polar(h, a1, 100), a1 + 90, 30)
        flecha(l, x, a1 + 180, 34 + 6 * math.sin(t * 9), ROJO_T, 4)
        etiqueta(l, "TIRA EL MÚSCULO", polar(x, a1 + 180, 30), (72, 190), 1, ROJO_T)
        y = (min(to[0], 236), to[1] if to[0] < 236 else mez(k[1], to[1], (236 - k[0]) / (to[0] - k[0])))
        flecha(l, (y[0] + 8, y[1] + 24), 180 + a2 * -1 - 20, 34, NARANJA_T, 4)
        etiqueta(l, "RESORTE", (y[0] - 10, y[1] + 28), (212, 410), 1, NARANJA_T)
    texto(l, 104, 440, "GIRO = FUERZA × DISTANCIA", 12, (255, 255, 255))
    capitulo(l, 3, "BIOMECÁNICA", sua(b, 36, .4))
    return l


def dentro(t, cam):
    b = t / P
    if 8 <= b < 20:
        return anatomia(t)
    if 20 <= b < 36:
        l = fisiologia(t)
        if b < 21:
            entra(l, anatomia(19.99 * P), t, 20 * P, .8 * P, 95, 250)
        return l
    if 36 <= b < 44:
        return palanca(t)
    return completo(t - Q * P if b >= 44 else t, cam)


def completo(t, cam):
    l = Lienzo(cam)
    b = t / P
    ts = 31 * P if 31 <= b < 32 else t
    fondo_rx(l, ts, P)
    x0, e, q = pose(ts)
    _, traba, pel = estado(ts)
    camilla(l, x0, ts, True, .2 + .75 * e)
    hombrera(l, x0, True)
    en = next((b - c for c in BIEN if c <= b < c + 4), None)
    f = .15 if en is None else (1 if en < 1 else .72)
    if traba > .2:
        f = .1
    animo = "panico" if traba > .3 or pel > .3 else ("fuerza" if en is not None and en < 1 else "feliz" if b >= 32 or 26 <= b < 28 or 30.3 <= b < 31 else "normal")
    cuerpo(l, q, ts, True, {"cuadriceps": f, "isquios": .35 * f, "gemelo": .3 * f, "gluteo": .8 * f, "abdomen": .5 if pel < .3 else .05, "lumbar": pel}, animo)
    if pel > .25:  # hueco bajo la pelvis
        for i in range(3):
            y = TOPE - 2 - 4 * i
            l.color(l.linea([(x0 + 84, y), (x0 + 100, y)], .8), (255, 96, 84))
    if b < 28 or b >= 32:
        dib = lambda s: rodilla_lupa(s, ts, e, traba)
        if 36 <= b < 40:  # segunda repetición: la misma fuerza vista en la fibra
            dib = lambda s: fibra(s, 135, 184, e, 1, ts, P, .62, 1, en is not None and en >= 1)
        lupa(l, dib, 135, 184, 72, q["rodilla"], cam)
    else:  # lupa de la pelvis
        def zona(s):
            y0 = 226
            s.pinta(s.caja(60, y0, 210, y0 + 12), C("2a2f7c 3d479f 5c69cc"), .7)
            h = 26 * pel
            pts = CURVA([((72, y0 - 16), (110, y0 - 16 - h * 1.7), (150, y0 - 18 - h))])
            for i, (x, y) in enumerate(pts):
                s.pinta(s.elipse(x, y, 6.5, 7), GOMA if pel > .4 else HUESO, .8)
            s.pinta(s.elipse(166, y0 - 22 - h, 19, 17), HUESO, np.clip(1 - (s.X - 150) / 50, 0, 1))
            s.pinta(s.elipse(172, y0 - 20 - h, 6), C("1b2468 27348c"), .3)
            for i in range(3):
                mini(s, 92 + i * 27, y0 - (24 + h * (.6 + .5 * math.sin(i + 1)) if pel > .3 else 25), ts, i, "vuela" if pel > .3 else "festeja", -1, (ROSA, LATON, AGUA)[i])
        lupa(l, zona, 135, 184, 72, q["cadera"], cam)
    if 24 <= b < 31:
        bien = 26 <= b < 28 or b >= 30
        marca(l, 206, 136, bien, sua(b, 26 if 26 <= b < 28 else 30 if b >= 30 else 24 if b < 26 else 28, .3))
    if en is not None:  # cuenta de la repetición
        n = 1 if en < 1 else int(en)
        z = 26 + 9 * math.exp(-((en % 1) * 6))
        l.pinta(l.elipse(38, 254, 18), VERDE if en < 1 else FUEGO, .45)
        texto(l, 38, 254, str(n), z, (255, 255, 255))
        texto(l, 38, 281, "SALE" if en < 1 else "FRENA", 12, (162, 240, 191) if en < 1 else (255, 210, 110))
    if b >= 32:  # chispas en cada empuje
        g = (b - 32) % 4
        if g < 1:
            for i in range(9):
                p = polar((q["tobillo"][0] + 6, 322), i * 40, 10 + 34 * sua(g, 0, .7))
                l.color(l.elipse(*p, 2.4 * (1 - g)), (255, 243, 168))
    return l


def fuera(t, cam):
    l = Lienzo(cam)
    t = t - Q * P if t > 20 * P else t
    b = t / P
    estudio(l, t, C("1f6f78 2f9a98 58c4b4 9be6cf"), C("6b3a5a 96587a c07f9c e6b0c0"), (38, 130, 134), P)
    x0, e, q = pose(t)
    camilla(l, x0, t, False, .2 + .7 * e)
    hombrera(l, x0)
    if b < 1.3 or b >= 47:
        animo = "fuerza" if .1 < b < 47 else "normal"
    elif b < 7:
        animo = "panico" if b >= 2 else "susto"
    else:
        animo = "feliz"
    cuerpo(l, q, t, False, None, animo)
    if 2 <= b < 4:  # choque
        k = b - 2
        for i in range(8):
            p1, p2 = polar((x0 + 104, 366), i * 45 + 20, 12 + 30 * sua(k, 0, .5)), polar((x0 + 104, 366), i * 45 + 20, 20 + 36 * sua(k, 0, .5))
            if k < 1.1:
                l.pinta(l.linea([p1, p2], 2.2), FUEGO, .9)
        for i in range(4):
            a = i * 90 + t * 260
            p = (x0 + 14 + 26 * math.cos(math.radians(a)), 312 + 7 * math.sin(math.radians(a)))
            l.pinta(l.elipse(*p, 3.4), LATON, 1)
    return l


def escena(t, cam, interior):
    return dentro(t, cam) if interior else fuera(t, cam)
