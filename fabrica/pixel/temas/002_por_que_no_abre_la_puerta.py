import math
import numpy as np

from motor import *

TITULO = "¿Por qué no abre la puerta? 🔑"
DESCRIPCION = ("El mecanismo de pernos y la línea de corte en acción.\n"
               "Se simplificó el número de pernos para mayor claridad visual.")
HASHTAGS = "#Cerradura #Ingenieria #Pipo #PorDentro #Shorts"
DUR = 32
DROP = (22, 28)
CORTES = (4.0, 5.5, 27.5, 28.5)
PULSO = "tic"
CAJA = "metal"
SUBIDA = (14.0, 21.5)
AMBIENTE = None

EVENTOS = [
    (0.0, "Pipo frente a la puerta con una pizza", "papel"),
    (1.0, "Inserta la pizza en la cerradura", "golpe"),
    (2.0, "Zoom rápido al ojo de la cerradura", "barrido"),
    (4.0, "Corte transversal: se ve el mecanismo", "corte"),
    (6.0, "Pizza avanza: sube perno 1", "clic"),
    (6.5, "Pizza avanza: sube perno 2", "clic"),
    (7.0, "Pizza avanza: sube perno 3", "clic"),
    (7.5, "Pizza avanza: sube perno 4", "clic"),
    (8.0, "Pizza avanza: sube perno 5", "clic"),
    (9.0, "Pernos quedan todos desalineados", "resorte"),
    (10.0, "Pipo intenta girar: el rotor choca", "metal"),
    (11.0, "Intenta de nuevo: más fuerza", "metal"),
    (12.0, "El rotor vibra pero no se mueve", "metal"),
    (14.0, "Pipo transpira, cara de esfuerzo", "aire"),
    (14.5, "Vibración intensa en los contrapernos", "tic"),
    (15.5, "Vibración intensa en los contrapernos", "tic"),
    (16.5, "Vibración intensa en los contrapernos", "tic"),
    (17.5, "La pizza se empieza a aplastar", "pop"),
    (18.5, "Resortes al límite de compresión", "resorte"),
    (19.5, "Pipo se pone rojo del esfuerzo", "aire"),
    (20.5, "Humo sale de la cerradura", "suspiro"),
    (21.0, "Pipo se rinde y suelta", "golpe"),
    (22.0, "Saca la pizza, mete llave real", "zap"),
    (23.0, "Pernos se alinean perfecto", "tope"),
    (24.0, "El rotor gira suavemente", "engranaje"),
    (26.0, "El pestillo se retrae", "metal"),
    (28.0, "Pipo entra victorioso", "caja"),
    (30.0, "Pipo sale por detrás al inicio", "pop"),
    (31.0, "Pipo mira la pizza de nuevo", "clic"),
]

CARTELES = [
    (4.5, 6.5, ["LLAVE", "ERRÓNEA"]),
    (9.0, 11.0, ["PERNOS", "TRABADOS"]),
    (14.0, 16.0, ["LÍNEA DE", "CORTE"]),
    (22.5, 24.5, ["LLAVE", "POSTA"]),
    (25.0, 27.0, ["ALINEACIÓN", "TOTAL"]),
    (28.5, 30.5, ["¡ABRE!", ""]),
]

CAMARA = [
    (0.0, 135, 270, 0.95),
    (1.8, 135, 270, 0.95),
    (3.5, 140, 290, 1.35),
    (4.5, 135, 255, 1.05),
    (10.0, 135, 255, 1.05),
    (13.5, 132, 255, 1.15),
    (17.5, 132, 255, 1.15),
    (19.0, 135, 255, 1.05),
    (21.5, 135, 255, 1.05),
    (22.0, 135, 255, 1.08),
    (24.0, 135, 255, 1.08),
    (26.0, 135, 255, 1.05),
    (27.5, 135, 255, 1.05),
    (28.5, 135, 270, 0.95),
    (32.0, 135, 270, 0.95),
]

XP = [84, 108, 132, 156, 180]
LP = [34, 18, 40, 22, 30]
LD = 22
YSHEAR = 260
YREST = 318
LIFT_PIZZA = [38, 20, 48, 14, 34]
LIFT_KEY = [24, 40, 18, 36, 28]

MADERA = C("2c160f 4a271a 743e2a a35f40")
ORO = C("7a5214 b88225 f5b83d ffe57a")


def pizza_item(l, x, y, ang=0.0, esc=1.0):
    ca, sa = math.cos(ang), math.sin(ang)
    pts = [(-20, -10), (14, 0), (-20, 10)]
    t_pts = [(x + (px * ca - py * sa) * esc, y + (px * sa + py * ca) * esc) for px, py in pts]
    l.pinta(l.poli(t_pts), LATON, 0.75)
    pts_q = [(-16, -7), (10, 0), (-16, 7)]
    t_q = [(x + (px * ca - py * sa) * esc, y + (px * sa + py * ca) * esc) for px, py in pts_q]
    l.pinta(l.poli(t_q), C("d49c28 ffd96b ffeea6"), 0.85, False)
    l.pinta(l.linea([(x + (-19 * ca - py * sa) * esc, y + (-19 * sa + py * ca) * esc) for py in (-9, 9)], 2.5 * esc), LATON, 0.5)
    for dx, dy in ((-10, -2), (-2, 0), (-8, 3)):
        px, py = x + (dx * ca - dy * sa) * esc, y + (dx * sa + dy * ca) * esc
        l.pinta(l.elipse(px, py, 2.5 * esc, 2.0 * esc), GOMA, 0.7, False)


def llave_item(l, x, y, rot=0.0):
    l.pinta(l.caja(x, y - 4, x + 120, y + 5), METAL, 0.8)
    l.pinta(l.elipse(x - 14, y, 16, 14), ORO, 0.85)
    l.color(l.elipse(x - 14, y, 6, 6), HUECO)
    for i, xp in enumerate(XP):
        h = LIFT_KEY[i] * 0.35
        l.pinta(l.caja(x + 24 + i * 24, y - 4 - h, x + 36 + i * 24, y - 4), METAL, 0.9, False)


def resortes(l, xp, y_top, y_bot):
    pts = [(xp + (3.5 if k % 2 else -3.5), y) for k, y in enumerate(np.linspace(y_top, y_bot, 9))]
    l.color(l.linea(pts, 1.1), (200, 208, 225))


def fuera(t, cam):
    l = Lienzo(cam)
    cuarto(l, pared=C("18233c 25375c 395180 5271a8"), piso=C("1f1624 33243b 4d3659 6d4e7d"), y_piso=390)

    l.pinta(l.caja(20, 130, 60, 240), MADERA, 0.5)
    l.pinta(l.caja(24, 136, 56, 234), C("141d30 202e4c"), 0.6)
    l.color(l.elipse(40, 160, 5), (255, 235, 140))

    dx_door = 142
    p_open = sua(t, 28.0, 1.0) * (1 - sua(t, 31.2, 0.6))
    w_door = mez(84, 14, p_open)

    l.pinta(l.caja(dx_door - 4, 136, dx_door + 88, 394), MADERA, 0.3)
    if p_open > 0.05:
        l.pinta(l.caja(dx_door, 140, dx_door + 84, 390), C("ffd98a ffeeb8"), 0.95, False)

    door_poly = [(dx_door, 140), (dx_door + w_door, 140 + 12 * p_open),
                 (dx_door + w_door, 390 - 10 * p_open), (dx_door, 390)]
    l.pinta(l.poli(door_poly), MADERA, 0.7)

    for py in (160, 220, 290, 340):
        if w_door > 24:
            l.pinta(l.caja(dx_door + 8, py, dx_door + w_door - 8, py + 42), MADERA, 0.5)

    kx = dx_door + w_door - 12
    l.pinta(l.caja(kx - 4, 268, kx + 8, 308), ORO, 0.8)
    l.pinta(l.elipse(kx + 2, 282, 5, 5), ORO, 0.9)
    l.color(l.elipse(kx + 2, 296, 2.5, 4), BORDE)

    if t < 1.0 or t >= 31.0:
        pipo(l, 86, 335, "normal", t, (1.0, -0.2))
        pizza_item(l, 116, 332, 0.2, 0.9)
    elif t < 2.5:
        ins = sua(t, 1.0, 0.6)
        pipo(l, 86 + 18 * ins, 335, "susto", t, (1.0, -0.1), (mez(116, 144, ins), mez(332, 296, ins)))
        pizza_item(l, mez(116, 144, ins), mez(332, 296, ins), 0.0, 0.85)
    elif t < 28.0:
        pipo(l, 104, 335, "panico", t, (1.0, -0.2))
    elif t < 29.8:
        ent = sua(t, 28.0, 1.5)
        pipo(l, mez(104, 175, ent), mez(335, 320, ent), "feliz", t, (1.0, 0.0))
    elif t < 31.0:
        sal = sua(t, 29.8, 1.0)
        pipo(l, mez(35, 86, sal), 335, "aire", t, (0.0, 0.5))
        pizza_item(l, mez(50, 116, sal), 332, 0.2, 0.9)
    else:
        pipo(l, 86, 335, "normal", t, (1.0, -0.2))
        pizza_item(l, 116, 332, 0.2, 0.9)

    return l


def dentro(t, cam):
    l = Lienzo(cam)
    cuarto(l, pared=C("18233c 25375c 395180 5271a8"), piso=C("1f1624 33243b 4d3659 6d4e7d"), y_piso=390)
    oscurecer(l)

    t_calc = 21.5 if 21.5 <= t < 22.0 else t

    esfuerzo = 0.0
    if 10.0 <= t_calc < 21.0:
        esfuerzo = sua(t_calc, 10.0, 2.0) * (1.0 - sua(t_calc, 20.6, 0.4))
    vib = math.sin(t_calc * 60) * 1.8 * esfuerzo

    ang_rot = sua(t_calc, 24.0, 2.0)
    dx_rotor = vib if ang_rot < 0.05 else 0.0

    carcasa = l.caja(60, 142, 204, YSHEAR)
    l.pinta(carcasa, METAL, 0.65)
    rayado(l, carcasa, (80, 95, 130))

    pestillo_x = mez(200, 228, sua(t_calc, 26.0, 1.2))
    l.pinta(l.caja(pestillo_x, 266, pestillo_x + 36, 316), LATON, 0.8)

    rotor = l.caja(60 + dx_rotor, YSHEAR, 204 + dx_rotor, 338)
    l.pinta(rotor, LATON, 0.75 - 0.2 * ang_rot)

    # Línea de corte resaltada claramente
    if t_calc >= 4.0:
        is_highlight = 13.5 <= t_calc <= 16.5
        c_line = (60, 255, 230) if is_highlight else (255, 220, 100)
        for dx_s in range(54, 210, 6):
            if (dx_s // 6) % 2 == 0:
                l.color(l.caja(dx_s, YSHEAR - 1, dx_s + 4, YSHEAR + 1), c_line)

    ranura = l.caja(52 + dx_rotor, 292, 196 + dx_rotor, 322)
    l.color(ranura, HUECO)

    p_in = sua(t_calc, 5.5, 3.0) * (1.0 - sua(t_calc, 21.0, 0.7))
    k_in = sua(t_calc, 22.0, 0.8)

    pos_pernos = []
    for i, xp in enumerate(XP):
        l.color(l.caja(xp - 7, 146, xp + 7, YSHEAR), HUECO)
        if ang_rot < 0.5:
            l.color(l.caja(xp - 7 + dx_rotor, YSHEAR, xp + 7 + dx_rotor, 322), HUECO)

        sub_p = sua(p_in, (i + 1) * 0.16, 0.18) * LIFT_PIZZA[i]
        sub_k = sua(k_in, (i + 1) * 0.16, 0.18) * LIFT_KEY[i]
        elev = max(sub_p, sub_k)
        if esfuerzo > 0.1:
            elev += math.sin(t_calc * 35 + i) * 1.4 * esfuerzo

        yk_bot = YREST - elev
        yk_top = yk_bot - LP[i]

        if ang_rot > 0.05:
            desp_ang = ang_rot * 16
            yk_top += desp_ang
            yk_bot += desp_ang

        yd_bot = min(YSHEAR, yk_top) if ang_rot > 0.1 else yk_top
        yd_top = yd_bot - LD

        resortes(l, xp, 148, yd_top)
        l.pinta(l.caja(xp - 6, yd_top, xp + 6, yd_bot), METAL, 0.85)

        if ang_rot <= 0.8:
            l.pinta(l.caja(xp - 6 + dx_rotor, yk_top, xp + 6 + dx_rotor, yk_bot - 3), ORO, 0.85)
            l.pinta(l.poli([(xp - 6 + dx_rotor, yk_bot - 3), (xp + 6 + dx_rotor, yk_bot - 3), (xp + dx_rotor, yk_bot)]), ORO, 0.7)

        pos_pernos.append((yk_top, yk_bot))

    if p_in > 0.02:
        px = mez(10, 185, p_in) + dx_rotor
        py = 310
        pizza_item(l, px, py, 0.0, 1.25)
        if esfuerzo > 0.5:
            for d in (-6, 4, 12):
                l.pinta(l.elipse(px - 14 + d, py + 7, 2, 3), C("d93b2b ff7a62"), 0.7, False)

    if k_in > 0.02:
        kx = mez(0, 78, k_in) + dx_rotor
        llave_item(l, kx, 308, ang_rot)

    if 22.8 <= t_calc < 24.2:
        flash = math.sin((t_calc - 22.8) * math.pi / 1.4)
        l.color(l.linea([(56, YSHEAR), (206, YSHEAR)], 2.5 * flash), (170, 255, 200))

    if esfuerzo > 0.3:
        for xp, (ykt, _) in zip(XP, pos_pernos):
            if abs(ykt - YSHEAR) > 2:
                sx = xp + dx_rotor + (5 if vib > 0 else -5)
                l.color(l.elipse(sx, YSHEAR, 2.2, 2.2), (255, 230, 90))
        if t_calc >= 20.0:
            for k_s in range(4):
                smk_x = 130 + 15 * math.cos(t_calc * 5 + k_s)
                smk_y = YSHEAR - 15 - 20 * ((t_calc * 3 + k_s * 0.5) % 1)
                l.pinta(l.elipse(smk_x, smk_y, 4, 3), C("b9b4cc e6e2ee ffffff"), 0.5, False)

    if t < 21.5:
        animo_p = "panico" if esfuerzo > 0.5 else ("susto" if t >= 6.0 else "normal")
        mira_p = (1.0, -0.4) if esfuerzo > 0.2 else (0.8, -0.1)
        mano_p = (56 + dx_rotor, 308) if t >= 5.5 else None
        pipo(l, 42, 366, animo_p, t_calc, mira_p, mano_p)
    elif t < 22.0:
        pipo(l, 42, 366, "susto", 21.5, (1.0, -0.2), (56, 308))
    elif t < 27.5:
        animo_p = "feliz" if t >= 23.0 else "normal"
        mano_p = (62 + dx_rotor, 308)
        pipo(l, 42, 366, animo_p, t_calc, (0.8, -0.2), mano_p)

    return l


def escena(t, cam, interior):
    return dentro(t, cam) if interior else fuera(t, cam)


IDEA = 'La cerradura de tambor y la llave equivocada'
FUENTES = ['https://en.wikipedia.org/wiki/Pin_tumbler_lock', 'https://en.wikipedia.org/wiki/Pin_tumbler_lock', 'https://en.wikipedia.org/wiki/Lock']
