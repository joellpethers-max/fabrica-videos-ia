"""Estirar isquios con la correa en el pie: por qué llegás más lejos en segundos, en 3D realista. Las imágenes salen de fabrica/viaje_028.py.

Ficha (fabrica/pixel/psicologia.md)
Qué sintió ya: que al sostener un estiramiento, de golpe llega más lejos. Pregunta del segundo 1: ¿el músculo creció en segundos? Qué cree la gente: que estirar alarga el músculo en el momento y que rebotar ayuda.
Imagen nueva: el sensor enrollado en espiral adentro del músculo, avisando con luz. Emoción: asombro.
A quién se lo manda: al que no se toca los pies. Qué se lleva: entrar lento, sostener y no rebotar.
"""
import visor3d as X
from motor import *

LIENZO = (1080, 1920, 1)
CUADROS = 30
TITULO = "Tu músculo tiene un freno secreto (y así se suelta) 🧠"
DESCRIPCION = ("Adentro de cada músculo hay sensores en espiral que avisan cuánto y qué tan rápido se estira. Si el tirón es brusco, disparan más y la médula responde haciendo que el músculo se resista. Si entrás lento y sostenés, avisan menos.\n"
               "La ganancia de los primeros segundos no es un músculo más largo: sobre todo, tu sistema nervioso tolera más el estiramiento, y el tejido se pone un poco menos rígido. Cada persona gana distinto; los ángulos del video son un ejemplo. Estirá hasta sentir tensión, nunca dolor ni hormigueo.\n"
               "Recreación 3D hecha con código, no es una filmación. Está simplificada: colores y tamaños no son reales.")
HASHTAGS = "#PorDentro #Pilates #Reformer #Flexibilidad #Shorts"
FUENTES = ["https://pmc.ncbi.nlm.nih.gov/articles/PMC3273886", "https://pmc.ncbi.nlm.nih.gov/articles/PMC4540085", "https://pmc.ncbi.nlm.nih.gov/articles/PMC11239752", "https://pmc.ncbi.nlm.nih.gov/articles/PMC11258068/"]
IDEA = "Estirar isquios con la correa en el pie: el sensor del músculo, en 3D realista"
BPM = 84
P = 60 / BPM
DUR = 56 * P
DROP = (13 * P, 28 * P)
DESTELLO = False
CORTES = (-2, -1, DUR + 1, DUR + 2)
PULSO, CAJA = "tic", "gota"
SUBIDA = (6 * P, 12 * P)
SACUDIDA = 0
AMBIENTE = (190, 1200, [0, 2.8, 3.6, 8.4, 9.4, 14, 14.6, 20, 21, 40], [.03, .04, .20, .22, .26, .26, .16, .14, .03, .03])
_e = [(0, "sube la pierna", "estirar"), (1.5, "se traba", "tope"), (2.5, "tironea", "resorte"), (4, "hacia el músculo", "barrido"), (5, "adentro", "splash"), (6.5, "tirón", "estirar"), (7, "dispara", "zap"), (7.5, "dispara", "zap"), (8.5, "afloja", "soplido"), (10, "tirón", "estirar"), (10.5, "dispara", "zap"), (11, "dispara", "zap"),
      (13, "a la médula", "drop"), (14, "llega", "zap"), (15, "llega", "zap"), (15.5, "orden", "laser"), (16, "llega", "zap"), (16.5, "orden", "laser"), (17, "llega", "zap"), (17.5, "orden", "laser"), (18, "llega", "zap"), (18.5, "orden", "laser"),
      (20, "sostiene", "suspiro"), (22, "se estira lento", "estirar"), (24, "se calma", "tic"), (25, "se endereza", "soplido"), (26.5, "calma", "suspiro"),
      (28, "pierna de cristal", "laser"), (30.5, "rebote", "golpe"), (31.5, "rebote", "golpe"), (32.5, "rebote", "golpe"), (34, "para", "soplido"), (36, "bien", "magia"), (38.5, "avanza", "estirar"), (40, "sostiene", "campana"), (42, "avanza", "estirar"), (43, "sostiene", "campana"), (45, "avanza", "estirar"), (46, "llega", "campana"),
      (47.5, "sube", "estirar"), (50.5, "sonríe", "tope"), (53, "baja", "soplido"), (55, "vuelve", "aire")]
EVENTOS = [(round(b * 2) / 2 * P, q, s) for b, q, s in _e]
CARTELES = [(.2 * P, 4.3 * P, ["TU MÚSCULO", "TE FRENA"]), (6.6 * P, 11.6 * P, ["ESTE SENSOR", "TE DELATA"]), (15.4 * P, 19.4 * P, ["LA MÉDULA:", "¡FRENÁ!"]), (30.2 * P, 33.8 * P, ["REBOTAR", "LO ACTIVA"]), (38 * P, 45.4 * P, ["LENTO Y", "SOSTENIDO"]), (47.4 * P, 54.6 * P, ["¿LLEGASTE", "MÁS LEJOS?"])]
VOZ = [(0.15, 3.4, "¿Por qué tu músculo te frena al estirar?"),
       (3.7, 9.1, "Adentro hay un sensor en espiral. Si el tirón es brusco, se abre y dispara."),
       (9.4, 14.1, "El aviso va a la médula, y vuelve una orden: ¡resistir!"),
       (14.4, 19.8, "Pero si sostenés, el sensor se calma, y tu cuerpo tolera más el estiramiento."),
       (20.1, 24.4, "Por eso rebotar no ayuda: cada rebote lo despierta otra vez."),
       (24.8, 29.0, "Hacelo lento, con la rodilla larga y la cadera apoyada."),
       (29.3, 33.5, "El músculo no creció: tu sistema nervioso te dejó llegar más lejos."),
       (34.1, 39.4, "Hacé la prueba. ¿Llegaste más lejos? Contame en los comentarios.")]
COLOR = [(255, 190, 90), (255, 200, 90), (255, 120, 96), (255, 110, 96), (150, 245, 150), (120, 235, 205)]
ALTURA = {1: 1500, 2: 1500, 3: 1580, 4: 1580, 5: 1440}
CAMARA = [(0, 540, 960, 1), (DUR, 540, 960, 1)]
CLIP3D = "viaje_028"
FUERZA = .045
SALTOS = (5, 7, 10.7, 13, 15.5, 16.5, 17.5, 18.5, 28, 30.5, 31.5, 32.5)
CORTES3D = ((5, (150, 40, 25), .30), (13, (60, 90, 220), .28), (20, (150, 40, 30), .28), (28, (255, 248, 238), .22), (47, (255, 250, 240), .16))
NOTAS = [(5.3, 8.6, "ANATOMÍA", "HUSO MUSCULAR", "Un sensor escondido\nentre las fibras"), (8.7, 12.7, "FISIOLOGÍA", "TIRÓN RÁPIDO", "La espiral se abre\ny el nervio dispara"), (13.3, 19.7, "FISIOLOGÍA", "REFLEJO", "Va a la médula y vuelve:\nel músculo se resiste"), (20.3, 24, "FISIOLOGÍA", "SI SOSTENÉS", "El sensor avisa menos\ny vos tolerás más"), (24.1, 27.7, "BIOMECÁNICA", "EL TEJIDO", "Las hebras se acomodan\ny tiran un poco menos"),
         (28.3, 29.9, "ANATOMÍA", "ISQUIOS", "Del hueso de sentarse\na la rodilla"), (30.1, 34, "BIOMECÁNICA", "ERROR: REBOTAR", "Cada rebote despierta\nal sensor"), (34.6, 40.4, "BIOMECÁNICA", "BIEN: LENTO", "Rodilla larga, cadera\napoyada, sin dolor"), (40.5, 46.7, "FISIOLOGÍA", "NO SE ALARGÓ", "Tu sistema nervioso\nte dejó llegar más lejos")]
FLECHAS = []
RUTA = [(5.1, 59, 190), (12.9, 59, 190), (13.3, 75, 130), (19.7, 75, 130), (20.2, 59, 190), (28, 59, 190)]
PUNTO = lambda b: (255, 190, 80) if b < 13 else (255, 90, 60) if b < 20 else (90, 225, 190)


def medidas(a, b, q):
    mal = q["g"] > .35
    c = X.ROJO if mal else X.VERDE
    k = X.sua(b, 28.4, .5) * (1 - X.sua(b, 46.6, .3))
    X.angulo(a, X.px(q["cad"]), X.px(q["rod"]), X.px(q["hor"]), f"{q['ang']:.0f}°", c, k, 150, (250, 250))
    if b < 30.2 or 34.4 < b < 46.6:
        k2 = k if b < 31 else X.sua(b, 34.4, .4) * k
        X.flecha(a, X.px(q["isq"]), (730, 900), "ISQUIOS", k2, (255, 150, 130) if b < 34 else (150, 240, 215))


def MUSICA(k):
    p = k.p
    ac = [(0, 4, 7), (-3, 0, 4), (5, 9, 12), (-5, -1, 2)]
    for g in range(56):
        t = g * p
        if g == 12:
            continue
        c = ac[g // 4 % 4]
        drop, calma, bio, fin = 13 <= g < 20, 20 <= g < 28, 28 <= g < 47, g >= 47
        k.pon(t, "latido", 1.2 if drop or bio or fin else .4 if calma else .7)
        k.nota(t, c[0] - 3, .9 * p, .40 if drop or bio or fin else .24, "bajo")
        if drop:
            for j in range(4):
                k.nota(t + j * p / 4, c[(g + j) % 3] + 9 + 12 * (j % 2), .22, .13)
        elif calma:
            k.nota(t, c[g % 3] + 9, 1.2, .14)
        else:
            k.nota(t, c[g % 3] + 9, .6, .13); k.nota(t + p / 2, c[(g + 2) % 3] + 21, .5, .09)
        if g % 2 and (drop or bio or fin):
            k.pon(t, "caja", .45)
        if g > 4 and not calma:
            k.pon(t + p / 2, "tic", .45)
        if g % 4 == 0:
            for x in c:
                k.nota(t, x + 9, 3.9 * p if g != 8 else 3.8 * p, .12 if calma else .10, "colchon")
        if fin and g % 4 == 3:
            k.nota(t, c[2] - 3, 1.5 * p, .10, "silbido")


escena, cartel = X.armar(globals())
