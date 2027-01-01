"""Saltos en la tabla del reformer: por qué transpirás tanto, en 3D realista. Las imágenes salen de fabrica/viaje_040.py.

Ficha (fabrica/pixel/psicologia.md)
Qué sintió ya: terminar empapado y con vergüenza mientras otro está seco. Pregunta del segundo 1: ¿por qué transpiro tanto? Qué cree la gente: que sudar más es quemar más grasa.
Imagen nueva: viajar por dentro del tubito del sudor y salir por el poro. Emoción: asombro y alivio. A quién se lo manda: al que termina empapado.
Qué se lleva: al caer, rodillas en línea con los pies.
"""
import visor3d as X
from motor import *

LIENZO = (1080, 1920, 1)
CUADROS = 30
TITULO = "Por qué TRANSPIRÁS TANTO (no es grasa) 💦😅"
DESCRIPCION = ("Tu piel tiene millones de glándulas de sudor: un ovillo en el fondo fabrica el líquido y un tubito lo lleva hasta el poro. En el camino recupera parte de la sal. Afuera, el sudor se evapora y se lleva el calor.\n"
               "Sudar más no es quemar más grasa: el peso que baja en el momento es agua, y vuelve cuando tomás líquido. Cuánto suda cada uno depende del calor, del esfuerzo, del tamaño del cuerpo y del entrenamiento.\n"
               "Al caer del salto, llevá las rodillas en línea con los pies.\n"
               "Recreación 3D hecha con código, no es una filmación. Está simplificada: colores y tamaños no son reales.")
HASHTAGS = "#PorDentro #Pilates #Reformer #Sudor #Shorts"
FUENTES = ["https://pmc.ncbi.nlm.nih.gov/articles/PMC6773238", "https://pubmed.ncbi.nlm.nih.gov/32124007/"]
IDEA = "Saltos en la tabla: por qué transpirás tanto y cómo caer con las rodillas en línea, en 3D realista"
BPM = 108
P = 60 / BPM
DUR = 72 * P
DROP = (20 * P, 30 * P)
DESTELLO = False
CORTES = (-2, -1, DUR + 1, DUR + 2)
PULSO, CAJA = "tic", "gota"
SUBIDA = (13 * P, 19 * P)
SACUDIDA = 0
AMBIENTE = (180, 1000, [0, 2.8, 3.4, 10.0, 11.0, 11.4, 16.2, 17, 32, 32.6, 40], [.03, .04, .17, .17, .06, .15, .15, .04, .04, .03, .03])
_e = [(0, "cae", "golpe"), (2, "salta", "resorte"), (3, "gota", "gota"), (4, "cae", "golpe"), (5, "a la gota", "barrido"), (6, "adentro del tubito", "splash"), (7.5, "ovillo", "burbuja"), (9, "brota", "glug"), (10.5, "brota", "glug"), (12, "brota", "burbuja"), (13, "sube", "barrido"), (14, "sal", "campana"), (15, "sal", "clic"), (16, "sal", "clic"), (17, "tirabuzón", "aire"), (18, "el poro", "estirar"),
      (20, "sale la gota", "drop"), (21, "gota", "gota"), (22, "gotas", "pop"), (23, "gotas", "pop"), (24, "se evapora", "soplido"), (26, "se enfría", "aire"), (27.5, "se evapora", "soplido"), (29, "fresco", "magia"),
      (30, "piernas de cristal", "laser"), (32, "cae mal", "golpe"), (34, "salta", "resorte"), (36, "cae mal", "golpe"), (38, "salta", "resorte"), (40, "cae mal", "golpe"), (42, "salta", "resorte"), (44, "cae bien", "campana"), (46, "salta", "resorte"), (48, "cae bien", "gota"), (50, "salta", "resorte"), (52, "cae bien", "gota"), (54, "salta", "resorte"), (56, "cae bien", "gota"),
      (58, "Pipo", "magia"), (60, "cae", "gota"), (62, "salta", "resorte"), (64, "cae", "gota"), (66, "salta", "resorte"), (68, "cae", "golpe"), (70, "salta", "resorte")]
EVENTOS = [(round(b * 2) / 2 * P, q, s) for b, q, s in _e]
CARTELES = [(.2 * P, 5.4 * P, ["¿TRANSPIRÁS", "MUCHO?"]), (7.5 * P, 12.8 * P, ["FÁBRICA", "DE SUDOR"]), (23.4 * P, 29.4 * P, ["SE LLEVA", "EL CALOR"]), (32.4 * P, 42.5 * P, ["ERROR:", "SE CIERRAN"]), (44.4 * P, 57 * P, ["BIEN:", "EN LÍNEA"]), (60 * P, 70.5 * P, ["¿QUIÉN", "TERMINA ASÍ?"])]
VOZ = [(0.15, 3.1, "¿Por qué sudás tanto cuando entrenás?"),
       (3.4, 7.3, "Tu piel está llena de tubitos como este. En el fondo se fabrica el sudor."),
       (7.6, 10.9, "Mientras sube, el tubo recupera parte de la sal."),
       (11.3, 16.4, "Afuera, el sudor se evapora y se lleva el calor."),
       (17.0, 23.9, "Al caer del salto, el error es que las rodillas se van para adentro."),
       (24.4, 31.8, "Mejor, rodillas en línea con los pies: así el músculo frena el golpe."),
       (32.3, 39.4, "Y sudar más no es quemar más grasa: lo que baja en el momento es agua.")]
COLOR = [(150, 220, 255), (190, 180, 255), (150, 225, 255), (255, 120, 96), (150, 245, 150), (150, 220, 255)]
ALTURA = {1: 1540, 2: 1540, 3: 1560, 4: 1560, 5: 1500}
CAMARA = [(0, 540, 960, 1), (DUR, 540, 960, 1)]
CLIP3D = "viaje_040"
FUERZA = .042
SALTOS = (4, 6, 9, 13, 18, 20, 30, 32, 36, 40, 44)
CORTES3D = ((6, (150, 210, 255), .28), (20, (255, 240, 220), .30), (30, (240, 250, 255), .20), (58, (255, 250, 244), .16))
NOTAS = [(6.4, 12.9, "ANATOMÍA", "GLÁNDULA DE SUDOR", "Un ovillo de células\nsuelta el líquido"), (13.3, 19.6, "FISIOLOGÍA", "RECUPERA SAL", "Lo dorado es sal:\nparte vuelve al cuerpo"), (20.5, 29.6, "FISIOLOGÍA", "EVAPORACIÓN", "Cada gota se lleva\ncalor de la piel"),
         (30.5, 43.2, "BIOMECÁNICA", "ERROR: HACIA ADENTRO", "La rodilla sale de la línea\ncadera-pie"), (43.9, 57.6, "BIOMECÁNICA", "BIEN: ALINEADAS", "El cuádriceps frena\nla caída")]
FLECHAS = []
RUTA = [(6.1, 75, 30), (30, 75, 30)]
PUNTO = lambda b: (170, 190, 255) if b < 13 else (255, 200, 90) if b < 20 else (130, 215, 255)


def medidas(a, b, q):
    """Línea cadera, rodilla y pie de las dos piernas."""
    k = X.sua(b, 30.6, .6) * (1 - X.sua(b, 57.3, .5))
    c = X.ROJO if q["g"] > .35 else X.VERDE
    for n in "ab":
        X.linea(a, [X.px(q["c" + n]), X.px(q["r" + n]), X.px(q["t" + n])], c, k, 7, True)


def MUSICA(k):
    """Salto y rebote: bajo con síncopa, palmas y una subida que se corta antes de salir por el poro."""
    p = k.p
    ac = [(0, 3, 7), (5, 8, 12), (-2, 2, 5), (3, 7, 10)]
    for g in range(72):
        t = g * p
        if g == 19:
            continue
        c = ac[g // 8 % 4]
        tub, drop, bio, fin = 6 <= g < 20, 20 <= g < 30, 30 <= g < 58, g >= 58
        fuerte = drop or bio or fin
        k.nota(t, c[0] - 5, .5 * p, .34 if fuerte else .24, "bajo")
        if fuerte:
            k.nota(t + .5 * p, c[1 if g % 2 else 2] - 5, .35 * p, .22, "bajo")
            k.pon(t + .5 * p, "tic", .5)
        if g % 2 == 1:
            k.pon(t, "caja", .6 if fuerte else .35)
        for j, n in enumerate((0, 2, 1)):
            if (g + j) % 3 == 0 or drop:
                k.nota(t + j * p / 3, c[n] + 12 + (12 if tub else 0), .22, .10)
        if g % 4 == 0:
            for x in c:
                k.nota(t, x + 7, (2.9 if g == 16 else 3.8) * p, .07, "colchon")
        if drop and g % 4 == 2 or fin and g % 8 == 4:
            k.nota(t, c[2] + 5, 1.6 * p, .09, "silbido")


escena, cartel = X.armar(globals())
