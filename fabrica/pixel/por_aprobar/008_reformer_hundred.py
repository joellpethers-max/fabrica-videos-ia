"""The Hundred en reformer: anatomía del abdomen, diafragma, fuerza isométrica y piernas como palanca. Compás de 5 a 125 BPM."""
import math

import numpy as np

from anatomia import *
from cuerpo import *
from motor import *

IDEA = "Pilates reformer: the hundred"
TITULO = "The Hundred: por qué se te arquea la espalda 🔥"
DESCRIPCION = ("El abdomen hace fuerza casi sin acortarse (isométrica) mientras el diafragma mueve el aire. Cuanto más bajas las piernas, más lejos queda su peso y más palanca hacen sobre tu espalda. Si se arquea, subilas.\n"
               "Esquema simplificado. Son 10 respiraciones de 10 bombeos: 5 inhalando y 5 exhalando. Si te duele el cuello o la espalda, pará y consultá a tu instructor.")
HASHTAGS = "#PorDentro #PilatesReformer #TheHundred #Biomecanica #Shorts"
FUENTES = ["https://www.ncbi.nlm.nih.gov/books/NBK535418/", "https://www.ncbi.nlm.nih.gov/books/NBK519558/", "https://pubmed.ncbi.nlm.nih.gov/23733642/",
           "https://pilatesishealth.com/exercises/reformer/reformer-hundred/", "https://www.onepeloton.com/blog/pilates-hundred", "https://getfitcraft.com/exercises/hundred",
           "https://ideafit.com/fitness-library/pilates-exercise-lessons-from-the-lab"]
BPM = 125
P = 60 / BPM
DUR = 38.4
DROP = (60 * P, 75 * P)
CORTES = (6 * P, 7.6 * P, 74 * P, 75.2 * P)
SUBIDA = (40 * P, 49 * P)
Q = 20  # golpes que ocupan anatomía y fisiología
AMBIENTE = None
SACUDIDA = .6

_x = {0: ("Pipo bombea como loco", "soplido"), 3: ("¡la espalda se arquea!", "tope"), 4: ("cruje", "metal"), 5: ("zoom", "barrido"), 6: ("rayos X", "zap"),
      9: ("llega la cuadrilla", "pop"), 10: ("inhala", "aire"), 15: ("exhala", "suspiro"), 20: ("bajan las piernas", "palanca"), 27: ("¡vuela la cuadrilla!", "resorte"),
      28: ("la espalda se despega", "tope"), 30: ("suben las piernas", "palanca"), 33: ("espalda apoyada", "campana"), 35: ("tira el cuello", "estirar"),
      37: ("sube el abdomen", "campana"), 40: ("¡los cien!", "drop"), 45: ("inhala", "aire"), 50: ("exhala", "suspiro"), 54: ("¡100!", "magia"), 55: ("de vuelta en la sala", "corte"),
      57: ("se cansa", "suspiro"), 59: ("bajan otra vez", "estirar")}
_n = {10: ("crece el recto abdominal", "estirar"), 13: ("crecen los oblicuos", "estirar"), 16: ("crece el transverso", "estirar"), 19: ("se abren las capas: psoas", "papel"), 22: ("aparece el diafragma", "pop"),
      25: ("inhala: el diafragma baja", "aire"), 30: ("exhala: el diafragma sube", "suspiro"), 35: ("entramos a la fibra", "soplido"), 36: ("los remeros sostienen", "engranaje"), 38: ("no cambia el largo", "tope")}
EVENTOS = [(b * P, *_n.get(b, ("bombeo", "tic"))) for b in range(10, 40)]
EVENTOS += [((b if b < 10 else b + Q) * P, *_x.get(b, ("bombeo", "burbuja" if 20 <= b < 30 else "tic"))) for b in range(60) if b != 39 and not 10 <= b < 20]
CARTELES = [
    (3 * P, 6 * P, ["¡AY, MI", "ESPALDA!"]),
    (25 * P, 34.6 * P, ["EL DIAFRAGMA", "MUEVE AIRE"]),
    (36 * P, 39.8 * P, ["FUERZA SIN", "ACORTARSE"]),
    (42 * P, 47.6 * P, ["PIERNAS BAJAS:", "MÁS PALANCA"]),
    (50 * P, 54.6 * P, ["SUBE LAS", "PIERNAS"]),
    (55 * P, 58.8 * P, ["EL CUELLO", "NO TIRA"]),
]
CAMARA = [(0, 135, 262, .97), (3 * P, 135, 262, .97), (5.6 * P, 140, 330, 1.6), (6.5 * P, 140, 330, 1.6), (8.5 * P, 135, 240, 1), (40 * P, 135, 240, 1), (48.5 * P, 137, 243, 1.06),
          (51 * P, 135, 240, 1), (74 * P, 135, 240, 1), (76 * P, 135, 262, .97), (DUR, 135, 262, .97)]
ALTO, BAJO = 52, 13


def MUSICA(k):
    """Cinco tiempos nerviosos: cada bombeo es un golpe, y la melodía sube al inhalar y baja al exhalar."""
    p = k.p
    for g in range(80):
        t, c, q = g * p, g // 5, g % 5
        if g == 59:
            continue
        if 2 <= c < 8:  # cuerpo adentro: respira la música, sin batería
            k.pon(t, "tic", .4)
            if q in (0, 2):
                k.pon(t, "latido", .7 if q == 0 else .35)
            if q == 0:
                n = (0, 3, 5, 0, -2, 0)[c - 2]
                k.nota(t, n, 5 * p, .3, "colchon")
                k.nota(t, n + 7, 5 * p, .16, "colchon")
                k.nota(t, n, 2 * p, .45, "bajo")
            esc = (0, 3, 7, 10, 12)
            k.nota(t, 12 + (esc[4 - q] if c == 6 else esc[q]), .35, .2)
            continue
        c = c if c < 2 else c - 4
        k.pon(t, "tic", .7)
        if c < 1 or c == 11:
            k.nota(t, (0, 3, 7, 10, 12)[q] if c else (0, 1, 0, 1, 6)[q], .2, .2)
            continue
        r = (0, 0, 0, 5, 3, 3, 0, 5, 0, 5, 7, 0)[c]
        k.nota(t, r + (0, 12, 0, 12, 7)[q], p * .7, .4 if q else .58, "bajo")
        if q in (0, 3):
            k.pon(t, "latido", .8 if c < 8 else 1.1)
        if q in (2, 4) and c > 1:
            k.pon(t, "caja", .4 if c < 8 else .6)
        k.pon(t + p / 2, "clic", .3)
        if c in (2, 3) or c >= 8:
            esc = (0, 3, 5, 7, 12)
            n = esc[q] if c % 2 == 0 else esc[4 - q]
            k.nota(t, r + 12 + n, .3, .26)
            if c >= 8:
                k.nota(t + p / 2, r + 12 + n + 7, .2, .15)
                k.nota(t + p * .75, r + n, .15, .12)


def estado(t):
    """(ángulo de piernas, arco lumbar, cuello): lo que está bien o mal en cada momento."""
    b = t / P
    if b < 8:
        return BAJO, .55 + .45 * sua(b, 3, .3), 0
    if b < 20:
        return ALTO, 0, 0
    if b < 30:
        a = escalones(b, 20, 28, ALTO, BAJO, 1)
        return a, sua(a * -1, -26, 13), 0
    if b < 35:
        k = escalones(b, 30, 33, 0, 1, 1)
        return mez(BAJO, ALTO, k), 1 - sua(k, .3, .6), 0
    if b < 40:
        return ALTO, 0, sua(b, 35, .3) * (1 - sua(b, 37, .3))
    if b < 55.2:
        return ALTO, 0, 0
    k = escalones(b, 56, 60, 0, 1, 1)
    return mez(ALTO, BAJO, k), .55 * sua(k, .4, .6), 0


def pose(t):
    ang, arco, cue = estado(t)
    b = t / P
    x0 = 60 + .8 * math.sin(b * 2 * math.pi)
    ho, ca = (x0 + 45 - 2 * cue, TOPE - 25 + 6 * cue), (x0 + 95, TOPE - 11 - 3 * arco)
    bom = math.cos(b * 2 * math.pi)  # un bombeo por golpe, desde el hombro
    ma = polar(ho, 5 + 9 * bom, 45)
    q = dict(hombro=ho, cadera=ca, rodilla=polar(ca, ang, MUSLO), tobillo=polar(ca, ang, MUSLO + PIERNA), punta=polar(ca, ang - 4, MUSLO + PIERNA + 13), codo=polar(ho, 5 + 9 * bom, 23),
             mano=ma, comba=-4 + 15 * arco, cabeza=(x0 + 21 + 6 * cue, TOPE - 44 - 3 * cue, -58 + 26 * cue), gluteo=(ca[0] - 2, ca[1] + 6))
    return x0, ang, arco, cue, q


def pulmon(s, t, b):
    """Costillas que se abren en 5 golpes y se cierran en 5."""
    f = b % 10
    k = sum(sua(f, i, .4) for i in range(5)) / 5 if f < 5 else 1 - sum(sua(f, 5 + i, .4) for i in range(5)) / 5
    cx, cy = 135, 184
    for d in (-1, 1):
        r = 15 + 12 * k
        s.pinta(s.elipse(cx + d * (6 + r), cy + 4, r, 25 + 12 * k), C("a8286e e0458f ff7fb4 ffc2dc"), np.clip(.9 - (s.Y - cy + 20) / 80, .1, 1))
        for i in range(4):
            y = cy - 18 + i * 14
            s.pinta(s.linea(CURVA([((cx, y - 5), (cx + d * (30 + 30 * k), y - 14 - 3 * k), (cx + d * (24 + 26 * k), y + 12))]), 2.1), HUESO, .8)
    for i in range(6):
        s.pinta(s.caja(cx - 5, cy - 40 + i * 14, cx + 5, cy - 30 + i * 14), HUESO, .8)
    entra = f < 5
    for i in range(7):  # aire
        u = (b * .9 + i / 7) % 1
        u = u if entra else 1 - u
        s.color(s.elipse(cx + 5 * math.sin(i * 9), mez(122, 172, u), 2), (150, 232, 255))
    for d in (-1, 1):  # la cuadrilla abre y cierra
        mini(s, cx + d * (24 + 12 * k), 253, t, d, "tira", d if entra else -d, LATON if d < 0 else AGUA)


def balancin(s, t, ang, arco):
    """La pelvis es el eje: de un lado la pierna, del otro la cuadrilla del abdomen."""
    p = (128, 182)
    piso = 244
    s.pinta(s.caja(60, piso, 210, piso + 14), C("2a2f7c 3d479f 5c69cc"), .6)
    s.pinta(s.poli([(p[0] - 9, piso), (p[0] + 9, piso), p]), LATON, .5)
    fin = polar(p, ang, 74)
    izq = polar(p, ang + 180, 44)
    s.pinta(s.linea([p, fin], [12, 7]), C("1b2468 27348c"), .4, False)
    hueso(s, izq, p, 4)
    ro = polar(p, ang, 37)
    hueso(s, p, ro, 5); hueso(s, ro, fin, 4)
    s.pinta(s.linea([fin, polar(fin, ang + 70, 11)], 4), ROSA, .7)
    s.pinta(s.elipse(*p, 9), HUESO, 1)
    sube = sua(-ang, -30, 14)
    y = piso - 21 * sube
    m = None
    for i in range(2):
        m = mini(s, izq[0] - 9 + i * 18, y, t, i, "vuela" if sube > .4 else "tira", -1, (ROSA, AGUA)[i])
        cuerda(s, [m, izq], (255, 120, 90) if sube > .4 else (255, 214, 110), 1)
    # peso de la pierna y distancia al eje
    x, yy = polar(p, ang, 42)
    s.color(s.linea([(x, yy + 7), (x, yy + 22)], 2), (255, 178, 46))
    s.color(s.poli([(x - 6, yy + 21), (x + 6, yy + 21), (x, yy + 30)]), (255, 178, 46))
    c = (255, 96, 84) if ang < 28 else (162, 240, 191)
    s.color(s.caja(p[0], piso + 4, x, piso + 7), c)
    for q in (p[0], x):
        s.color(s.caja(q - 1, piso + 1, q + 1, piso + 10), c)


def cuello_lupa(s, t, cue):
    """Cuello o abdomen: quién levanta la cabeza."""
    bien = cue < .4
    pts = CURVA([((86, 178), (112, 196 + 10 * cue), (188, 232))])
    for i, (x, y) in enumerate(pts):
        s.pinta(s.elipse(x, y, 7), GOMA if not bien and i < 4 else HUESO, .8)
    s.pinta(s.elipse(82, 164, 17), HUESO, .9)
    s.color(s.elipse(88, 160, 4), BORDE)
    a, b = ((150, 196), (112, 172)) if bien else ((116, 160), (92, 152))
    for i in range(3 if bien else 1):
        m = mini(s, (150 + 17 * i) if bien else 128, (205 + 7 * i) if bien else 176, t, i, "tira" if bien else "frena", 1, (ROSA, LATON, AGUA)[i])
        cuerda(s, [m, (106, 180) if bien else (92, 154)], (255, 214, 110) if bien else (255, 96, 84), 1.1)


def tronco(l, t, capa, act, aire=0.0, arco=0.0, psoas=1.0):
    """Primer plano del tronco acostado: costillas, columna lumbar, pelvis, fémur, diafragma y capas del abdomen."""
    X, Y = l.X, l.Y
    h = (206, 344)
    silueta(l, [(-20, 316), (60, 312), (130, 324), (196, 336), polar(h, 48, 60), polar(h, 48, 150)], [66, 68, 54, 48, 38, 26])
    # columna
    esp = []
    for i in range(12):
        x = 2 + i * 16.5
        lum = max(0, i - 6)
        y = 364 - 9 * math.sin(max(0, x - 100) / 90 * math.pi) * (1 + 2.6 * arco) + (6 * math.cos(x / 60) if x < 100 else 0)
        esp.append((x, y))
        vertebra(l, x, y, 14 if lum else 11.5, 0, arco > .4 and lum > 0)
    # pulmón y diafragma
    dx = mez(96, 122, aire)
    pul = l.poli(CURVA([((8, 340), (4, 270), (60, 264 - 6 * aire)), ((60, 264 - 6 * aire), (dx - 6, 268 - 5 * aire), (dx, 306)), ((dx, 306), (dx - 4, 342), (8, 344))]))
    if capa("pulmon") > 0:
        l.pinta(pul & _t(capa("pulmon")), PULMON, np.clip(.45 + .35 * aire + .12 * np.sin(X / 6) * np.sin(Y / 6), 0, 1), False)
    if capa("diafragma") > 0:
        q = CURVA([((122, 262), (mez(76, 116, aire), 304), (126, 352))])
        l.pinta(l.linea(q, 4.6 * capa("diafragma")), CARNE, .45 + .45 * act.get("diafragma", 0))
    # psoas: de las lumbares al fémur
    tro = polar(h, 48, 26)
    if capa("psoas") > 0:
        for i in (7, 8, 9, 10):
            a = (esp[i][0], esp[i][1] - 7)
            vientre(l, a, (190, 322 + i), tro, 6.5, act.get("psoas", .2), capa("psoas"))
    # costillas
    for i in range(6):
        x = 6 + i * 18
        e = 4 * aire
        l.pinta(l.linea(CURVA([((x, 356), (x - 14, 300), (x + 12, 262 - e + i * 1.5)), ((x + 12, 262 - e + i * 1.5), (x + 22, 256 - e + i), (x + 30, 262 - e + i))]), 2.7), HUESO, np.clip(1 - (Y - 256) / 150, .2, 1))
    l.pinta(l.linea([(16, 258 - 4 * aire), (118, 266 - 4 * aire)], 3.2), HUESO, .9)
    # pelvis y fémur
    l.pinta(l.poli([(184, 366), (190, 318), (204, 296), (222, 300), (230, 318), (240, 330), (232, 352), (222, 372), (200, 376)]), HUESO, np.clip(1 - (Y - 296) / 110, 0, 1))
    hueso_largo(l, h, polar(h, 48, 150), 8, (1.5, 2))
    l.pinta(l.elipse(*h, 12), HUESO, .95)
    # capas del abdomen, de la más profunda a la más superficial
    zona = l.poli(CURVA([((112, 268), (150, 270), (206, 298)), ((206, 298), (196, 330), (188, 350)), ((188, 350), (150, 336), (118, 346)), ((118, 346), (108, 306), (112, 268))]))
    for n, eje in (("transverso", X), ("oblicuos", X * .75 + Y * .66)):
        if capa(n) > 0:
            f = act.get(n, .2)
            l.pinta(zona & _t(capa(n)), CARNE, np.clip(.25 + .45 * f + .16 * np.sin(eje * 1.15) - np.abs(Y - 306) / 260, 0, 1), capa(n) > .95)
    if capa("recto") > 0:
        q = CURVA([((100, 262 - 3 * aire), (154, 254 - 14 * arco), (208, 298))])
        vientre(l, q[0], (154, 254 - 14 * arco), q[-1], 10, act.get("recto", .2), 1, capa("recto"))
        for i in (2, 4, 6):  # intersecciones tendinosas
            l.color(l.elipse(q[i][0], q[i][1], 1.8, 9) & _t(capa("recto")), (255, 236, 214))
    return h, esp, dx, tro


def _t(op):
    return np.ones((480, 270), bool) if op >= 1 else ((np.floor(PX) % 4 * 5 + np.floor(PY) % 4 * 7) % 16) / 16 + .03 < op


def anatomia(t):
    """Golpes 10 a 35: capas del abdomen, psoas y diafragma respirando."""
    l = Lienzo((135, 240, 1))
    b = t / P
    fondo_rx(l, t, P)
    late = lambda i: .35 + .6 * math.exp(-(b % 1) * 2.5) if b >= i else 0
    abre = 1 - .78 * sua(b, 19, .6)
    capas = {"recto": sua(b, 10, .5) * (1 - .55 * sua(b, 19, .6)), "oblicuos": sua(b, 13, .5) * (1 - sua(b, 19, .6)), "transverso": sua(b, 16, .5) * (1 - sua(b, 19, .6)),
             "psoas": sua(b, 19.3, .5), "diafragma": sua(b, 22, .5), "pulmon": sua(b, 22, .5)}
    if 16 <= b < 19:  # el transverso está abajo: se corren las capas de encima
        capas["oblicuos"] = 1 - .97 * sua(b, 16, .5)
    aire = 0 if b < 25 else (sum(sua(b, 25 + i, .5) for i in range(5)) / 5 if b < 30 else 1 - sum(sua(b, 30 + i, .5) for i in range(5)) / 5)
    h, esp, dx, tro = tronco(l, t, lambda n: capas[n], {"recto": late(10), "oblicuos": late(13), "transverso": late(16), "psoas": late(19), "diafragma": 1 if 25 <= b < 30 else .2}, aire)
    N, A = NARANJA_T, CELESTE_T
    for ini, fin, nom, pt, lug, c in ((10, 19, "RECTO ABDOMINAL", (150, 262), (92, 186), N), (13, 16, "OBLICUOS", (150, 304), (212, 214), N), (16, 19, "TRANSVERSO", (150, 304), (212, 214), N),
                                      (10.5, 19, "LUMBARES", esp[9], (140, 420), A), (19, 25, "PSOAS", (184, 326), (206, 210), N), (20.5, 25, "NACE EN LA COLUMNA", (esp[8][0], esp[8][1] - 6), (150, 420), A),
                                      (22, 35, "DIAFRAGMA", (mez(98, 121, aire), 300), (84, 190), N), (25, 35, "PULMÓN", (50, 300), (52, 420), (255, 170, 205))):
        if ini <= b < fin:
            etiqueta(l, nom, pt, lug, sua(b, ini, .3), c)
    if b >= 25:
        baja = b < 30
        for y in (286, 306, 326):
            flecha(l, (mez(104, 128, aire) + (8 if baja else 30), y), 0 if baja else 180, 13 + 5 * math.exp(-(b % 1) * 4), A if baja else (255, 178, 110), 2)
        c = A if baja else (255, 178, 110)
        texto(l, 204, 196, "INHALA" if baja else "EXHALA", 17, c)
        texto(l, 204, 222, str(int(b % 5) + 1), 26 + 9 * math.exp(-(b % 1) * 6), c)
        texto(l, 172, 446, "BAJA HACIA LA PELVIS" if baja else "SUBE HACIA EL PECHO", 11, c)
    capitulo(l, 1 if b < 25 else 2, "ANATOMÍA" if b < 25 else "FISIOLOGÍA", sua(b, 10, .4) if b < 24 else 1)
    return l


def isometrica(t):
    """Golpes 35 a 40: el sarcómero hace fuerza y no cambia de largo."""
    l = Lienzo((135, 240, 1))
    b = t / P
    fondo_fibra(l, t, .5)
    L = fibra(l, 135, 252, .5 + .02 * math.sin(t * 40), 1, t, P)
    l.color(l.caja(135 - L, 329, 135 + L, 331), (255, 255, 255))
    for d in (-1, 1):
        l.color(l.caja(135 + d * L - 1, 323, 135 + d * L + 1, 337), (255, 255, 255))
        flecha(l, (135 + d * (L + 27), 252), 90 + 90 * d, 11 + 5 * math.exp(-(b % 1) * 4), VERDE_T, 3)
    texto(l, 135, 344, "MISMO LARGO = ISOMÉTRICA", 12, VERDE_T)
    etiqueta(l, "MIOSINA TIRA", (135 + 24, 222), (184, 168), 1, NARANJA_T)
    etiqueta(l, "ACTINA", (135 - L + 18, 207), (52, 168), 1)
    capitulo(l, 2, "FISIOLOGÍA")

    def chico(cam):
        s = Lienzo(cam)
        fondo_rx(s, 0, P)
        x0, ang, arco, cue, q = pose(12 * P + t % P)
        camilla(s, x0, t, True, .5, False, q["mano"])
        cuerpo(s, q, t, True, {"abdomen": 1, "cuadriceps": .3, "hombro": .6}, "fuerza")
        return s
    ventana(l, chico, 45, 362, 225, 446, (135, 334, .7))
    return l


def dentro(t, cam):
    b = t / P
    if 10 <= b < 35:
        return anatomia(t)
    if 35 <= b < 40:
        l = isometrica(t)
        if b < 36:
            entra(l, anatomia(34.99 * P), t, 35 * P, .8 * P, 150, 262)
        return l
    l = completo(t - Q * P if b >= 40 else t, cam)
    if 40 <= b < 55:
        capitulo(l, 3, "BIOMECÁNICA", sua(b, 40, .4) * (1 - sua(b, 41.6, .3)))
    return l


def completo(t, cam):
    l = Lienzo(cam)
    b = t / P
    ts = 39 * P if 39 <= b < 40 else t
    bs = ts / P
    fondo_rx(l, ts, P, (28, 34, 92) if b < 40 else (52, 40, 120))
    x0, ang, arco, cue, q = pose(ts)
    camilla(l, x0, ts, True, .5, False, q["mano"])
    hombrera(l, x0, True)
    animo = "panico" if arco > .5 or cue > .4 else ("sopla" if (bs % 10) >= 5 and (bs < 20 or bs >= 40) else "feliz" if 33 <= bs < 35 or bs >= 40 else "fuerza" if 20 <= bs < 30 else "normal")
    cuerpo(l, q, ts, True, {"abdomen": max(.75 - .7 * arco - .6 * cue, .05), "cuadriceps": .4, "hombro": .55 + .4 * math.cos(bs * 2 * math.pi), "lumbar": arco, "cuello": cue, "psoas": .35 + .6 * arco}, animo)
    # la palanca, dibujada sobre el cuerpo
    if 20 <= b < 35:
        c = (255, 96, 84) if ang < 28 else (162, 240, 191)
        xa, xb = q["cadera"][0], q["tobillo"][0]
        l.color(l.caja(xa, 395, xb, 398), c)
        for x in (xa, xb):
            l.color(l.caja(x - 1, 391, x + 1, 402), c)
        l.color(l.caja(xb - .7, q["tobillo"][1] + 8, xb + .7, 391) & (l.Y % 6 < 3), c)
    if arco > .5 and b >= 20:
        for i in range(3):
            x = x0 + 62 + i * 8
            l.color(l.linea([(x, TOPE - 2), (x, TOPE - 9)], .9), (255, 96, 84))
    if b < 20 or b >= 40:
        lupa(l, lambda s: pulmon(s, ts, bs), 135, 184, 72, (q["hombro"][0] + 10, q["hombro"][1]), cam)
    elif b < 35:
        lupa(l, lambda s: balancin(s, ts, ang, arco), 135, 184, 72, q["cadera"], cam)
    else:
        lupa(l, lambda s: cuello_lupa(s, ts, cue), 135, 184, 72, (x0 + 34, TOPE - 34), cam)
    for ini, fin, bien in ((27, 30, False), (33, 35, True), (35, 37, False), (37, 40, True)):
        if ini <= b < fin:
            marca(l, 206, 136, bien, sua(b, ini, .3))
    if 10 <= b < 20:
        n = int(b % 5) + 1
        c = (150, 232, 255) if b < 15 else (255, 178, 110)
        for i in range(5):
            r = 7.5 if i < n else 5
            l.pinta(l.elipse(26, 252 - i * 21, r), AGUA if b < 15 else FUEGO, .85 if i < n else .05)
        texto(l, 244, 186, str(n), 34 + 10 * math.exp(-(b % 1) * 6), c)
    if b >= 40:  # contador hasta 100
        n = int(round((min(int(b), 54) - 39) / 15 * 100))
        z = 44 + 12 * math.exp(-(b % 1) * 6) + (10 if n == 100 else 0)
        for dx, dy in ((-3, 0), (3, 0), (0, 3), (0, -3), (2, 4), (-2, 4)):
            texto(l, 135 + dx, 82 + dy, str(n), z, tuple(int(v) for v in BORDE))
        texto(l, 135, 82, str(n), z, (255, 229, 60) if n < 100 else (162, 240, 191))
    return l


def fuera(t, cam):
    l = Lienzo(cam)
    t = t - Q * P if t > 30 * P else t
    b = t / P
    estudio(l, t, C("7a3b6e a8528a d67fa4 f5b3bd"), C("24406e 345c96 5583bd 86b2dd"), (140, 66, 120), P)
    x0, ang, arco, cue, q = pose(t)
    camilla(l, x0, t, False, .5, False, q["mano"])
    hombrera(l, x0)
    animo = "fuerza" if b < 3 or b >= 57 else ("panico" if b < 9 else "feliz")
    cuerpo(l, q, t, False, None, animo)
    if 3 <= b < 8:
        for i in range(5):
            a = 50 + i * 20
            p1, p2 = polar((x0 + 70, 352), a, 26), polar((x0 + 70, 352), a, 36 + 4 * math.sin(t * 40 + i))
            l.pinta(l.linea([p1, p2], 1.9), FUEGO, .85)
    # líneas de los brazos bombeando
    c = math.cos(b * 2 * math.pi)
    for d in (-1, 1):
        x, y = q["mano"]
        l.color(l.linea(CURVA([((x + 8, y + d * 7), (x + 11, y + d * 11), (x + 8, y + d * 15))]), .8), (255, 255, 255))
    return l


def escena(t, cam, interior):
    return dentro(t, cam) if interior else fuera(t, cam)
