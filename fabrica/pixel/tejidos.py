"""Láminas de tejido en alta resolución para los videos de pilates: piel, grasa, músculo, hueso esponjoso, nervios.

El cuerpo se pinta UNA vez estirado (s = a lo largo: 0 hombro, 100 cadera, 178 rodilla, 254 tobillo; v = a lo ancho: + adelante, − atrás)
y en cada cuadro se dobla sobre la línea del esqueleto. Por dentro y por fuera es el mismo cuerpo.
"""
import math
from functools import lru_cache

import numpy as np
from PIL import Image, ImageDraw
from scipy.ndimage import distance_transform_edt, gaussian_filter
from scipy.spatial import cKDTree

R = lambda s: np.array([[int(h[i:i + 2], 16) for i in (0, 2, 4)] for h in s.split()], np.float32)
MUSCULO = R("3a0f1c 5c1722 86232a ad3835 cf5a4a e98a6e")
MUSCULO2 = R("2f0d1c 4d1425 701d2e 963138 b84c46 d6735f")
HUESO_E = R("5a3218 8f5a26 c08a3a dfb45c f3d68a")
HUESO_C = R("b98d58 e0c088 f6e2b4 fff4d8")
GRASA = R("7a3d12 b8701e e39a30 f8c75a ffe594")
PIEL_C = R("7d2f16 b9502a e87b46 ffa873 ffc99c")
NERVIO = R("2f2a66 5450a0 8b8ad6 c3c6f8 f2f3ff")
VENA = R("231f57 38379a 5b63cf 90a0f2")
ARTERIA = R("5a0a16 9c1420 dc2c2c ff6a55")
TENDON = R("6d7190 a5abc8 d5daee ffffff")
DISCO = R("2c5a78 4f8fae 8cc7da d2f2f5")
MEDULA = R("8a6420 c99b38 f1cd68 fff0b0")
PIEL_P = R("7a2413 b5401c e4661f fb8d34 ffb45c ffd58f")
ROPA = R("0f1b46 1a2d70 27459e 3d68cc 6d97f0")
TOALLA = R("7c1c55 b42f77 e2559a ff86b8 ffb8d6")
NEGRO = np.array([14, 8, 22], np.float32)


def curva(pts, cerrada=True, n=10):
    """Catmull-Rom por los puntos."""
    p = np.array(pts, float)
    q = np.vstack([p[-1:], p, p[:2]]) if cerrada else np.vstack([p[:1], p, p[-1:]])
    k = np.linspace(0, 1, n, endpoint=False)[:, None]
    o = [.5 * (2 * b + (c - a) * k + (2 * a - 5 * b + 4 * c - d) * k ** 2 + (3 * b - a - 3 * c + d) * k ** 3)
         for a, b, c, d in zip(q, q[1:], q[2:], q[3:])]
    return np.vstack(o + ([] if cerrada else [p[-1:]]))


class Placa:
    """Superficie de pintura en coordenadas propias, a `e` píxeles por unidad."""
    def __init__(self, x0, y0, x1, y1, e, semilla=1):
        self.x0, self.y0, self.e = x0, y0, e
        self.w, self.h = int((x1 - x0) * e), int((y1 - y0) * e)
        y, x = np.mgrid[0:self.h, 0:self.w].astype(np.float32)
        self.X, self.Y = x / e + x0, y / e + y0
        self.rgb = np.zeros((self.h, self.w, 3), np.float32)
        self.a = np.zeros((self.h, self.w), bool)
        self.id = np.zeros((self.h, self.w), np.uint8)
        self.rng = np.random.default_rng(semilla)

    def poli(self, pts):
        m = Image.new("1", (self.w, self.h))
        ImageDraw.Draw(m).polygon([((x - self.x0) * self.e, (y - self.y0) * self.e) for x, y in pts], fill=1)
        return np.array(m)

    def forma(self, pts):
        return self.poli(curva(pts))

    def tubo(self, pts, r, suave=True):
        """Máscara y perfil (0 borde, 1 centro) de un tubo de radio r (número o lista)."""
        p = curva(pts, False) if suave else np.array(pts, float)
        rs = np.interp(np.linspace(0, 1, len(p)), np.linspace(0, 1, len(np.atleast_1d(r))), np.atleast_1d(r))
        m = Image.new("1", (self.w, self.h))
        d = ImageDraw.Draw(m)
        q = [((x - self.x0) * self.e, (y - self.y0) * self.e) for x, y in p]
        for i, ((x, y), k) in enumerate(zip(q, rs * self.e)):
            d.ellipse((x - k, y - k, x + k, y + k), fill=1)
            if i:
                d.line((q[i - 1], (x, y)), fill=1, width=max(1, int(round(2 * k))))
        return np.array(m)

    def luz(self, m, r, dirx=-.35, diry=-.75):
        """Volumen: 0 (sombra) a 1 (brillo) según la distancia al borde."""
        c = _caja(m)
        k = np.pad(m[c], 1)
        d = distance_transform_edt(k) / self.e
        z = gaussian_filter(np.sqrt(np.clip(1 - (1 - np.clip(d / r, 0, 1)) ** 2, 0, 1)) * r, self.e * .5)
        gy, gx = np.gradient(z, 1 / self.e)
        n = np.sqrt(gx ** 2 + gy ** 2 + 1)
        o = np.zeros(m.shape, np.float32)
        o[c] = (.5 + .5 * (-(gx * dirx + gy * diry) + .65) / n)[1:-1, 1:-1]
        return np.clip(o, 0, 1)

    def pon(self, m, rampa, v, borde=.55, c=NEGRO, ident=None):
        """Pinta la máscara con tonos planos (cel) y un contorno oscuro."""
        v = np.broadcast_to(v, m.shape)
        if borde:
            k = max(1, int(round(borde * self.e)))
            g = _crece(m, k) & ~m
            self.rgb[g] = c
            self.a |= g
        n = len(rampa)
        self.rgb[m] = rampa[np.clip(np.round(v[m] * (n - 1)), 0, n - 1).astype(int)]
        self.a |= m
        if ident is not None:
            self.id[m] = ident

    def ruido(self, escala, semilla=0):
        """Ruido suave de 0 a 1 con manchas del tamaño `escala`."""
        g = np.random.default_rng(semilla + 11).standard_normal((self.h // 2 + 2, self.w // 2 + 2)).astype(np.float32)
        g = gaussian_filter(g, escala * self.e / 2)
        g = np.repeat(np.repeat(g, 2, 0), 2, 1)[:self.h, :self.w]
        return np.clip(.5 + g / (g.std() * 4 + 1e-6), 0, 1)

    # ---- tejidos ----
    def celdas(self, m, paso, semilla=0):
        """Voronoi dentro de la máscara: distancia al borde de la celda (0-1) y tono de cada celda."""
        rg = np.random.default_rng(semilla)
        ys, xs = np.nonzero(m)
        P = np.stack([self.X[m], self.Y[m]], 1)
        lo, hi = P.min(0) - paso, P.max(0) + paso
        gx, gy = np.meshgrid(np.arange(lo[0], hi[0], paso), np.arange(lo[1], hi[1], paso))
        s = np.stack([gx.ravel(), gy.ravel()], 1) + rg.uniform(-.48, .48, (gx.size, 2)) * paso
        d, i = cKDTree(s).query(P, k=2)
        borde, tono = np.zeros(m.shape, np.float32), np.zeros(m.shape, np.float32)
        borde[m] = np.clip((d[:, 1] - d[:, 0]) / paso * 1.6, 0, 1)
        tono[m] = rg.random(len(s))[i[:, 0]]
        lz = np.zeros(m.shape, np.float32)
        lz[m] = (s[i[:, 0], 1] - P[:, 1] + .5 * (s[i[:, 0], 0] - P[:, 0])) / paso
        return borde, tono, lz

    def grasa(self, m, paso=2.1, semilla=0):
        b, t, z = self.celdas(m, paso, semilla)
        self.pon(m, GRASA, 0, 0)
        self.rgb[m] = (58, 22, 20)
        g = m & (b > .3) & (t > .12)
        self.pon(g, GRASA, .28 + .4 * t + .55 * z, 0)

    def esponja(self, m, paso=1.25, semilla=0, corteza=.9):
        """Hueso cortado: corteza clara y trabéculas adentro."""
        self.pon(m, HUESO_C, self.luz(m, 3) * .9 + .15, .5, ident=1)
        n = _mengua(m, max(1, int(corteza * self.e)))
        if not n.any():
            return
        b, t, z = self.celdas(n, paso, semilla)
        gr = self.ruido(3, semilla)
        self.pon(n, HUESO_E, np.clip(.55 + .3 * (t - .5) + .35 * z + .25 * (gr - .5) - .55 * (b < .13), 0, 1), 0)
        hoyo = n & (t < .13 + .12 * gr) & (b > .3)
        self.rgb[hoyo] = (112, 58, 28)

    def fibras(self, m, a, b, rampa=MUSCULO, paso=1.0, curvo=0.0, semilla=0, ident=2, luz=5, fascia=True):
        """Músculo entre los puntos a y b: haces ondulados, con vetas claras y volumen."""
        (x0, y0), (x1, y1) = a, b
        L = math.hypot(x1 - x0, y1 - y0)
        ux, uy = (x1 - x0) / L, (y1 - y0) / L
        p = (self.X - x0) * ux + (self.Y - y0) * uy
        q = -(self.X - x0) * uy + (self.Y - y0) * ux
        q = q + curvo * 4 * (p / L) * (1 - p / L)
        n1, n2 = self.ruido(4, semilla), self.ruido(.8, semilla + 5)
        w = q / paso + 1.6 * (n1 - .5) + .5 * np.sin(p / 5 + 3 * n1)
        haz = np.abs(((w / 3.4) % 1) - .5) * 2       # haces gruesos
        hilo = np.abs((w % 1) - .5) * 2              # fibras finas
        v = .12 + .52 * self.luz(m, luz) + .30 * hilo + .24 * (haz - .5) + .12 * (n2 - .5)
        v = v - .3 * (haz < .1) 
        self.pon(m, rampa, np.clip(v, 0, 1), .5, ident=ident)
        if fascia:  # membrana clara del borde
            f = m & ~_mengua(m, max(1, int(.38 * self.e)))
            self.rgb[f] = self.rgb[f] * .45 + np.array([214, 142, 130]) * .55

    def conducto(self, pts, r, rampa, brillo=True, ident=None):
        m = self.tubo(pts, r)
        k = float(np.max(np.atleast_1d(r)))
        self.pon(m, rampa, np.clip(self.luz(m, k * 1.1, -.5, -.9) * 1.25 - .12, 0, 1), .35, ident=ident)


def _caja(m, z=1):
    ys, xs = np.nonzero(m.any(1))[0], np.nonzero(m.any(0))[0]
    if not len(ys):
        return slice(0, 1), slice(0, 1)
    return slice(ys[0], ys[-1] + 1), slice(xs[0], xs[-1] + 1)


def _crece(m, k):
    g = m.copy()
    for _ in range(k):
        h = g.copy()
        h[1:] |= g[:-1]; h[:-1] |= g[1:]; h[:, 1:] |= g[:, :-1]; h[:, :-1] |= g[:, 1:]
        g = h
    return g


def _mengua(m, k):
    return ~_crece(~m, k)


# ---------- Contorno del cuerpo ----------
_S = [0, 12, 28, 45, 62, 76, 90, 103, 114, 126, 142, 160, 172, 180, 190, 203, 220, 238, 254]
_ATRAS = [15, 19, 21, 19.5, 16.5, 15.5, 21, 27.5, 26, 19, 16, 13, 10.5, 9.5, 12, 14.5, 11.5, 7, 6.5]
_ADEL = [13, 18, 20.5, 19, 17.5, 18, 17, 15, 17, 18.5, 17.5, 14, 12.5, 13, 9.5, 8.5, 7.5, 6.5, 6.5]
from scipy.interpolate import PchipInterpolator  # noqa: E402
ATRAS, ADEL = PchipInterpolator(_S, _ATRAS), PchipInterpolator(_S, _ADEL)
E = 6  # píxeles por unidad de la lámina
S0, S1, V1 = -6, 260, 33


def _placa(semilla=1):
    p = Placa(S0, -V1, S1, V1, E, semilla)   # X = s, Y = v
    p.at, p.ad = -ATRAS(np.clip(p.X, 0, 254)), ADEL(np.clip(p.X, 0, 254))
    p.dentro = lambda g=0.0, gb=None: (p.Y > p.at + (g if gb is None else gb)) & (p.Y < p.ad - g) & (p.X >= 0) & (p.X <= 254)
    return p


# trayectos en la lámina, para chispas y flechas
LUMBARES = [(60.4 + 6.5 * i, -5.6 + 1.5 * math.sin(math.pi * (i + .3) / 5)) for i in range(5)]
NERVIO_GLUTEO = [(40, -12.6), (58, -11.8), (76, -11), (90, -13), (98, -14.4), (106, -14.6)]
RAMAS = [[(96, -14), (97, -17), (100, -20)], [(103, -14.8), (107, -17.6), (112, -20)], [(106, -14.6), (113, -13), (119, -13.6)], [(109, -14), (114, -9.6), (120, -7.6)]]


@lru_cache(1)
def lamina_dentro():
    """Corte lateral del cuerpo, del hombro al tobillo."""
    p = _placa()
    X, Y = p.X, p.Y
    todo = p.dentro()
    p.pon(todo, PIEL_C, np.clip(.62 - .3 * np.sin(X * 1.3) * .2 + .35 * (np.abs(Y) % 2.2 < .9), 0, 1), .8)
    # piel: banda clara por fuera
    e = np.minimum(Y - p.at, p.ad - Y)
    p.pon(todo & (e < 2.1), PIEL_C, np.clip(1 - np.abs(e - .8) / 1.7 + .1 * (p.ruido(1.5) - .5), .15, 1), 0)
    capa = 2.1 + 1.0 * np.exp(-((X - 104) / 15) ** 2) + 1.2 + .8 * np.exp(-((X - 70) / 14) ** 2)
    p.grasa(todo & (e >= 2.1) & (e < capa + 1.2), 1.75)
    dentro = todo & (e >= capa + .7)
    p.pon(dentro, MUSCULO2, .1 + .25 * p.ruido(2), .3)
    lim = lambda m: m & dentro
    # ---- tórax y abdomen ----
    pulmon = lim(p.forma([(-6, -7), (4, 10), (20, 15), (36, 14), (40, 6), (38, -5), (20, -9)]))
    b, t, z = p.celdas(pulmon, 1.6, 4)
    p.pon(pulmon, R("5e2247 92375f c65c80 ef8fa4 ffbec4"), np.clip(.45 + .3 * (t - .5) + .3 * z + .35 * (p.luz(pulmon, 8) - .5) - .3 * (b < .16), 0, 1), .5)
    diaf = lim(p.tubo([(41, -8), (37, -1), (37, 8), (43, 16)], 1.1))
    p.fibras(diaf, (41, -8), (43, 16), paso=.6)
    panza = lim(p.forma([(42, -4), (42, 14), (60, 15), (80, 14.5), (95, 10), (92, 2), (76, 0), (58, -1)]))
    p.pon(panza, R("2a0d28 43163a"), .4, .5)
    rg = np.random.default_rng(3)
    for i in range(26):  # asas del intestino
        x, y = rg.uniform(50, 92), rg.uniform(1, 12)
        a = rg.uniform(0, 6.28)
        m = p.tubo([(x - 4 * math.cos(a), y - 2.4 * math.sin(a)), (x, y + 1.2), (x + 4 * math.cos(a), y + 2.4 * math.sin(a))], 1.9) & panza
        if m.any():
            p.pon(m, R("5b2140 8c3a55 b9586a dd8783 f4b3a4"), np.clip(p.luz(m, 2) + .16 * (np.sin(X * 3 * math.cos(a) + Y * 3 * math.sin(a)) > .3) - .1, 0, 1), .3)
    higado = lim(p.forma([(42, 0), (42, 14), (52, 14), (56, 8), (50, 0)]))
    p.pon(higado, R("3c0f1e 5e1a28 87303a a94a4b"), p.luz(higado, 5) + .12 * (p.ruido(.7) - .5), .4)
    # recto abdominal, con sus cortes de tendón
    recto = lim(p.forma([(30, 14.5), (44, 16.5), (62, 14.8), (78, 15.2), (96, 12.5), (97, 10.6), (80, 11.8), (62, 11.6), (44, 12.8), (31, 12.5)]))
    p.fibras(recto, (30, 14), (97, 12), paso=.55, ident=6, luz=2.4)
    for x in (45, 57, 69):
        p.pon(lim(p.tubo([(x, 10), (x + .6, 18)], .5)) & recto, TENDON, .75, 0)
    # ---- espalda ----
    ere = lim(p.forma([(-6, -17), (10, -18), (30, -18.4), (50, -16.8), (66, -13.8), (80, -13.4), (92, -17), (90, -12.5), (76, -11.4), (60, -12.6), (40, -15), (20, -15.6), (0, -13)]))
    p.fibras(ere, (0, -15), (92, -14), paso=.6, curvo=-2, ident=5, luz=2.6)
    # médula y canal
    canal = [(-6, -10), (15, -13), (35, -13.4), (52, -12), (66, -10.4), (82, -10.6), (96, -15), (103, -17)]
    p.conducto(canal, 1.7, R("1c1840 2c2860"))
    # vértebras
    def vertebra(x, y, a, w, h, sem):
        c, s_ = math.cos(a), math.sin(a)
        g = lambda u, v: (x + u * c - v * s_, y + u * s_ + v * c)
        esp = p.poli(curva([g(-w * .2, -h * .72), g(w * .5, -h * .8), g(w * .9, -h * 1.75), g(w * .5, -h * 1.95), g(-w * .1, -h * 1.25)]))
        p.esponja(lim(esp), 1.0, sem + 50, .5)
        m = p.poli(curva([g(-w * .5, -h * .5), g(0, -h * .43), g(w * .5, -h * .5), g(w * .46, 0), g(w * .5, h * .5), g(0, h * .43), g(-w * .5, h * .5), g(-w * .46, 0)]))
        p.esponja(m, 1.05, sem, .55)
    for i in range(10):
        x = -1 + 6.05 * i
        y = -9.2 - 1.6 * math.sin(math.pi * i / 9)
        if i:
            p.pon(p.elipse_(x - 3.05, y, .9, 2.6), DISCO, .6, .3)
        vertebra(x, y, 0, 5, 5.6, i)
    p.lum = []
    for i, (x, y) in enumerate(LUMBARES):
        d = p.elipse_(x - 3.4, y - .1, 1.25, 3.7)
        p.pon(d, DISCO, np.clip(.5 + (x - 3.4 - X) * .5 + .2 * np.sin(Y * 4), 0, 1), .35, ident=7)
        vertebra(x, y, .05 * (i - 2), 5.5, 7.4, 20 + i)
    p.pon(p.elipse_(91.6, -6.6, 1.3, 3.6), DISCO, .6, .35, ident=7)
    # psoas ilíaco
    pso = p.forma([(63, -1.6), (75, .8), (88, 3.6), (98, 9), (108, 6.6), (112, 2.6), (106, 3.6), (97, 4.6), (86, -.6), (72, -2.6)])
    p.fibras(lim(pso), (63, -1), (110, 5), paso=.6, curvo=-4, ident=4, luz=3)
    # ---- pelvis y cadera ----
    sac = p.forma([(91, -9.4), (94, -3.8), (99, -7), (105, -13.6), (110, -19.4), (108.4, -20.6), (102, -18), (95.5, -14.6)])
    p.esponja(sac, 1.15, 40, .6)
    for i in range(4):
        x, y = 96.4 + 3.2 * i, -10.2 - 2.7 * i
        p.pon(p.tubo([(x + 1.2, y + 2.6), (x - 1.4, y - 1.6)], .24), HUESO_C, 0, 0)
    pel = p.forma([(90.5, -.6), (90.5, 4.6), (94, 7.4), (99, 8.4), (104, 11), (107, 9), (104.6, 5.4), (108.6, 0), (113, -6), (112.6, -9.6), (108, -9.6), (102, -7.6), (95, -6.4), (92, -3.6)])
    p.esponja(pel, 1.3, 41, .7)
    p.pon(p.elipse_(100, 0, 7.3, 7.3), DISCO, .85, .4)       # cartílago
    # ---- pierna ----
    # isquiotibiales (nacen en el isquion) y aductor de fondo
    isq = p.forma([(111, -8), (120, -13.6), (138, -13), (156, -9.8), (170, -7.4), (184, -5), (183, -3.6), (168, -4.4), (150, -4.6), (132, -4.6), (118, -5)])
    p.fibras(lim(isq), (111, -8), (183, -4), paso=.75, curvo=-3, ident=8, luz=4)
    cua = p.forma([(104, 11.6), (118, 14.6), (136, 14.6), (154, 11.6), (168, 9), (171, 7), (160, 4.2), (140, 4), (120, 4.4), (109, 6)])
    p.fibras(lim(cua), (104, 10), (172, 8), paso=.75, curvo=3, ident=9, luz=4.5)
    vas = p.forma([(116, 4.6), (136, 8.4), (156, 8.2), (170, 7.4), (158, 3.8), (136, 3.8)])
    p.fibras(lim(vas), (116, 4), (170, 7), MUSCULO2, paso=.6, curvo=2, ident=9, luz=3)
    # fémur
    fem = p.poli(np.vstack([curva([(103, -3.4), (108, -3.4), (113, -4.6), (120, -2.8), (136, -2.2), (156, -2.6), (168, -4.4), (174, -7.2), (177.4, -4), (177.6, 1), (177, 5.6), (172, 6.4), (166, 4), (154, 3), (136, 3.2), (120, 3.6), (111, 3.2), (105, 3.6)])]))
    p.esponja(fem, 1.35, 42, .95)
    p.esponja(p.elipse_(100, 0, 6, 6), 1.25, 43, .7)
    med = p.tubo([(122, .4), (138, .5), (158, .3)], [.6, 1.3, .7])
    p.grasa(med, 1.1, 5)
    # tibia, rótula, gemelo, tibial
    gem = p.forma([(174, -7.4), (186, -11), (200, -12), (216, -8.6), (228, -5.4), (222, -3.4), (204, -3), (186, -4)])
    p.fibras(lim(gem), (174, -7), (228, -4), paso=.7, curvo=-3, ident=10, luz=4)
    p.conducto([(222, -5.2), (236, -4.8), (254, -4.6)], [1.4, 1, 1.4], TENDON)
    p.fibras(lim(p.forma([(190, 5), (204, 6.4), (222, 5), (240, 4), (238, 2.6), (210, 2.6)])), (190, 5), (240, 3), paso=.6, ident=11, luz=2.5)
    p.pon(p.tubo([(178.6, -5.4), (178.8, 4.4)], .8), DISCO, .8, .3)
    p.esponja(p.poli(curva([(180, -6), (180, 5.6), (186, 5.8), (194, 3), (216, 2.2), (240, 2.2), (254, 3), (254, -3), (240, -1.8), (216, -1.8), (194, -2.6), (186, -5)])), 1.3, 44, .9)
    p.conducto([(168, 8.4), (174, 10.4), (181, 8.8), (188, 6)], [.9, .8, .8], TENDON)
    p.esponja(p.elipse_(174.6, 9, 3.6, 2.1), 1, 45, .5)
    # vasos y nervios
    p.conducto([(60, -.4), (74, 1.8), (90, 5.4), (104, 9), (122, 4.6), (150, -3.6), (176, -7)], [1.0, .9, .8, .7, .7, .6, .6], ARTERIA)
    p.conducto([(60, 1.4), (74, 3.6), (90, 7), (104, 10.6), (122, 5.8), (150, -4.8), (176, -8)], [.9, .8, .8, .7, .7, .6, .6], VENA)
    p.conducto([(105, -19), (112, -13.6), (126, -6.6), (150, -6), (176, -5.6), (200, -3.4), (240, -3)], [1.1, 1, .9, .9, .8, .5, .4], NERVIO)
    p.conducto([(-6, -10)] + canal[1:-1], [1, 1, .9, .8, .8, .7, .7], MEDULA)
    # ---- glúteo mayor: del sacro y la pelvis al fémur ----
    glu = p.forma([(82, -14), (90, -18.6), (100, -23.2), (111, -23.2), (120, -17.6), (128, -8), (125, -3.4), (118, -4.4), (111, -7.4), (104, -10.6), (97, -12.4), (89, -12)])
    p.fibras(lim(glu), (86, -14), (125, -5), paso=.85, curvo=-7, semilla=8, ident=3, luz=7)
    p.conducto([(119, -8), (122.6, -5.4), (125, -3)], [.5, 1, .8], TENDON)
    for r, k in [(NERVIO_GLUTEO[3:], .7)] + [(q, .42) for q in RAMAS]:
        p.conducto(r, [k, k * .7], NERVIO)
    return p


def _elipse(p, x, y, rx, ry):
    return ((p.X - x) / rx) ** 2 + ((p.Y - y) / ry) ** 2 <= 1


Placa.elipse_ = _elipse


@lru_cache(1)
def lamina_piel():
    """Pipo por fuera: piel naranja con relieve de músculos y malla azul."""
    p = _placa(2)
    X, Y = p.X, p.Y
    m = p.dentro()
    # relieve: cada músculo suma su bulto
    z = np.zeros(X.shape, np.float32)
    for x, y, a, b, h in ((22, 4, 26, 13, 1), (70, 6, 26, 12, .6), (104, -17, 17, 12, 1.4), (138, 7, 30, 9, 1.1), (140, -8, 28, 7, .8), (199, -8, 17, 6, 1.2), (174.5, 7, 7, 6, .8), (215, 3, 30, 4, .4)):
        d = ((X - x) / a) ** 2 + ((Y - y) / b) ** 2
        z += h * 3 * np.sqrt(np.clip(1 - d, 0, 1))
    z = gaussian_filter(z, E * 1.2)
    gy, gx = np.gradient(z, 1 / E)
    n = p.ruido(5, 3)
    u = (Y - p.at) / (p.ad - p.at)              # 0 espalda, 1 frente
    v = .16 + .66 * np.sqrt(np.clip(1 - ((u - .62) / .66) ** 2, 0, 1)) + .55 * gy * .5 + .12 * (n - .5)
    p.pon(m, PIEL_P, np.clip(v, 0, 1), .8)
    # pliegues de rodilla y tobillo, pecas y brillo
    for pts in ([(170, 11), (173, 5.6), (178, 4.6)], [(179, 11), (184, 6), (186, 2)], [(176, -8), (178, -4)], [(192, -3), (208, -4.6), (222, -3)], [(128, 1), (146, 1.6), (162, 2.6)]):
        p.pon(p.tubo(pts, .32) & m, PIEL_P, .2, 0)
    rg = np.random.default_rng(6)
    for _ in range(40):
        p.pon(p.elipse_(rg.uniform(132, 250), rg.uniform(-9, 9), .5, .5) & m, PIEL_P, .3, 0)
    # malla
    ropa = m & (X < 136 + 1.6 * np.sin(Y / 3)) & (X > 4 + .05 * Y ** 2)
    pl = .5 + .5 * np.sin(X * .33 + 9 * p.ruido(7, 9) + Y * .3)
    p.pon(ropa, ROPA, np.clip(v * .95 - .05 - .16 * (pl < .05) + .1 * (pl > .97), 0, 1), .4)
    p.pon(ropa & (X > 131 + 1.6 * np.sin(Y / 3)), TOALLA, np.clip(v + .1, 0, 1), .3)
    banda = ropa & (np.abs(Y - (p.at + 13 + 3 * np.sin(X / 22))) < 1.3)
    p.pon(banda, TOALLA, np.clip(v + .05, 0, 1), .3)
    for x in (90, 97):  # pliegues de la cadera
        p.pon(p.tubo([(x, 15), (x + 6, 7), (x + 15, 2)], .35) & ropa, ROPA, 0, 0)
    return p


# ---------- Doblar la lámina ----------
def eje(hombro, cadera, rodilla, tobillo, comba, giro_cadera=.13):
    """Línea del cuerpo: puntos, y su coordenada s. comba > 0 arquea la zona lumbar hacia el frente."""
    A, B, K, T = (np.array(q, float) for q in (hombro, cadera, rodilla, tobillo))
    d = B - A
    n = np.array([d[1], -d[0]]) / np.hypot(*d)      # hacia el frente (panza) con la cabeza a la izquierda
    k = np.linspace(0, 1, 60)[:, None]
    tr = A + d * k + n * comba * np.sin(np.pi * np.clip((k - .3) / .7, 0, 1)) ** 1.5
    mu = B + (K - B) * np.linspace(0, 1, 50)[1:, None]
    pi_ = K + (T - K) * np.linspace(0, 1, 50)[1:, None]
    P = np.vstack([tr, mu, pi_])
    s = np.concatenate([np.linspace(0, 100, 60), np.linspace(100, 178, 50)[1:], np.linspace(178, 254, 50)[1:]])
    Q = np.stack([gaussian_filter(np.pad(P[:, i], 12, mode="reflect", reflect_type="odd"), 3.2)[12:-12] for i in (0, 1)], 1)
    ss = np.linspace(0, 254, 700)
    c = np.stack([np.interp(ss, s, Q[:, i]) for i in (0, 1)], 1)
    g = np.gradient(c, axis=0)
    g /= np.hypot(g[:, 0], g[:, 1])[:, None]
    nn = np.stack([g[:, 1], -g[:, 0]], 1)
    return ss, c, nn, g


def lugar(ej, s, v):
    """Punto del mundo de la coordenada (s, v) del cuerpo."""
    ss, c, n, _ = ej
    i = int(np.clip(np.searchsorted(ss, s), 0, len(ss) - 1))
    return float(c[i, 0] + n[i, 0] * v), float(c[i, 1] + n[i, 1] * v)


@lru_cache(12)
def _mip(cual, f):
    p = LAMINAS[cual]()
    if f == 1:
        return p.rgb, p.a, p.id
    h, w = p.h // f * f, p.w // f * f
    a = p.a[:h, :w].reshape(h // f, f, w // f, f)
    c = (p.rgb[:h, :w] * p.a[:h, :w, None]).reshape(h // f, f, w // f, f, 3).sum((1, 3)) / np.maximum(a.sum((1, 3)), 1)[..., None]
    c = np.clip(c + (c - gaussian_filter(c, (1.2, 1.2, 0))) * .9, 0, 255)  # se recupera el filo al achicar
    return c, a.mean((1, 3)) > .5, p.id[f // 2:h:f, f // 2:w:f]


def dobla(X, Y, ej, cual, escala, bulto=None):
    """Muestrea la lámina sobre el esqueleto. Devuelve rgb, máscara, id y (s, v) de cada píxel."""
    ss, c, n, g = ej
    m = (X > c[:, 0].min() - 40) & (X < c[:, 0].max() + 40) & (Y > c[:, 1].min() - 40) & (Y < c[:, 1].max() + 40)
    P = np.stack([X[m], Y[m]], 1)
    d, i = cKDTree(c).query(P, distance_upper_bound=36)
    ok = np.isfinite(d)
    i = np.where(ok, i, 0)
    q = P - c[i]
    v = np.sign((q * n[i]).sum(1)) * np.where(ok, d, 99)
    s = ss[i] + np.clip((q * g[i]).sum(1), -8, 8) * ((i == 0) | (i == len(ss) - 1))
    vv = bulto(s, v) if bulto else v
    f = 1 if escala > 3 else 2 if escala > 1.6 else 3 if escala > 1.1 else 4
    rgb, a, ident = _mip(cual, f)
    e = E / f
    ix, iy = ((s - S0) * e).astype(int), ((vv + V1) * e).astype(int)
    ok &= (ix >= 0) & (ix < rgb.shape[1]) & (iy >= 0) & (iy < rgb.shape[0])
    ix, iy = np.clip(ix, 0, rgb.shape[1] - 1), np.clip(iy, 0, rgb.shape[0] - 1)
    M, C_, I = np.zeros(X.shape, bool), np.zeros(X.shape + (3,), np.float32), np.zeros(X.shape, np.uint8)
    Sm, Vm = np.zeros(X.shape, np.float32), np.zeros(X.shape, np.float32)
    k = ok & a[iy, ix]
    M[m] = k
    C_[m], I[m], Sm[m], Vm[m] = rgb[iy, ix], ident[iy, ix], s, vv
    return C_, M, I, Sm, Vm


# ---------- Brazo, pies y cabeza ----------
@lru_cache(1)
def lamina_brazo():
    p = _placa(4)
    X, Y = p.X, p.Y
    an = np.interp(X, [0, 12, 30, 46, 58, 78, 86], [9, 9.5, 8, 6.4, 7.4, 4.8, 4.8])
    m = (np.abs(Y) < an) & (X > -4) & (X < 87)
    v = .2 + .72 * np.sqrt(np.clip(1 - ((Y / an - .3) / 1.35) ** 2, 0, 1)) + .1 * (p.ruido(5) - .5)
    mano = p.forma([(82, -5), (92, -6.6), (99, -5), (100, 1), (98, 5), (88, 6), (82, 4.6)])
    p.pon(m, PIEL_P, np.clip(v, 0, 1), .8)
    p.pon(p.tubo([(88, 4), (93, 9), (99, 9)], [2.6, 2.4, 1.8]), PIEL_P, .75, .6)
    p.pon(mano, PIEL_P, np.clip(v + .05, 0, 1), .6)
    for i in range(4):
        y = -5 + 3.1 * i
        q = p.tubo([(96, y), (103, y + .3), (108 - abs(i - 1.3), y + .8)], [1.8, 1.7, 1.4])
        p.pon(q, PIEL_P, np.clip(p.luz(q, 2) + .15, 0, 1), .4)
    manga = m & (X < 13 + .06 * Y ** 2)
    p.pon(manga, ROPA, np.clip(v, 0, 1), .4)
    p.pon(manga & (X > 9.6 + .06 * Y ** 2), TOALLA, np.clip(v, 0, 1), .3)
    for q in ([(43, -4), (47, 0), (45, 4)], [(20, 1), (32, 2.6), (40, 1)]):
        p.pon(p.tubo(q, .3), PIEL_P, .2, 0)
    return p


LAMINAS = {"dentro": lamina_dentro, "piel": lamina_piel, "brazo": lamina_brazo}


@lru_cache(2)
def pie(dentro):
    """Pie de perfil: tobillo en (0, 0), dedos hacia +x, planta en y = 13."""
    p = Placa(-20, -14, 42, 20, E, 7)
    c = [(-6.5, -8), (6.5, -8), (9, -2), (18, 3.4), (28, 6), (34, 8), (35, 12), (30, 13.4), (18, 12.2), (8, 12), (-4, 13.4), (-11, 12), (-11.5, 6), (-7.6, 0)]
    m = p.forma(c)
    if dentro:
        p.pon(m, PIEL_C, .75, .8)
        n = _mengua(m, int(1.6 * E))
        p.grasa(n, 1.6, 3)
        p.fibras(p.forma([(-6, 9), (8, 7.6), (24, 9.6), (24, 11), (8, 10.6), (-5, 11)]), (-6, 9), (24, 10), paso=.6)
        for q in ([(-4.5, -7), (4.5, -7), (5, -1), (-4, -1)], [(-4, .4), (5.4, .2), (8.4, 3.6), (3, 6), (-4, 4)], [(-9, 4), (-4, 5), (3, 7), (2, 9.6), (-6, 11), (-10, 9)], [(9, 3.4), (13, 4.6), (13, 8), (8, 7)], [(14, 5), (24, 7.4), (24, 9.4), (14, 8.6)], [(25.4, 7.8), (32, 9.2), (32, 11), (25.4, 10.2)]):
            p.esponja(p.forma(q), 1.1, len(q), .5)
        p.conducto([(-7.4, -8), (-8.4, 0), (-9.4, 5)], [1, 1, 1.3], TENDON)
        return p
    p.pon(m, TOALLA, np.clip(p.luz(m, 9) * 1.1, 0, 1), .8)
    b, t, z = p.celdas(m, 1.5, 2)
    p.rgb[m & (b < .16)] *= .86
    p.pon(m & (p.Y > 11.2), ROPA, .4, 0)
    p.pon(m & (p.X > 27 - .2 * p.Y), ROPA, np.clip(p.luz(m, 7), 0, 1), .3)
    p.pon(m & (p.Y < -4.4), TOALLA, np.where(np.sin(p.X * 3) > 0, .95, .6), .3)
    return p


@lru_cache(12)
def cara(animo, parpado=0):
    """Cabeza de Pipo mirando a la derecha, centro (0, 0), radio ~29. animo: dolor, duda, foco, alivio, feliz."""
    p = Placa(-46, -62, 46, 40, E, 9)
    X, Y = p.X, p.Y
    m = p.elipse_(0, 2, 30, 29)
    v = np.clip(p.luz(m, 27, -.5, -.85) * 1.15 - .1 + .1 * (p.ruido(6) - .5), 0, 1)
    p.pon(p.elipse_(-13, 8, 6, 8), PIEL_P, .35, .8)
    p.pon(m, PIEL_P, v, .9)
    p.pon(p.elipse_(-14, 8, 5, 7), PIEL_P, np.clip(.8 - (X + 14) / 14, 0, 1), .5)      # oreja
    p.pon(p.elipse_(-13.4, 8.6, 2.6, 4.2), PIEL_P, .1, 0)
    hoc = m & p.elipse_(11, 14, 19, 14)
    p.pon(hoc, PIEL_P, np.clip(.72 + .3 * p.luz(hoc, 12, -.4, -.8), 0, 1), 0)
    for x in (-3, 25):
        p.pon(m & p.elipse_(x, 11, 5.6, 3.8), R("f0603a ff7d52 ff9b74"), .5 + .4 * (np.sin(X * 3 + Y * 3) > .4), 0)
    rg = np.random.default_rng(5)
    for _ in range(9):
        p.pon(p.elipse_(rg.uniform(-4, 25), rg.uniform(6, 11), .5, .5) & m, PIEL_P, .3, 0)
    # ojos
    malo = animo == "dolor"
    for x, rx in ((4, 8.2), (20.5, 7.2)):
        y = -1
        if animo in ("feliz", "alivio"):
            u = -1 if animo == "feliz" else 1
            p.pon(p.tubo([(x - 6, y + 2.4 * -u), (x, y + 3 * u), (x + 6, y + 2.4 * -u)], 1.15), R("2a0f16"), 0, 0)
            for d in (-5, 5):
                p.pon(p.tubo([(x + d, y - 2.2 * u), (x + d * 1.4, y - 3.4 * u)], .5), R("2a0f16"), 0, 0)
        elif parpado:
            p.pon(p.elipse_(x, y, rx, 9), PIEL_P, .6, .6)
            p.pon(p.tubo([(x - rx, y + 2), (x, y + 4.4), (x + rx, y + 2)], .9), R("2a0f16"), 0, 0)
        else:
            o = p.elipse_(x, y, rx, 10.5 if malo else 9)
            p.pon(o, R("9fb0d8 d6e0f4 ffffff"), np.clip(1.2 - (y - 3 - Y) / 8, 0, 1), .8)
            ix, iy = x + 1.8, y + (.6 if malo else 1.6)
            ir = 3.2 if malo else 4.8
            p.pon(p.elipse_(ix, iy, ir, ir * 1.1) & o, R("4a1c10 8a3a1a c9702c"), np.clip(.5 + (Y - iy) / 8, 0, 1), .5)
            p.pon(p.elipse_(ix, iy, ir * .52, ir * .6) & o, R("140812"), 0, 0)
            p.pon(p.elipse_(ix - 1.6, iy - 2, 1.3, 1.5) & o, R("ffffff"), 0, 0)
            if animo == "foco":
                p.pon(o & (Y < y - 3.4 + .22 * (X - x) * (1 if x < 10 else -1)), PIEL_P, .5, .5)
        # cejas
        inc = {"dolor": -.75, "duda": -.25, "foco": .38}.get(animo, 0) * (1 if x < 10 else -1)
        yy = y - (13.5 if malo else 11.4)
        p.pon(p.tubo([(x - 6, yy - inc * 6), (x, yy - 1.4), (x + 6, yy + inc * 6)], [1, 1.7, 1]), R("5a1a10 8e2f14"), .6, .3)
    if malo:  # ceño y lágrimas a punto de caer
        for x in (-2.6, 27):
            p.pon(p.elipse_(x, 6.4, 1.7, 2.4), R("5fc8f0 c8f4ff"), .5, .4)
    # boca
    if malo:
        b = p.forma([(2, 24.4), (5, 16.6), (12, 14.4), (19.6, 16.6), (23, 24.4), (18, 22.6), (12.4, 21.8), (7, 22.6)])
        p.pon(b, R("ffffff"), 0, .9)
        p.pon(b & ((np.abs(Y - 18.9 - .02 * (X - 12.4) ** 2) < .45) | (np.abs((X - 12.4) % 4 - 2) < .3)), R("6b1530"), 0, 0)
        for q in ([(0, 14), (-1.6, 18), (0, 22)], [(25, 14), (26, 18), (25, 22)]):
            p.pon(p.tubo(q, .4), PIEL_P, .15, 0)
    elif animo == "foco":
        p.pon(p.tubo([(6, 18.6), (12, 17.4), (19, 18.4)], [.8, 1.1, .8]), R("3a0f16"), 0, 0)
    elif animo == "duda":
        p.pon(p.tubo([(5, 19), (9, 17.4), (13, 19), (17, 17.4), (20, 18.6)], .95), R("3a0f16"), 0, 0)
    elif animo == "alivio":
        p.pon(p.elipse_(15, 18, 3.4, 3.8), R("3a0a1c 6b1530"), .5, .7)
    else:
        b = p.forma([(2, 14), (12, 16.6), (22, 14), (19, 22), (12, 24.6), (6, 22)])
        p.pon(b, R("3a0a1c 6b1530"), .5, .8)
        p.pon(b & (Y < 17.8), R("ffffff"), 0, 0)
        p.pon(b & p.elipse_(12, 24, 5, 3.4), R("ee6f86"), 0, 0)
    # turbante de toalla: rizos
    def toalla(q, sem, r):
        b, t, z = p.celdas(q, 2.0, sem)
        p.pon(q, TOALLA, np.clip(p.luz(q, r, -.5, -.9) * 1.1 - .12 + .22 * z - .25 * (b < .16), 0, 1), .9)
    toalla(p.forma([(-24, -44), (-10, -57), (8, -53), (14, -42), (6, -30), (-16, -29)]), 1, 13)
    toalla(p.forma([(-32, -14), (-31, -26), (-14, -35), (8, -35), (24, -27), (30, -15), (20, -13), (4, -17.6), (-14, -14), (-26, -4)]), 2, 10)
    for q in ([(-27, -18), (-8, -26), (14, -30)], [(-20, -13), (0, -20), (25, -21)], [(-16, -46), (-4, -42), (8, -46)]):
        p.pon(p.tubo(q, .45), TOALLA, .05, 0)
    p.conducto([(-18, -31), (-2, -35.4), (12, -34)], 2.3, TOALLA)
    return p


@lru_cache(64)
def _chica(nombre, arg, f):
    p = {"cara": lambda: cara(*arg), "pie": lambda: pie(*arg), "fondo": lambda: arg()}[nombre]()
    if f == 1:
        return p.rgb, p.a, p.e, p.x0, p.y0
    h, w = p.h // f * f, p.w // f * f
    a = p.a[:h, :w].reshape(h // f, f, w // f, f)
    c = (p.rgb[:h, :w] * p.a[:h, :w, None]).reshape(h // f, f, w // f, f, 3).sum((1, 3)) / np.maximum(a.sum((1, 3)), 1)[..., None]
    return np.clip(c + (c - gaussian_filter(c, (1.2, 1.2, 0))) * .7, 0, 255), a.mean((1, 3)) > .5, p.e / f, p.x0, p.y0


def pega(l, nombre, arg, x=0.0, y=0.0, ang=0.0, esc=1.0, tono=None):
    """Pone una lámina rígida girada y escalada en el lienzo."""
    k = l.s * esc
    base = {"cara": E, "pie": E}.get(nombre, 3)
    f = max(1, int(round(base / max(k, .1) * .8)))
    rgb, a, e, x0, y0 = _chica(nombre, arg, min(f, 6))
    c, s_ = math.cos(math.radians(ang)), math.sin(math.radians(ang))
    dx, dy = (l.X - x) / esc, (l.Y - y) / esc
    ix, iy = np.floor((c * dx + s_ * dy - x0) * e).astype(int), np.floor((-s_ * dx + c * dy - y0) * e).astype(int)
    m = (ix >= 0) & (iy >= 0) & (ix < rgb.shape[1]) & (iy < rgb.shape[0])
    m[m] = a[iy[m], ix[m]]
    col = rgb[iy[m], ix[m]]
    l.a[m] = np.clip(col if tono is None else tono(col), 0, 255).astype(np.uint8)
    return m


# ---------- Letras de píxeles ----------
_G = {"A": "0E11111F111111", "B": "1E11111E11111E", "C": "0E11101010110E", "D": "1E11111111111E", "E": "1F10101E10101F", "F": "1F10101E101010", "G": "0E11101713110F",
      "H": "1111111F111111", "I": "0E04040404040E", "J": "0702020202120C", "K": "11121418141211", "L": "1010101010101F", "M": "111B1515111111", "N": "11191915131311",
      "O": "0E11111111110E", "P": "1E11111E101010", "Q": "0E11111115120D", "R": "1E11111E141211", "S": "0F10100E01011E", "T": "1F040404040404", "U": "1111111111110E",
      "V": "11111111110A04", "W": "1111111515150A", "X": "11110A040A1111", "Y": "11110A04040404", "Z": "1F01020408101F", "0": "0E11131519110E", "1": "040C040404040E",
      "2": "0E11010204081F", "3": "1F02040201110E", "4": "02060A121F0202", "5": "1F101E0101110E", "6": "0608101E11110E", "7": "1F010204080808", "8": "0E11110E11110E",
      "9": "0E11110F01020C", " ": "00000000000000", ".": "00000000000C0C", ",": "000000000C0408", ":": "000C0C000C0C00", "?": "0E110102040004", "!": "04040404040004",
      "¿": "04000408101 10E".replace(" ", ""), "¡": "04000404040404", "-": "0000001F000000", "+": "0004041F040400", "=": "00001F001F0000", "°": "0C12120C000000", ">": "10180C060C1810"}
_AC = {"Á": "A", "É": "E", "Í": "I", "Ó": "O", "Ú": "U", "Ñ": "N"}


@lru_cache(256)
def letras(s, k):
    """Máscara del texto con píxeles de lado k (letra de 5x7, más tilde)."""
    m = np.zeros((10, 6 * len(s)), bool)
    for i, ch in enumerate(s):
        g = _G[_AC.get(ch, ch)]
        for y in range(7):
            b = int(g[2 * y:2 * y + 2], 16)
            for x in range(5):
                m[y + 3, 6 * i + x] = b >> (4 - x) & 1
        if ch == "Ñ":
            m[1, 6 * i + 1:6 * i + 4] = True
        elif ch in _AC:
            m[0, 6 * i + 3] = m[1, 6 * i + 2] = True
    return np.kron(m, np.ones((k, k), bool)).astype(bool)


def rotulo(a, x, y, s, k=2, c=(255, 255, 255), borde=None, centro=True):
    """Escribe sobre el cuadro; (x, y) = centro (o esquina) de la línea."""
    m = letras(s, k)
    b = k if borde is None else borde
    m = np.pad(m, b)
    g = _crece(m, b)
    x0, y0 = int(x - (m.shape[1] / 2 if centro else 0)), int(y - m.shape[0] / 2)
    H_, W_ = a.shape[:2]
    ys, xs = slice(max(y0, 0), min(y0 + m.shape[0], H_)), slice(max(x0, 0), min(x0 + m.shape[1], W_))
    sub = (slice(ys.start - y0, ys.stop - y0), slice(xs.start - x0, xs.stop - x0))
    a[ys, xs][g[sub]] = NEGRO
    a[ys, xs][m[sub]] = c
