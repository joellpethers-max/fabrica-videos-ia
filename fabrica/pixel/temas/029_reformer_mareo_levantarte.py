"""Enrollarse de pie (roll down): por qué te mareás si subís rápido, en 3D realista. Las imágenes salen de fabrica/viaje_029.py.

Ficha (fabrica/pixel/psicologia.md)
Qué sintió ya: ver negro o marearse al pararse de golpe. Pregunta del segundo 1: ¿qué pasa adentro en esos segundos? Qué cree la gente: que siempre es falta de comida o "baja presión" todo el día.
Imagen nueva: la sangre que cae a las piernas y el sensor del cuello que se apaga y da la alarma. Emoción: un poco de alarma que se resuelve.
A quién se lo manda: al que siempre se marea al levantarse. Qué se lleva: subir despacio, apretar las piernas y la cabeza al final.
"""
import visor3d as X
from motor import *

LIENZO = (1080, 1920, 1)
CUADROS = 30
TITULO = "Por qué te mareás al levantarte rápido 😵‍💫"
DESCRIPCION = ("Al pararte de golpe, la gravedad deja parte de la sangre en las piernas y por unos segundos llega menos presión al cerebro. En las arterias del cuello y en la aorta hay sensores que sienten ese cambio: mandan apurar el corazón y cerrar un poco los vasos. En general la presión se recupera en menos de medio minuto.\n"
               "En pilates pasa seguido al volver del roll down. Subí lento, apretá las piernas y dejá la cabeza para el final. Si te mareás, sentate o acostate. Si te pasa seguido, te desmayaste, tomás remedios para la presión o estás embarazada, consultá.\n"
               "Recreación 3D hecha con código, no es una filmación. Está simplificada: colores, tamaños y tiempos no son reales.")
HASHTAGS = "#PorDentro #Pilates #Reformer #Mareo #Shorts"
FUENTES = ["https://www.ncbi.nlm.nih.gov/books/NBK448192/", "https://pmc.ncbi.nlm.nih.gov/articles/PMC4978226/", "https://pmc.ncbi.nlm.nih.gov/articles/PMC9724614", "https://pubmed.ncbi.nlm.nih.gov/17199559/"]
IDEA = "Roll down de pie: la sangre, la presión y el mareo al subir rápido, en 3D realista"
BPM = 96
P = 60 / BPM
DUR = 64 * P
DROP = (7 * P, 31 * P)
DESTELLO = False
CORTES = (-2, -1, DUR + 1, DUR + 2)
PULSO, CAJA = "latido", "tope"
SUBIDA = (2 * P, 6 * P)
SACUDIDA = 0
AMBIENTE = (170, 1100, [0, 2.6, 3.2, 8, 8.4, 13, 13.8, 19, 20, 40], [.03, .04, .10, .12, .24, .24, .26, .24, .03, .03])
_e = [(0, "cuelga", "suspiro"), (1, "sube de golpe", "barrido"), (2, "se marea", "resorte"), (3, "se tambalea", "glup"), (4.5, "hacia adentro", "barrido"), (5, "cuerpo de cristal", "laser"), (7, "cae la sangre", "drop"), (8, "baja", "chorro"), (9.5, "se junta abajo", "glup"), (11, "se junta abajo", "burbuja"), (12, "poca arriba", "suspiro"),
      (13, "en la arteria", "splash"), (14, "sensor", "zap"), (15, "sensor", "zap"), (16.5, "baja la presión", "soplido"), (18, "se apaga", "clic"), (20, "alarma", "campana"), (22, "al vaso", "splash"), (23, "llega la orden", "zap"), (24.5, "aprieta", "estirar"), (26, "aprieta", "motor"), (27, "empuja", "chorro"), (28.5, "más rápido", "chorro"), (30, "vuelve", "magia"),
      (31, "cuerpo de cristal", "laser"), (32, "sube de golpe", "barrido"), (33, "error", "zap"), (35, "se marea", "resorte"), (38, "baja", "soplido"), (40.5, "aprieta piernas", "motor"), (42, "vértebra", "tic"), (43, "vértebra", "tic"), (44, "vértebra", "tic"), (45, "vértebra", "tic"), (46, "vértebra", "tic"), (47, "vértebra", "tic"), (49, "la cabeza al final", "campana"), (51, "bien", "magia"),
      (54, "sube lento", "estirar"), (56, "vértebra", "tic"), (58, "vértebra", "tic"), (60, "sonríe", "campana"), (61, "vuelve a bajar", "soplido"), (63, "cuelga", "aire")]
EVENTOS = [(round(b * 2) / 2 * P, q, s) for b, q, s in _e]
CARTELES = [(.2 * P, 4.3 * P, ["¿TE MAREÁS", "AL PARARTE?"]), (7.4 * P, 12.4 * P, ["LA SANGRE", "SE CAE"]), (17 * P, 21.4 * P, ["EL SENSOR", "SE APAGA"]), (24.6 * P, 30 * P, ["LOS VASOS", "APRIETAN"]), (41 * P, 48 * P, ["SUBÍ EN", "OCHO"]), (55 * P, 61.6 * P, ["LA CABEZA", "AL FINAL"])]
VOZ = [(0.15, 2.95, "¿Por qué te viene un mareo al levantarte rápido?"),
       (3.3, 7.9, "Al pararte de golpe, la gravedad deja parte de la sangre en las piernas."),
       (8.2, 13.6, "En el cuello, un sensor de presión empieza a avisar menos. Esa es la alarma."),
       (13.9, 19.2, "Los vasos se cierran, el corazón se apura, y la sangre vuelve a la cabeza."),
       (19.6, 24.8, "Si subís de golpe, por unos segundos llega menos sangre arriba."),
       (25.2, 29.2, "Mejor subí despacio, con las piernas apretadas."),
       (29.5, 33.6, "Vértebra por vértebra, y la cabeza al final."),
       (34.2, 39.6, "¿Conocés a alguien que siempre se marea al pararse? Mandale este video.")]
COLOR = [(255, 120, 110), (214, 150, 255), (255, 200, 90), (255, 160, 90), (150, 245, 150), (150, 245, 150)]
ALTURA = {0: 1500, 1: 1590, 2: 1500, 3: 1500, 4: 1590, 5: 1570}
CAMARA = [(0, 540, 960, 1), (DUR, 540, 960, 1)]
CLIP3D = "viaje_029"
FUERZA = .04
SALTOS = (1.5, 5, 7, 13, 18, 22, 24.5, 31, 32.5)
CORTES3D = ((5, (255, 248, 238), .26), (13, (150, 30, 25), .28), (22, (120, 25, 25), .28), (31, (255, 248, 238), .24), (54, (255, 250, 240), .16))
NOTAS = [(5.3, 7.2, "BIOMECÁNICA", "SUBÍS DE GOLPE", "La cabeza pasa de abajo\na bien arriba", 150), (7.3, 12.7, "FISIOLOGÍA", "GRAVEDAD", "Parte de la sangre\nqueda en las piernas", 150), (13.3, 16.6, "ANATOMÍA", "SENSOR DE PRESIÓN", "Nervios en la arteria\nde tu cuello"), (16.7, 21.7, "FISIOLOGÍA", "BAJA LA PRESIÓN", "El sensor avisa menos:\nesa es la alarma"), (22.3, 25, "ANATOMÍA", "ARTERIOLA", "Un vaso finito rodeado\nde músculo"), (25.1, 30.7, "FISIOLOGÍA", "LA RESPUESTA", "Los vasos se cierran\ny el corazón se apura"),
         (31.3, 37.4, "BIOMECÁNICA", "ERROR: DE GOLPE", "Unos segundos con\nmenos sangre arriba", 150), (40.2, 46.4, "BIOMECÁNICA", "BIEN: DESPACIO", "Apretá las piernas:\nempujan la sangre", 150), (46.5, 53.7, "BIOMECÁNICA", "BIEN: ORDEN", "Vértebra por vértebra\ny la cabeza al final", 150)]
FLECHAS = []
RUTA = [(13.1, 81, 58), (21.7, 81, 58), (22.3, 60, 240), (31, 60, 240)]
PUNTO = lambda b: (255, 200, 90) if b < 22 else (255, 120, 70)


def medidas(a, b, q):
    """Barra: cuánta presión le llega al cerebro."""
    fin = 12.8 if b < 13 else 53.8
    k = X.sua(b, 5.2 if b < 13 else 31.2, .5) * (1 - X.sua(b, fin - .4, .4))
    p = max(0., min(1., (q["p"] - .1) / .9))
    c = X.ROJO if p < .55 else (255, 214, 110) if p < .8 else X.VERDE
    x, y0, y1 = 985, 1380, 620
    X.linea(a, [(x, y0), (x, y1)], (255, 255, 255), k * .55, 17, False)
    X.linea(a, [(x, y0), (x, y0 + (y1 - y0) * max(p, .03))], c, k, 12, False)
    X.pega(a, X.chico("PRESIÓN", (255, 255, 255), 38), 850, 1412, k)
    X.pega(a, X.chico("ARRIBA", (255, 255, 255), 38), 866, 1456, k)
    if 9 < b < 12.6:
        z = X.px(q["pan"])
        X.flecha(a, z, (60, int(z[1]) - 150), "SE JUNTA", k * X.sua(b, 9, .4), (214, 150, 255))
    if 41 < b < 50:
        X.flecha(a, X.px(q["cua"]), (60, 1130), "APRETÁ", k * X.sua(b, 41, .4) * (1 - X.sua(b, 49.6, .4)), X.VERDE)


def MUSICA(k):
    p = k.p
    ac = [(0, 3, 7), (-4, 0, 3), (3, 7, 10), (-2, 2, 5)]
    lat = 0.
    while lat < 64:                                                       # el corazón marca el ritmo: se apura cuando baja la presión
        ap = 1.8 <= lat < 5 or 8 <= lat < 13 or 17 <= lat < 29 or 33 <= lat < 38
        if not 6 <= lat < 7:
            k.pon(lat * p, "latido", 1.25 if ap else .95)
        lat += .5 if ap else 1.
    for g in range(64):
        t = g * p
        if g == 6:                                                        # silencio antes de que caiga la sangre
            continue
        c = ac[g // 4 % 4]
        drop, bio, fin = 7 <= g < 13, 31 <= g < 54, g >= 54
        k.nota(t, c[0] - 5, .8 * p, .40 if drop or bio or fin else .26, "bajo")
        if drop:
            for j in range(4):                                            # escalera que baja, como la sangre
                k.nota(t + j * p / 4, c[2 - j % 3] + 19 - 12 * (j // 2), .3, .13)
        elif 40 <= g < 50 or 54 <= g < 60:
            k.nota(t, c[0] + 7 + (0, 2, 3, 5, 7, 8, 10, 12, 12, 12)[(g - (40 if g < 50 else 54)) % 10], .8, .16)      # escalera que sube
        else:
            k.nota(t, c[g % 3] + 7, .6, .12); k.nota(t + p / 2, c[(g + 1) % 3] + 19, .4, .08)
        if g % 2 and (drop or bio or fin):
            k.pon(t, "caja", .45)
        if g > 4 and g % 2 == 0:
            k.pon(t + p / 2, "tic", .4)
        if g % 4 == 0:
            for x in c:
                k.nota(t, x + 7, 3.9 * p if g != 4 else 1.9 * p, .10, "colchon")


escena, cartel = X.armar(globals())
