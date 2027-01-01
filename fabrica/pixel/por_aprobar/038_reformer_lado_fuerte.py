"""Empuje de brazos en la caja del reformer: por qué un lado es más fuerte, en 3D realista. Las imágenes salen de fabrica/viaje_038.py.

Ficha (fabrica/pixel/psicologia.md)
Qué sintió ya: un brazo que llega y el otro que tiembla. Pregunta del segundo 1: ¿por qué un lado es más fuerte? Qué cree la gente: que le falta músculo de ese lado.
Imagen nueva: los cables del cerebro cruzándose y dos músculos con distinta cantidad de fibras encendidas. Emoción: asombro (entrenás un brazo y mejora el otro). A quién se lo manda: a quien tiene un lado flojo.
Qué se lleva: de a un brazo, empezando por el flojo.
"""
import visor3d as X
from motor import *

LIENZO = (1080, 1920, 1)
CUADROS = 30
TITULO = "Entrenás UN brazo y mejora EL OTRO 🤯💪"
DESCRIPCION = ("Cada mitad del cerebro maneja sobre todo el lado contrario del cuerpo. En el lado que más practicó, la orden enciende más fibras a la vez; por eso al principio la fuerza mejora antes de que el músculo crezca.\n"
               "Si empujás siempre con los dos brazos, el fuerte tapa al flojo. Probá de a uno, empezando por el flojo, con la misma cantidad para los dos. Los estudios muestran que el lado que no entrena también gana algo de fuerza: cerca de un 8 %.\n"
               "Tener una diferencia chica entre lados es normal. Si apareció de golpe, o con hormigueo o dolor, consultá.\n"
               "Recreación 3D hecha con código, no es una filmación. Está simplificada: los colores, los tamaños y la cantidad de fibras no son reales.")
HASHTAGS = "#PorDentro #Pilates #Reformer #Cerebro #Shorts"
FUENTES = ["https://pubmed.ncbi.nlm.nih.gov/15075311/", "https://pmc.ncbi.nlm.nih.gov/articles/PMC8488821/"]
IDEA = "Empuje de brazos: por qué un lado es más fuerte y por qué entrenar de a uno, en 3D realista"
BPM = 102
P = 60 / BPM
DUR = 68 * P
DROP = (17 * P, 44 * P)
DESTELLO = False
CORTES = (-2, -1, DUR + 1, DUR + 2)
PULSO, CAJA = "tic", "caja"
SUBIDA = (12 * P, 16 * P)
SACUDIDA = 0
AMBIENTE = (120, 900, [0, 3.3, 3.8, 9.4, 10, 16, 16.6, 31.5, 32, 40], [.03, .04, .14, .14, .18, .18, .04, .04, .03, .03])
_e = [(0, "empuja", "estirar"), (1.5, "tiembla", "tope"), (3, "vuelve", "aire"), (4.5, "hacia la cabeza", "barrido"), (6, "el cerebro", "splash"), (7.5, "se transparenta", "magia"), (9, "orden", "zap"), (10.5, "orden", "zap"), (12, "baja", "barrido"), (13.5, "se cruzan", "campana"), (15, "sigue", "zap"),
      (17, "dos músculos", "drop"), (18.5, "se encienden", "zap"), (20, "aflojan", "aire"), (21.5, "se encienden", "zap"), (23, "aflojan", "aire"), (24.5, "practica", "tecla"), (25.5, "más fibras", "zap"), (27, "más fibras", "campana"),
      (28, "cuerpo de cristal", "laser"), (29.5, "empujan juntos", "estirar"), (31, "se tuerce", "tope"), (33.5, "otra vez", "estirar"), (35, "se tuerce", "golpe"), (36.5, "de a uno", "clic"), (38, "el flojo solo", "estirar"), (40.5, "otra vez", "estirar"), (42, "bien", "campana"),
      (44, "el otro también", "laser"), (45.5, "gana fuerza", "zap"), (47, "los dos", "campana"), (48.5, "ahora el fuerte", "estirar"), (50.5, "vuelve", "aire"), (52.5, "el flojo", "estirar"), (54, "Pipo", "magia"), (56.5, "el fuerte", "estirar"), (58.5, "vuelve", "aire"), (60.5, "el flojo", "estirar"), (62.5, "vuelve", "aire"), (64.5, "los dos", "estirar"), (66.5, "vuelve", "aire")]
EVENTOS = [(round(b * 2) / 2 * P, q, s) for b, q, s in _e]
CARTELES = [(.15 * P, 5.4 * P, ["¿UN LADO", "MÁS FUERTE?"]), (11.5 * P, 16.5 * P, ["LOS CABLES", "SE CRUZAN"]), (29.6 * P, 35.6 * P, ["ERROR:", "SIEMPRE JUNTOS"]), (37 * P, 42.8 * P, ["BIEN:", "DE A UNO"]), (44.6 * P, 51 * P, ["EL OTRO", "TAMBIÉN MEJORA"]), (55.5 * P, 66.6 * P, ["¿TU LADO", "FLOJO?"])]
VOZ = [(0.15, 3.3, "¿Por qué tenés un lado más fuerte que el otro?"),
       (3.7, 9.5, "Cada mitad del cerebro maneja el lado contrario: los cables se cruzan acá, en la base."),
       (10.1, 16.1, "En el lado que más practicó se encienden muchas fibras. En el otro, menos. Practicando, se suman."),
       (16.6, 20.9, "El error es empujar siempre con los dos: el fuerte tapa al flojo."),
       (21.3, 25.0, "Mejor, un brazo por vez, empezando por el más flojo."),
       (25.9, 31.3, "Y lo mejor: cuando entrenás un brazo, el otro también gana algo de fuerza."),
       (32.6, 37.6, "¿Cuál es tu lado flojo: el derecho o el izquierdo?")]
COLOR = [(255, 205, 90), (255, 226, 170), (255, 120, 96), (150, 245, 150), (255, 190, 100), (255, 205, 90)]
ALTURA = {1: 1540, 2: 1540, 3: 1540, 4: 1540, 5: 1540}
CAMARA = [(0, 540, 960, 1), (DUR, 540, 960, 1)]
CLIP3D = "viaje_038"
FUERZA = .045
SALTOS = (6, 17, 28, 44)
CORTES3D = ((6, (120, 110, 230), .28), (17, (200, 60, 40), .26), (28, (255, 246, 236), .20), (54, (255, 246, 238), .16))
NOTAS = [(6.3, 11.2, "ANATOMÍA", "CORTEZA MOTORA", "De acá sale la orden\nde mover cada brazo"), (11.5, 16.7, "ANATOMÍA", "VÍA PIRAMIDAL", "La mayoría de los cables\ncambia de lado"), (17.4, 22.6, "FISIOLOGÍA", "FIBRAS ENCENDIDAS", "Naranja: lado fuerte\nCeleste: lado flojo"), (22.9, 27.7, "FISIOLOGÍA", "CON PRÁCTICA", "El cerebro enciende\nmás fibras a la vez"),
         (28.4, 35.8, "BIOMECÁNICA", "EL FUERTE TAPA", "El tronco se va\nhacia un costado"), (36.4, 43.7, "BIOMECÁNICA", "BIEN: DE A UNO", "Tronco quieto,\nmisma cantidad"), (44.3, 53.8, "FISIOLOGÍA", "EDUCACIÓN CRUZADA", "El brazo que descansa\ngana cerca de un 8 %")]
FLECHAS = []
RUTA = [(6.1, 75, 30), (10, 75, 30), (12, 75, 48), (16.7, 75, 48), (17.1, 53, 92), (28, 53, 92)]
PUNTO = lambda b: (255, 190, 90)


def medidas(a, b, q):
    """Eje del tronco, qué brazo trabaja y qué gana el otro."""
    k = X.sua(b, 28.6, .5) * (1 - X.sua(b, 43.5, .4))
    mal = b < 36
    c = X.ROJO if mal else X.VERDE
    X.linea(a, [X.px(q["cad"]), X.px(q["cue"])], c, k, 7, False)
    k = X.sua(b, 29.2, .5) * (1 - X.sua(b, 35.6, .4))
    X.flecha(a, X.px(q["bf"]), (90, 1390), "FUERTE", k, (255, 190, 90))
    X.flecha(a, X.px(q["bd"]), (760, 1390), "FLOJO", k, (130, 215, 255))
    k = X.sua(b, 44.4, .5) * (1 - X.sua(b, 48., .4))
    X.flecha(a, X.px(q["bf"]), (70, 1390), "DESCANSA Y GANA", k, (255, 190, 90))


def MUSICA(k):
    """Dos voces, una a cada lado: una firme y otra que titubea; al final tocan parejas."""
    p = k.p
    ac = [(0, 4, 7), (-3, 0, 4), (-7, -3, 0), (-5, -1, 2)]
    for g in range(68):
        t = g * p
        if g in (16, 43):
            continue
        c = ac[g // 4 % 4]
        cer, mus, bio, mal, cru, fin = 6 <= g < 17, 17 <= g < 28, 28 <= g < 54, 28 <= g < 36, 44 <= g < 54, g >= 54
        k.nota(t, c[0] - 5, .85 * p, .34 if mus or cru or fin else .26, "bajo")
        if mus or bio and not mal or fin:
            k.nota(t + .75 * p, c[0] - 5 + 12, .2, .12, "bajo")
        k.nota(t, c[g % 3] + 12, .32, .13)                                # la voz firme
        if g % 2 or cru or fin:
            k.nota(t + (.58 if mal or g < 6 else .5) * p, c[(g + 1) % 3] + 19, .22, .05 if g < 24 or mal else .11)       # la que titubea
        if g % 2 and not cer:
            k.pon(t, "caja", .5 if mus or cru or fin else .3)
        if (mus or cru or fin):
            k.pon(t + p / 2, "tic", .45)
        if g % 4 == 0:
            for x in c:
                k.nota(t, x + 7, (3.8 if g not in (40,) else 2.8) * p, .09, "colchon")
        if (cru or fin) and g % 8 == 6:
            k.nota(t, c[2] + 5, 1.8 * p, .09, "silbido")


escena, cartel = X.armar(globals())
