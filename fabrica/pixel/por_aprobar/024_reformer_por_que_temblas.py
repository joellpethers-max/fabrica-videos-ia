"""Sostener la pierna a mitad de camino en el reformer: por qué tiembla, en 3D realista. Las imágenes salen de fabrica/viaje_024.py.

Ficha (fabrica/pixel/psicologia.md)
Qué sintió ya: la pierna que tiembla sola en clase. Pregunta del segundo 1: ¿por qué tiembla? Qué cree la gente: que es debilidad o que algo anda mal.
Imagen nueva: los equipos de fibras del músculo que se turnan, cada uno de un color, y de golpe entran todos desparejos.
Emoción: asombro y alivio. A quién se lo manda: a quien tiembla en clase, o a la profe. Qué se lleva: no trabar la rodilla; bajar un resorte si pierde el control.
"""
import math
import visor3d as X
from motor import *

LIENZO = (1080, 1920, 1)
CUADROS = 30
TITULO = "¿Por qué temblás en pilates? Mirá adentro 🫨"
DESCRIPCION = ("Sostener la pierna a mitad de camino en el reformer. Adentro del músculo las fibras trabajan por equipos (unidades motoras) y cada equipo da empujones cortos. Cuando se cansan, el sistema nervioso suma más equipos y la fuerza sale despareja: eso se ve como temblor. "
               "En un esfuerzo es común y no quiere decir que seas débil. Si perdés el control, bajá un resorte o descansá. Si temblás en reposo, te mareás o aparece dolor, consultá a un profesional.\n"
               "¿A vos qué ejercicio te hace temblar?\n"
               "Recreación 3D hecha con código, no es una filmación. Está simplificada: los colores no son reales, los equipos son muchos más y el temblor está agrandado.")
HASHTAGS = "#PorDentro #Pilates #Reformer #Temblor #Shorts"
FUENTES = ["https://pmc.ncbi.nlm.nih.gov/articles/PMC9694672", "https://pmc.ncbi.nlm.nih.gov/articles/PMC6027928", "https://pmc.ncbi.nlm.nih.gov/articles/PMC5629984", "https://pmc.ncbi.nlm.nih.gov/articles/PMC2278734", "https://pmc.ncbi.nlm.nih.gov/articles/PMC8101995/"]
IDEA = "Sostener la pierna: por qué tiembla el músculo, en 3D realista"
BPM = 108
P = 60 / BPM
DUR = 72 * P
DROP = (11 * P, 17 * P)
DESTELLO = False
CORTES = (-2, -1, DUR + 1, DUR + 2)
PULSO, CAJA = "latido", "golpe"
SUBIDA = (5 * P, 10 * P)
SACUDIDA = 0
AMBIENTE = (80, 600, [0, 2.6, 2.9, 5.5, 5.7, 6.1, 9.4, 15, 31, 40], [.03, .03, .20, .26, .0, .30, .24, .20, .03, .03])
_e = [(0, "tiembla", "cadena"), (1, "tiembla", "cadena"), (2, "se acerca al muslo", "barrido"), (3, "tiembla", "cadena"), (4, "casi adentro", "aire"), (5, "entra al músculo", "splash"), (6, "un equipo", "glug"), (7, "otro equipo", "tic"), (8, "otro", "glug"), (9, "otro", "tic"),
      (11, "todos juntos", "drop"), (12, "tirones", "resorte"), (13, "tirones", "zap"), (14, "tirones", "resorte"), (15, "tirones", "zap"), (16, "tirones", "resorte"), (17, "neurona", "corte"), (18, "orden", "zap"), (19, "orden", "tic"), (20, "orden", "zap"), (21, "orden", "tic"), (22, "entran más", "laser"), (23, "más", "zap"), (24, "más", "zap"), (25, "más", "zap"), (26, "más", "zap"),
      (27, "cabezas que tiran", "engranaje")]
_e += [(b, "tiran", "engranaje" if b % 2 else "tope") for b in range(28, 34)]
_e += [(34, "pierna de cristal", "laser"), (35, "tiembla", "cadena"), (37, "tiembla", "cadena"), (39, "tiembla", "cadena"), (41, "tiembla", "cadena"), (43, "tiembla", "cadena"), (44, "se estira", "estirar"), (45.5, "traba la rodilla", "tope"), (47, "error", "zap"), (48, "carga la articulación", "zap"), (49.5, "afloja", "glup"), (51, "vuelve al músculo", "magia"), (53, "respira", "suspiro"), (56, "sonríe", "campana"),
       (58, "empuja", "estirar"), (59.6, "llega", "tope"), (60, "vuelve", "resorte"), (62, "empuja", "estirar"), (63.4, "llega", "tope"), (64, "vuelve", "resorte"), (66, "empuja", "estirar"), (68, "sostiene", "resorte"), (70, "tiembla", "cadena"), (71, "tiembla", "cadena")]
EVENTOS = [(round(b * 2) / 2 * P, q, s) for b, q, s in _e]
CARTELES = [(.2 * P, 4.4 * P, ["¿POR QUÉ", "TEMBLÁS?"]), (11.2 * P, 16 * P, ["SE CANSAN:", "ENTRAN TODOS"]), (22.4 * P, 26.6 * P, ["NO SOS", "DÉBIL"]), (45 * P, 49.2 * P, ["NO TRABES", "LA RODILLA"]), (51 * P, 55.4 * P, ["TEMBLAR", "ES TRABAJAR"]), (62 * P, 68 * P, ["¿DÓNDE", "TEMBLÁS VOS?"])]
COLOR = [(255, 176, 90), (255, 200, 90), (150, 245, 150), (255, 110, 96), (150, 245, 150), (255, 176, 90)]
ALTURA = {3: 1440, 4: 1440, 5: 1440}
CAMARA = [(0, 540, 960, 1), (DUR, 540, 960, 1)]
CLIP3D = "viaje_024"
FUERZA = .05
SALTOS = (5, 11, 12.2, 13.4, 14.6, 17, 22, 27, 34, 45.4)
CORTES3D = ((5, (120, 30, 20), .30), (11, (255, 226, 190), .16), (17, (40, 50, 130), .30), (27, (120, 24, 30), .28), (34, (255, 246, 236), .22), (56, (255, 250, 240), .16))
NOTAS = [(5.3, 8.9, "ANATOMÍA", "FIBRAS DEL MÚSCULO", "Trabajan por equipos:\nacá, un color cada uno"), (9, 10.9, "FISIOLOGÍA", "SE TURNAN", "Unas tiran mientras\notras descansan"), (11.2, 16.8, "FISIOLOGÍA", "FATIGA", "Hacen falta más equipos\ny los tirones no coinciden"),
         (17.3, 21.9, "ANATOMÍA", "NEURONA MOTORA", "Cada una, en la médula,\nmaneja un equipo de fibras"), (22.2, 26.8, "FISIOLOGÍA", "MÁS ÓRDENES", "El cuerpo suma equipos\npara no soltar la carga"), (27.3, 33.8, "FISIOLOGÍA", "EL MOTOR", "Millones de cabezas tiran.\nCansadas, tiran menos"),
         (34.3, 43.9, "BIOMECÁNICA", "A MITAD DE CAMINO", "El cuádriceps frena los\nresortes sin descansar"), (44.4, 49.4, "BIOMECÁNICA", "ERROR: TRABARLA", "Deja de temblar porque\ndescansás en la articulación"), (50.2, 55.8, "BIOMECÁNICA", "BIEN", "Rodilla suelta y control.\n¿Lo perdés? Un resorte menos")]
FLECHAS = [(7, 8.8, (610, 900), (520, 1480), "UNA FIBRA"), (13, 15.8, (640, 1000), (560, 1520), "NERVIO"), (29, 33.5, (870, 560), (560, 520), "CABEZA")]
RUTA = [(5.2, 91, 200), (16.9, 91, 200), (17.1, 75, 120), (26.9, 75, 120), (27.1, 91, 200), (34, 91, 200)]
PUNTO = lambda b: (255, 140, 60) if b < 17 or b >= 27 else (90, 160, 255)


def _fuerza(t, cansado):
    """Suma de tirones: pareja con los equipos frescos, a los saltos cuando se cansan."""
    return .30 * math.sin(2 * math.pi * 1.1 * t) if not cansado else math.sin(2 * math.pi * 4.3 * t) * .62 + .45 * math.sin(2 * math.pi * 6.1 * t + 1) + .25 * math.sin(2 * math.pi * 9.2 * t + 2)


def medidas(a, b, q):
    A, R, T = (X.px(q[n]) for n in ("cad", "rod", "tob"))
    traba = X.sua(b, 44.4, .5) * (1 - X.sua(b, 49.6, .5))
    k = X.sua(b, 34.3, .4)
    c = X.ROJO if traba > .5 else X.VERDE
    X.angulo(a, R, A, T, "%d°" % round(q["ang"]), c, k, 110, (190, 190))
    if b < 44:
        X.flecha(a, X.px(q["cua"]), (60, 1180), "CUÁDRICEPS", k, (255, 150, 130))
    # medidor: la fuerza que hace el músculo en este momento
    x0, x1, y0 = 90, 990, 1560
    if b < 44 or 51 < b < 56:
        k2 = X.sua(b, 35, .5) if b < 44 else X.sua(b, 51, .5)
        n = 90
        pts = [(x0 + (x1 - x0) * i / (n - 1), y0 - 46 * _fuerza(b * P - .9 * (1 - i / (n - 1)), True) * (.35 + .65 * i / (n - 1))) for i in range(n)]
        X.linea(a, pts, (255, 200, 90), k2, 6, False)
        X.pega(a, X.chico("FUERZA", (255, 220, 150), 40), x0 - 14, y0 - 165, k2)


def MUSICA(k):
    p = k.p
    ac = [(0, 3, 7), (5, 8, 12), (-2, 2, 5), (3, 7, 10)]
    for g in range(72):
        t = g * p
        if g == 10:
            continue
        c = ac[g // 4 % 4]
        drop, final = 11 <= g < 34, g >= 51
        k.pon(t, "golpe" if drop and g % 2 else "latido", .55 if drop and g % 2 else 1.1 if drop or final else .6)
        k.nota(t, c[0] - 3, .5 * p, .40 if drop or final else .26, "bajo")
        k.nota(t + .75 * p, c[0] - 3, .3 * p, .28 if drop else .12, "bajo")
        n = 6 if 11 <= g < 27 or 34 <= g < 44 else 2              # notas repetidas y rápidas: el temblor
        for j in range(n):
            k.nota(t + j * p / n, c[(g + j // 2) % 3] + 9 + (12 if j % 3 == 2 else 0), .16, (.13 if drop else .09) * (1 - .1 * (j % 2)))
        if g % 4 == 2 and g > 4:
            k.pon(t, "caja", .5 if drop or final else .28)
        if g > 4:
            k.pon(t + p / 2, "tic", .45)
        if g % 4 == 0 and g > 3:
            for x in c:
                k.nota(t, x + 9, 4 * p if g != 8 else 1.9 * p, .08, "colchon")
        if (drop or final) and g % 8 == 7:
            k.nota(t, c[2] - 3, 1.6 * p, .10, "silbido")


escena, cartel = X.armar(globals())
