"""Inodoro de sifón. Tema de referencia: también es el ejemplo que lee Gemini para escribir los demás."""
import math

import numpy as np

from motor import *

TITULO = "¿Qué pasa cuando tirás la cadena? 🚽"
DESCRIPCION = ("Así trabaja por dentro un inodoro de sifón: el agua sube, el conducto se llena y se lleva todo.\n"
               "Pipo casi inunda el baño. ¿Qué abrimos la próxima? (Los inodoros de arrastre funcionan distinto.)")
HASHTAGS = "#PorDentro #ComoFunciona #PixelArt #Ciencia #Shorts"
FUENTES = ["https://assist.kohler.com/en/toilets-and-seats/How-a-Toilet-Flushes", "https://home.howstuffworks.com/toilet4.htm"]
DUR = 32
DROP = (22, 28)          # el silencio va en el medio segundo anterior
CORTES = (4, 5.5, 27.7, 28.7)  # se abre y se cierra el corte interno
PULSO, CAJA = "gota", "chorro"
SUBIDA = (10, 21.5)      # las gotas suben de tono
AMBIENTE = (300, 2400, [0, 7.7, 8.2, 14, 21.45, 21.5, 22, 22.02, 25.6, 26.1, 29.4, 29.5, 32], [0, 0, .12, .16, .26, 0, 0, .5, .4, .1, .06, 0, 0])
# (segundo, acción visible, sonido): todo en múltiplos de 0,5 s
EVENTOS = [
    (0.0, "el papel cae en la taza", "papel"), (0.5, "se acumula", "papel"), (1.0, "se acumula más", "papel"),
    (1.5, "se corta la tira, cara de susto", "corte"), (2.0, "Pipo estira el brazo", "estirar"),
    (4.0, "empieza el corte transversal", "barrido"), (5.5, "corte completo", "clic"),
    (6.0, "baja la palanca", "palanca"), (6.5, "sube el brazo interior", "engranaje"),
    (7.0, "se tensa la cadena", "cadena"), (7.5, "se abre la válvula", "pop"),
    (8.0, "el agua baja del tanque", "chorro"), (8.5, "el flotador baja y abre la carga", "clic"),
    (9.0, "el agua llega al borde", "gota"), (9.5, "cae en la taza", "splash"),
    *[(10 + i / 2, "sube un escalón el agua", "gota") for i in range(23)],
    (22.0, "arranca el sifón (drop)", "drop"), (22.5, "el papel entra al conducto", "glug"),
    (23.0, "el papel sube el codo", "glug"), (23.5, "el papel cruza la cresta", "glug"),
    (24.0, "el papel cae al desagüe", "glug"), (24.5, "se cierra la válvula", "tope"),
    (25.0, "el tanque vuelve a cargar", "chorro"), (25.5, "la taza casi vacía", "glug"),
    (26.0, "entra aire y se corta el sifón", "glup"), (26.5, "burbuja", "burbuja"), (27.0, "burbuja", "burbuja"),
    (28.0, "Pipo respira aliviado", "suspiro"), (29.5, "el flotador cierra la carga", "clic"),
    (30.0, "le pica la nariz", "gota"), (30.5, "toma aire", "aire"), (31.0, "¡estornudo!", "achis"),
    (31.5, "el rollo se suelta otra vez", "papel"),
]
CARTELES = [(0.5, 2.0, ["DEMASIADO", "PAPEL"]), (6.0, 7.5, ["TIRA LA", "CADENA"]), (7.5, 9.5, ["SE ABRE", "LA VÁLVULA"]),
            (15.0, 18.0, ["EL AGUA", "SUBE"]), (22.0, 24.5, ["ARRANCA", "EL SIFÓN"]), (26.0, 28.0, ["ENTRA AIRE:", "SE CORTA"])]

CAMARA = [(0, 165, 262, .86), (2, 165, 262, .88), (4, 105, 225, 1.3), (5.8, 84, 200, 1.8), (7.9, 84, 200, 1.85), (8.6, 95, 235, 1.7),
       (9.8, 150, 262, 1.32), (14, 150, 266, 1.36), (21.5, 160, 276, 1.6), (21.98, 160, 276, 1.6), (22.2, 146, 276, 1.42),
       (26, 140, 280, 1.46), (27.2, 120, 262, 1.2), (28.7, 165, 262, .86), (32, 165, 262, .86)]

REPOSO, TOPE, VACIO = 301, 267, 337


def estado(t):
    e = {"palanca": sua(t, 6, .1) * (1 - sua(t, 8, .4)), "cadena": sua(t, 6.5, .12) * .5 + sua(t, 7, .1) * .5}
    e["valvula"] = sua(t, 7.5, .12) * (1 - sua(t, 24.4, .1))
    e["cadena"] *= 1 - sua(t, 24.4, .1)
    if t < 22:
        n = escalones(t, 10, 14, REPOSO, 294) if t < 14 else escalones(t, 14, 21.5, 294, TOPE)
    elif t < 26:
        n = escalones(t, 22, 26, TOPE, VACIO)
    else:
        n = mez(VACIO, REPOSO, sua(t, 26.6, 2.6))
    e["taza"] = n
    e["tanque"] = escalones(t, 8, 21.5, 155, 230) if t < 22 else mez(mez(230, 236, sua(t, 22, 2)), 155, sua(t, 25, 4.5))
    e["sifon"] = 22 <= t < 26.1
    e["entra"] = 7.7 < t < 21.5  # agua del tanque hacia la taza
    e["carga"] = 8.5 <= t < 29.5
    return e


R = 13
# Conducto: baja, sube hasta la cresta y cae al desagüe del piso.
CAÑO = CURVA([((176, 338), (158, 349), (143, 345)), ((143, 345), (124, 340), (118, 315)), ((118, 315), (113, 288), (96, 288)),
              ((96, 288), (77, 288), (76, 318)), ((76, 318), (76, 380), (76, 540))])
CRESTA = 22
TAZA = CURVA([((122, 255), (122, 296), (146, 322)), ((146, 322), (152, 340), (176, 351)), ((176, 351), (200, 346), (214, 318)),
              ((214, 318), (232, 290), (232, 255))])
CUERPO = [(100, 246), (244, 246), (246, 260), (240, 264)] + CURVA([((238, 266), (238, 300), (218, 330)), ((218, 330), (196, 356), (196, 402))]) + \
         [(200, 408), (54, 408), (56, 330), (52, 262), (52, 250)]
TANQUE = [(27, 128), (103, 128), (100, 252), (31, 252)]


def fondo(l, oscuro, t):
    X, Y = l.X, l.Y
    cuarto(l)
    # ventana con luna
    l.pinta(l.caja(24, 20, 88, 92), LATON, .75); l.pinta(l.caja(30, 26, 82, 86), C("151a4d 26307a 4a4fae"), (Y - 20) / 80)
    l.color(l.elipse(66, 42, 9) & ~l.elipse(62, 39, 8), (255, 244, 190))
    for x, y in ((40, 38), (47, 66), (74, 70), (36, 78)):
        if (int(t * 2) + x) % 3:
            l.color(l.caja(x, y, x + 1.6, y + 1.6), (255, 255, 255))
    l.color(l.caja(55, 26, 58, 86) | l.caja(30, 54, 82, 57), (217, 154, 46))
    # cuadro
    l.pinta(l.caja(232, 66, 290, 116), C("6d2f1e a9552c d98a45"), .7); l.color(l.caja(238, 72, 284, 110), (255, 233, 190))
    l.pinta(l.elipse(259, 91, 12, 7), ROSA, .8); l.pinta(l.poli([(249, 91), (241, 84), (241, 98)]), ROSA, .5)
    l.color(l.elipse(265, 89, 1.6), BORDE)
    if oscuro:  # el corte interno va sobre fondo oscuro
        oscurecer(l)


def rollo(l, t):
    """Rollo de papel en la pared y tira que cae a la taza."""
    suelta = t < 1.5 or t >= 31.5
    if suelta:
        largo = 1 if t < 1.5 else (t - 31.5) / .5
        y1 = mez(186, REPOSO, largo)
        ys = np.linspace(186, y1, 24)
        pts = [(214 - 24 * sua(y, 200, 90) + 2.5 * math.sin(y / 13 - 4 * math.pi * t), y) for y in ys]
        l.pinta(l.linea(pts, 6.5), PAPEL, .75)
        for k in range(12):  # puntitos de corte
            y = 186 + ((k * 14 + t * 112) % 168)
            if y < y1 - 3:
                l.color(l.caja(208 - 24 * sua(y, 200, 90), y, 220 - 24 * sua(y, 200, 90), y + 1.2) & (PX % 3 < 1), (150, 144, 178))
    elif t < 2:
        l.pinta(l.linea([(214, 186), (214, 196 - 6 * sua(t, 1.5, .2))], 6.5), PAPEL, .75)
    l.pinta(l.linea([(196, 172), (232, 172)], 2.2), METAL, .7)
    l.pinta(l.elipse(214, 178, 15), PAPEL, .85 - (l.Y - 165) / 60); l.pinta(l.elipse(214, 178, 5), C("6d4a35 a9764f"), .5)
    a = -t * 4 * math.pi if suelta else 0
    l.color(l.linea([(214 + 8 * math.cos(a), 178 + 8 * math.sin(a)), (214 + 13 * math.cos(a), 178 + 13 * math.sin(a))], .8), (176, 170, 200))


def bola_papel(l, x, y, esc, t):
    for i, (dx, dy, r) in enumerate(((-15, 1, 9), (15, 1, 9), (0, 3, 11), (-8, -6, 8), (9, -7, 8), (0, -12, 7))):
        o = math.sin(t * 2 * math.pi + i) * 1
        l.pinta(l.elipse(x + dx * esc, y + dy * esc + o, r * esc, r * esc * .85), PAPEL, .95 - (l.Y - y + 12) / 45)
    l.color(l.linea([(x - 10 * esc, y - 3), (x + 9 * esc, y - 5)], .6), (170, 164, 196))


def persona(l, t, e):
    if 9 <= t < 27:  # asomado detrás de la taza
        baja = 75 * (1 - sua(t, 9, .45) + sua(t, 26.3, .5)) + 18 * sua(t, 21.4, .1) * (1 - sua(t, 22, .15))
        if t < 14:
            a, m = "susto" if t >= 10 else "normal", (-.3, .9)
        elif t < 22:
            a, m = "panico", (-.2, 1)
        elif t < 25:
            a, m = "susto", (-.8, .8)
        else:
            a, m = "feliz", (0, 0)
        salto = -7 * abs(math.sin(t * 2 * math.pi)) if a == "feliz" else 0
        return pipo(l, 188, 219 - (10 * sua(t, 14, 7)) + baja + salto, a, t, m)
    x, y = 277, 366
    if t < 1.5:
        return pipo(l, x, y, "susto", t, (-1, -.4 if t < 1 else .4))
    if t < 9:
        est = sua(t, 2, .35) * (1 - sua(t, 8, .4))
        mano = (mez(x - 34, 123, est), mez(y + 6, 151 + 9 * e["palanca"], est)) if est else None
        return pipo(l, x, y - 3 * math.exp(-6 * abs(t - 6)), "normal" if t > 2 else "susto", t, (-1, -.7), mano)
    if t < 30:
        return pipo(l, x, y - 8 * abs(math.sin((t - 28) * math.pi)) * (28.5 < t < 29.5), "alivio", t)
    if t < 30.5:
        return pipo(l, x, y, "normal", t, (0, .8))
    if t < 31:
        return pipo(l, x, y - 3, "aire", t, (0, -1))
    if t < 31.5:
        k = (t - 31) / .5
        pipo(l, x - 9 * math.exp(-6 * k), y + 4 * math.exp(-6 * k), "achis", t)
        for i in range(14):
            an = math.pi + (i - 7) * .1 + .75
            r = 34 + (50 + 9 * (i * 7 % 11)) * sua(k, 0, .8)
            l.color(l.elipse(x - 5 + r * math.cos(an), y + 10 + r * math.sin(an), 2.2 * (1.1 - k)), (225, 248, 255))
        return
    pipo(l, x, y, "susto", t, (-1, -.4))


def palanca(l, e):
    a = e["palanca"]
    l.pinta(l.linea([(100, 150), (123, 151 + 9 * a)], 3), LATON, .7); l.pinta(l.elipse(99, 150, 5), LATON, .55)


def tapa(l, claro):
    l.pinta(l.poli([(109, 246), (116, 166), (121, 163), (125, 168), (118, 246)]), claro, .5)


def fuera(t, e, cam):
    """Vista normal del baño."""
    l = Lienzo(cam)
    fondo(l, False, t)
    rollo(l, t)
    atras = 9 <= t < 27
    if atras:
        persona(l, t, e)
    l.color(l.elipse(135, 408, 95, 9) & (l.Y > 400), (70, 32, 92))
    tapa(l, LOZA)
    if t < 6 or t > 27:  # papel que asoma
        k = .5 + .5 * sum(sua(t, i / 2, .2) for i in range(3)) / 3 if t < 6 else 0
        if k and not (t < .02):
            bola_papel(l, 184, 246 - 9 * k, k * 1.15, t)
    v = np.clip(.95 - (l.X - 60) / 330 - (l.Y - 240) / 330, 0, 1)
    l.pinta(l.poli(CUERPO), LOZA, v)
    l.pinta(l.poli([(98, 243), (246, 243), (249, 249), (246, 255), (98, 255)]), LOZA, .95)
    l.pinta(l.poli(TANQUE), LOZA, np.clip(1 - (l.X - 30) / 130, 0, 1))
    l.pinta(l.poli([(22, 118), (108, 118), (108, 129), (22, 129)]), LOZA, .9)
    l.color(l.caja(36, 136, 40, 180), (255, 255, 255))
    palanca(l, e)
    if not atras:
        persona(l, t, e)
    return l


def dentro(t, e, cam):
    """Corte transversal."""
    l = Lienzo(cam)
    fondo(l, True, t)
    atras = 9 <= t < 27
    if atras:
        persona(l, t, e)
    tapa(l, LOZA_C)
    v = np.clip(.8 - (l.Y - 250) / 260, 0, 1)
    cuerpo = l.poli(CUERPO)
    l.pinta(cuerpo, LOZA_C, v)
    rayado(l, cuerpo)
    l.pinta(l.poli(TANQUE), LOZA_C, .8); l.pinta(l.poli([(22, 118), (108, 118), (108, 129), (22, 129)]), LOZA_C, .95)
    l.pinta(l.linea([(76, 404), (76, 540)], R + 5) & (l.Y > 408), LOZA_C, .3)
    taza = l.poli(TAZA + [(232, 240), (122, 240)])
    tubo = l.linea(CAÑO, R)
    antes = l.linea(CAÑO[:CRESTA + 1], R)
    tanque = l.caja(36, 134, 96, 247)
    paso = l.poli([(56, 246), (78, 246), (78, 256), (113, 256), (122, 262), (122, 270), (104, 268), (56, 268)])
    borde = l.caja(232, 256, 236, 268)
    for m in (taza, tubo, tanque, paso, borde):
        g = m.copy(); g[1:] |= m[:-1]; g[:-1] |= m[1:]; g[:, 1:] |= m[:, :-1]; g[:, :-1] |= m[:, 1:]
        l.color(g, BORDE)
    for m in (taza, tubo, tanque, paso):
        l.color(m, HUECO)
    # ---- tanque
    agua(l, tanque, e["tanque"], t, 1.2 if not (21.5 <= t < 22) else 0)
    l.pinta(l.linea([(44, 246), (44, 160)], 2.6), METAL, .6)  # válvula de carga
    fy = e["tanque"] - 1
    l.pinta(l.caja(37, fy - 7, 52, fy + 7), GOMA, .75); l.color(l.caja(38, fy - 5, 51, fy - 3), (255, 190, 160))
    l.pinta(l.linea([(44, 150), (44, 156)], 5), LATON, .7)
    if e["carga"]:
        corriente(l, l.caja(53, 160, 56, max(162, e["tanque"])), t, 0, 1, 160)
        l.pinta(l.linea([(46, 158), (54, 160)], 1.6), METAL, .5)
    l.pinta(l.linea([(86, 246), (86, 146)], 3), C("2a6b58 48b083 a2f0bf"), .6)  # tubo de rebose
    val = e["valvula"]
    an = -1.1 * val
    punta = (60 + 20 * math.cos(an), 244 + 20 * math.sin(an))
    if val > .1:
        corriente(l, l.caja(58, 240, 76, 250), t, 0, 1)
    l.pinta(l.linea([(60, 244), punta], 3.2), GOMA, .8); l.pinta(l.elipse(60, 244, 3), LATON, .6)
    # brazo interior y cadena
    sube = 13 * e["cadena"] * (1 - sua(t, 8, .4))
    ex, ey = 66, 152 - sube
    l.pinta(l.linea([(98, 150), (ex, ey)], 2.2), LATON, .75)
    cx, cy = mez(60, punta[0], .75), mez(244, punta[1], .75) - 3
    flojo = 7 * (1 - sua(t, 6.5, .6)) if t < 12 else 0
    if t > 8:
        flojo = 6 * sua(t, 8, .4)
    for i in range(23):
        k = i / 22
        x, y = mez(ex, cx, k) + flojo * math.sin(k * math.pi) * math.sin(k * 9), mez(ey + 3, cy, k)
        l.pinta(l.elipse(x, y, 1.7 if i % 2 else 1.1, 1.8), METAL, .9 if i % 2 else .5, False)
    # ---- agua que baja a la taza
    if e["entra"]:
        av = sua(t, 8, 1.0) * 70 + 56
        corriente(l, paso & (l.X < av), t, 1, .15)
        if t >= 9:
            fin = mez(262, e["taza"], sua(t, 9, .5))
            f = 1 + .25 * math.exp(-((t * 2) % 1) * 4)
            for x0, x1, xd in ((123, 131, 14), (223, 231, -14)):
                desv = xd * np.clip((l.Y - 262) / 45, 0, 1) ** 1.4
                corriente(l, (l.X > x0 + desv - (f - 1) * 4) & (l.X < x1 + desv + (f - 1) * 4) & (l.Y > 262) & (l.Y < fin) & taza, t, 0, 1, 170)
    # ---- taza y conducto
    n, quieto = e["taza"], 21.5 <= t < 22
    onda = 0 if quieto else 1.3 + (1.5 if e["entra"] else 0)
    desp = tubo & ~antes
    if e["sifon"]:
        corriente(l, tubo & ~(taza & (l.Y < n)), t, -.75, .65, 260)
        agua(l, taza, n, t, 3)
        if t < 25.6:  # remolino
            for i in range(7):
                k = (t * 1.6 + i / 7) % 1
                a = k * 9 + i
                y = mez(n + 5, 340, k)
                l.color(l.elipse(177 + (32 * (1 - k) + 4) * math.cos(a), y, 2.6, 1.4) & taza, (214, 250, 255))
    else:
        agua(l, taza | antes, n, t, onda)
        if n < REPOSO - .5 and t < 22:  # hilo que rebasa la cresta
            g = (REPOSO - n) / (REPOSO - TOPE)
            q = [(x, y + (R - 2 - 8 * g) * max(0, (320 - y) / 32)) for x, y in CAÑO[CRESTA + 3:]]
            hilo = l.linea([(x + 7 * (1 - g), y) for x, y in q], 1.5 + 6.5 * g) & tubo
            corriente(l, hilo, t if not quieto else 21.5, 0, 1, 190)
        if 26.1 <= t < 27:
            corriente(l, l.linea([(76, 330 + 130 * (t - 26.1)), (76, 470)], 7) & tubo, t, 0, 1, 260)
    if 25.9 <= t < 27.6:  # aire
        for i in range(8):
            k = (t - 25.9 - i * .11) * 1.25
            if 0 < k < 1:
                x, y = punto(CAÑO, .06 + .62 * k)
                l.pinta(l.elipse(x + 4 * math.sin(i * 2.4), y + 3 * math.cos(i * 5), 3.6 - i % 3), C("bff4ff ffffff"), .8)
    # papel
    if t < 22.4:
        bola_papel(l, 177, n - 3, 1.15, t if not quieto else 21.5)
    elif t < 24.6:
        k = sum(sua(t, a, .42) * w for a, w in ((22.4, .16), (23, .2), (23.5, .2), (24, .5)))
        x, y = punto([(177, 290), (177, 325), *CAÑO], k)
        bola_papel(l, x, y, mez(1.05, .62, sua(k, .05, .15)), t)
    if 9.5 <= t < 21.5:  # salpicaduras en cada golpe
        k = (t * 2) % 1
        for i in range(8):
            d = (i - 3.5) * (1 + .5 * (int(t * 2) * (i + 3) % 5))
            l.color(l.elipse((144, 210)[i % 2] + d * k * 3.2, n - 34 * k * (1 - k) * (1 + i % 3 * .4), 1.7), (190, 246, 255))
    # aro y asiento en corte
    for x in (113, 233):
        l.pinta(l.poli([(x, 242), (x + 13, 242), (x + 14, 249), (x + 11, 254), (x, 254)]), LOZA, .8)
    palanca(l, e)
    if not atras:
        persona(l, t, e)
    return l


def escena(t, cam, interior):
    e = estado(t)
    return dentro(t, e, cam) if interior else fuera(t, e, cam)
