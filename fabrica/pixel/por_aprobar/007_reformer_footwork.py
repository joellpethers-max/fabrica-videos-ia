"""Footwork en reformer: el cuádriceps empuja en 1 y frena el resorte en 3. Compás de 4 a 96 BPM."""
import math

import numpy as np

from cuerpo import *
from motor import *

IDEA = "Pilates reformer: footwork"
TITULO = "Footwork: tu error está en la VUELTA 🦵"
DESCRIPCION = ("En el footwork del reformer el cuádriceps empuja el carro y, al volver, sigue trabajando: frena al resorte mientras se estira. Si soltás, el carro choca.\n"
               "Las cuentas son una guía: tu instructor puede marcarte otro ritmo. Si te duele, pará y consultá.")
HASHTAGS = "#PorDentro #PilatesReformer #Pilates #Biomecanica #Shorts"
FUENTES = ["https://www.clucklabs.com/exercises/pilates-reformer-footwork/", "https://www.dcpilates.net/blogs/mastering-footwork-on-the-reformer/",
           "https://inspiredacademy.com.au/repertoire/reformer-pilates-parallel-toes/"]
BPM = 96
P = 60 / BPM
DUR = 30
DROP = (32 * P, 44 * P)
CORTES = (5 * P, 6.8 * P, 43 * P, 44 * P)
SUBIDA = (24 * P, 31 * P)
AMBIENTE = None

_e = [(0, "Pipo empuja de golpe", "soplido"), (1, "el resorte lo devuelve", "resorte"), (2, "¡choca contra el tope!", "golpe"), (3, "queda temblando", "metal"),
      (4, "zoom a la pierna", "barrido"), (5, "se encienden los rayos X", "zap"), (7, "llega la cuadrilla", "pop")]
for _c in (8, 12, 16, 20, 32, 36, 40):  # una repetición: empuja en 1, vuelve en 3
    _e += [(_c, "la cuadrilla tira y el carro sale", "drop" if _c == 32 else "soplido"), (_c + 1, "frena: 1", "engranaje"), (_c + 2, "frena: 2", "engranaje"), (_c + 3, "frena: 3", "engranaje")]
_e += [(24, "traba la rodilla", "tope"), (25, "tiembla", "tic"), (26, "la afloja", "campana"), (27, "vuelve", "engranaje"),
       (28, "levanta la pelvis", "tope"), (29, "se arquea", "tic"), (30, "la apoya", "campana"),
       (43, "el carro llega suave", "clic"), (44, "volvemos a la sala", "corte"), (45, "Pipo contento", "magia"), (47, "toma aire", "aire")]
EVENTOS = [(b * P, q, s) for b, q, s in _e if b != 31 and not (b == 43 and s == "engranaje")]
CARTELES = [
    (2.2 * P, 5 * P, ["¿POR QUÉ", "CHOCA?"]),
    (8 * P, 11.6 * P, ["EL CUÁDRICEPS", "EMPUJA"]),
    (16 * P, 22 * P, ["AL VOLVER,", "TAMBIÉN FRENA"]),
    (24 * P, 27.6 * P, ["NO TRABES", "LA RODILLA"]),
    (28 * P, 30.8 * P, ["PELVIS QUIETA"]),
    (33 * P, 39 * P, ["1 AFUERA", "3 ADENTRO"]),
]
CAMARA = [(0, 135, 262, .97), (3.8 * P, 135, 262, .97), (5.5 * P, 190, 325, 1.7), (6 * P, 190, 325, 1.7), (7.6 * P, 135, 240, 1), (24 * P, 135, 240, 1), (30 * P, 137, 244, 1.05),
          (32 * P, 135, 240, 1), (43 * P, 135, 240, 1), (44.5 * P, 135, 262, .97), (DUR, 135, 262, .97)]
BIEN = (8, 12, 16, 20, 32, 36, 40)


def MUSICA(k):
    """Canto de trabajo: golpe grave al empujar y tres notas que bajan al frenar."""
    p, linea = k.p, [0, 0, 5, 3, 0, 0, -2, -5, 0, 0, 3, 5]
    for c in range(12):
        t0, r = c * 4 * p, linea[c]
        if c in (0, 1):
            if c:
                k.nota(t0, r, 4 * p, .3, "bajo")
            for g in range(4):
                k.pon(t0 + g * p, "tic", .5)
            continue
        fuerte = 8 <= c < 11
        if c == 11:
            for i, n in enumerate((0, 7, 12)):
                k.nota(t0 + i * p, n, .5, .25)
            continue
        k.pon(t0, "golpe", .75 if fuerte else .5)
        k.nota(t0, r, p * .95, .62, "bajo")
        for g in range(1, 4):
            if c == 7 and g == 3:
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


def pose(t):
    e, traba, pel = estado(t)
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


def dentro(t, cam):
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
        lupa(l, lambda s: rodilla_lupa(s, ts, e, traba), 135, 184, 72, q["rodilla"], cam)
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
