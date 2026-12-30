"""Pierna en la correa con la punta estirada: por qué se acalambra la pantorrilla, en 3D realista. Las imágenes salen de fabrica/viaje_030.py.

Ficha (fabrica/pixel/psicologia.md)
Qué sintió ya: la pantorrilla que se traba sola y duele. Pregunta del segundo 1: ¿por qué se traba si nadie se lo ordenó? Qué cree la gente: que siempre es falta de potasio.
Imagen nueva: un acelerador y un freno sobre la neurona, y el tendón que prende el freno. Emoción: alarma que se resuelve.
A quién se lo manda: al que se despierta con un calambre. Qué se lleva: acercar los dedos hacia uno y sostener.
"""
import visor3d as X
from motor import *

LIENZO = (1080, 1920, 1)
CUADROS = 30
TITULO = "Por qué se te acalambra la pierna (y cómo se suelta) ⚡"
DESCRIPCION = ("En el calambre del ejercicio, la explicación con más apoyo está en los nervios: con el músculo cansado y acortado, llegan más avisos que lo aceleran y menos que lo frenan. La neurona no para de dar la orden y la pantorrilla se traba.\n"
               "Al llevar los dedos hacia vos, el tendón se tensa y su sensor ayuda a frenar esa orden. Por eso estirar suele aliviarlo. La falta de líquidos o sales puede influir en algunos casos, y no todos los calambres son iguales. Si se repiten mucho, vienen con hinchazón o debilidad, consultá.\n"
               "Recreación 3D hecha con código, no es una filmación. Está simplificada: colores y tamaños no son reales.")
HASHTAGS = "#PorDentro #Pilates #Reformer #Calambre #Shorts"
FUENTES = ["https://pmc.ncbi.nlm.nih.gov/articles/PMC5857054", "https://pubmed.ncbi.nlm.nih.gov/9232553/", "https://pubmed.ncbi.nlm.nih.gov/27159592/"]
IDEA = "Pierna en la correa: por qué se acalambra la pantorrilla, en 3D realista"
BPM = 90
P = 60 / BPM
DUR = 60 * P
DROP = (21 * P, 34 * P)
DESTELLO = False
CORTES = (-2, -1, DUR + 1, DUR + 2)
PULSO, CAJA = "tic", "gota"
SUBIDA = (14 * P, 20 * P)
SACUDIDA = 0
AMBIENTE = (170, 1100, [0, 2.6, 3.4, 8.4, 9, 13, 14, 19, 22, 40], [.03, .04, .20, .24, .24, .10, .18, .18, .03, .03])
_e = [(0, "estira la punta", "estirar"), (1.5, "se traba", "golpe"), (2, "tironea", "resorte"), (4, "hacia la pantorrilla", "barrido"), (5, "adentro", "splash"), (6.5, "llega una orden", "zap"), (7.5, "se cierra", "resorte"), (8, "órdenes", "zap"), (9, "órdenes", "zap"), (10, "órdenes", "zap"), (11, "órdenes", "zap"), (12, "órdenes", "zap"),
      (13, "a la neurona", "laser"), (14, "acelera", "zap"), (15, "orden", "zap"), (16, "orden", "zap"), (17, "orden", "zap"), (18, "orden", "zap"),
      (21, "al tendón", "drop"), (22.5, "se tensa", "estirar"), (24, "el sensor avisa", "magia"), (25.5, "avisa", "campana"), (27, "avisa", "campana"), (29, "viaja a la neurona", "barrido"), (30.5, "frena", "soplido"), (32.5, "calma", "suspiro"),
      (34, "pierna de cristal", "laser"), (36, "estira la punta", "estirar"), (37.5, "calambre", "golpe"), (39, "tironea", "resorte"), (41, "tironea", "resorte"), (43.5, "acerca los dedos", "estirar"), (45, "sube el aviso", "magia"), (46.5, "se suelta", "soplido"), (48, "sostiene", "campana"), (50, "sostiene", "campana"),
      (53, "acerca los dedos", "estirar"), (55, "sostiene", "tope"), (57.5, "suelta", "soplido"), (59, "vuelve", "aire")]
EVENTOS = [(round(b * 2) / 2 * P, q, s) for b, q, s in _e]
CARTELES = [(.2 * P, 4.3 * P, ["¿POR QUÉ", "SE TRABA?"]), (14.4 * P, 19.8 * P, ["ACELERA", "SIN FRENO"]), (23.4 * P, 28.4 * P, ["EL TENDÓN", "LO FRENA"]), (37.6 * P, 42.6 * P, ["PUNTA:", "PEOR"]), (44 * P, 51.2 * P, ["DEDOS", "HACIA VOS"]), (52.4 * P, 59 * P, ["GUARDALO PARA", "EL PRÓXIMO"])]
VOZ = [(0.15, 3.2, "¿Por qué se te acalambra la pierna de golpe?"),
       (3.5, 8.5, "Adentro de la pantorrilla, miles de fibras reciben la orden de apretar, una y otra vez."),
       (8.7, 14.05, "Con la pantorrilla cansada, la neurona recibe más acelerador y menos freno. No puede parar."),
       (14.2, 19.2, "El freno está en el tendón: al estirarlo, sus hebras aprietan un nervio, y avisa."),
       (19.5, 22.5, "Ese aviso calma a la neurona."),
       (23.0, 28.5, "Si estirás la punta del pie, el músculo se acorta más, y el calambre puede empeorar."),
       (28.9, 34.4, "Hacé lo contrario: acercá los dedos hacia vos y sostené, suave, hasta que afloje."),
       (34.9, 39.6, "Guardá este video para el próximo. Y mandáselo a quien siempre se acalambra.")]
COLOR = [(255, 120, 96), (255, 190, 90), (120, 205, 255), (255, 110, 96), (150, 245, 150), (255, 205, 110)]
ALTURA = {1: 1540, 2: 1500, 3: 1500, 4: 1500, 5: 1440}
CAMARA = [(0, 540, 960, 1), (DUR, 540, 960, 1)]
CLIP3D = "viaje_030"
FUERZA = .045
SALTOS = (1.8, 5, 8, 13, 21, 24, 34, 37.5)
CORTES3D = ((5, (150, 40, 25), .30), (13, (60, 90, 220), .28), (21, (255, 240, 225), .28), (29, (60, 90, 220), .28), (34, (255, 248, 238), .22), (52, (255, 250, 240), .16))
NOTAS = [(5.3, 8.2, "ANATOMÍA", "PANTORRILLA", "Miles de fibras que\ntiran del talón"), (8.4, 12.7, "FISIOLOGÍA", "CALAMBRE", "La orden de apretar\nllega sin parar"), (13.3, 16.8, "FISIOLOGÍA", "ACELERADOR", "Los sensores del músculo\nexcitan a la neurona"), (17, 20.7, "FISIOLOGÍA", "SIN FRENO", "Cansado y corto, el freno\navisa menos"),
         (21.3, 24.6, "ANATOMÍA", "SENSOR DEL TENDÓN", "Un nervio trenzado\nentre las hebras"), (24.8, 28.7, "FISIOLOGÍA", "SE TENSA", "Las hebras lo aprietan\ny el nervio avisa"), (29.3, 33.7, "FISIOLOGÍA", "FRENO", "La neurona se calma\ny deja de ordenar"),
         (34.3, 36.6, "ANATOMÍA", "GEMELOS", "De la rodilla al talón"), (36.8, 42.8, "BIOMECÁNICA", "ERROR: PUNTA", "El músculo ya está corto\ny lo acortás más"), (43.6, 47.6, "BIOMECÁNICA", "BIEN: ESTIRÁ", "Acercá los dedos\ny estirá la rodilla"), (47.8, 51.7, "FISIOLOGÍA", "SOSTENÉ", "Suave, sin rebotar,\nhasta que afloje")]
FLECHAS = []
RUTA = [(5.1, 59, 250), (12.9, 59, 250), (13.3, 75, 130), (20.8, 75, 130), (21.2, 59, 290), (28.8, 59, 290), (29.2, 75, 130), (34, 75, 130)]
PUNTO = lambda b: (255, 90, 60) if b < 21 else (110, 200, 255)


def medidas(a, b, q):
    k = X.sua(b, 34.4, .5) * (1 - X.sua(b, 51.6, .3))
    mal = q["g"] > .3
    c = X.ROJO if mal else X.VERDE if b > 44 else (255, 255, 255)
    X.angulo(a, X.px(q["tob"]), X.px(q["rod"]), X.px(q["pie"]), f"{q['pu']:.0f}°", c, k, 110, (210, 170))
    if 34.6 < b < 43.4:
        X.flecha(a, X.px(q["gem"]), (690, 1010), "GEMELOS", k * (1 - X.sua(b, 43., .4)), (255, 150, 130))
    if 45 < b < 51.6:
        X.flecha(a, X.px(q["ten"]), (640, 890), "TENDÓN", X.sua(b, 45, .4) * k, (130, 210, 255))


def MUSICA(k):
    p = k.p
    ac = [(0, 3, 7), (-4, 0, 3), (3, 7, 10), (-2, 2, 5)]
    for g in range(60):
        t = g * p
        if g == 20:
            continue
        c = ac[g // 4 % 4]
        drop, calma, bio, fin = 21 <= g < 29, 29 <= g < 34, 34 <= g < 52, g >= 52
        fuerte = drop or bio or fin
        k.pon(t, "latido", 1.2 if fuerte else .4 if calma else .7)
        k.nota(t, c[0] - 3, .9 * p, .40 if fuerte else .24, "bajo")
        if drop:
            for j in range(3):
                k.nota(t + j * p / 3, c[(g + j) % 3] + 9 + 12 * (j == 2), .24, .13)
        elif calma:
            k.nota(t, c[g % 3] + 9, 1.2, .14)
        elif 13 <= g < 20:
            for j in range(4):                             # la orden que no para
                k.nota(t + j * p / 4, c[0] + 9, .10, .09 + .008 * (g - 13))
        else:
            k.nota(t, c[g % 3] + 9, .6, .13); k.nota(t + 2 * p / 3, c[(g + 2) % 3] + 21, .4, .08)
        if g > 4 and not calma:
            k.pon(t + p / 2, "tic", .45)
        if g % 2 and fuerte:
            k.pon(t, "caja", .45)
        if g % 4 == 0:
            for x in c:
                k.nota(t, x + 9, (3.8 if g // 4 == 20 // 4 else 3.9) * p if g // 4 != 20 // 4 else (20 % 4 - .1) * p, .12 if calma else .10, "colchon")
        if fin and g % 4 == 3:
            k.nota(t, c[2] - 3, 1.5 * p, .10, "silbido")


escena, cartel = X.armar(globals())
