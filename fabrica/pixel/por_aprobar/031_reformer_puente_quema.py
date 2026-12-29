"""Puente sostenido en el reformer: por qué quema el músculo, en 3D realista. Las imágenes salen de fabrica/viaje_031.py.

Ficha (fabrica/pixel/psicologia.md)
Qué sintió ya: el fuego en los glúteos cuando la profe dice "ocho más". Pregunta del segundo 1: ¿qué se está quemando? Qué cree la gente: que es solo ácido láctico o que se está lastimando.
Imagen nueva: los vasos que se aprietan entre las fibras y el músculo por dentro llenándose de chispas. Emoción: asombro y alivio.
A quién se lo manda: al que se queja en la última serie. Qué se lleva: una pausa corta lo lava.
"""
import visor3d as X
from motor import *

LIENZO = (1080, 1920, 1)
CUADROS = 30
TITULO = "¿Qué te quema cuando te quema el músculo? 🔥"
DESCRIPCION = ("Mientras sostenés el puente, el músculo apretado deja pasar menos sangre y se juntan residuos del esfuerzo. Los sensores del nervio responden a la mezcla: en un estudio con personas, protones, lactato y ATP juntos dieron cansancio y dolor; por separado, casi nada.\n"
               "Ese ardor es un aviso de esfuerzo: al parar, la sangre vuelve y baja en poco tiempo. Es distinto de un dolor punzante, en la articulación o que sigue después: ahí se frena y se consulta. La pausa de 20 a 30 segundos es un ejemplo.\n"
               "Recreación 3D hecha con código, no es una filmación. Está simplificada: colores y tamaños no son reales.")
HASHTAGS = "#PorDentro #Pilates #Reformer #Gluteos #Shorts"
FUENTES = ["https://pmc.ncbi.nlm.nih.gov/articles/PMC3946674", "https://www.ncbi.nlm.nih.gov/pmc/articles/PMC4574767/", "https://pubmed.ncbi.nlm.nih.gov/24142455/"]
IDEA = "Puente sostenido: por qué quema el músculo, en 3D realista"
BPM = 108
P = 60 / BPM
DUR = 72 * P
DROP = (33 * P, 41 * P)
DESTELLO = False
CORTES = (-2, -1, DUR + 1, DUR + 2)
PULSO, CAJA = "tic", "gota"
SUBIDA = (25 * P, 32 * P)
SACUDIDA = 0
AMBIENTE = (150, 1300, [0, 2.2, 3, 7.6, 8.4, 13.5, 14.5, 17.4, 18.4, 22.4, 23.4, 40], [.03, .04, .18, .18, .24, .28, .24, .28, .30, .16, .03, .03])
_e = [(0, "pulsito", "tope"), (1, "pulsito", "tope"), (2, "pulsito", "tope"), (3, "arde", "resorte"), (4, "hacia el glúteo", "barrido"), (5, "adentro", "splash"), (6.5, "aprieta", "estirar"), (8.5, "se cierra", "golpe"), (10.5, "aparecen residuos", "gota"), (12, "más", "gota"),
      (14, "adentro de la fibra", "barrido"), (16, "chispas", "gota"), (18, "más chispas", "zap"), (20, "más chispas", "zap"), (22, "lleno", "resorte"), (24, "lleno", "zap"),
      (25.5, "al nervio", "laser"), (27.5, "se abren", "zap"), (28.5, "avisa", "zap"), (29.5, "avisa", "zap"), (30.5, "avisa", "zap"), (31.5, "avisa", "zap"),
      (33, "suelta", "drop"), (35, "vuelve la sangre", "splash"), (37, "lava", "soplido"), (39, "limpio", "magia"),
      (41, "cuerpo de cristal", "laser"), (43.5, "arquea", "golpe"), (45.5, "la espalda trabaja", "resorte"), (48.5, "costillas adentro", "soplido"), (49.5, "bien", "magia"), (51, "arde", "zap"), (53, "baja", "estirar"), (55, "pausa", "suspiro"), (57.5, "sube", "estirar"), (59.5, "arriba", "campana"),
      (62, "baja", "soplido"), (64, "descansa", "suspiro"), (67, "sube", "estirar"), (69, "arriba", "tope"), (71, "vuelve", "aire")]
EVENTOS = [(round(b * 2) / 2 * P, q, s) for b, q, s in _e]
CARTELES = [(.2 * P, 4.3 * P, ["¿QUÉ SE", "ESTÁ QUEMANDO?"]), (8.4 * P, 13.4 * P, ["PASA", "MENOS SANGRE"]), (18 * P, 24.6 * P, ["SE JUNTAN", "RESIDUOS"]), (34.6 * P, 40.2 * P, ["SOLTÁS Y", "SE LAVA"]), (53.2 * P, 59.6 * P, ["20 SEGUNDOS", "DE PAUSA"]), (62 * P, 70.6 * P, ["¿TE QUEMA", "ACÁ TAMBIÉN?"])]
VOZ = [(0.15, 2.75, "¿Qué te quema cuando te quema el músculo?"),
       (3.0, 7.6, "El glúteo apretado aplasta sus propios vasos, y pasa menos sangre."),
       (7.9, 14.0, "Adentro de la fibra, el oxígeno no alcanza. Se suma la vía rápida, y se juntan residuos."),
       (14.3, 18.1, "Esa mezcla enciende los nervios. No es solo ácido láctico."),
       (18.5, 22.4, "Cuando soltás, la sangre vuelve y se los lleva."),
       (23.0, 26.6, "Ojo: con la espalda arqueada, trabaja ella."),
       (26.9, 29.5, "Costillas abajo, y a empujar con los talones."),
       (29.8, 33.8, "Con veinte segundos de pausa, arde menos y seguís mejor."),
       (34.3, 39.5, "¿Y vos, dónde sentís el fuego? Contame en los comentarios.")]
COLOR = [(255, 140, 70), (255, 110, 96), (255, 190, 90), (150, 245, 150), (150, 245, 150), (255, 170, 80)]
ALTURA = {1: 1540, 2: 1540, 3: 1540, 4: 1500, 5: 1440}
CAMARA = [(0, 540, 960, 1), (DUR, 540, 960, 1)]
CLIP3D = "viaje_031"
FUERZA = .045
SALTOS = (1, 2, 5, 8.5, 14, 25.5, 28.5, 33, 41, 43.5)
CORTES3D = ((5, (190, 60, 25), .32), (14, (255, 150, 60), .30), (25.5, (190, 60, 25), .30), (33, (255, 225, 200), .32), (41, (255, 248, 238), .24), (61, (255, 250, 240), .18))
NOTAS = [(5.3, 8.4, "ANATOMÍA", "GLÚTEO POR DENTRO", "Vasos finitos pasan\nentre las fibras"), (8.6, 13.7, "FISIOLOGÍA", "MÚSCULO APRETADO", "Aplasta los vasos y\nentra menos sangre"), (14.3, 18.6, "ANATOMÍA", "MITOCONDRIAS", "Usan oxígeno para darte\nenergía"), (18.8, 25.2, "FISIOLOGÍA", "NO ALCANZA", "Suman la vía rápida y se\njuntan residuos"),
         (25.8, 28.8, "ANATOMÍA", "SENSORES", "Puntas de nervio entre\nlas fibras"), (29, 32.7, "FISIOLOGÍA", "LA MEZCLA ARDE", "No es solo ácido láctico:\nson varios juntos"), (33.4, 40.7, "FISIOLOGÍA", "AL SOLTAR", "La sangre vuelve\ny se los lleva"),
         (41.3, 43.2, "ANATOMÍA", "GLÚTEO E ISQUIOS", "Suben la cadera"), (43.4, 48.3, "BIOMECÁNICA", "ERROR: ARQUEAR", "La espalda hace el\ntrabajo del glúteo"), (48.6, 53, "BIOMECÁNICA", "BIEN: LÍNEA LARGA", "Costillas abajo y\nempujá con los talones"), (53.2, 60.7, "FISIOLOGÍA", "LA PAUSA SIRVE", "Arde menos y la próxima\nsale mejor")]
FLECHAS = []
RUTA = [(5.1, 60, 160), (33, 60, 160), (41, 60, 160)]
PUNTO = lambda b: (255, 130, 60) if b < 34 else (120, 230, 170)


def medidas(a, b, q):
    k = X.sua(b, 41.4, .5) * (1 - X.sua(b, 60.6, .3))
    mal = q["g"] > .35
    if q["k"] > .9 and b < 53:
        X.linea(a, [X.px(q["hom"]), X.px(q["lum" if mal else "cad"]), X.px(q["rod"])], X.ROJO if mal else X.VERDE, k * X.sua(q["k"], .9, .08), 7)
    X.flecha(a, X.px(q["glu"]), (560, 1290), "GLÚTEO", k * (1 - X.sua(b, 52.6, .4)), (255, 160, 110))
    if mal:
        X.flecha(a, X.px(q["lum"]), (150, 1330), "ESPALDA", k * X.sua(q["g"], .35, .4), X.ROJO)


def MUSICA(k):
    p = k.p
    ac = [(0, 3, 7), (5, 8, 12), (-2, 2, 5), (3, 7, 10)]
    for g in range(72):
        t = g * p
        if g == 32:
            continue
        c = ac[g // 4 % 4]
        drop, calma, bio, fin = 33 <= g < 41, False, 41 <= g < 61, g >= 61
        fuerte = drop or bio or fin
        k.pon(t, "latido", 1.2 if fuerte else .4 if calma else .7)
        k.nota(t, c[0] - 3, .9 * p, .40 if fuerte else .24, "bajo")
        if drop:
            for j in range(4):
                k.nota(t + j * p / 4, c[(g + 2 * j) % 3] + 9 + 12 * (j % 2), .20, .12)
        elif 14 <= g < 32:
            k.nota(t, c[g % 3] + 9, .3, .11); k.nota(t + p / 2, c[(g + 1) % 3] + 9 + 12 * (g > 24), .3, .07 + .003 * (g - 14))
        else:
            k.nota(t, c[g % 3] + 9, .5, .13); k.nota(t + p / 2, c[(g + 2) % 3] + 21, .4, .08)
        if g > 4:
            k.pon(t + p / 2, "tic", .45)
        if 25 <= g < 32:
            k.pon(t, "latido", .9)
        if g % 2 and fuerte:
            k.pon(t, "caja", .45)
        if g % 4 == 0:
            for x in c:
                k.nota(t, x + 9, (3.8 if g // 4 == 32 // 4 else 3.9) * p if g // 4 != 32 // 4 else (32 % 4 - .1) * p, .12 if calma else .10, "colchon")
        if fin and g % 4 == 3:
            k.nota(t, c[2] - 3, 1.5 * p, .10, "silbido")


escena, cartel = X.armar(globals())
