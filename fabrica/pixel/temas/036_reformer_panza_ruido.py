"""Pies en correas en el reformer: por qué te suena la panza, en 3D realista. Las imágenes salen de fabrica/viaje_036.py.

Ficha (fabrica/pixel/psicologia.md)
Qué sintió ya: la panza sonando en plena clase, en silencio. Pregunta del segundo 1: ¿por qué suena? Qué cree la gente: que siempre es hambre.
Imagen nueva: el intestino en corte, con el gas pasando por el paso angosto. Emoción: risa y alivio. A quién se lo manda: a quien le suena la panza en clase.
Qué se lleva: es normal, y la cola apoyada al traer las rodillas.
"""
import visor3d as X
from motor import *

LIENZO = (1080, 1920, 1)
CUADROS = 30
TITULO = "Por qué te SUENA LA PANZA en pilates 😳🔊"
DESCRIPCION = ("El ruido aparece cuando el músculo del intestino empuja gas y líquido por un paso angosto. Pasa todo el día. Con la panza vacía se escucha más, porque no hay comida que amortigüe, y el cuerpo hace sus olas de limpieza. Por eso no siempre es hambre.\n"
               "Al traer las rodillas, los muslos aprietan la panza y el gas se mueve. Para cuidar la espalda: traé las rodillas hasta donde la cola siga apoyada.\n"
               "Si el ruido viene con dolor fuerte, vómitos o panza muy hinchada, consultá.\n"
               "Recreación 3D hecha con código, no es una filmación. Está simplificada: la ola va más rápido que la real y los colores y tamaños no son reales.")
HASHTAGS = "#PorDentro #Pilates #Reformer #Panza #Shorts"
FUENTES = ["https://vivo.colostate.edu/hbooks/pathphys/digestion/stomach/mmcomplex.html", "https://pubmed.ncbi.nlm.nih.gov/22450306/"]
IDEA = "Pies en correas: por qué suena la panza y por qué la cola no se despega, en 3D realista"
BPM = 90
P = 60 / BPM
DUR = 60 * P
DROP = (14 * P, 27 * P)
DESTELLO = False
CORTES = (-2, -1, DUR + 1, DUR + 2)
PULSO, CAJA = "tic", "palanca"
SUBIDA = (10 * P, 13 * P)
SACUDIDA = 0
AMBIENTE = (150, 900, [0, 3.0, 3.6, 8.6, 9.2, 17.6, 18.2, 33.6, 34.2, 40], [.03, .04, .22, .22, .05, .20, .04, .04, .03, .03])
_e = [(0, "suena", "glug"), (1, "suena", "burbuja"), (2, "estira", "estirar"), (3, "suena otra vez", "glug"), (4, "hacia la panza", "barrido"), (5, "adentro", "splash"), (6, "la ola", "chorro"), (7.5, "burbujas", "burbuja"), (8.5, "otra ola", "glug"), (10, "burbujas", "burbuja"), (11, "otra ola", "chorro"), (12.5, "gas", "glup"),
      (14, "en corte", "drop"), (15, "aprieta", "glug"), (16, "ruido", "burbuja"), (17, "ola", "glup"), (18.5, "aprieta", "glug"), (20, "ruido", "burbuja"), (21.5, "entra comida", "gota"), (23, "silencio", "tope"), (24.5, "pasa sin ruido", "suspiro"), (26, "cambio", "barrido"),
      (27, "cuerpo de cristal", "laser"), (28.5, "estira", "estirar"), (30.5, "aprieta la panza", "glug"), (32.5, "estira", "estirar"), (34.5, "aprieta", "glug"), (36, "cola arriba", "tope"), (38.5, "otra vez", "golpe"), (40, "error", "tic"), (42, "se corrige", "campana"), (43.5, "cola apoyada", "clic"), (45, "estira", "estirar"), (46.5, "vuelve", "aire"), (48, "bien", "campana"), (49.5, "estira", "estirar"),
      (51, "Pipo", "magia"), (53, "estira", "estirar"), (55.5, "suena", "glug"), (57, "se ríe", "burbuja"), (58.5, "vuelve", "aire")]
EVENTOS = [(round(b * 2) / 2 * P, q, s) for b, q, s in _e]
CARTELES = [(.15 * P, 4.6 * P, ["¿TE SUENA", "LA PANZA?"]), (15 * P, 20.4 * P, ["GAS EN", "PASO ANGOSTO"]), (22 * P, 26.4 * P, ["CON COMIDA:", "SILENCIO"]), (35.2 * P, 40.4 * P, ["ERROR:", "COLA ARRIBA"]), (42.6 * P, 49.6 * P, ["COLA", "APOYADA"]), (52 * P, 59.2 * P, ["¿A QUIÉN", "LE PASA?"])]
VOZ = [(0.15, 3.3, "¿Por qué te suena la panza en plena clase?"),
       (3.6, 9.1, "Así se ve tu intestino por dentro. Una ola de músculo empuja líquido y gas."),
       (9.5, 14.0, "Cuando el gas pasa por un lugar angosto, hace ruido."),
       (14.4, 17.8, "Con comida casi no se oye. Vacía, suena más."),
       (18.2, 23.0, "Y al traer las rodillas, los muslos aprietan la panza y mueven el gas."),
       (23.4, 27.6, "Pero si las traés de más, la cola se despega."),
       (28.0, 33.6, "Frená justo antes, con la cola apoyada, y cuidás la espalda."),
       (34.2, 39.4, "Así que tranquilo: no siempre es hambre. ¿A quién le pasa?")]
COLOR = [(255, 196, 110), (130, 225, 255), (255, 200, 130), (255, 120, 96), (150, 245, 150), (255, 196, 110)]
ALTURA = {1: 1540, 2: 1540, 3: 1540, 4: 1540, 5: 1500}
CAMARA = [(0, 540, 960, 1), (DUR, 540, 960, 1)]
CLIP3D = "viaje_036"
FUERZA = .045
SALTOS = (5, 14, 18, 27, 36)
CORTES3D = ((5, (200, 90, 60), .28), (14, (220, 120, 90), .26), (27, (255, 246, 236), .20), (51, (255, 246, 238), .16))
NOTAS = [(5.3, 9.4, "ANATOMÍA", "INTESTINO DELGADO", "Pliegues y vellosidades\npara absorber"), (9.7, 13.7, "FISIOLOGÍA", "PERISTALTISMO", "El músculo aprieta\ny empuja hacia adelante"), (14.4, 21.2, "FISIOLOGÍA", "DE DÓNDE SALE", "Gas y líquido juntos\npor un paso angosto"), (21.5, 26.7, "FISIOLOGÍA", "PANZA LLENA", "La comida amortigua\nel ruido"),
         (27.4, 34, "BIOMECÁNICA", "MUSLOS Y PANZA", "Al doblar la cadera\nbaja el espacio"), (34.6, 41, "BIOMECÁNICA", "ERROR: DE MÁS", "La pelvis rueda y la\ncintura se dobla"), (41.6, 50.8, "BIOMECÁNICA", "BIEN: HASTA AHÍ", "Rodillas cerca,\ncola apoyada")]
FLECHAS = []
RUTA = [(5.1, 75, 122), (14, 75, 122), (27, 75, 122)]
PUNTO = lambda b: (120, 220, 255) if b < 27 else (255, 170, 90)


def medidas(a, b, q):
    """El gas que se mueve, la cola y el carro."""
    k = X.sua(b, 27.6, .5) * (1 - X.sua(b, 33.6, .5))
    X.flecha(a, X.px(q["tri"]), (120, 1330), "GAS EN CAMINO", k, (130, 225, 255))
    k = X.sua(b, 34.4, .6) * (1 - X.sua(b, 50.4, .4))
    mal = q["al"] > .012
    c = X.ROJO if mal else X.VERDE
    X.linea(a, [X.px(q["pa"]), X.px(q["pb"])], c, k, 8, False)
    X.flecha(a, X.px(q["col"]), (150, 1400), "SE DESPEGA" if mal else "APOYADA", k, c)


def MUSICA(k):
    """Divertida y liviana: contrabajo a saltitos, chasquidos y burbujas; se calla antes de cada golpe."""
    p = k.p
    ac = [(0, 4, 7), (2, 5, 9), (-3, 0, 4), (-5, -1, 2)]
    for g in range(60):
        t = g * p
        if g in (13, 26):
            continue
        c = ac[g // 4 % 4]
        aden, corte, bio, mal, fin = 5 <= g < 14, 14 <= g < 27, 27 <= g < 51, 35 <= g < 41, g >= 51
        lleno = 22 <= g < 26
        k.nota(t, c[0] - 5 + (7 if g % 2 else 0), .55 * p, .32 if corte or fin else .24, "bajo")
        if corte and not lleno or bio and not mal or fin:
            k.nota(t + .5 * p, c[(g + 1) % 3] + 12, .22, .12)
            k.pon(t + .5 * p, "tic", .45)
        if g % 2 and not lleno:
            k.pon(t, "caja", .5 if corte or fin else .3)
        if (g % 4 == 2) and not mal:
            k.pon(t + .5 * p, "gota", .5)
        if g % 2 == 0 and not aden:
            k.nota(t, c[g // 2 % 3] + 12, .3, .13 if not mal else .07)
        if g % 4 == 0:
            for x in c:
                k.nota(t, x + 7, 3.7 * p if g not in (12, 24) else .9 * p, .08, "colchon")
        if fin and g % 4 == 3:
            k.nota(t, c[2] + 5, 1.2 * p, .09, "silbido")


escena, cartel = X.armar(globals())
