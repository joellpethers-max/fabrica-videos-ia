"""Plancha larga en el reformer: por qué te falta el aire, en 3D realista. Las imágenes salen de fabrica/viaje_037.py.

Ficha (fabrica/pixel/psicologia.md)
Qué sintió ya: la desesperación por respirar en la plancha. Pregunta del segundo 1: ¿por qué me falta el aire? Qué cree la gente: que se quedó sin oxígeno.
Imagen nueva: la sangre llenándose de moléculas y las neuronas que se encienden en alarma. Emoción: sorpresa. A quién se lo manda: a quien aguanta el aire sin darse cuenta.
Qué se lleva: soltar el aire al volver y no dejar caer la cintura.
"""
import visor3d as X
from motor import *

LIENZO = (1080, 1920, 1)
CUADROS = 30
TITULO = "No te falta OXÍGENO: por qué te ahogás en la plancha 😮‍💨🧠"
DESCRIPCION = ("Cuando trabás el aire, en la sangre se junta dióxido de carbono. Neuronas de la base del cerebro lo detectan y dan la orden de respirar. Por eso las ganas de respirar aparecen mucho antes de quedarte sin oxígeno.\n"
               "El error común es aguantar el aire: la presión sube y suele perderse la línea del cuerpo. Tomá aire cuando el carro se va y soltalo al volver.\n"
               "Si te falta el aire en reposo, con esfuerzos chicos o con dolor de pecho, consultá.\n"
               "Recreación 3D hecha con código, no es una filmación. Está simplificada: también influyen otras señales, y los colores y tamaños no son reales.")
HASHTAGS = "#PorDentro #Pilates #Reformer #Plancha #Shorts"
FUENTES = ["https://pmc.ncbi.nlm.nih.gov/articles/PMC4559867/", "https://www.ncbi.nlm.nih.gov/books/NBK482414/"]
IDEA = "Plancha larga: por qué falta el aire (dióxido de carbono) y cómo respirar, en 3D realista"
BPM = 78
P = 60 / BPM
DUR = 52 * P
DROP = (14 * P, 24 * P)
DESTELLO = False
CORTES = (-2, -1, DUR + 1, DUR + 2)
PULSO, CAJA = "latido", "metal"
SUBIDA = (9 * P, 13 * P)
SACUDIDA = 0
AMBIENTE = (110, 700, [0, 3.6, 4.0, 10.4, 11, 18.2, 18.8, 33.4, 34.2, 40], [.03, .04, .20, .22, .18, .20, .04, .04, .03, .03])
_e = [(0, "plancha", "tope"), (1, "se va", "estirar"), (2.5, "vuelve", "estirar"), (4, "hacia la cabeza", "barrido"), (5, "adentro de la sangre", "splash"), (6, "corriente", "chorro"), (7.5, "molécula", "pop"), (8.5, "más moléculas", "burbuja"), (9.5, "más", "pop"), (10.5, "más", "burbuja"), (11.5, "más", "pop"), (12.5, "lleno", "glup"),
      (14, "neuronas", "drop"), (15, "se cargan", "tecla"), (16, "se cargan", "tecla"), (17, "dispara", "zap"), (18, "dispara", "zap"), (19, "dispara", "zap"), (20, "dispara", "zap"), (21, "más rápido", "zap"), (22, "alarma", "zap"), (22.5, "alarma", "zap"),
      (24, "cuerpo de cristal", "laser"), (25, "toma aire", "aire"), (26.5, "suelta", "soplido"), (28, "traba el aire", "tope"), (29.5, "se hunde", "golpe"), (31, "alarma", "zap"), (32, "alarma", "zap"), (33, "alarma", "zap"), (34.5, "respira", "suspiro"), (36, "se alinea", "campana"), (38, "suelta el aire", "soplido"), (40, "toma aire", "aire"), (42, "suelta el aire", "soplido"),
      (44, "Pipo", "magia"), (46, "suelta el aire", "soplido"), (48, "toma aire", "aire"), (50, "suelta el aire", "soplido")]
EVENTOS = [(round(b * 2) / 2 * P, q, s) for b, q, s in _e]
CARTELES = [(.15 * P, 4.5 * P, ["¿TE FALTA", "EL AIRE?"]), (7 * P, 12.4 * P, ["SE JUNTA", "CO₂"]), (17 * P, 22.6 * P, ["ALARMA:", "¡RESPIRÁ!"]), (29.2 * P, 33.6 * P, ["ERROR:", "TRABAR EL AIRE"]), (37.2 * P, 42.8 * P, ["SOLTÁ", "AL VOLVER"]), (45 * P, 51 * P, ["¿AGUANTABAS", "EL AIRE?"])]
VOZ = [(0.15, 3.3, "¿Por qué te falta el aire en la plancha?"),
       (3.7, 10.3, "No te quedaste sin oxígeno. Trabaste la respiración, y en la sangre se junta dióxido de carbono."),
       (10.9, 17.9, "Estas neuronas, en la base del cerebro, lo detectan y dan la alarma: ¡respirá!"),
       (18.5, 21.6, "La orden baja por un nervio hasta el diafragma."),
       (21.9, 26.4, "El error es trabar el aire: la cintura se hunde y la alarma suena."),
       (26.9, 33.3, "Tomá aire cuando el carro se va, y soltalo al volver, con el cuerpo en una línea."),
       (34.0, 39.0, "Ahora decime: ¿aguantabas el aire sin darte cuenta?")]
COLOR = [(255, 180, 130), (190, 160, 255), (255, 150, 90), (255, 120, 96), (150, 245, 150), (255, 180, 130)]
ALTURA = {1: 1540, 2: 1540, 3: 1540, 4: 1540, 5: 1500}
CAMARA = [(0, 540, 960, 1), (DUR, 540, 960, 1)]
CLIP3D = "viaje_037"
FUERZA = .045
SALTOS = (5, 14, 17, 22, 24, 29.5)
CORTES3D = ((5, (190, 50, 40), .28), (14, (90, 90, 220), .26), (24, (255, 246, 236), .20), (44, (255, 246, 238), .16))
NOTAS = [(5.3, 9.2, "FISIOLOGÍA", "DENTRO DE LA SANGRE", "Violeta: dióxido\nde carbono"), (9.5, 13.7, "FISIOLOGÍA", "SIN SOLTAR EL AIRE", "No sale por el pulmón\ny se acumula"), (14.4, 18.8, "ANATOMÍA", "BASE DEL CEREBRO", "Neuronas que miden\nla acidez de la sangre"), (19.1, 23.7, "FISIOLOGÍA", "LA ALARMA", "Cuanto más se junta,\nmás seguido disparan"),
         (24.4, 27.8, "ANATOMÍA", "NERVIO FRÉNICO", "Del cuello\nal diafragma"), (28.3, 34, "BIOMECÁNICA", "ERROR: SIN AIRE", "La cintura cae y\ncarga la espalda"), (34.6, 43.8, "BIOMECÁNICA", "BIEN: EN LÍNEA", "Hombro, cadera y tobillo,\nsoltando el aire")]
FLECHAS = []
RUTA = [(5.1, 78, 90), (13.7, 78, 90), (14.1, 75, 42), (24, 75, 42)]
PUNTO = lambda b: (190, 150, 255) if b < 14 else (255, 150, 80) if b < 24 else (255, 200, 120)


def medidas(a, b, q):
    """Diafragma, línea del cuerpo y cuánto dióxido de carbono se junta."""
    k = X.sua(b, 24.5, .5) * (1 - X.sua(b, 27.6, .4))
    X.flecha(a, X.px(q["dia"]), (110, 1330), "DIAFRAGMA", k, (255, 170, 130))
    k = X.sua(b, 29., .6) * (1 - X.sua(b, 43.4, .4))
    c = X.ROJO if q["g"] > .25 else X.VERDE
    X.linea(a, [X.px(q["hom"]), X.px(q["lum"]), X.px(q["cad"]), X.px(q["tob"])], c, k, 7, False)
    k = X.sua(b, 27.8, .5) * (1 - X.sua(b, 43.4, .4))
    p = max(0., min(1., q["c"]))
    c = X.ROJO if p > .75 else (200, 165, 255)
    x, y0, y1 = 95, 1380, 860
    X.linea(a, [(x, y0), (x, y1)], (255, 255, 255), k * .55, 17, False)
    X.linea(a, [(x, y0), (x, y0 + (y1 - y0) * max(p, .03))], c, k, 12, False)
    X.pega(a, X.chico("CO2", (255, 255, 255), 38), 60, 1412, k)


def MUSICA(k):
    """Tensa al principio, con el pulso cada vez más apretado; se abre y respira cuando Pipo suelta el aire."""
    p = k.p
    ac = [(0, 3, 7), (-4, 0, 3), (-2, 2, 5), (-5, -2, 2)]
    lu = [(3, 7, 10), (-2, 2, 5), (0, 3, 7), (-4, 0, 3)]
    for g in range(52):
        t = g * p
        if g in (13, 23):
            continue
        sangre, neu, bio, mal, bien = 5 <= g < 14, 14 <= g < 24, 24 <= g < 44, 28 <= g < 34, g >= 35
        c = (lu if bien else ac)[g // 4 % 4]
        k.nota(t, c[0] - 5, .9 * p, .34 if neu or bien else .26, "bajo")
        if not bien:
            k.nota(t + .5 * p, c[0] - 5, .3 * p, .18 if g > 2 else .10, "bajo")
        if neu or mal:
            for j in range(4):
                k.nota(t + j * p / 4, c[j % 3] + 12 + (12 if g >= 20 and j == 3 else 0), .18, .09)
        if sangre and g % 2 == 0:
            k.nota(t, c[g // 2 % 3] + 12, .5, .11)
        if bien:
            for j in range(2):
                k.nota(t + j * p / 2, c[(g + j) % 3] + 12, .6, .12)
            k.pon(t + p / 2, "tic", .3)
        if g % 2 and (neu or bien):
            k.pon(t, "caja", .3)
        if g % 4 == 0:
            for x in c:
                k.nota(t, x + 7, (3.8 if g not in (12, 20) else 1. if g == 12 else 2.9) * p, .11, "colchon")
        if bien and g % 4 == 3:
            k.nota(t, c[2] + 5, 1.4 * p, .08, "silbido")


escena, cartel = X.armar(globals())
