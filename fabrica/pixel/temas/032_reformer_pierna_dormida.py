"""Sentado en la caja del reformer: por qué se te duerme la pierna, en 3D realista. Las imágenes salen de fabrica/viaje_032.py.

Ficha (fabrica/pixel/psicologia.md)
Qué sintió ya: el pie dormido y después las hormigas. Pregunta del segundo 1: ¿qué se duerme de verdad? Qué cree la gente: que es solo falta de sangre en el pie.
Imagen nueva: los cables del nervio que se apagan y, al volver la sangre, disparan todos sin orden. Emoción: sorpresa y risa.
A quién se lo manda: al que se sienta sobre una pierna. Qué se lleva: sacar el borde del muslo y mover el tobillo.
"""
import visor3d as X
from motor import *

LIENZO = (1080, 1920, 1)
CUADROS = 30
TITULO = "Qué pasa cuando se te duerme la pierna 😳⚡"
DESCRIPCION = ("Cuando un borde aprieta el muslo un rato, aprieta también el nervio y los vasitos que lo alimentan. Sus cables se quedan sin energía y dejan de avisar: eso es la pierna dormida. Al liberarlo vuelve la sangre y, mientras se recuperan, algunos cables disparan solos y sin orden: esas son las hormigas.\n"
               "Suele pasar en unos minutos. Si ocurre seguido, sin apretar nada, no se va o viene con debilidad, consultá. Hasta que sientas bien el pie, no te levantes de golpe.\n"
               "Recreación 3D hecha con código, no es una filmación. Está simplificada: colores y tamaños no son reales.")
HASHTAGS = "#PorDentro #Pilates #Reformer #Hormigueo #Shorts"
FUENTES = ["https://my.clevelandclinic.org/health/symptoms/24932-paresthesia", "https://academic.oup.com/brain/article/120/2/317/291308"]
IDEA = "Sentado en la caja: por qué se duerme la pierna, en 3D realista"
BPM = 84
P = 60 / BPM
DUR = 56 * P
DROP = (23 * P, 30 * P)
DESTELLO = False
CORTES = (-2, -1, DUR + 1, DUR + 2)
PULSO, CAJA = "tic", "gota"
SUBIDA = (14 * P, 21 * P)
SACUDIDA = 0
AMBIENTE = (180, 1000, [0, 2.8, 3.6, 8.8, 9.6, 14, 16, 17.5, 21, 22, 40], [.03, .04, .20, .22, .18, .06, .05, .24, .24, .03, .03])
_e = [(0, "hormigas", "tic"), (1, "hormigas", "zap"), (2, "hormigas", "zap"), (4, "hacia el muslo", "barrido"), (5, "adentro", "splash"), (7, "aprieta", "estirar"), (8.5, "aplastado", "golpe"), (10.5, "no pasa", "tope"),
      (13, "los cables", "laser"), (15, "se apaga uno", "soplido"), (16.5, "se apaga otro", "soplido"), (18, "se apagan", "soplido"), (19.5, "silencio", "suspiro"),
      (23, "disparan", "drop"), (23.5, "chispa", "zap"), (24, "chispa", "zap"), (24.5, "chispa", "zap"), (25, "chispa", "zap"), (25.5, "chispa", "zap"), (26, "chispa", "zap"), (27, "chispa", "zap"), (28, "se ordena", "magia"), (29, "se ordena", "campana"),
      (30, "cuerpo de cristal", "laser"), (32, "el borde", "golpe"), (34, "sin señal", "tope"), (37, "se corre adelante", "barrido"), (39, "vuelve la señal", "magia"), (40, "hormigas", "zap"), (41, "mueve el pie", "estirar"), (43, "mueve el pie", "estirar"), (45, "mueve el pie", "estirar"),
      (47.5, "mueve el pie", "estirar"), (49.5, "mueve el pie", "estirar"), (51.5, "bien", "campana"), (53.5, "se va atrás", "soplido"), (55, "vuelve", "aire")]
EVENTOS = [(round(b * 2) / 2 * P, q, s) for b, q, s in _e]
CARTELES = [(.2 * P, 4.3 * P, ["¿PIERNA", "DORMIDA?"]), (8.4 * P, 12.6 * P, ["EL NERVIO", "SE APLASTA"]), (16.4 * P, 20.6 * P, ["SE QUEDA", "SIN ENERGÍA"]), (23.2 * P, 27.6 * P, ["VUELVE", "Y EXPLOTA"]), (41.4 * P, 46.4 * P, ["MOVÉ", "EL TOBILLO"]), (47.4 * P, 54.8 * P, ["¿SOBRE QUÉ", "ESTÁS SENTADO?"])]
VOZ = [(0.15, 3.4, "¿Qué pasa cuando se te duerme la pierna?"),
       (3.7, 9.1, "El borde de la caja te aprieta el nervio, y también los vasitos que lo alimentan."),
       (9.4, 14.9, "Sin sangre, sus cables se quedan sin energía y se apagan. Por eso no sentís el pie."),
       (15.2, 21.2, "Cuando la sangre vuelve, se despiertan disparando solos, sin orden. ¡Esas son las hormigas!"),
       (21.7, 25.9, "El error es apoyar el peso en el muslo, contra el borde."),
       (26.2, 29.3, "Sentate más adelante, sobre los huesos de la cadera."),
       (29.6, 33.2, "Y hacé círculos con el tobillo: ayuda a que se pase."),
       (34.0, 39.4, "¿Y a vos? ¿Algo te aprieta el muslo ahora mismo?")]
COLOR = [(200, 185, 255), (255, 120, 96), (150, 180, 255), (255, 210, 110), (150, 245, 150), (200, 185, 255)]
ALTURA = {1: 1540, 2: 1540, 3: 1540, 4: 1620, 5: 1500}
CAMARA = [(0, 540, 960, 1), (DUR, 540, 960, 1)]
CLIP3D = "viaje_032"
FUERZA = .045
SALTOS = (5, 8.5, 13, 23, 24.5, 26, 30, 32)
CORTES3D = ((5, (190, 80, 30), .28), (13, (70, 80, 190), .26), (21, (20, 20, 50), .26), (30, (255, 248, 238), .20), (47, (255, 250, 240), .16))
NOTAS = [(5.3, 8.4, "ANATOMÍA", "NERVIO CIÁTICO", "Un manojo de cables con\nsus propios vasitos"), (8.6, 12.7, "BIOMECÁNICA", "EL BORDE APRIETA", "Aplasta los cables\ny les corta la sangre"), (13.3, 16.8, "ANATOMÍA", "LOS CABLES", "Llevan lo que siente\ntu pie"), (17, 20.7, "FISIOLOGÍA", "SE APAGAN", "Sin sangre no hay energía:\ndejás de sentir"),
         (21.2, 23.6, "FISIOLOGÍA", "VUELVE LA SANGRE", "Los cables despiertan"), (23.8, 29.7, "FISIOLOGÍA", "HORMIGUEO", "Disparan solos y sin orden\nhasta recuperarse"),
         (30.3, 36.4, "BIOMECÁNICA", "ERROR: EL BORDE", "Tu peso cae sobre el\nmuslo, no en la cadera"), (36.8, 41, "BIOMECÁNICA", "BIEN: ADELANTE", "Sentate en los huesos,\nmuslo libre"), (41.2, 46.7, "FISIOLOGÍA", "MOVÉ EL PIE", "Ayuda a la sangre: las\nhormigas pasan")]
FLECHAS = []
RUTA = [(5.1, 59, 200), (13, 59, 200), (30, 59, 200)]
PUNTO = lambda b: (255, 110, 70) if b < 13 else (130, 140, 220) if b < 22 else (230, 215, 255)


def medidas(a, b, q):
    k = X.sua(b, 30.4, .5) * (1 - X.sua(b, 46.6, .3))
    if b < 37.4:
        X.flecha(a, X.px(q["bor"]), (110, 1400), "EL BORDE", k * (1 - X.sua(b, 36.8, .5)), X.ROJO)
    if b < 44:
        X.flecha(a, X.px(q["nal"]), (60, 1060), "NERVIO", k * (1 - X.sua(b, 43.4, .5)), (255, 190, 110))


def MUSICA(k):
    p = k.p
    ac = [(0, 4, 7), (-1, 2, 7), (-3, 0, 4), (-5, -1, 2)]
    for g in range(56):
        t = g * p
        if g == 22:
            continue
        c = ac[g // 4 % 4]
        drop, calma, bio, fin = 23 <= g < 30, 15 <= g < 22, 30 <= g < 47, g >= 47
        fuerte = drop or bio or fin
        k.pon(t, "latido", 1.2 if fuerte else .4 if calma else .7)
        k.nota(t, c[0] - 3, .9 * p, .40 if fuerte else .24, "bajo")
        if drop:
            for j in range(5):                              # notas desparejas, como las chispas
                k.nota(t + (0, .22, .41, .63, .84)[j] * p, c[(g * 2 + j * j) % 3] + 9 + 12 * ((g + j) % 3 == 0) + 12 * (j == 3), .16, .12)
        elif calma:
            if g < 19:
                k.nota(t, c[g % 3] + 9, 1.2, .14 - .025 * (g - 15))
        else:
            k.nota(t, c[g % 3] + 9, .6, .13); k.nota(t + p / 2, c[(g + 1) % 3] + 21, .5, .09)
        if g > 4 and not calma:
            k.pon(t + p / 2, "tic", .45)
        if g % 2 and fuerte:
            k.pon(t, "caja", .45)
        if g % 4 == 0:
            for x in c:
                k.nota(t, x + 9, (3.8 if g // 4 == 22 // 4 else 3.9) * p if g // 4 != 22 // 4 else (22 % 4 - .1) * p, .12 if calma else .10, "colchon")
        if fin and g % 4 == 3:
            k.nota(t, c[2] - 3, 1.5 * p, .10, "silbido")


escena, cartel = X.armar(globals())
