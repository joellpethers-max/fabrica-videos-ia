"""Footwork a una pierna: por qué cruje la rodilla, en 3D realista. Las imágenes salen de fabrica/viaje_023.py."""
import visor3d as X
from motor import *

LIENZO = (1080, 1920, 1)
CUADROS = 60
TITULO = "¿Por qué cruje tu rodilla? Mirá adentro 🦵"
DESCRIPCION = ("Footwork a una pierna en el reformer. A veces el crujido es gas: una burbuja que se forma de golpe en el líquido de la articulación (se filmó con resonancia en nudillos). También puede ser un tendón que se desliza u otras causas. "
               "Un ruido sin dolor es frecuente. Si cruje y además duele, se hincha o se traba, consultá a un profesional.\n"
               "Adentro: el agua del cartílago sostiene la mayor parte de la carga al principio, y el hueso se adapta a la fuerza que recibe.\n"
               "Recreación 3D hecha con código, no es una filmación. Está simplificada: colores y tamaños no son reales.")
HASHTAGS = "#PorDentro #Pilates #Reformer #Rodilla #Shorts"
FUENTES = ["https://pmc.ncbi.nlm.nih.gov/articles/PMC4398549", "https://pubmed.ncbi.nlm.nih.gov/39375004/", "https://pmc.ncbi.nlm.nih.gov/articles/PMC2842190", "https://pmc.ncbi.nlm.nih.gov/articles/PMC2833094", "https://pmc.ncbi.nlm.nih.gov/articles/PMC2805256",
           "https://pmc.ncbi.nlm.nih.gov/articles/PMC4556293"]
IDEA = "Footwork a una pierna: por qué cruje la rodilla, en 3D realista"
BPM = 100
P = .6
DUR = 64 * P
DROP = (12 * P, 24 * P)
DESTELLO = False
CORTES = (-2, -1, DUR + 1, DUR + 2)
PULSO, CAJA = "tic", "golpe"
SUBIDA = (5 * P, 11 * P)
SACUDIDA = 0
AMBIENTE = (70, 500, [0, 2.8, 3.2, 6.5, 6.7, 7.2, 19, 19.4, 38.4], [.02, .02, .22, .26, .0, .30, .28, .02, .02])
_e = [(0, "empuja la barra", "estirar"), (1, "se estira", "resorte"), (1.5, "¡crac!", "corte"), (2, "se asusta", "pop"), (3, "se acerca a la rodilla", "barrido"), (4, "casi adentro", "aire"), (5, "entra a la rodilla", "splash"), (6, "aprieta", "glug"), (7, "líquido", "burbuja"), (8, "aprieta", "glug"), (9, "se separan", "estirar"), (10, "se separan", "suspiro"),
      (12, "¡burbuja!", "drop"), (12.5, "chispas", "pop"), (13, "tiembla", "glup"), (14, "burbujitas", "burbuja"), (15, "burbujitas", "burbuja"), (16, "entra al cartílago", "splash"), (16.5, "pisa", "golpe"), (17.5, "vuelve el agua", "aire"), (18.5, "pisa", "golpe"), (19.5, "vuelve el agua", "aire"), (20.5, "pisa", "golpe"), (21.5, "vuelve el agua", "aire"), (22.5, "pisa", "golpe"), (23.5, "vuelve", "aire"),
      (24, "entra al hueso", "corte")]
_e += [(b, "la carga baja por las vigas", "tope" if b % 2 else "metal") for b in range(25, 32)]
_e += [(32, "pierna de cristal", "laser"), (33, "empuja", "estirar"), (34, "frena", "resorte"), (35, "vuelve", "aire"), (36, "empuja", "estirar"), (37, "se acorta el cuádriceps", "glug"), (38, "frena", "resorte"), (39, "vuelve", "aire"), (40, "empuja", "estirar"), (41, "larga", "tope"), (42, "la rodilla se mete", "resorte"), (43, "error", "zap"), (44, "error", "zap"), (45, "aprieta", "glug"), (46, "duele", "zap"),
       (47, "se alinea", "magia"), (48, "empuja", "estirar"), (49, "derecha", "tope"), (50, "vuelve", "aire"), (51, "derecha", "tic"), (52, "empuja", "estirar"), (53, "sonríe", "campana")]
_e += [(b, "empuja" if b % 4 < 2 else "vuelve", ("estirar", "resorte", "aire", "tope")[b % 4]) for b in range(54, 64)]
EVENTOS = [(b * P, q, s) for b, q, s in _e]
CARTELES = [(.3 * P, 4.3 * P, ["¿POR QUÉ", "CRUJE?"]), (12.3 * P, 15.8 * P, ["A VECES", "ES GAS"]), (17 * P, 22 * P, ["EL AGUA", "TE SOSTIENE"]), (25.2 * P, 30.4 * P, ["TU HUESO", "SE ADAPTA"]), (42.6 * P, 46.6 * P, ["NO LA METAS", "ADENTRO"]), (47.6 * P, 52.4 * P, ["RODILLA", "CON EL PIE"])]
COLOR = [(255, 176, 90), (120, 214, 255), (120, 214, 255), (255, 220, 140), (255, 110, 96), (150, 245, 150)]
ALTURA = {4: 1440, 5: 1440}
CAMARA = [(0, 540, 960, 1), (DUR, 540, 960, 1)]
CLIP3D = "viaje_023"
FUERZA = .055
SALTOS = (1.5, 5, 12, 12.5, 16.5, 18.5, 20.5, 22.5, 24, 25, 26, 27, 28, 29, 30, 31, 42)
CORTES3D = ((5, (120, 44, 26), .30), (12, (255, 246, 220), .22), (16, (190, 215, 245), .30), (24, (150, 40, 24), .28), (32, (255, 250, 240), .22), (42, (255, 250, 240), .14), (53, (255, 250, 240), .16))
NOTAS = [(5.3, 8.4, "ANATOMÍA", "DENTRO DE LA RODILLA", "Fémur arriba, tibia abajo\ny ligamentos al medio"), (8.5, 11.9, "ANATOMÍA", "LÍQUIDO SINOVIAL", "Lubrica la articulación\ny tiene gas disuelto"), (12.2, 15.8, "FISIOLOGÍA", "BURBUJA", "Si las caras se separan de\ngolpe, puede formarse gas"),
         (16.3, 23.8, "FISIOLOGÍA", "CARTÍLAGO", "Al apoyar, su agua sostiene\nla mayor parte de la carga"), (24.3, 27.9, "ANATOMÍA", "HUESO ESPONJOSO", "Vigas finas, médula\ny células vivas"), (28, 31.8, "FISIOLOGÍA", "OSTEOCITOS", "Sienten la fuerza y avisan\ndónde reforzar el hueso"),
         (32.3, 41.9, "BIOMECÁNICA", "RODILLA", lambda q: "Empujás: el cuádriceps\nse acorta" if (q or {}).get("fase", 0) < .5 else "Volvés: el cuádriceps\nfrena los resortes"), (42.2, 47, "BIOMECÁNICA", "ERROR", "La rodilla se va adentro\ny carga más un lado"), (47.2, 52.9, "BIOMECÁNICA", "BIEN", "Cadera, rodilla y pie\nen una misma línea")]
FLECHAS = [(5.8, 8.3, (520, 1010), (60, 1480), "LIGAMENTO CRUZADO"), (9, 11.8, (700, 700), (560, 540), "CARTÍLAGO"), (12.6, 15.6, (560, 1000), (600, 1190), "BURBUJA")]
RUTA = [(5.2, 91, 222), (12, 91, 222), (24, 91, 226), (32, 91, 230)]
PUNTO = lambda b: (255, 140, 60) if b < 16 else (70, 170, 255) if b < 24 else (255, 200, 110)


def medidas(a, b, q):
    if b < 24:
        X.flecha(a, X.px(q["cel"]), (740, 620), "CÉLULA", X.sua(b, 16.4, .3) * (1 - X.sua(b, 17.8, .3)))
        return
    A, R, T, F = (X.px(q[n]) for n in ("cad", "rod", "tob", "pie"))
    if b < 42:
        q["fase"] = 0. if (b % 4) < 1.9 else 1.
        k = X.sua(b, 32.3, .4)
        X.flecha(a, X.px(q["cua"]), (60, 560), "CUÁDRICEPS", k, (255, 150, 130))
        X.flecha(a, X.px(q["rot"]), (700, 500), "RÓTULA", k, X.CREMA)
        X.flecha(a, X.px(q["ten"]), (640, 1240), "TENDÓN", k, X.CREMA)
        X.angulo(a, R, A, T, "%d°" % round(q["ang"]), X.VERDE, k, 120, (210, 210))
    else:
        mal = q["falla"] > .5
        c = X.ROJO if mal else X.VERDE
        k = X.sua(b, 42.3, .4)
        X.linea(a, [A, R, F], c, k, 8)
        X.pega(a, X.chico("RODILLA", c, 48), int(R[0] + 60), int(R[1] - 90), k)
        if mal:
            v = (A[0] - F[0], A[1] - F[1]); h = ((R[0] - F[0]) * v[0] + (R[1] - F[1]) * v[1]) / (v[0] ** 2 + v[1] ** 2)
            u = (F[0] + v[0] * h, F[1] + v[1] * h)                 # dónde tendría que estar la rodilla
            X.linea(a, [(F[0] + (A[0] - F[0]) * i / 23, F[1] + (A[1] - F[1]) * i / 23) for i in range(24)], (255, 255, 255), k * .75, 4, False, True)
            X.tira(a, u, (R[0] - (28 if R[0] > u[0] else -28), R[1]), X.ROJO, k * X.sua(b, 42.8, .4), 10)


def MUSICA(k):
    p = k.p
    ac = [(0, 4, 9), (-5, -1, 4), (-3, 0, 4), (-7, -3, 0)]
    for g in range(64):
        t = g * p
        if g == 11:
            continue
        c = ac[g // 4 % 4]
        drop, final = 12 <= g < 32, g >= 47
        k.pon(t, "golpe" if g % 4 == 0 and g > 11 else "latido", .55 if g % 4 == 0 and g > 11 else 1.1 if drop or final else .6)
        k.pon(t + .75 * p, "latido", .5 if drop or final else .2)
        k.nota(t, c[0] - 3, .7 * p, .40 if drop or final else .26, "bajo")
        k.nota(t + p / 2, c[0] + (4 if g % 2 else -3), .4 * p, .24 if g > 4 else .12, "bajo")
        for j in (0, .5, .75) if g % 2 else (.25, .5):
            k.nota(t + j * p, c[int(g + 4 * j) % 3] + 9 + (12 if g % 4 == 3 else 0), .3, .16 if drop or final else .10)
        if g % 2 and g > 11:
            k.pon(t, "caja", .5 if drop or final else .3)
        if g > 4:
            k.pon(t + p / 2, "tic", .5)
        if g % 4 == 0 and g > 4:
            for x in c:
                k.nota(t, x + 9, 4 * p if g != 8 else 2.9 * p, .08, "colchon")
        if (drop or final) and g % 8 == 4:
            k.nota(t, c[2] - 3, 2 * p, .10, "silbido")


escena, cartel = X.armar(globals())
