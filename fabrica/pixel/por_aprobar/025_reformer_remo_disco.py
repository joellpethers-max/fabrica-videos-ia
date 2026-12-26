"""Remo sentado en el reformer: por qué a la noche medís menos, en 3D realista. Las imágenes salen de fabrica/viaje_025.py.

Ficha (fabrica/pixel/psicologia.md)
Qué sintió ya: la espalda cansada al final del día. Pregunta del segundo 1: ¿cómo que mido menos? Qué cree la gente: que la altura es fija y que el disco es un hueso.
Imagen nueva: volar adentro del disco, ver el agua que se escapa de día y vuelve de noche. Emoción: asombro.
A quién se lo manda: a cualquiera que pueda medirse dos veces y comprobarlo hoy. Qué se lleva: sentarse alto, no colgarse del cuello, descansar acostado.
"""
import visor3d as X
from motor import *

LIENZO = (1080, 1920, 1)
CUADROS = 30
TITULO = "¿Por qué de noche medís menos? Mirá tu columna 📏"
DESCRIPCION = ("Remo sentado en el reformer. Con el peso del día, los discos de la columna pierden parte de su agua y bajan un poco; acostado la recuperan. En un estudio con adultos jóvenes la diferencia fue de unos 19 mm, cerca del 1% de la altura, y más de la mitad se perdió en la primera hora de levantarse. Es normal. "
               "Probalo: medite al despertar y otra vez a la noche, y contame cuánto te dio.\n"
               "El centro del disco adulto casi no tiene vasos: el oxígeno y el azúcar le llegan de a poco desde el hueso vecino. Doblarse al máximo sentado sube la presión del disco (medida directa en un voluntario). Si te duele la espalda, consultá a un profesional.\n"
               "Recreación 3D hecha con código, no es una filmación. Está simplificada: colores, tamaños y tiempos no son reales.")
HASHTAGS = "#PorDentro #Pilates #Reformer #Columna #Shorts"
FUENTES = ["https://scilit.com/publications/54cf6a90b28c1186def73df917b79ed6", "https://pubmed.ncbi.nlm.nih.gov/21944584/", "https://pmc.ncbi.nlm.nih.gov/articles/PMC3207351", "https://pmc.ncbi.nlm.nih.gov/articles/PMC6112070", "https://pubmed.ncbi.nlm.nih.gov/10222525/"]
IDEA = "Remo sentado: el disco de la columna pierde y recupera agua, en 3D realista"
BPM = 84
P = 60 / BPM
DUR = 56 * P
DROP = (12 * P, 26 * P)
DESTELLO = False
CORTES = (-2, -1, DUR + 1, DUR + 2)
PULSO, CAJA = "latido", "soplido"
SUBIDA = (5 * P, 11 * P)
SACUDIDA = 0
AMBIENTE = (90, 700, [0, 2.6, 3, 7.6, 7.9, 8.6, 14.5, 16.5, 18.6, 22, 40], [.03, .04, .20, .26, .0, .30, .26, .10, .16, .04, .03])
_e = [(0, "estira los brazos", "estirar"), (1, "da la vuelta", "barrido"), (2, "vuelve", "resorte"), (3, "hacia la espalda", "aire"), (4, "entra a la columna", "corte"), (5, "dos vértebras", "tope"), (6, "aprieta", "glug"), (7, "vuelve", "burbuja"), (8, "aprieta", "glug"), (9, "vuelve", "burbuja"), (10, "aprieta", "glug"),
      (12, "adentro del gel", "splash"), (13, "gotas", "gota"), (14, "pesa el día", "golpe"), (15, "se escapa el agua", "chorro"), (16, "pesa", "golpe"), (17, "se escapa", "chorro"), (18, "pesa", "golpe"), (19, "queda bajo", "suspiro"), (21, "llega la noche", "magia"), (22, "gota", "gota"), (22.5, "gota", "gota"), (23, "vuelve el agua", "burbuja"), (24, "vuelve", "glup"), (25, "lleno", "burbuja"),
      (26, "capilares", "corte"), (27, "suben", "burbuja"), (28, "oxígeno", "tic"), (29, "azúcar", "tic"), (30, "célula", "magia"), (31, "cuerpo de cristal", "laser"), (32, "estira", "estirar"), (34, "vuelve", "resorte"), (36, "estira", "estirar"), (38, "vuelve", "resorte"), (39.8, "se desploma", "glup"), (41, "error", "zap"), (42, "el cuello tira", "zap"), (43.8, "crece", "magia"), (45, "alto", "campana"),
      (48, "estira", "estirar"), (50, "sonríe", "campana"), (52, "estira", "estirar"), (54, "vuelve", "resorte")]
EVENTOS = [(round(b * 2) / 2 * P, q, s) for b, q, s in _e]
CARTELES = [(.2 * P, 3.5 * P, ["DE NOCHE", "MEDÍS MENOS"]), (12.4 * P, 15.6 * P, ["TU COLUMNA", "PIERDE AGUA"]), (21.6 * P, 25.2 * P, ["DORMIDO", "SE RECARGA"]), (40.2 * P, 43.4 * P, ["NO TE", "DESPLOMES"]), (44.4 * P, 48 * P, ["CRECÉ", "HACIA ARRIBA"]), (50.4 * P, 55 * P, ["MEDITE Y", "CONTAME"])]
COLOR = [(255, 200, 90), (120, 214, 255), (170, 190, 255), (255, 110, 96), (150, 245, 150), (255, 200, 90)]
ALTURA = {3: 1470, 4: 1470, 5: 1440}
CAMARA = [(0, 540, 960, 1), (DUR, 540, 960, 1)]
CLIP3D = "viaje_025"
FUERZA = .045
SALTOS = (4, 6, 8, 10, 12, 14, 16, 18, 26, 31, 40)
CORTES3D = ((4, (40, 60, 130), .30), (12, (190, 225, 255), .28), (26, (90, 40, 60), .28), (31, (255, 248, 238), .22), (50, (255, 250, 240), .16))
NOTAS = [(4.3, 8, "ANATOMÍA", "DISCO", "Entre dos vértebras:\nanillo firme, centro de gel"), (8.1, 11.8, "BIOMECÁNICA", "AMORTIGUADOR", "Con la carga se aplasta\ny el anillo la contiene"), (12.3, 16.9, "FISIOLOGÍA", "DE DÍA", "El peso exprime de a poco\nparte del agua del gel"), (17, 20.9, "FISIOLOGÍA", "AL FINAL DEL DÍA", "Discos más bajos: cerca\nde 1% menos de altura"), (21.5, 25.8, "FISIOLOGÍA", "ACOSTADO", "Sin peso, estos cepillos\nvuelven a atraer el agua"),
         (26.3, 30.8, "FISIOLOGÍA", "CASI SIN VASOS", "Oxígeno y azúcar llegan\nde a poco desde el hueso"), (31.3, 39.5, "BIOMECÁNICA", "SENTADO ALTO", "La espalda sostiene,\nlos brazos reman"), (39.9, 43.6, "BIOMECÁNICA", "ERROR", "Muy doblado sube la presión\ndel disco y tira el cuello"), (44, 49.8, "BIOMECÁNICA", "BIEN", "Cabeza sobre la cadera\ny costillas en su lugar")]
FLECHAS = [(4.8, 7.8, (560, 960), (560, 1330), "GEL"), (8.4, 10.4, (800, 900), (640, 1480), "ANILLO"), (27, 30.6, (230, 1420), (330, 1650), "CAPILAR")]
RUTA = [(4.2, 75, 138), (12, 75, 138), (31, 75, 138)]
PUNTO = lambda b: (255, 200, 110) if b < 12 else (70, 170, 255) if b < 26 else (255, 90, 80)


def medidas(a, b, q):
    mal = q["s"] > .4
    c = X.ROJO if mal else X.VERDE
    k = X.sua(b, 31.4, .5) * (1 - X.sua(b, 49.6, .4))
    X.linea(a, [X.px(p) for p in q["col"]], c, k * .85, 6, False)
    if b < 39.5:
        X.flecha(a, X.px(q["ere"]), (40, 1480), "ERECTORES", k, (255, 150, 130))
    else:
        o, h, z = X.px(q["ore"]), X.px(q["hom"]), X.px(q["cad"])
        n = 24
        X.linea(a, [(z[0], z[1] + (o[1] - 160 - z[1]) * i / (n - 1)) for i in range(n)], (255, 255, 255), k * .8, 4, False, True)      # la vertical sobre la cadera
        if mal:
            X.tira(a, (z[0], o[1]), (o[0] - 20, o[1]), X.ROJO, k * X.sua(b, 40.6, .4) * (1 - X.sua(b, 43.4, .4)), 10)
        elif q["a"] > .3:
            X.tira(a, (z[0] + 230, h[1] + 40), (z[0] + 230, h[1] - 170), X.VERDE, k * X.sua(b, 44.6, .4), 11)


def MUSICA(k):
    p = k.p
    ac = [(0, 4, 7), (-3, 0, 4), (-7, -3, 0), (-5, -1, 2)]
    for g in range(56):
        t = g * p
        if g == 11:
            continue
        c = ac[g // 4 % 4]
        dia, noche, fin = 12 <= g < 21, 21 <= g < 31, g >= 44
        k.pon(t, "latido", 1.2 if dia or fin else .45 if noche else .7)
        if not noche:
            k.nota(t, c[0] - 3, .8 * p, .40 if dia or fin else .26, "bajo")
        if g % 2 and g > 3 and not noche:
            k.pon(t, "caja", .45 if dia or fin else .25)
        for j in range(4 if noche or dia else 3):                 # de noche, notas altas y sueltas como gotas
            n = 4 if noche or dia else 3
            k.nota(t + j * p / n, c[(g + j) % 3] + 9 + (12 if noche or j == n - 1 else 0), .5 if noche else .25, .11 if noche else .14)
        if g % 4 == 0:
            for x in c:
                k.nota(t, x + 9, 4 * p if g != 8 else 2.8 * p, .10, "colchon")
        if (noche or fin) and g % 8 == 4:
            k.nota(t, c[2] - 3, 2 * p, .10, "silbido")


escena, cartel = X.armar(globals())
