"""Footwork en el reformer: qué es el tum-tum del corazón, en 3D realista. Las imágenes salen de fabrica/viaje_033.py.

Ficha (fabrica/pixel/psicologia.md)
Qué sintió ya: el corazón retumbando en el pecho. Pregunta del segundo 1: ¿qué es ese ruido? Qué cree la gente: que es el músculo golpeando.
Imagen nueva: las válvulas cerrándose de golpe vistas desde adentro. Emoción: asombro. A quién se lo manda: a quien siente su corazón al entrenar.
Qué se lleva: soltar el aire mientras empuja.
"""
import visor3d as X
from motor import *

LIENZO = (1080, 1920, 1)
CUADROS = 30
TITULO = "Qué es el TUM-TUM de tu corazón 🫀😳"
DESCRIPCION = ("El primer ruido del latido es el cierre de las válvulas que separan las aurículas de los ventrículos. El segundo es el cierre de las válvulas de salida. Al cerrarse, la sangre y las paredes vibran, y eso es lo que se escucha en el pecho.\n"
               "Si aguantás el aire mientras hacés fuerza, la presión de la sangre sube más que si lo soltás. Por eso: soltá el aire al empujar. Si tenés presión alta o un problema del corazón, consultá antes de entrenar.\n"
               "Recreación 3D hecha con código, no es una filmación. Está simplificada: se muestra el lado izquierdo y los colores y tamaños no son reales.")
HASHTAGS = "#PorDentro #Pilates #Reformer #Corazon #Shorts"
FUENTES = ["https://www.ncbi.nlm.nih.gov/books/NBK541010/", "https://pubmed.ncbi.nlm.nih.gov/7741618/"]
IDEA = "Footwork: qué es el ruido del corazón y por qué no aguantar el aire, en 3D realista"
BPM = 72
P = 60 / BPM
DUR = 48 * P
DROP = (6 * P, 13 * P)
DESTELLO = False
CORTES = (-2, -1, DUR + 1, DUR + 2)
PULSO, CAJA = "tic", "gota"
SUBIDA = (2 * P, 5 * P)
SACUDIDA = 0
AMBIENTE = (120, 800, [0, 2.4, 3.3, 4.1, 5, 10.8, 11.2, 18.3, 19, 40], [.03, .04, .20, .03, .22, .22, .20, .18, .03, .03])
_e = [(0, "latido", "latido"), (1, "latido", "latido"), (2, "hacia el pecho", "barrido"), (3, "latido", "latido"), (4, "adentro", "splash"), (4.5, "se abre", "aire"), (6, "se cierra", "drop"), (6.5, "se abre", "aire"), (8, "se cierra", "golpe"), (8.5, "se abre", "aire"),
      (10, "se cierra", "golpe"), (10.5, "se abre", "aire"), (12, "se cierra", "golpe"), (13, "la otra válvula", "splash"), (13.5, "chorro", "chorro"), (15, "se cierra", "tope"), (15.5, "chorro", "chorro"), (17, "se cierra", "tope"), (17.5, "chorro", "chorro"),
      (19, "se cierra", "tope"), (19.5, "chorro", "chorro"), (21, "se cierra", "tope"), (22, "cuerpo de cristal", "laser"), (23, "tum", "campana"), (24, "tum", "tic"), (25, "se aleja", "barrido"), (26, "empuja", "estirar"),
      (28.5, "aguanta el aire", "tope"), (30, "sube la presión", "golpe"), (32, "aguanta", "estirar"), (33.5, "afloja", "suspiro"), (34.5, "bien", "campana"), (36.5, "suelta el aire", "soplido"), (38.5, "toma aire", "aire"), (40.5, "suelta el aire", "soplido"), (42, "Pipo", "magia"), (44.5, "empuja", "estirar"), (46.5, "vuelve", "aire")]
EVENTOS = [(round(b * 2) / 2 * P, q, s) for b, q, s in _e]
CARTELES = [(.15 * P, 3.7 * P, ["¿QUÉ ES ESE", "TUM-TUM?"]), (6.1 * P, 9.8 * P, ["TUM:", "SE CIERRA"]), (15.1 * P, 18.8 * P, ["Y TUM:", "OTRA VEZ"]), (29 * P, 33.4 * P, ["SIN AIRE:", "MÁS PRESIÓN"]), (36.2 * P, 41 * P, ["SOLTÁ EL AIRE", "AL EMPUJAR"]), (43 * P, 47.3 * P, ["¿LO", "SENTÍS?"])]
VOZ = [(0.15, 3.2, "¿Qué es el tum tum de tu corazón?"),
       (3.5, 10.7, "No es el músculo golpeando. El primer ruido es esta válvula, que se cierra de golpe para que la sangre no vuelva."),
       (11.0, 18.1, "Después la sangre sale con fuerza. Y el segundo ruido son estas tres hojitas, que se cierran detrás de ella."),
       (18.5, 23.4, "Eso pasa miles de veces por día, y se escucha desde afuera."),
       (23.7, 28.6, "El error es aguantar el aire cuando empujás: la presión sube de más."),
       (29.0, 34.8, "Soltá el aire mientras estirás las piernas, y tomá aire al volver. Así la presión sube menos."),
       (35.3, 39.6, "Apoyá la mano en el pecho. ¿Lo sentís?")]
COLOR = [(255, 170, 120), (255, 190, 90), (120, 200, 255), (255, 120, 96), (150, 245, 150), (255, 170, 120)]
ALTURA = {1: 1540, 2: 1540, 3: 1540, 4: 1540, 5: 1500}
CAMARA = [(0, 540, 960, 1), (DUR, 540, 960, 1)]
CLIP3D = "viaje_033"
FUERZA = .045
SALTOS = (4, 6, 8, 10, 12, 13, 15, 17, 19, 21, 22, 30)
CORTES3D = ((4, (190, 60, 40), .28), (13, (200, 80, 60), .26), (22, (255, 246, 236), .20), (42, (255, 246, 238), .16))
NOTAS = [(4.3, 8.6, "ANATOMÍA", "VÁLVULA MITRAL", "Dos velos atados\ncon cuerdas"), (8.8, 12.8, "FISIOLOGÍA", "PRIMER RUIDO", "Se cierra y todo vibra:\nla sangre no vuelve"), (13.3, 17.4, "ANATOMÍA", "VÁLVULA AÓRTICA", "Tres hojas a la salida\ndel corazón"), (17.6, 21.8, "FISIOLOGÍA", "SEGUNDO RUIDO", "La sangre empuja hacia\natrás y las cierra"),
         (22.4, 27.8, "FISIOLOGÍA", "SE OYE EN EL PECHO", "Naranja: primer ruido\nCeleste: segundo ruido"), (28.4, 34, "BIOMECÁNICA", "ERROR: SIN RESPIRAR", "Empujás con el pecho\ncerrado a presión"), (34.6, 41.8, "BIOMECÁNICA", "BIEN: SOLTÁ EL AIRE", "Al empujar soltás,\nal volver tomás")]
FLECHAS = []
RUTA = [(4.1, 78, 90), (13, 78, 90), (22, 78, 90)]
PUNTO = lambda b: (255, 170, 70) if b < 13 else (110, 200, 255) if b < 22 else (255, 90, 70)


def medidas(a, b, q):
    """Los dos ruidos sobre el corazón y, después, la barra de presión."""
    if b < 25.6:
        k = X.sua(b, 22.3, .5) * (1 - X.sua(b, 25.2, .4))
        X.flecha(a, X.px(q["mit"]), (150, 1330), "PRIMERO", k * (.55 + .45 * q["s1"]), (255, 180, 80))
        X.flecha(a, X.px(q["aor"]), (580, 1330), "SEGUNDO", k * (.55 + .45 * q["s2"]), (120, 205, 255))
        return
    k = X.sua(b, 28., .5) * (1 - X.sua(b, 41.5, .4))
    p = max(0., min(1., q["p"]))
    c = X.ROJO if p > .62 else (255, 214, 110) if p > .5 else X.VERDE
    x, y0, y1 = 985, 1380, 640
    X.linea(a, [(x, y0), (x, y1)], (255, 255, 255), k * .55, 17, False)
    X.linea(a, [(x, y0), (x, y0 + (y1 - y0) * max(p, .03))], c, k, 12, False)
    X.pega(a, X.chico("PRESIÓN", (255, 255, 255), 38), 850, 1412, k)


def MUSICA(k):
    p = k.p
    ac = [(0, 4, 7), (-3, 0, 4), (5, 9, 12), (-5, -1, 2)]
    for g in range(48):
        t = g * p
        if g == 5:
            continue
        c = ac[g // 4 % 4]
        drop, bio, mal, fin = 6 <= g < 13, 22 <= g < 42, 28 <= g < 34, g >= 42
        fuerte = drop or 13 <= g < 22 or fin
        k.pon(t, "latido", 1.35 if fuerte else 1.0)              # el video late: dos golpes por pulso
        k.pon(t + .36 * p, "latido", .85 if fuerte else .6)
        k.nota(t, c[0] - 3, .9 * p, .36 if fuerte else .24, "bajo")
        for j in range(2 if fuerte or bio else 1):
            k.nota(t + j * p / 2, c[(g + j) % 3] + 9 + 12 * (j == 1), .5, .12 if not mal else .07)
        if g > 6 and not mal:
            k.pon(t + p / 2, "tic", .4); k.pon(t + 3 * p / 4, "tic", .2)
        if g % 2 and (bio or fin) and not mal:
            k.pon(t, "caja", .4)
        if g % 4 == 0:
            for x in c:
                k.nota(t, x + 9, .9 * p if g == 4 else 3.9 * p, .10, "colchon")
        if fin and g % 4 == 3:
            k.nota(t, c[2] - 3, 1.5 * p, .10, "silbido")


escena, cartel = X.armar(globals())
