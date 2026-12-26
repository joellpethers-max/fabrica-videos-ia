"""Brazos en correas, acostado: el viaje de la orden del cerebro en 3D realista. Las imágenes salen de fabrica/viaje_022.py."""
import visor3d as X
from motor import *

LIENZO = (1080, 1920, 1)
TITULO = "Esto pasa en tu cuerpo antes de mover un brazo ⚡"
DESCRIPCION = ("Brazos en correas, acostado en el reformer. La orden sale de la corteza motora, baja por la médula, salta por el nervio y llega al brazo en unas 2 centésimas de segundo. "
               "Ahí el nervio suelta acetilcolina y los filamentos del músculo tiran: el dorsal ancho, el tríceps y el deltoides posterior bajan el brazo contra los resortes.\n"
               "Recreación 3D hecha con código, no es una filmación. Está simplificada: colores y chispas no son reales, y en la médula la señal pasa a una segunda neurona. Si te duele el hombro, consultá a un profesional.")
HASHTAGS = "#PorDentro #Pilates #Reformer #Cerebro #Shorts"
FUENTES = ["https://www.ncbi.nlm.nih.gov/books/NBK10921/", "https://openstax.org/books/anatomy-and-physiology-2e/pages/10-3-muscle-fiber-contraction-and-relaxation", "https://www.kenhub.com/en/library/physiology/saltatory-conduction",
           "https://pmc.ncbi.nlm.nih.gov/articles/PMC11076191", "https://s3.amazonaws.com/s3.pilates.com/resources/instructions/10829_A2fitkit.pdf"]
IDEA = "Brazos en correas: la orden viaja del cerebro al músculo, en 3D realista"
BPM = 120
P = .5
DUR = 80 * P
DROP = (50 * P, 66 * P)
DESTELLO = False
CORTES = (-2, -1, DUR + 1, DUR + 2)
PULSO, CAJA = "tecla", "zap"
SUBIDA = (30 * P, 49 * P)
SACUDIDA = 0
AMBIENTE = (90, 700, [0, 2.8, 3.2, 12, 13, 20, 24.4, 24.6, 25, 29, 40], [.02, .02, .16, .16, .05, .16, .20, .0, .20, .02, .02])
_e = [(0, "brazos arriba", "tope"), (1, "piensa", "gota"), (1.5, "la cabeza se vuelve de cristal", "laser"), (3, "chispa", "zap"), (4, "se enciende la corteza", "magia"), (5, "entra al cerebro", "barrido"), (6, "bosque de neuronas", "aire"), (7, "chispa", "tic"), (8, "llegan señales", "tic"), (8.5, "llegan señales", "tic"), (9, "llegan señales", "tic"),
      (9.5, "llegan señales", "tic"), (10, "¡dispara!", "zap"), (11, "baja por el axón", "laser"), (12, "otra dispara", "tic"), (13, "baja", "soplido"), (14, "baja", "tic"), (15, "baja", "soplido"), (16, "baja", "tic"), (17, "sale", "barrido"),
      (18, "cuerpo de cristal", "corte"), (19, "sale del cerebro", "laser"), (20, "médula", "tic"), (21, "médula", "tic"), (22, "cambia de neurona", "zap"), (23, "nervio del brazo", "laser"), (24, "codo", "tic"), (25, "mano", "zap")]
_e += [(b, "salta de nodo en nodo", "laser" if b % 2 else "zap") for b in range(26, 40)]
_e += [(40, "llega al final del nervio", "barrido"), (41, "baja", "laser"), (42, "suelta acetilcolina", "splash"), (43, "se encienden los receptores", "magia"), (44, "suelta acetilcolina", "splash"), (45, "receptores", "tic"), (46, "suelta acetilcolina", "splash"), (47, "receptores", "tic"), (48, "suelta acetilcolina", "splash"), (50, "los filamentos tiran", "drop")]
_e += [(b, "tiran", "golpe" if b % 2 else "glup") for b in range(51, 58)]
_e += [(58, "baja los brazos", "estirar"), (59, "resortes", "resorte"), (60, "frena la vuelta", "aire"), (61, "vuelve", "tope"), (62, "baja los brazos", "estirar"), (63, "resortes", "resorte"), (64, "frena la vuelta", "aire"), (65, "vuelve", "tope"), (66, "sube los hombros", "resorte"), (67, "error", "zap"), (68, "cuello duro", "zap"), (69, "suelta", "suspiro"),
       (70, "hombros abajo", "magia"), (71, "baja", "estirar"), (72, "vuelve", "tope"), (73, "sonríe", "campana"), (74, "baja", "estirar"), (75, "vuelve", "aire"), (76, "tope", "tope"), (77, "baja", "estirar"), (78, "vuelve", "aire"), (79, "listo", "tope")]
EVENTOS = [(b * P, q, s) for b, q, s in _e]
CARTELES = [(.3 * P, 5.2 * P, ["TU CEREBRO", "DISPARA"]), (20 * P, 25.4 * P, ["MENOS QUE", "UN PARPADEO"]), (27 * P, 31.5 * P, ["LA SEÑAL", "SALTA"]), (42.3 * P, 46.5 * P, ["SUELTA", "UN MENSAJE"]), (50.4 * P, 55.5 * P, ["TU MÚSCULO", "TIRA"]), (69.6 * P, 72.8 * P, ["HOMBROS LEJOS", "DE OREJAS"])]
COLOR = [(110, 200, 255), (255, 220, 120), (110, 200, 255), (255, 190, 90), (255, 120, 110), (150, 245, 150)]
CAMARA = [(0, 540, 960, 1), (DUR, 540, 960, 1)]
CLIP3D = "viaje_022"
FUERZA = .045
SALTOS = (3, 6, 10, 18, 22, 26, 28, 30, 32, 34, 36, 38, 42, 44, 46, 48, 50, 51, 52, 53, 54, 55, 56, 57, 66)
CORTES3D = ((1.4, (190, 225, 255), .20), (6, (200, 232, 255), .30), (18, (190, 225, 255), .25), (26, (150, 210, 255), .25), (40, (70, 40, 120), .30), (50, (255, 200, 180), .25), (58, (255, 250, 240), .22), (66, (255, 250, 240), .16), (73, (255, 250, 240), .18))
NOTAS = [(6.3, 11.4, "ANATOMÍA", "CORTEZA MOTORA", "Millones de neuronas\nplanean el movimiento"), (11.5, 17.9, "FISIOLOGÍA", "AXÓN", "La orden baja como\nuna señal eléctrica"), (18.3, 21.8, "ANATOMÍA", "MÉDULA ESPINAL", "Ahí la señal pasa\na otra neurona"), (21.9, 25.9, "FISIOLOGÍA", "NERVIO DEL BRAZO", "Cerebro a brazo: unas\n2 centésimas de segundo"),
         (26.3, 33, "ANATOMÍA", "MIELINA", "Vainas de grasa\naíslan el nervio"), (33.1, 39.9, "FISIOLOGÍA", "NERVIO", "La señal salta de hueco\nen hueco: así va más rápido"), (40.3, 49, "FISIOLOGÍA", "NERVIO Y MÚSCULO", "La acetilcolina cruza\ny despierta al músculo"),
         (50.2, 57.9, "FISIOLOGÍA", "FIBRA MUSCULAR", "Las cabezas de miosina\ntiran de la actina"), (58.3, 65.9, "BIOMECÁNICA", "BRAZO", lambda q: "Contra el resorte:\nel dorsal baja el brazo" if ((q or {}).get("fase", 0) < .5) else "Al volver, el dorsal\nfrena los resortes"),
         (66.2, 69.4, "BIOMECÁNICA", "ERROR", "El trapecio sube los\nhombros a las orejas"), (69.6, 72.9, "BIOMECÁNICA", "BIEN", "Hombros abajo:\ntrabaja la espalda")]
FLECHAS = [(7, 9.8, (520, 1500), (560, 1660), "NEURONA"), (28, 32.8, (520, 1180), (300, 1620), "MIELINA"), (40.8, 41.9, (620, 880), (650, 640), "NERVIO"), (43.2, 45.4, (330, 1300), (60, 1560), "RECEPTORES")]
RUTA = [(6.2, 75, 22), (18, 75, 24), (18.5, 75, 30), (21.8, 75, 70), (22.5, 98, 74), (25.8, 114, 160), (26, 112, 80), (40, 114, 118), (58, 114, 120)]
PUNTO = lambda b: (60, 150, 255)


def _fase(b):
    f = (b - 58) % 4
    return 0. if f < 2.1 else 1.


def medidas(a, b, q):
    if b < 26:
        k = X.sua(b, 18.4, .4)
        X.flecha(a, X.px(q["cerebro"]), (60, 620), "CEREBRO", k * (1 - X.sua(b, 21.6, .3)), (255, 190, 180))
        X.flecha(a, X.px(q["medula"]), (520, 1160), "MÉDULA", k * (1 - X.sua(b, 25, .4)), (255, 226, 130))
        X.flecha(a, X.px(q["nervio"]), (700, 640), "NERVIO", X.sua(b, 22, .4), (120, 205, 255))
        return
    if b < 66:
        q["fase"] = _fase(b)
        k = X.sua(b, 58.3, .4)
        X.flecha(a, X.px(q["dorsal"]), (420, 1240), "DORSAL ANCHO", k, (255, 150, 130))
        X.flecha(a, X.px(q["tri"]), (60, 1160), "TRÍCEPS", k, (255, 150, 130))
        T, M_ = X.px(q["hombro"]), X.px(q["mano"])
        X.angulo(a, T, M_, (T[0] + 200, T[1] + 6), "%d°" % round(max(q["ang"], 0)), X.VERDE, k, 130, (240, 210))
    else:
        mal = q["sube"] > .5
        c = X.ROJO if mal else X.VERDE
        k = X.sua(b, 66.3, .4)
        for o, h in zip(q["oreja"], q["hs"]):
            X.linea(a, [X.px(o), X.px(h)], c, k, 7)
        if mal:
            X.flecha(a, X.px(q["trap"]), (50, 800), "TRAPECIO", k, X.ROJO)


def MUSICA(k):
    p = k.p
    ac = [(0, 3, 7), (-4, 0, 3), (3, 7, 10), (-2, 2, 5)]
    for g in range(80):
        t = g * p
        if g == 49:
            continue
        c = ac[g // 4 % 4]
        dentro, drop = 6 <= g < 58, 50 <= g < 66
        k.pon(t, "latido", 1.35 if drop else .95 if dentro else .7)
        n = 4 if drop or 26 <= g < 40 else 2                  # el arpegio corre como la señal
        for j in range(n):
            k.nota(t + j * p / n, c[(g * n + j) % 3] + 9 + 12 * ((g + j) % 2), .22, .17 if drop else .12)
        k.nota(t + p / 2, c[0] - 3, .4 * p, .40 if drop else .24, "bajo")
        if g % 2 and g > 5:
            k.pon(t, "caja", .5 if drop else .22)
        if g % 4 == 0:
            for x in c:
                k.nota(t, x + 9, 4 * p if g != 48 else .9 * p, .10, "colchon")
        if drop and g % 4 == 2:
            k.nota(t, c[2] - 3, 1.6 * p, .11, "silbido")


escena, cartel = X.armar(globals())
