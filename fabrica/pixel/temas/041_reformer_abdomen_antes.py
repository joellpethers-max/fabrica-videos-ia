"""Rodillas al pecho en cuatro apoyos en el reformer: el músculo que se prende antes de que te muevas, en 3D realista. Las imágenes salen de fabrica/viaje_041.py.

Ficha (fabrica/pixel/psicologia.md)
Qué sintió ya: que le repitan "activá el abdomen" y no saber qué es. Pregunta del segundo 1: ¿cómo que se prende antes? Qué cree la gente: que activar es meter la panza con fuerza.
Imagen nueva: el cinturón profundo que recibe la orden antes que la pierna. Emoción: asombro por el propio cuerpo. A quién se lo manda: a quien escucha eso en cada clase.
Qué se lleva: mover las piernas con el tronco quieto.
"""
import visor3d as X
from motor import *

LIENZO = (1080, 1920, 1)
CUADROS = 30
TITULO = "El músculo que se prende ANTES de que te muevas 🤯"
DESCRIPCION = ("El transverso es el músculo más profundo de la pared de la panza: la rodea como un cinturón. En estudios con personas sin dolor de espalda, se activó antes que los músculos que mueven la pierna.\n"
               "En el reformer: las rodillas van y vienen, el tronco queda quieto y la espalda no se hunde. Activar no es meter la panza con toda la fuerza ni aguantar el aire: es lo justo para sostener.\n"
               "El transverso no trabaja solo: todo el tronco ayuda. Si te duele la espalda, consultá.\n"
               "Recreación 3D hecha con código, no es una filmación. Está simplificada: en la realidad la diferencia es de centésimas de segundo.")
HASHTAGS = "#PorDentro #Pilates #Reformer #Abdomen #Shorts"
FUENTES = ["https://pubmed.ncbi.nlm.nih.gov/9037214/", "https://pubmed.ncbi.nlm.nih.gov/9493770/"]
IDEA = "Rodillas al pecho en cuatro apoyos: el transverso se activa antes que la pierna, en 3D realista"
BPM = 84
P = 60 / BPM
DUR = 56 * P
DROP = (9 * P, 16 * P)
DESTELLO = False
CORTES = (-2, -1, DUR + 1, DUR + 2)
PULSO, CAJA = "tecla", "clic"
SUBIDA = (5 * P, 8 * P)
SACUDIDA = 0
AMBIENTE = (110, 800, [0, 3.2, 3.8, 11, 11.6, 18.2, 18.8, 32.5, 33, 40], [.03, .04, .15, .15, .17, .17, .04, .04, .03, .03])
_e = [(0, "respira", "aire"), (1, "va", "estirar"), (2.5, "vuelve", "aire"), (4, "a la cintura", "barrido"), (5, "en corte", "laser"), (6.5, "sale el cinturón", "estirar"), (9, "se prende", "drop"), (10, "aprieta", "engranaje"), (11.5, "afloja", "suspiro"), (13, "aprieta", "engranaje"), (14.5, "sostiene", "magia"),
      (16, "la carrera", "splash"), (16.5, "salen las órdenes", "zap"), (17.5, "primero el cinturón", "campana"), (18.5, "después la pierna", "tope"), (19.5, "otra vez", "zap"), (20.5, "cinturón", "campana"), (21.5, "pierna", "tope"), (23, "otra vez", "zap"), (24, "cinturón", "campana"), (25, "pierna", "tope"),
      (26, "cuerpo de cristal", "laser"), (29, "se hunde", "resorte"), (30.5, "vuelve", "aire"), (33, "se hunde", "resorte"), (34.5, "error", "tic"), (36, "se prende", "magia"), (37, "va", "estirar"), (38.5, "vuelve", "aire"), (40, "se prende", "campana"), (41, "va", "estirar"), (42.5, "vuelve", "aire"), (44, "se prende", "campana"), (45, "va", "estirar"),
      (46, "Pipo", "magia"), (48, "respira", "aire"), (49, "va", "estirar"), (50.5, "vuelve", "aire"), (52, "respira", "aire"), (53, "va", "estirar"), (54.5, "vuelve", "aire")]
EVENTOS = [(round(b * 2) / 2 * P, q, s) for b, q, s in _e]
CARTELES = [(.2 * P, 4.6 * P, ["¡ACTIVÁ", "EL ABDOMEN!"]), (9.3 * P, 15.2 * P, ["UN CINTURÓN", "PROFUNDO"]), (17.7 * P, 25.3 * P, ["SE PRENDE", "PRIMERO"]), (27.5 * P, 35.5 * P, ["ERROR:", "SE HUNDE"]), (37 * P, 45.3 * P, ["BIEN:", "TRONCO QUIETO"]), (47.5 * P, 55.2 * P, ["¿QUIÉN LO", "DICE SIEMPRE?"])]
VOZ = [(0.15, 3.4, "¿Te olvidás de activar el abdomen? Tu cuerpo no."),
       (3.7, 11.0, "Este músculo profundo rodea tu cintura como un cinturón."),
       (11.5, 18.3, "Antes de que muevas la pierna, la orden ya le llegó a él. Recién después, la pierna."),
       (18.8, 25.7, "El error acá es mover las piernas con el tronco flojo: la espalda se hunde."),
       (26.2, 32.6, "Mejor, dejá el tronco quieto: solo las rodillas van y vienen."),
       (33.1, 39.4, "No hace falta apretar con toda la fuerza. ¿Quién te lo dice siempre?")]
COLOR = [(255, 190, 150), (130, 255, 190), (130, 255, 190), (255, 120, 96), (150, 245, 150), (255, 190, 150)]
ALTURA = {1: 1540, 2: 1580, 3: 1540, 4: 1540, 5: 1500}
CAMARA = [(0, 540, 960, 1), (DUR, 540, 960, 1)]
CLIP3D = "viaje_041"
FUERZA = .040
SALTOS = (5, 9, 13, 16, 17.5, 20.5, 24, 26, 36)
CORTES3D = ((5, (255, 190, 170), .26), (16, (120, 170, 255), .26), (26, (255, 246, 236), .20), (46, (255, 246, 238), .16))
NOTAS = [(5.4, 8.8, "ANATOMÍA", "CINTURA EN CORTE", "Tres capas de músculo\na cada costado"), (9.2, 15.7, "ANATOMÍA", "TRANSVERSO", "La capa más honda:\nda toda la vuelta"), (16.4, 25.7, "FISIOLOGÍA", "DOS ÓRDENES", "Verde: el cinturón\nNaranja: la pierna"),
         (26.5, 35.9, "BIOMECÁNICA", "ERROR: FLOJO", "La zona lumbar cae\ncuando el carro se va"), (36.9, 45.7, "BIOMECÁNICA", "BIEN: SOSTENIDO", "Se mueve la cadera,\nno la espalda")]
FLECHAS = []
RUTA = [(5.1, 75, 118), (16, 75, 118), (16.8, 75, 54), (17.6, 75, 112), (19, 59, 200), (26, 59, 200)]
PUNTO = lambda b: (130, 255, 190) if b < 18 else (255, 170, 80)


def medidas(a, b, q):
    """Línea de la espalda y el cinturón."""
    k = X.sua(b, 26.6, .6) * (1 - X.sua(b, 45.4, .4))
    c = X.ROJO if b < 36.4 else X.VERDE
    X.linea(a, [X.px(p) for p in q["esp"]], c, k, 8, False)
    if b < 36.4:
        X.flecha(a, X.px(q["lum"]), (110, 620), "LUMBAR", X.sua(b, 27.5, .5) * (1 - X.sua(b, 35.6, .5)), c)
    else:
        X.flecha(a, X.px(q["cin"]), (110, 620), "CINTURÓN", X.sua(b, 37, .5) * (1 - X.sua(b, 45.2, .5)), (130, 255, 190))


def MUSICA(k):
    """Intriga: el bajo entra siempre antes que la melodía, como el músculo antes que la pierna."""
    p = k.p
    ac = [(0, 3, 7), (-4, 0, 3), (-7, -4, 0), (-5, -1, 2)]
    for g in range(56):
        t = g * p
        if g == 8:
            continue
        c = ac[g // 4 % 4]
        cor, car, bio, mal, fin = 5 <= g < 16, 16 <= g < 26, 26 <= g < 46, 26 <= g < 36, g >= 46
        k.nota(t, c[0] - 5, .4 * p, .32, "bajo")
        if g % 2:
            k.nota(t + .75 * p, c[1] - 5, .2 * p, .22, "bajo")
        k.nota(t + .5 * p, c[g % 3] + 12 + (12 if car else 0), .34, .13 if not mal else .09)
        if car or bio and not mal or fin:
            k.nota(t + .75 * p, c[(g + 1) % 3] + 12, .22, .10)
            k.pon(t + .5 * p, "tic", .5)
        if g % 2 == 1:
            k.pon(t, "caja", .5)
        if g % 4 == 0:
            for x in c:
                k.nota(t, x + 7, 3.8 * p, .08, "colchon")
        if (cor or fin) and g % 8 == 2:
            k.nota(t, c[2] + 5, 1.8 * p, .08, "silbido")


escena, cartel = X.armar(globals())
