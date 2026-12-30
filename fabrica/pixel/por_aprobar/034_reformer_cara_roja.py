"""Saltos en la tabla del reformer: por qué te ponés rojo, en 3D realista. Las imágenes salen de fabrica/viaje_034.py.

Ficha (fabrica/pixel/psicologia.md)
Qué sintió ya: la cara ardiendo y roja en el espejo de la clase. Pregunta del segundo 1: ¿por qué me pongo rojo? Qué cree la gente: que es por estar fuera de forma.
Imagen nueva: la piel en corte con los vasitos abriéndose y el sudor subiendo hasta el poro. Emoción: risa y alivio.
A quién se lo manda: al amigo que termina como un tomate. Qué se lleva: caer blando, doblando las rodillas.
"""
import visor3d as X
from motor import *

LIENZO = (1080, 1920, 1)
CUADROS = 30
TITULO = "Por qué te ponés ROJO al entrenar 🍅🥵"
DESCRIPCION = ("La mayor parte de la energía que usan los músculos termina en calor. La sangre lo lleva hasta la piel, los vasitos se abren y por eso te ves rojo: es tu cuerpo enfriándose, junto con el sudor que se evapora. En pieles oscuras pasa lo mismo, pero se nota menos.\n"
               "Al saltar, doblá las rodillas al caer: el músculo frena el golpe. Si además del rojo tenés mareo, náuseas o confusión, pará, buscá un lugar fresco y pedí ayuda.\n"
               "Recreación 3D hecha con código, no es una filmación. Está simplificada: colores y tamaños no son reales.")
HASHTAGS = "#PorDentro #Pilates #Reformer #CaraRoja #Shorts"
FUENTES = ["https://pmc.ncbi.nlm.nih.gov/articles/PMC2963327", "https://pmc.ncbi.nlm.nih.gov/articles/PMC3754812"]
IDEA = "Saltos en la tabla: por qué te ponés rojo, en 3D realista"
BPM = 120
P = 60 / BPM
DUR = 80 * P
DROP = (22 * P, 34 * P)
DESTELLO = False
CORTES = (-2, -1, DUR + 1, DUR + 2)
PULSO, CAJA = "tic", "gota"
SUBIDA = (10 * P, 20 * P)
SACUDIDA = 0
AMBIENTE = (200, 1100, [0, 3.4, 4.0, 9, 10.4, 11, 17, 22.6, 23.4, 40], [.03, .04, .16, .16, .05, .16, .14, .14, .03, .03])
_e = [(0, "cae", "golpe"), (2, "salta", "resorte"), (4, "cae", "golpe"), (5, "se pone rojo", "estirar"), (6, "salta", "resorte"), (8, "adentro del músculo", "splash"), (10, "aprieta", "fuego"), (12, "aprieta", "fuego"), (14, "sangre caliente", "fuego"), (16, "sube", "barrido"), (18, "la piel", "laser"), (20, "vasos cerrados", "tic"),
      (22, "se abren", "drop"), (23, "se abre", "pop"), (24, "se abre", "pop"), (25, "se abre", "pop"), (26, "todo rojo", "fuego"), (28, "sale el calor", "soplido"), (30, "sale el calor", "soplido"), (32, "sale el calor", "soplido"), (34, "la glándula", "burbuja"), (35, "sube el sudor", "glug"), (36.5, "gota", "gota"), (37.5, "gota", "gota"), (38.5, "sale por el poro", "pop"), (39.5, "gota", "gota"), (41, "se evapora", "soplido"), (43, "se evapora", "aire"), (44.5, "fresco", "magia"),
      (46, "cuerpo de cristal", "laser"), (48, "cae dura", "golpe"), (50, "salta", "resorte"), (52, "cae dura", "golpe"), (54, "salta", "resorte"), (56, "cae blando", "campana"), (58, "salta", "resorte"), (60, "cae blando", "gota"), (62, "salta", "resorte"), (64, "cae blando", "gota"), (66, "Pipo", "magia"), (68, "cae", "gota"), (70, "salta", "resorte"), (72, "se le va", "suspiro"), (74, "salta", "resorte"), (76, "cae", "gota"), (78, "salta", "resorte")]
EVENTOS = [(round(b * 2) / 2 * P, q, s) for b, q, s in _e]
CARTELES = [(.2 * P, 7. * P, ["¿POR QUÉ TE", "PONÉS ROJO?"]), (10.5 * P, 16.5 * P, ["EL MÚSCULO", "DA CALOR"]), (22.4 * P, 29.5 * P, ["SE ABREN", "LOS VASOS"]), (39 * P, 45 * P, ["EL SUDOR", "TE ENFRÍA"]), (56.4 * P, 63.5 * P, ["CAÉ", "BLANDO"]), (68.5 * P, 78. * P, ["¿A QUIÉN", "LE PASA?"])]
VOZ = [(0.15, 3.8, "¿Por qué te ponés rojo como un tomate cuando entrenás?"),
       (4.1, 8.9, "Tus músculos trabajan, y la mayor parte de esa energía termina en calor."),
       (9.2, 13.3, "Para enfriarte, tu cuerpo manda esa sangre caliente a la piel."),
       (13.6, 17.0, "Los vasitos se abren, y ese es el rojo que ves."),
       (17.3, 22.7, "Y esta glándula larga sudor, que se evapora y se lleva el calor."),
       (23.1, 27.7, "El error al saltar es caer con las rodillas duras: el golpe va a las articulaciones."),
       (28.1, 32.8, "Al caer, doblá las rodillas despacio, y el músculo frena el golpe."),
       (33.2, 39.5, "Ponerte rojo no es estar fuera de forma: es tu cuerpo enfriándose. ¿A quién le pasa?")]
COLOR = [(255, 130, 100), (255, 180, 80), (255, 110, 90), (130, 215, 255), (150, 245, 150), (255, 190, 120)]
ALTURA = {1: 1540, 2: 1540, 3: 1540, 4: 1540, 5: 1500}
CAMARA = [(0, 540, 960, 1), (DUR, 540, 960, 1)]
CLIP3D = "viaje_034"
FUERZA = .040
SALTOS = (4, 8, 12, 18, 22, 24, 26, 34, 38.5, 46, 48, 52, 56, 60)
CORTES3D = ((8, (200, 60, 30), .28), (18, (240, 190, 170), .26), (34, (170, 215, 255), .20), (46, (240, 250, 255), .20), (66, (255, 250, 244), .16))
NOTAS = [(8.4, 17.6, "FISIOLOGÍA", "CALOR", "Las fibras entibian la\nsangre que pasa"), (18.4, 21.7, "ANATOMÍA", "LA PIEL EN CORTE", "Asas finitas debajo\nde la superficie"), (22.2, 33.6, "FISIOLOGÍA", "VASOS ABIERTOS", "Más sangre arriba:\nel calor se va"), (34.4, 38.6, "ANATOMÍA", "GLÁNDULA DE SUDOR", "Un ovillo con un tubo\nhasta el poro"), (38.9, 45.6, "FISIOLOGÍA", "SE EVAPORA", "Cada gota se lleva\ncalor"),
         (46.6, 55.2, "BIOMECÁNICA", "ERROR: RODILLA DURA", "El golpe va directo\na la articulación"), (55.9, 65.6, "BIOMECÁNICA", "BIEN: DOBLÁ", "El cuádriceps se alarga\ny frena la caída")]
FLECHAS = []
RUTA = [(8.1, 59, 200), (17.7, 59, 200), (18.1, 75, 34), (46, 75, 34)]
PUNTO = lambda b: (255, 130, 50) if b < 18 else (255, 100, 90) if b < 34 else (120, 205, 255)


def medidas(a, b, q):
    k = X.sua(b, 46.5, .6) * (1 - X.sua(b, 65.5, .4))
    mal = q["g"] > .35
    c = X.ROJO if mal else X.VERDE
    X.angulo(a, X.px(q["rod"]), X.px(q["cad"]), X.px(q["tob"]), f"{q['ang']:.0f}°", c, k * (1 - .75 * X.sua(q["vu"], .1, .4)), 92, (170, 170))
    if b > 56.4:
        X.flecha(a, X.px(q["cua"]), (120, 1270), "CUÁDRICEPS", k * X.sua(b, 56.4, .6), (255, 170, 110))


def MUSICA(k):
    p = k.p
    ac = [(0, 4, 7), (5, 9, 12), (-3, 0, 4), (7, 11, 14)]
    for g in range(80):
        t = g * p
        if g == 21:
            continue
        c = ac[g // 8 % 4]
        drop, calma, bio, fin = 22 <= g < 34, 34 <= g < 46, 46 <= g < 66, g >= 66
        fuerte = drop or bio or fin
        k.pon(t, "latido", 1.15 if fuerte else .5 if calma else .8)
        if g % 2 == 0 or fuerte:
            k.nota(t, c[0] - 3 + 12 * (g % 4 == 3), .8 * p, .36 if fuerte else .22, "bajo")
        k.nota(t + (0 if g % 4 < 2 else p / 2), c[g % 3] + 9 + 12 * (g % 4 == 1), .32, .13)
        if drop or fin:
            k.nota(t + p / 2, c[(g + 1) % 3] + 21, .24, .09)
        if g > 3 and not calma:
            k.pon(t + p / 2, "tic", .5)
        if g % 2 and fuerte:
            k.pon(t, "caja", .5)
        if g % 8 == 0:
            for x in c:
                k.nota(t, x + 9, (4.8 if g == 16 else 7.8) * p, .10, "colchon")
        if g == 22:
            for x in c:
                k.nota(t, x + 9, 1.9 * p, .10, "colchon")
        if fin and g % 8 == 6:
            k.nota(t, c[2] - 3, 1.8 * p, .10, "silbido")


escena, cartel = X.armar(globals())
