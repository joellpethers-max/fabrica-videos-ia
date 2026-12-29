"""Tríceps en correas: por qué duele dos días después, en 3D realista. Las imágenes salen de fabrica/viaje_027.py.

Ficha (fabrica/pixel/psicologia.md)
Qué sintió ya: el dolor que aparece uno o dos días después de entrenar. Pregunta del segundo 1: ¿por qué duele DESPUÉS y no en el momento? Qué cree la gente: que es ácido láctico.
Imagen nueva: ver romperse una fibra por dentro y a las células que la limpian y la arreglan. Emoción: sorpresa y alivio.
A quién se lo manda: al que hoy no puede bajar la escalera o levantar los brazos. Qué se lleva: frenar la vuelta y sumar carga de a poco.
"""
import visor3d as X
from motor import *

LIENZO = (1080, 1920, 1)
CUADROS = 30
TITULO = "Por qué te duele dos días después de entrenar 😖"
DESCRIPCION = ("Las agujetas aparecen sobre todo después de frenar una carga: cuando el músculo se alarga mientras hace fuerza, como en la vuelta del tríceps en correas. Ahí se dañan partes muy chiquitas de las fibras. En las horas siguientes llegan células de defensa, el tejido se inflama y las terminaciones nerviosas quedan más sensibles: por eso el pico suele llegar entre uno y tres días después.\n"
               "El ácido láctico no lo explica: se va mucho antes. El mecanismo completo todavía se estudia. Con el entrenamiento repetido, el mismo ejercicio duele menos. Si el dolor es muy fuerte, hay mucha hinchazón o la orina sale oscura, hay que consultar.\n"
               "Recreación 3D hecha con código, no es una filmación. Está simplificada: colores, tamaños y tiempos no son reales.")
HASHTAGS = "#PorDentro #Pilates #Reformer #Agujetas #Shorts"
FUENTES = ["https://pubmed.ncbi.nlm.nih.gov/30537791/", "https://pubmed.ncbi.nlm.nih.gov/11731568/", "https://pubmed.ncbi.nlm.nih.gov/12617692/", "https://pubmed.ncbi.nlm.nih.gov/11809052/"]
IDEA = "Tríceps en correas: por qué el músculo duele dos días después, en 3D realista"
BPM = 102
P = 60 / BPM
DUR = 68 * P
DROP = (11 * P, 39 * P)
DESTELLO = False
CORTES = (-2, -1, DUR + 1, DUR + 2)
PULSO, CAJA = "tic", "tope"
SUBIDA = (5.5 * P, 10 * P)
SACUDIDA = 0
AMBIENTE = (180, 1200, [0, 2.6, 3.2, 6, 10, 17, 23, 30, 34, 40], [.03, .04, .20, .22, .05, .22, .22, .20, .03, .03])
_e = [(0, "brazo estirado", "estirar"), (1, "duele", "zap"), (2.5, "vuelve", "soplido"), (4, "hacia adentro", "barrido"), (5, "adentro del músculo", "splash"), (6, "frena", "estirar"), (7.5, "suelta", "soplido"), (9, "frena", "resorte"), (11, "se rompe", "drop"), (12.5, "se rompe", "golpe"), (14, "se rompe", "golpe"), (15.5, "queda flojo", "resorte"),
      (17, "un día después", "campana"), (18, "llegan células", "glup"), (19.5, "células", "burbuja"), (21, "comen restos", "glup"), (22.5, "comen restos", "pop"), (24, "comen restos", "glup"), (25.5, "comen restos", "pop"), (27, "limpio", "burbuja"),
      (29, "dos días después", "campana"), (29.5, "duele", "zap"), (30.5, "duele", "zap"), (31.5, "duele", "zap"), (32.5, "duele", "zap"), (34, "llega la reparación", "magia"), (35.5, "se acomodan", "gota"), (37, "se cierra", "suspiro"),
      (39, "brazo de cristal", "laser"), (40, "empuja", "motor"), (42, "frena la vuelta", "estirar"), (46, "empuja", "motor"), (47.5, "suelta de golpe", "corte"), (48.5, "tirón", "golpe"), (50, "empuja", "motor"), (52, "frena despacio", "magia"), (54, "frena", "tic"), (56, "bien", "campana"), (58, "empuja", "aire"), (60, "frena", "estirar"), (62, "sonríe", "tope"), (64.5, "empuja", "aire"), (66, "vuelve", "soplido")]
EVENTOS = [(round(b * 2) / 2 * P, q, s) for b, q, s in _e]
CARTELES = [(.2 * P, 4.3 * P, ["DUELE DOS", "DÍAS DESPUÉS"]), (11.4 * P, 15.6 * P, ["SE ROMPE", "POR DENTRO"]), (29.4 * P, 33.2 * P, ["AHORA SÍ", "DUELE"]), (47.6 * P, 50.2 * P, ["NO SUELTES", "LA VUELTA"]), (52.2 * P, 56.8 * P, ["FRENÁ EN", "CUATRO"]), (59 * P, 66 * P, ["Y VUELVE", "MÁS FUERTE"])]
VOZ = [(0.15, 2.8, "¿Por qué te duele dos días después?"),
       (3.0, 6.3, "Esta es la pieza del músculo que hace fuerza."),
       (6.5, 9.95, "Cuando frenás una carga, las más débiles se rompen."),
       (10.2, 16.8, "Al otro día llegan células de defensa y se comen los restos. La zona se inflama."),
       (17.1, 19.9, "Recién ahí duele. Y no es ácido láctico."),
       (20.1, 22.8, "Después se repara, y queda mejor preparado."),
       (23.1, 27.5, "Acá trabaja el tríceps: estira el codo contra el resorte."),
       (27.8, 29.6, "No sueltes de golpe."),
       (29.9, 34.0, "Volvé lento, contando hasta cuatro, con el codo quieto."),
       (34.5, 39.5, "Mandáselo a quien hoy no puede ni levantar los brazos.")]
COLOR = [(255, 120, 96), (255, 170, 90), (255, 110, 96), (255, 110, 96), (150, 245, 150), (150, 245, 150)]
ALTURA = {1: 1470, 2: 1500, 3: 1540, 4: 1540, 5: 1440}
CAMARA = [(0, 540, 960, 1), (DUR, 540, 960, 1)]
CLIP3D = "viaje_027"
FUERZA = .05
SALTOS = (5, 11, 12.5, 14, 17, 29, 30.5, 31.5, 32.5, 34, 39, 48.5)
CORTES3D = ((5, (160, 30, 20), .30), (17, (200, 220, 255), .28), (29, (255, 90, 60), .26), (39, (255, 248, 238), .22), (58, (255, 250, 240), .16))
NOTAS = [(5.3, 10.6, "ANATOMÍA", "SARCÓMERO", "La pieza que hace fuerza.\nRojo y dorado se deslizan"), (11.4, 16.7, "BIOMECÁNICA", "AL FRENAR", "Se estira mientras tira:\nlos más débiles ceden"), (17.4, 22.8, "FISIOLOGÍA", "UN DÍA DESPUÉS", "Llegan células de defensa\na limpiar los restos"), (22.9, 28.7, "FISIOLOGÍA", "INFLAMACIÓN", "Esas señales despiertan\na los nervios de al lado"),
         (29.4, 33.6, "FISIOLOGÍA", "DOS DÍAS DESPUÉS", "Nervio más sensible.\nNo es ácido láctico"), (34, 38.7, "FISIOLOGÍA", "REPARACIÓN", "Células de reserva\nse suman a la fibra"), (39.3, 47.2, "ANATOMÍA", "TRÍCEPS", "Tres cabezas que\nestiran el codo"), (47.5, 50.1, "BIOMECÁNICA", "ERROR", "El resorte te gana\ny el codo recibe el tirón"), (50.4, 57.7, "BIOMECÁNICA", "BIEN", "Vuelta lenta, codo quieto\ny carga de a poco")]
FLECHAS = [(6.2, 9.2, (560, 960), (60, 1560), "SARCÓMERO"), (24.2, 28, (560, 900), (60, 1560), "MACRÓFAGO")]
RUTA = [(5.1, 37, 105), (39, 37, 105)]
PUNTO = lambda b: (255, 150, 70) if b < 17 else (120, 190, 255) if b < 29 else (255, 80, 60) if b < 34 else (90, 230, 170)


def medidas(a, b, q):
    mal = q["g"] > .4
    c = X.ROJO if mal else X.VERDE
    k = X.sua(b, 39.5, .5) * (1 - X.sua(b, 57.4, .4))
    T, A, B = X.px(q["codo"]), X.px(q["hom"]), X.px(q["mano"])
    X.angulo(a, T, A, B, f"{q['ang']:.0f}°", c, k, 105, (150, 210))
    if b < 47:
        X.flecha(a, X.px(q["tri"]), (60, 1490), "TRÍCEPS", k, (255, 150, 130))


def MUSICA(k):
    p = k.p
    ac = [(0, 3, 7), (0, 3, 8), (-2, 3, 7), (-4, 0, 5)]
    for g in range(68):
        t = g * p
        if g == 10:                                                       # silencio antes de que ceda
            continue
        c = ac[g // 4 % 4]
        drop, dolor, bio, fin = 11 <= g < 17, 29 <= g < 34, 39 <= g < 58, g >= 58
        k.pon(t, "latido", 1.2 if drop or bio or fin else .8 if dolor else .5)
        for j in ((0, .75) if drop or bio or fin else (0,)):
            k.nota(t + j * p, c[0] - 5 if j == 0 else c[2] - 12, .6 * p, .40 if j == 0 else .24, "bajo")
        if g % 2 and (drop or bio or fin):
            k.pon(t, "caja", .5)
        if g > 4 and not 17 <= g < 29:
            k.pon(t + p / 2, "tic", .45)
        if 17 <= g < 29:                                                  # las células: notas redondas y tranquilas
            k.nota(t, c[g % 3] + 7, .8, .14); k.nota(t + p / 2, c[(g + 1) % 3] + 19, .5, .08)
        elif 34 <= g < 39 or fin:
            for j in range(4):
                k.nota(t + j * p / 4, c[j % 3] + 12 + 12 * (j == 3), .3, .11)
        elif g % 2 == 0:
            k.nota(t, c[1] + 7, .5, .12)
        if g % 4 == 0:
            for x in c:
                k.nota(t, x + 7, 3.9 * p if g != 8 else 1.9 * p, .10, "colchon")


escena, cartel = X.armar(globals())
