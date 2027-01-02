"""Círculos de piernas en correas en el reformer: por qué te cruje la cadera, en 3D realista. Las imágenes salen de fabrica/viaje_039.py.

Ficha (fabrica/pixel/psicologia.md)
Qué sintió ya: el clac de la cadera al hacer círculos. Pregunta del segundo 1: ¿por qué cruje? Qué cree la gente: que el hueso se está gastando.
Imagen nueva: el tendón trepando un borde del hueso y saltando de golpe. Emoción: susto que se vuelve alivio. A quién se lo manda: a quien le cruje todo.
Qué se lleva: círculos más chicos con la pelvis quieta.
"""
import visor3d as X
from motor import *

LIENZO = (1080, 1920, 1)
CUADROS = 30
TITULO = "Por qué te CRUJE LA CADERA (no es el hueso) 😳🦴"
DESCRIPCION = ("En los círculos de piernas, el clac de la cadera muchas veces es un tendón (el del psoas) que pasa por encima de un borde del hueso y salta. Otras veces es una burbuja de gas que se forma dentro de la articulación cuando las superficies se separan.\n"
               "Si no duele, en general no es señal de daño. Para que suene menos: círculos más chicos y la pelvis quieta.\n"
               "Si el clac viene con dolor, se traba la cadera o apareció después de un golpe, consultá.\n"
               "Recreación 3D hecha con código, no es una filmación. Está simplificada: el salto va en cámara lenta y los colores y tamaños no son reales.")
HASHTAGS = "#PorDentro #Pilates #Reformer #Cadera #Shorts"
FUENTES = ["https://www.ncbi.nlm.nih.gov/books/NBK448200/", "https://pmc.ncbi.nlm.nih.gov/articles/PMC4398549/"]
IDEA = "Círculos en correas: por qué cruje la cadera y por qué hacerlos más chicos, en 3D realista"
BPM = 96
P = 60 / BPM
DUR = 64 * P
DROP = (17 * P, 27 * P)
DESTELLO = False
CORTES = (-2, -1, DUR + 1, DUR + 2)
PULSO, CAJA = "tic", "clic"
SUBIDA = (12 * P, 16 * P)
SACUDIDA = 0
AMBIENTE = (140, 900, [0, 2.7, 3.2, 10.2, 10.7, 16.4, 17.0, 32.8, 33.2, 40], [.03, .04, .16, .16, .18, .18, .04, .04, .03, .03])
_e = [(0, "círculo", "estirar"), (1.5, "círculo", "aire"), (3, "clac", "tope"), (4, "hacia la cadera", "barrido"), (5, "adentro", "splash"), (6.5, "trepa", "estirar"), (7.5, "se traba", "engranaje"), (8.5, "salta", "golpe"), (10, "trepa", "estirar"), (11.5, "salta", "golpe"), (13, "trepa", "estirar"), (14.5, "salta", "golpe"), (15.5, "cambio", "barrido"),
      (17, "en corte", "drop"), (18.5, "se separan", "estirar"), (20, "se separan", "aire"), (22, "burbuja", "pop"), (23.5, "burbujitas", "burbuja"), (25, "flota", "burbuja"),
      (27, "cuerpo de cristal", "laser"), (28.5, "círculo grande", "estirar"), (31, "clac", "tope"), (33, "otra vuelta", "estirar"), (35, "clac", "tope"), (36.5, "error", "tic"), (38.5, "se achica", "aire"), (40, "pelvis quieta", "campana"), (41.5, "círculo", "estirar"), (43.5, "vuelve", "aire"), (45.5, "círculo", "estirar"), (47.5, "sin ruido", "campana"), (49.5, "círculo", "estirar"), (51.5, "vuelve", "aire"),
      (53, "Pipo", "magia"), (55, "círculo", "estirar"), (57, "vuelve", "aire"), (59, "círculo", "estirar"), (61, "vuelve", "aire"), (63, "clac", "tope")]
EVENTOS = [(round(b * 2) / 2 * P, q, s) for b, q, s in _e]
CARTELES = [(.15 * P, 4.6 * P, ["¿TE CRUJE", "LA CADERA?"]), (9 * P, 14 * P, ["EL TENDÓN", "SALTA"]), (22.2 * P, 26.4 * P, ["O UNA", "BURBUJA"]), (30.4 * P, 37 * P, ["ERROR:", "CÍRCULO GRANDE"]), (40.2 * P, 50 * P, ["BIEN:", "MÁS CHICO"]), (54.4 * P, 62.6 * P, ["¿A QUIÉN", "LE CRUJE?"])]
VOZ = [(0.15, 2.9, "¿Por qué te cruje la cadera?"),
       (3.3, 10.3, "Muchas veces no es el hueso. Es un tendón que se traba en un borde, y salta."),
       (10.8, 16.5, "Otras veces es una burbuja que se forma dentro de la articulación."),
       (17.0, 23.2, "Con círculos muy grandes, la pelvis baila y el tendón salta en cada vuelta."),
       (24.2, 31.8, "Hacelos más chicos, con la pelvis quieta. El ruido suele bajar."),
       (33.0, 39.2, "Si no duele, en general no es daño. ¿A quién le cruje todo?")]
COLOR = [(255, 205, 150), (255, 200, 120), (140, 215, 255), (255, 120, 96), (150, 245, 150), (255, 205, 150)]
ALTURA = {1: 1540, 2: 1540, 3: 1540, 4: 1540, 5: 1500}
CAMARA = [(0, 540, 960, 1), (DUR, 540, 960, 1)]
CLIP3D = "viaje_039"
FUERZA = .045
SALTOS = (5, 8.5, 11.5, 14.5, 17, 22, 27)
CORTES3D = ((5, (190, 70, 110), .28), (17, (150, 190, 255), .26), (27, (255, 246, 236), .20), (53, (255, 246, 238), .16))
NOTAS = [(5.3, 9.8, "ANATOMÍA", "TENDÓN DEL PSOAS", "Pasa por delante\nde la cadera"), (10.1, 16.7, "BIOMECÁNICA", "RESORTE", "Trepa el borde del hueso\ny salta de golpe"), (17.4, 21.7, "ANATOMÍA", "CADERA EN CORTE", "Hueso, cartílago (blanco)\ny líquido (azul)"), (22., 26.7, "FISIOLOGÍA", "CAVITACIÓN", "Al separarse,\nse forma gas"),
         (27.4, 38.2, "BIOMECÁNICA", "ERROR: DE MÁS", "La pelvis se levanta\ny el tendón salta"), (39., 52.8, "BIOMECÁNICA", "BIEN: CONTROLADO", "Pelvis apoyada,\ncírculo parejo")]
FLECHAS = []
RUTA = [(5.1, 64, 140), (17, 64, 140), (27, 64, 140)]
PUNTO = lambda b: (255, 190, 110) if b < 17 else (130, 215, 255)


def medidas(a, b, q):
    """Recorrido del pie, tendón y pelvis."""
    k = X.sua(b, 28, .6) * (1 - X.sua(b, 52.2, .5))
    mal = q["g"] > .35
    c = X.ROJO if mal else X.VERDE
    X.linea(a, [X.px(p) for p in q["vue"]], c, k, 6, False)
    X.linea(a, [X.px(q["pa"]), X.px(q["pb"])], c, k, 8, False)
    X.flecha(a, X.px(q["ten"]), (110, 1420), "TENDÓN", X.sua(b, 28, .5) * (1 - X.sua(b, 37.6, .5)), (255, 200, 130))
    X.flecha(a, X.px(q["pel"]), (110, 1420), "PELVIS QUIETA", X.sua(b, 40, .5) * (1 - X.sua(b, 51.6, .5)), c)


def MUSICA(k):
    """Con picardía: bajo que camina y un silencio antes de cada clac, para que el clac sea parte del ritmo."""
    p = k.p
    ac = [(0, 3, 7), (-4, 0, 3), (-2, 2, 5), (-5, -1, 2)]
    for g in range(64):
        t = g * p
        if g in (16, 26):
            continue
        c = ac[g // 4 % 4]
        ten, cor, bio, mal, bien, fin = 5 <= g < 17, 17 <= g < 27, 27 <= g < 53, 27 <= g < 38, 39 <= g < 53, g >= 53
        k.nota(t, c[g % 3] - 5, .6 * p, .32 if bien or fin else .25, "bajo")
        if bien or fin:
            k.nota(t + .5 * p, c[(g + 2) % 3] + 12, .24, .12)
            k.pon(t + .5 * p, "tic", .45)
        if g % 4 == 1 or (bien or fin) and g % 2:
            k.pon(t, "caja", .5)
        if g % 2 == 0:
            k.nota(t, c[g // 2 % 3] + 12 + (12 if cor else 0), .30, .12 if not mal else .08)
        if g % 4 == 0:
            for x in c:
                k.nota(t, x + 7, (1.9 if g in (24,) else 3.7) * p, .08, "colchon")
        if (bien or fin) and g % 8 == 6:
            k.nota(t, c[2] + 5, 1.7 * p, .09, "silbido")


escena, cartel = X.armar(globals())
