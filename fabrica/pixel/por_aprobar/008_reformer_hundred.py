"""The Hundred en reformer: brazos que bombean, respiración 5+5 y piernas como palanca. Compás de 5 a 125 BPM."""
import math

import numpy as np

from cuerpo import *
from motor import *

IDEA = "Pilates reformer: the hundred"
TITULO = "The Hundred: por qué se te arquea la espalda 🔥"
DESCRIPCION = ("Cuanto más bajas las piernas, más lejos queda su peso y más palanca hacen sobre tu espalda. Si se arquea, subilas o doblá las rodillas.\n"
               "Son 10 respiraciones de 10 bombeos: 5 inhalando y 5 exhalando. Si te duele el cuello o la espalda, pará y consultá a tu instructor.")
HASHTAGS = "#PorDentro #PilatesReformer #TheHundred #Biomecanica #Shorts"
FUENTES = ["https://pilatesishealth.com/exercises/reformer/reformer-hundred/", "https://www.onepeloton.com/blog/pilates-hundred", "https://getfitcraft.com/exercises/hundred",
           "https://ideafit.com/fitness-library/pilates-exercise-lessons-from-the-lab"]
BPM = 125
P = 60 / BPM
DUR = 28.8
DROP = (40 * P, 55 * P)
CORTES = (6 * P, 7.6 * P, 54 * P, 55.2 * P)
SUBIDA = (20 * P, 29 * P)
AMBIENTE = None
SACUDIDA = .6

_x = {0: ("Pipo bombea como loco", "soplido"), 3: ("¡la espalda se arquea!", "tope"), 4: ("cruje", "metal"), 5: ("zoom", "barrido"), 6: ("rayos X", "zap"),
      9: ("llega la cuadrilla", "pop"), 10: ("inhala", "aire"), 15: ("exhala", "suspiro"), 20: ("bajan las piernas", "palanca"), 27: ("¡vuela la cuadrilla!", "resorte"),
      28: ("la espalda se despega", "tope"), 30: ("suben las piernas", "palanca"), 33: ("espalda apoyada", "campana"), 35: ("tira el cuello", "estirar"),
      37: ("sube el abdomen", "campana"), 40: ("¡los cien!", "drop"), 45: ("inhala", "aire"), 50: ("exhala", "suspiro"), 54: ("¡100!", "magia"), 55: ("de vuelta en la sala", "corte"),
      57: ("se cansa", "suspiro"), 59: ("bajan otra vez", "estirar")}
EVENTOS = [(b * P, *_x.get(b, ("bombeo", "burbuja" if 20 <= b < 30 else "tic"))) for b in range(60) if b != 39]
CARTELES = [
    (3 * P, 6 * P, ["¡AY, MI", "ESPALDA!"]),
    (10 * P, 14.8 * P, ["INHALA EN 5"]),
    (15 * P, 19.8 * P, ["EXHALA EN 5"]),
    (22 * P, 27.6 * P, ["PIERNAS BAJAS:", "MÁS PALANCA"]),
    (30 * P, 34.6 * P, ["SUBE LAS", "PIERNAS"]),
    (35 * P, 38.8 * P, ["EL CUELLO", "NO TIRA"]),
]
CAMARA = [(0, 135, 262, .97), (3 * P, 135, 262, .97), (5.6 * P, 140, 330, 1.6), (6.5 * P, 140, 330, 1.6), (8.5 * P, 135, 240, 1), (20 * P, 135, 240, 1), (28.5 * P, 137, 243, 1.06),
          (31 * P, 135, 240, 1), (54 * P, 135, 240, 1), (56 * P, 135, 262, .97), (DUR, 135, 262, .97)]
ALTO, BAJO = 52, 13


def MUSICA(k):
    """Cinco tiempos nerviosos: cada bombeo es un golpe, y la melodía sube al inhalar y baja al exhalar."""
    p = k.p
    for g in range(60):
        t, c, q = g * p, g // 5, g % 5
        if g == 39:
            continue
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


def dentro(t, cam):
    l = Lienzo(cam)
    b = t / P
    ts = 39 * P if 39 <= b < 40 else t
    bs = ts / P
    fondo_rx(l, ts, P, (28, 34, 92) if b < 40 else (52, 40, 120))
    x0, ang, arco, cue, q = pose(ts)
    camilla(l, x0, ts, True, .5, False, q["mano"])
    hombrera(l, x0, True)
    animo = "panico" if arco > .5 or cue > .4 else ("sopla" if (bs % 10) >= 5 and (bs < 20 or bs >= 40) else "feliz" if 33 <= bs < 35 or bs >= 40 else "fuerza" if 20 <= bs < 30 else "normal")
    cuerpo(l, q, ts, True, {"abdomen": max(.75 - .7 * arco - .6 * cue, .05), "cuadriceps": .4, "hombro": .55 + .4 * math.cos(bs * 2 * math.pi), "lumbar": arco, "cuello": cue}, animo)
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
