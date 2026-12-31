"""El cien en el reformer: por qué duele el cuello al hacer abdominales, en 3D realista. Las imágenes salen de fabrica/viaje_035.py.

Ficha (fabrica/pixel/psicologia.md)
Qué sintió ya: el cuello quemando antes que la panza. Pregunta del segundo 1: ¿por qué me duele el cuello si trabajo el abdomen? Qué cree la gente: que le falta fuerza en el cuello.
Imagen nueva: los dos cordones del cuello tironeando de la cabeza y los músculos profundos en verde. Emoción: reconocimiento y alivio.
A quién se lo manda: al que siempre se queja del cuello en clase. Qué se lleva: subir el pecho, mentón apenas adentro y, si molesta, apoyar la cabeza.
"""
import visor3d as X
from motor import *

LIENZO = (1080, 1920, 1)
CUADROS = 30
TITULO = "Por esto te duele el CUELLO en los abdominales 😖"
DESCRIPCION = ("Acostado, los músculos de adelante del cuello sostienen el peso de la cabeza: unos cinco kilos. Si el pecho no sube con el abdomen, los dos cordones de adelante hacen casi todo el trabajo y se cansan.\n"
               "Subí primero el pecho, mentón apenas adentro y mirada hacia el ombligo. Si igual molesta, apoyá la cabeza: el ejercicio sirve igual. Si el dolor baja por el brazo, hormiguea o no se va, consultá.\n"
               "Recreación 3D hecha con código, no es una filmación. Está simplificada: colores y tamaños no son reales.")
HASHTAGS = "#PorDentro #Pilates #Reformer #DolorDeCuello #Shorts"
FUENTES = ["https://www.jstage.jst.go.jp/article/jpts/28/1/28_jpts-2015-753/_article/-char/en", "https://pmc.ncbi.nlm.nih.gov/articles/PMC6263552", "https://pubmed.ncbi.nlm.nih.gov/25768685/"]
IDEA = "El cien: por qué duele el cuello en los abdominales, en 3D realista"
BPM = 102
P = 60 / BPM
DUR = 68 * P
DROP = (24 * P, 34 * P)
DESTELLO = False
CORTES = (-2, -1, DUR + 1, DUR + 2)
PULSO, CAJA = "tic", "gota"
SUBIDA = (15 * P, 22 * P)
SACUDIDA = 0
AMBIENTE = (140, 900, [0, 2.8, 3.5, 12.6, 13.4, 14.1, 15, 40], [.03, .04, .16, .20, .03, .10, .03, .03])
_e = [(0, "bombea", "tic"), (1, "bombea", "tic"), (2, "bombea", "tic"), (3, "hacia el cuello", "barrido"), (4.5, "tironea", "estirar"), (6, "adentro", "splash"), (8, "la cabeza pesa", "golpe"), (10, "tira", "estirar"), (12, "tira", "estirar"), (14, "se cansa", "fuego"), (16, "se cansa", "fuego"), (17.5, "los profundos", "magia"), (19, "verde", "campana"), (21, "agotado", "suspiro"),
      (24, "el abdomen", "drop"), (25, "aprieta", "pop"), (26, "aprieta", "pop"), (27, "sube el pecho", "estirar"), (28.5, "sube el pecho", "estirar"), (30, "arriba", "campana"), (32, "aprieta", "pop"), (34, "de costado", "laser"), (35.5, "el error", "tope"), (37, "tira del cuello", "golpe"), (39, "tira del cuello", "golpe"), (41, "tira del cuello", "golpe"), (43, "sube el pecho", "barrido"), (44.5, "bien", "campana"), (46, "bombea", "tic"), (47, "mentón", "clic"), (49, "bombea", "tic"),
      (50.5, "descansa", "suspiro"), (52, "bombea", "tic"), (54, "bombea", "tic"), (56, "Pipo", "magia"), (58, "bombea", "tic"), (60, "baja", "soplido"), (62, "bombea", "tic"), (64, "tironea", "estirar"), (66, "vuelve", "aire")]
EVENTOS = [(round(b * 2) / 2 * P, q, s) for b, q, s in _e]
CARTELES = [(.2 * P, 5.4 * P, ["¿TE DUELE", "EL CUELLO?"]), (7.4 * P, 12.8 * P, ["CARGA TODA", "TU CABEZA"]), (24.3 * P, 30.5 * P, ["SUBE", "EL ABDOMEN"]), (36.2 * P, 41.6 * P, ["SOLO CABEZA:", "ERROR"]), (44.2 * P, 50.5 * P, ["MENTÓN", "ADENTRO"]), (57 * P, 66 * P, ["MANDÁSELO", "A QUIEN SUFRE"])]
VOZ = [(0.15, 3.4, "¿Te duele el cuello cuando hacés abdominales?"),
       (3.7, 8.7, "Tu cabeza pesa unos cinco kilos. Acostado, la sostienen estos dos cordones de adelante."),
       (9.0, 13.9, "Si hacen todo solos, se agotan. Los que dan firmeza son estos, los profundos, en verde."),
       (14.3, 19.8, "Y el que tiene que subirte es el abdomen: acerca las costillas a la cadera y levanta el pecho."),
       (20.2, 24.7, "El error es levantar solamente la cabeza: todo el peso queda en el cuello."),
       (25.1, 29.6, "Subí primero el pecho, con el mentón apenas adentro, como sosteniendo una mandarina."),
       (29.9, 32.8, "Si igual te molesta, apoyá la cabeza."),
       (33.3, 39.4, "Guardá este video, y mandáselo a quien siempre se queja del cuello.")]
COLOR = [(255, 130, 110), (255, 150, 120), (150, 245, 150), (255, 110, 90), (150, 245, 150), (225, 185, 255)]
ALTURA = {1: 1600, 2: 1540, 3: 1540, 4: 1540, 5: 1500}
CAMARA = [(0, 540, 960, 1), (DUR, 540, 960, 1)]
CLIP3D = "viaje_035"
FUERZA = .040
SALTOS = (6, 8, 14, 17.5, 24, 30, 34, 37, 44)
CORTES3D = ((6, (190, 60, 50), .28), (24, (255, 246, 236), .22), (34, (255, 246, 236), .16), (56, (255, 248, 240), .16))
NOTAS = [(6.4, 12.6, "ANATOMÍA", "DOS CORDONES", "De atrás de la oreja al\npecho y la clavícula"), (12.9, 17., "FISIOLOGÍA", "SE CANSAN", "Trabajan sin descanso\ny empiezan a doler"), (17.4, 23.6, "ANATOMÍA", "LOS PROFUNDOS", "Pegados a las vértebras:\nsostienen el cuello"),
         (24.4, 33.6, "ANATOMÍA", "RECTO ABDOMINAL", "Del pubis a las costillas:\nsube el pecho"), (34.6, 42.6, "BIOMECÁNICA", "ERROR: SOLO CABEZA", "El pecho queda abajo y\nel cuello carga todo"), (43.4, 50., "BIOMECÁNICA", "BIEN: SUBE EL PECHO", "Mentón apenas adentro,\nmirada al ombligo"), (50.4, 55.6, "FISIOLOGÍA", "¿MOLESTA?", "Apoyá la cabeza: el\nabdomen trabaja igual")]
FLECHAS = []
RUTA = [(6.1, 75, 54), (23.8, 75, 54), (24.2, 75, 116), (34, 75, 116)]
PUNTO = lambda b: (255, 100, 80) if b < 17.4 else (120, 240, 150)


def medidas(a, b, q):
    if b < 34:
        k = X.sua(b, 24.4, .5) * (1 - X.sua(b, 33.6, .3))
        X.flecha(a, X.px(q["rec"]), (640, 860), "ABDOMEN", k, X.VERDE)
        return
    k = X.sua(b, 34.4, .5) * (1 - X.sua(b, 55.5, .4))
    mal = q["g"] > .35
    X.flecha(a, X.px(q["cue"]), (90, 1240), "CUELLO", k * (1 if mal else .8), X.ROJO if mal else X.VERDE)
    x, y = X.px(q["pec"])
    if not mal and b > 43:
        X.tira(a, (x + 60, y + 10), (x + 30, y - 150), X.VERDE, k * X.sua(b, 43.2, .8), 10)
    if mal:
        x, y = X.px(q["cab"])
        X.tira(a, (x + 250, y - 90), (x + 250, y + 90), X.ROJO, k * X.sua(q["g"], .35, .4), 10)
        X.pega(a, X.chico("5 KG", X.ROJO, 54), int(x + 285), int(y - 60), k * X.sua(q["g"], .35, .4))


def MUSICA(k):
    p = k.p
    ac = [(0, 3, 7), (-2, 2, 5), (-4, 0, 3), (-5, -1, 2)]
    for g in range(68):
        t = g * p
        if g == 23:
            continue
        c = ac[g // 4 % 4]
        drop, tenso, bio, fin = 24 <= g < 34, 12 <= g < 23, 34 <= g < 56, g >= 56
        fuerte = drop or bio or fin
        k.pon(t, "latido", 1.15 if fuerte else .6)
        k.nota(t, c[0] - 3, .5 * p, .36 if fuerte else .24, "bajo")
        k.nota(t + 3 * p / 4, c[0] - 3, .22 * p, .22 if fuerte else .12, "bajo")
        if tenso:
            for j in range(2):
                k.nota(t + j * p / 2, c[(g + j) % 3] + 9, .16, .10 + .004 * (g - 12))
        else:
            for j in (0, 3, 6) if fuerte else (0, 4):
                k.nota(t + j * p / 8, c[(g + j) % 3] + 9 + 12 * (j == 6), .3, .12)
        if g > 5:
            k.pon(t + p / 2, "tic", .45)
        if g % 2 and fuerte:
            k.pon(t, "caja", .48)
        if g % 4 == 0:
            for x in c:
                k.nota(t, x + 9, (2.9 if g == 20 else 3.9) * p, .10, "colchon")
        if fin and g % 4 == 3:
            k.nota(t, c[2] - 3, 1.5 * p, .10, "silbido")


escena, cartel = X.armar(globals())
