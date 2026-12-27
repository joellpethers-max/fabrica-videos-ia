"""De rodillas sobre el carro: los cristales del oído que te mantienen en equilibrio, en 3D realista. Las imágenes salen de fabrica/viaje_026.py.

Ficha (fabrica/pixel/psicologia.md)
Qué sintió ya: que se tambalea al cerrar los ojos. Pregunta del segundo 1: ¿cómo que tengo cristales en el oído? Qué cree la gente: que el oído solo sirve para escuchar.
Imagen nueva: volar al ras de un campo de cristales que se queda atrás cuando el carro arranca. Emoción: asombro.
A quién se lo manda: es un desafío (ojos cerrados, cuántos segundos). Qué se lleva: mirar un punto fijo y alinear cadera con rodillas.
"""
import visor3d as X
from motor import *

LIENZO = (1080, 1920, 1)
CUADROS = 30
TITULO = "Tenés cristales en el oído y te mantienen de pie 💎"
DESCRIPCION = ("De rodillas sobre el carro del reformer, el equilibrio trabaja todo el tiempo. En el oído interno hay unos canales con líquido que sienten los giros y miles de cristales diminutos de carbonato de calcio que, por su peso, se quedan atrás cuando te movés o te inclinás y doblan los pelitos de las células. El cerebro suma esa información con la vista y con lo que sienten músculos y articulaciones.\n"
               "Probá en el piso, al lado de una pared: parate en un pie y cerrá los ojos. ¿Cuántos segundos aguantás? No lo hagas si te mareás o tenés riesgo de caerte. Los mareos que se repiten necesitan una consulta.\n"
               "Recreación 3D hecha con código, no es una filmación. Está simplificada: colores y tamaños no son reales.")
HASHTAGS = "#PorDentro #Pilates #Reformer #Equilibrio #Shorts"
FUENTES = ["https://www.ncbi.nlm.nih.gov/books/NBK532978/", "https://www.ncbi.nlm.nih.gov/books/NBK10792/", "https://pmc.ncbi.nlm.nih.gov/articles/PMC5391102", "https://pmc.ncbi.nlm.nih.gov/articles/PMC5476729"]
IDEA = "De rodillas sobre el carro: cristales del oído y equilibrio, en 3D realista"
BPM = 96
P = 60 / BPM
DUR = 64 * P
DROP = (21 * P, 33 * P)
DESTELLO = False
CORTES = (-2, -1, DUR + 1, DUR + 2)
PULSO, CAJA = "tic", "gota"
SUBIDA = (12 * P, 20 * P)
SACUDIDA = 0
AMBIENTE = (200, 1300, [0, 2.4, 3.1, 7.5, 12.2, 12.6, 13.2, 20.5, 32, 40], [.03, .04, .18, .24, .26, .0, .28, .20, .03, .03])
_e = [(0, "abre los brazos", "estirar"), (1.6, "cierra los ojos", "clic"), (2.5, "se tambalea", "resorte"), (3.5, "hacia el oído", "barrido"), (5, "entra al oído", "splash"), (6, "gira", "aire"), (7, "líquido", "burbuja"), (8, "gira", "aire"), (9, "líquido", "burbuja"), (10, "al canal", "barrido"), (12, "adentro del canal", "splash"), (13, "corriente", "burbuja"), (14, "empuja la vela", "chorro"), (15, "señal", "zap"), (16.2, "vuelve", "chorro"), (17, "señal", "zap"), (18.4, "empuja", "chorro"), (19, "señal", "zap"),
      (21, "los cristales", "drop"), (22.4, "se quedan atrás", "metal"), (23, "brillan", "campana"), (24.6, "vuelven", "metal"), (25.5, "brillan", "campana"), (26.8, "bajan", "barrido"), (28, "se doblan los pelos", "resorte"), (28.8, "vuelven", "metal"), (29.5, "señal", "zap"), (31, "se quedan atrás", "metal"), (31.8, "señal", "zap"),
      (33, "cuerpo de cristal", "laser"), (34, "equilibra", "tic"), (36, "abre", "estirar"), (38, "equilibra", "tic"), (40, "cierra", "resorte"), (42, "la cadera se va", "glup"), (43.5, "error", "zap"), (45, "error", "zap"), (46.4, "se alinea", "magia"), (48, "bien", "campana"), (50, "abre", "estirar"), (52, "sonríe", "tope"), (55.2, "cierra los ojos", "clic"), (56.5, "se tambalea", "resorte"), (58, "aguanta", "tic"), (59, "aguanta", "tic"), (60, "abre los ojos", "campana"), (62, "vuelve", "aire")]
EVENTOS = [(round(b * 2) / 2 * P, q, s) for b, q, s in _e]
CARTELES = [(.2 * P, 4.3 * P, ["CRISTALES EN", "TU OÍDO"]), (21.3 * P, 25.6 * P, ["SON ESTOS", "Y PESAN"]), (28.4 * P, 32.4 * P, ["TE MOVÉS:", "AVISAN"]), (42.6 * P, 46 * P, ["LA CADERA", "NO ATRÁS"]), (47 * P, 51.4 * P, ["MIRÁ UN", "PUNTO FIJO"]), (55 * P, 62 * P, ["¿CUÁNTO", "AGUANTÁS?"])]
COLOR = [(255, 214, 120), (255, 214, 120), (120, 214, 255), (255, 110, 96), (150, 245, 150), (255, 214, 120)]
ALTURA = {2: 1500, 3: 1500, 4: 1500, 5: 1440}
CAMARA = [(0, 540, 960, 1), (DUR, 540, 960, 1)]
CLIP3D = "viaje_026"
FUERZA = .045
SALTOS = (5, 12, 14, 16.2, 18.4, 21, 24.6, 28.8, 31, 33, 42)
CORTES3D = ((5, (130, 60, 40), .30), (12, (180, 215, 250), .28), (21, (255, 236, 190), .26), (33, (255, 248, 238), .22), (52, (255, 250, 240), .16))
NOTAS = [(5.3, 8.6, "ANATOMÍA", "OÍDO INTERNO", "El caracol escucha.\nLo de arriba te equilibra"), (8.7, 11.8, "ANATOMÍA", "TRES CANALES", "Aros con líquido, uno para\ncada dirección de giro"), (12.3, 16.1, "FISIOLOGÍA", "GIRÁS LA CABEZA", "El líquido se atrasa\ny empuja esta vela de gel"), (16.2, 20.8, "FISIOLOGÍA", "PELITOS", "Se doblan y la célula\nle avisa al cerebro"),
         (21.3, 26.2, "ANATOMÍA", "OTOLITOS", "Miles de cristales de\ncarbonato de calcio"), (27.4, 32.8, "FISIOLOGÍA", "EL CARRO ARRANCA", "Los cristales se quedan atrás\ny doblan los pelitos"), (33.3, 41.7, "BIOMECÁNICA", "EQUILIBRIO", "Tu peso tiene que caer\nadentro de la base"), (42.1, 46.3, "BIOMECÁNICA", "ERROR", "Cadera atrás: la cintura\nhace todo el trabajo"), (46.8, 51.8, "BIOMECÁNICA", "BIEN", "Cadera sobre rodillas:\nel centro sostiene")]
FLECHAS = [(5.8, 8.4, (300, 1420), (60, 1640), "CARACOL")]
RUTA = [(5.1, 88, 30), (33, 88, 30)]
PUNTO = lambda b: (70, 170, 255) if b < 21 else (255, 200, 90)


def medidas(a, b, q):
    mal = q["g"] > .4
    c = X.ROJO if mal else X.VERDE
    k = X.sua(b, 33.4, .5) * (1 - X.sua(b, 51.5, .4))
    m, p = X.px(q["masa"]), X.px(q["piso"])
    X.linea(a, [X.px(q["ba"]), X.px(q["bb"])], (255, 255, 255), k * .9, 7)                                     # base de apoyo
    n = 20
    X.linea(a, [(m[0], m[1] + (p[1] - m[1]) * i / (n - 1)) for i in range(n)], c, k, 7, False, True)             # por dónde cae el peso
    X.pega(a, X.chico("PESO", c, 46), int(m[0] + 34), int(m[1] - 34), k)
    X.linea(a, [(m[0] - 1, m[1]), (m[0] + 1, m[1])], c, k, 12)
    if b < 42:
        X.flecha(a, X.px(q["glu"]), (40, 1080), "GLÚTEO", k, (255, 150, 130))
        v = X.px(q["abd"])
        X.flecha(a, (v[0] - 8, v[1] + 72), (800, 1190), "ABDOMEN", k, (255, 150, 130))
    elif mal:
        z, r = X.px(q["cad"]), X.px(q["rod"])
        X.tira(a, (r[0], z[1]), (z[0], z[1]), X.ROJO, X.sua(b, 42.6, .4) * (1 - X.sua(b, 46.2, .4)), 11)
    else:
        o = X.px(q["ojo"])
        k2 = X.sua(b, 47, .4) * k
        X.linea(a, [(o[0] + 20 + (1040 - o[0] - 20) * i / 13, o[1]) for i in range(14)], (255, 255, 255), k2, 4, False, True)      # la mirada


def MUSICA(k):
    p = k.p
    ac = [(0, 4, 11), (-3, 0, 7), (5, 9, 12), (-5, 2, 7)]
    for g in range(64):
        t = g * p
        if g == 20:
            continue
        c = ac[g // 4 % 4]
        drop, bio, fin = 21 <= g < 33, 33 <= g < 52, g >= 52
        k.pon(t, "latido", 1.2 if drop or fin else .6)
        k.nota(t, c[0] - 3, .7 * p, .38 if drop or fin else .24, "bajo")
        for j, n in enumerate((12, 19, 16, 24) if drop else (12, 16)):             # campanitas de cristal
            k.nota(t + j * p / (4 if drop else 2), c[(g + j) % 3] + 9 + (12 if j % 2 else 0) + (12 if drop else 0), .45, .11 if drop else .10)
        if g % 2 and g > 11:
            k.pon(t, "caja", .4 if drop or fin else .22)
        if g > 4 and g % 2 == 0:
            k.pon(t + p / 2, "tic", .45)
        if g % 4 == 0:
            for x in c:
                k.nota(t, x + 9, 4 * p if g != 16 else 3.9 * p, .10, "colchon")
        if (drop or fin) and g % 8 == 5:
            k.nota(t, c[2] - 3, 2 * p, .10, "silbido")


escena, cartel = X.armar(globals())
