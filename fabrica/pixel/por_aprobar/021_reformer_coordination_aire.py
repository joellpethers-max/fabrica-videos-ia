"""Coordination en reformer: el viaje del aire en 3D realista. Las imágenes salen de fabrica/viaje_021.py (clip en fabrica/clips3d/viaje_021.mp4)."""
import visor3d as X
from motor import *

LIENZO = (1080, 1920, 1)
CUADROS = 30
TITULO = "Seguí el aire hasta el fondo de tus pulmones 🫁"
DESCRIPCION = ("Coordination en el reformer: soltás el aire mientras estirás brazos y piernas, y lo tomás al volver. "
               "El aire pasa entre las cuerdas vocales, baja por la tráquea, se divide unas 23 veces y llega a los alvéolos, donde el oxígeno pasa a la sangre. "
               "Al soltarlo con fuerza, el abdomen aprieta y empuja el diafragma hacia arriba.\n"
               "Recreación 3D hecha con código, no es una filmación. Está simplificada: el aire no se ve y se muestran pocas de las divisiones. Si te falta el aire o te duele la espalda, consultá a un profesional.")
HASHTAGS = "#PorDentro #Pilates #Reformer #Respiracion #Shorts"
FUENTES = ["https://openstax.org/books/anatomy-and-physiology-2e/pages/22-3-the-process-of-breathing", "https://www.openanesthesia.org/keywords/respiratory-anatomy/", "https://wtcs.pressbooks.pub/medterm/chapter/4-4-anatomy-of-the-respiratory-system/",
           "https://bionumbers.hms.harvard.edu/bionumber.aspx?id=101731", "https://www.pilatesanytime.com/exercise-view/6269/video/Pilates-Coordination-by-Meredith-Rogers"]
IDEA = "Coordination: el viaje del aire en 3D realista"
BPM = 90
P = 60 / BPM
DUR = 60 * P
DROP = (30 * P, 42 * P)
DESTELLO = False
CORTES = (-2, -1, DUR + 1, DUR + 2)
PULSO, CAJA = "latido", "soplido"
SUBIDA = (18 * P, 29 * P)
SACUDIDA = 0
AMBIENTE = (300, 1500, [0, 2, 2.6, 10, 11.5, 19, 19.3, 20, 40], [.02, .10, .26, .30, .12, .10, .0, .03, .02])
_e = [(0, "toma aire", "suspiro"), (1, "mira", "gota"), (2, "el aire entra", "barrido"), (3, "hacia la boca", "aire"), (4, "adentro", "soplido"), (5, "se abren las cuerdas vocales", "estirar"), (6, "pasa entre las cuerdas", "soplido"), (7, "tráquea", "aire"), (8, "anillos", "tope"),
      (9, "acelera", "barrido"), (10, "se divide", "glug"), (11, "dobla", "soplido"), (12, "se divide", "glug"), (13, "dobla", "soplido"), (14, "se divide", "glug"), (15, "más angosto", "aire"), (16, "se divide", "glug"), (17, "llega al alvéolo", "magia"),
      (18, "se infla", "aire"), (19, "burbuja", "burbuja"), (20, "se infla", "burbuja"), (21, "burbuja", "burbuja"), (22, "toca la pared", "tic"), (23, "cruza a la sangre", "corte"), (24, "oxígeno", "tic"), (25, "oxígeno", "tic"), (26, "la sangre se pone roja", "gota"), (27, "oxígeno", "tic"), (28, "sopla", "soplido"),
      (30, "el diafragma sube", "drop"), (31, "sopla", "soplido"), (32, "abre las piernas", "estirar"), (33, "cierra", "tope"), (34, "toma aire", "aire"), (35, "el diafragma baja", "glup"), (36, "suelta el aire", "soplido"), (37, "el abdomen aprieta", "estirar"), (38, "abre", "estirar"), (39, "cierra", "tope"), (40, "toma aire", "aire"), (41, "baja", "glup"),
      (42, "la espalda se despega", "resorte"), (43, "error", "zap"), (44, "las piernas caen", "zap"), (45, "aguanta el aire", "tope"), (46, "exhala", "soplido"), (47, "espalda apoyada", "magia"), (48, "estira", "soplido"), (49, "sostiene", "estirar"), (50, "sonríe", "campana"), (51, "vuelve", "aire")]
_e += [(b, "suelta" if b % 6 < 3 else "toma", "soplido" if b % 6 < 3 else "aire") for b in range(52, 60)]
EVENTOS = [(b * P, q, s) for b, q, s in _e]
CARTELES = [(.3 * P, 3.7 * P, ["SEGUÍ", "ESTE AIRE"]), (9.5 * P, 13.2 * P, ["¿HASTA DÓNDE", "LLEGA?"]), (17.6 * P, 21.4 * P, ["300 MILLONES", "DE BOLSITAS"]), (30.2 * P, 33.4 * P, ["SOLTÁ", "EL AIRE"]), (42.3 * P, 45.7 * P, ["¡NO AGUANTES", "EL AIRE!"]), (46.4 * P, 49.8 * P, ["EXHALÁ", "Y ESTIRÁ"])]
COLOR = [(120, 214, 255), (255, 220, 120), (120, 214, 255), (120, 214, 255), (255, 110, 96), (150, 245, 150)]
ALTURA = {3: 1430, 4: 1450, 5: 1450}
CAMARA = [(0, 540, 960, 1), (DUR, 540, 960, 1)]
CLIP3D = "viaje_021"
SALTOS = (4, 6, 10, 12, 14, 16, 17, 23, 30, 42, 46)
CORTES3D = ((4, (60, 10, 10), .25), (9.2, (90, 30, 26), .28), (17, (255, 214, 200), .25), (23, (120, 40, 36), .25), (28, (255, 240, 225), .18), (30, (255, 255, 255), .16), (42, (255, 90, 70), .10), (50, (255, 250, 240), .14))
NOTAS = [(4.3, 6.9, "ANATOMÍA", "LARINGE", "Las cuerdas vocales se\nabren para que pase"), (7, 9.3, "ANATOMÍA", "TRÁQUEA", "Anillos de cartílago\nla mantienen abierta"), (9.6, 16.9, "ANATOMÍA", "BRONQUIOS", "Se dividen unas 23 veces,\ncomo ramas de un árbol"),
         (17.3, 22.9, "ANATOMÍA", "ALVÉOLOS", "Paredes finísimas\ncubiertas de vasitos"), (23.2, 27.9, "FISIOLOGÍA", "DE AIRE A SANGRE", "El oxígeno cruza la pared\ny la sangre se pone roja"),
         (30.2, 33.6, "FISIOLOGÍA", "EXHALA", "El abdomen aprieta:\nel diafragma sube"), (33.7, 36, "FISIOLOGÍA", "INHALA", "El diafragma baja:\nel pulmón se llena"), (36.1, 39.6, "FISIOLOGÍA", "EXHALA", "El abdomen aprieta:\nel diafragma sube"), (39.7, 41.9, "FISIOLOGÍA", "INHALA", "El diafragma baja:\nel pulmón se llena"),
         (42.2, 46, "BIOMECÁNICA", "ERROR", "Sin abdomen, la zona\nlumbar se despega"), (46.2, 49.9, "BIOMECÁNICA", "BIEN", "El abdomen sostiene:\nla espalda no se mueve")]
FLECHAS = [(5.2, 6.4, (330, 1010), (70, 1420), "CUERDAS VOCALES"), (7.5, 9.0, (300, 760), (70, 560), "CARTÍLAGO"), (19, 21.2, (760, 1050), (690, 620), "ALVÉOLO"), (24.2, 27.7, (560, 930), (250, 1430), "GLÓBULO ROJO")]
RUTA = [(4.1, 75, 40), (6, 75, 58), (9, 75, 78), (12, 70, 88), (17, 60, 104), (23, 57, 110), (28, 57, 112)]
PUNTO = lambda b: (70, 170, 255)


def medidas(a, b, q):
    if b < 42:
        k = X.sua(b, 30.4, .5)
        X.flecha(a, X.px(q["pulmon"]), (40, 640), "PULMÓN", k, (255, 190, 180))
        X.flecha(a, X.px(q["diaf"]), (40, 1010), "DIAFRAGMA", k, (255, 150, 130))
        X.flecha(a, X.px(q["trans"]), (40, 1230), "TRANSVERSO", k, (255, 150, 130))
        d = 1 if (b % 6) > 3.5 else -1                       # hacia dónde se mueve el diafragma
        x, y = X.px(q["alto"])
        z = (b % 6) / 3.2 if d < 0 else ((b % 6) - 3.6) / 2.3
        f = k * (1 - X.sua(z, .85, .15)) * X.sua(z, 0, .12)
        X.tira(a, (930, 960 - 90 * d), (930, 960 + 90 * d), (120, 214, 255), f, 14)
    else:
        mal = q["falla"] > .5
        c = X.ROJO if mal else X.VERDE
        k = X.sua(b, 42.4, .4)
        pts = [X.px(p) for p in q["lum"]]
        X.linea(a, pts, c, k, 9)
        X.linea(a, [X.px(p) for p in q["piso"]], (255, 255, 255), k * .8, 4, False)
        X.pega(a, X.chico("ZONA LUMBAR", c, 50), int(min(max(pts[4][0] - 170, 40), 660)), int(pts[4][1] + 90), k)


def MUSICA(k):
    p = k.p
    ac = [(0, 4, 7), (-3, 0, 4), (-7, -3, 0), (-5, -1, 2)]
    for g in range(60):
        t = g * p
        if g == 29:
            continue
        c = ac[g // 6 % 4]
        drop = 30 <= g < 42
        if g % 3 == 0:                                        # el colchón respira: entra y sale como el pecho
            for x in c:
                k.nota(t, x + 9, 3 * p if g != 27 else 1.9 * p, .17 if drop else .13, "colchon")
        k.pon(t, "latido", 1.15 if drop else .55 if g > 3 else .35)
        if g % 2 == 0 and g > 3:
            k.nota(t, c[0] - 3, 1.8 * p if g != 28 else .8 * p, .36 if drop else .24, "tuba")
        n = 3 if drop or 9 <= g < 17 else 2 if g > 16 else 1
        for j in range(n):
            k.nota(t + j * p / n, c[(g + j * 2) % 3] + 9 + (12 if (g + j) % 4 == 3 else 0), .5, .15 if drop else .11)
        if drop and g % 2:
            k.pon(t, "caja", .4)
        if drop and g % 6 == 0:
            k.nota(t, c[2] - 3, 3 * p, .10, "silbido")
        if g > 49 and g % 6 == 2:
            k.nota(t, c[1] - 3, 2 * p, .07, "silbido")


escena, cartel = X.armar(globals())
