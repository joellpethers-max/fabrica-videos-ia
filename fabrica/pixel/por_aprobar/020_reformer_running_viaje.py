"""Running en reformer: el viaje de un glóbulo rojo en 3D realista. Las imágenes salen de fabrica/viaje3d.py (clip en fabrica/clips3d/viaje.mp4)."""
import json
import math
import os
import subprocess
import tempfile
from functools import lru_cache
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

from motor import *

LIENZO = (1080, 1920, 1)
CUADROS = 30
TITULO = "Seguí una gota de tu sangre por dentro del cuerpo 🩸"
DESCRIPCION = ("Running en el reformer: un talón baja mientras el otro sube. Cada vez que la pantorrilla aprieta, empuja la sangre de la pierna hacia el corazón. "
               "De ahí va al pulmón, toma oxígeno y vuelve por la aorta hasta tus músculos.\n"
               "Recreación 3D hecha con código, no es una filmación. Está simplificada: en la sangre real hay muchísimos más glóbulos y no están a esta escala. Si tenés hinchazón o dolor en la pierna, consultá a un profesional.")
HASHTAGS = "#PorDentro #Pilates #Reformer #CuerpoHumano #Shorts"
FUENTES = ["https://openstax.org/books/anatomy-and-physiology-2e/pages/20-2-blood-flow-blood-pressure-and-resistance", "https://openstax.org/books/concepts-biology/pages/16-3-circulatory-and-respiratory-systems",
           "https://pmc.ncbi.nlm.nih.gov/articles/PMC7510250/", "https://bionumbers.hms.harvard.edu/bionumber.aspx?id=101731", "https://www.pilatesanytime.com/exercise-view/6225/video/Pilates-Running-by-Amy-Havens"]
IDEA = "Running: el viaje de un glóbulo rojo en 3D realista"
BPM = 80
P = .75
DUR = 76 * P
DROP = (40 * P, 56 * P)
DESTELLO = False
CORTES = (-2, -1, DUR + 1, DUR + 2)
PULSO, CAJA = "latido", "golpe"
SUBIDA = (30 * P, 39 * P)
SACUDIDA = 0
AMBIENTE = (60, 420, [0, 3.6, 5.2, 28.8, 29.3, 30, 42, 43.2, 57], [.02, .02, .30, .34, .0, .40, .36, .02, .02])
_e = [(0, "talones quietos", "tope"), (1, "mira", "gota"), (2, "tensa", "suspiro"), (3, "se acerca la cámara", "barrido"), (4, "llega a la pantorrilla", "aire"), (5, "atraviesa la piel", "splash"), (6, "atraviesa el músculo", "glug"),
      (7, "entra a la vena", "burbuja"), (8, "la sangre flota", "latido"), (9, "se frena", "suspiro"), (10, "válvula cerrada", "tope"), (11, "retrocede", "latido"), (12, "espera", "aire")]
_e += [(b, "la pantorrilla aprieta y abre", "glup") if b % 2 else (b, "la válvula se cierra", "tope") for b in range(13, 21)]
_e += [(21, "entra al corazón", "barrido"), (22, "late", "latido"), (23, "se abre la tricúspide", "glug"), (24, "cruza la válvula", "soplido"), (25, "entre las cuerdas", "latido"), (26, "late", "latido"), (27, "se contrae", "golpe"), (28, "sale hacia el pulmón", "soplido"),
       (29, "aparecen los alvéolos", "aire"), (30, "respira", "aire"), (31, "avanza", "burbuja"), (32, "respira", "aire"), (33, "entra al capilar", "corte"), (34, "toma oxígeno", "tic"), (35, "más rojo", "tic"), (36, "toma oxígeno", "tic"), (37, "rojo vivo", "tic"), (38, "sale", "tic"),
       (40, "se abre la aorta", "drop")]
_e += [(b, "empuje del corazón", "golpe" if b % 2 else "soplido") for b in range(41, 48)] + [(b, "la fibra se contrae", "glug" if b % 2 else "latido") for b in range(48, 56)]
_e += [(56, "sale por la piel", "barrido"), (57, "afuera", "pop"), (58, "baja un talón", "estirar"), (59, "baja el otro", "estirar"), (60, "la pierna se vuelve transparente", "laser")]
_e += [(b, "talón abajo: se estira" if b % 2 else "talón arriba: se acorta", "estirar" if b % 2 else "glug") for b in range(61, 66)]
_e += [(66, "la cadera se hamaca", "resorte"), (67, "para el otro lado", "resorte"), (68, "error", "zap"), (69, "pelvis quieta", "magia"), (70, "solo el tobillo", "estirar"), (71, "solo el tobillo", "estirar"),
       (72, "sonríe", "campana"), (73, "guiño", "gota"), (74, "otra vez", "estirar"), (75, "frena", "tope")]
EVENTOS = [(b * P, q, s) for b, q, s in _e]
CARTELES = [(.3 * P, 3.8 * P, ["SEGUÍ", "ESTA GOTA"]), (8.2 * P, 12.4 * P, ["¿CÓMO VUELVE", "AL CORAZÓN?"]), (13.5 * P, 19.6 * P, ["EL TALÓN", "LA BOMBEA"]), (33.8 * P, 38.4 * P, ["AQUÍ TOMA", "OXÍGENO"]),
            (49 * P, 55.4 * P, ["TU MÚSCULO", "RESPIRA"]), (69.2 * P, 71.8 * P, ["TOBILLO SÍ,", "CADERA NO"])]
CAMARA = [(0, 540, 960, 1), (DUR, 540, 960, 1)]
COLOR = [(255, 92, 84), (255, 214, 120), (255, 214, 120), (150, 226, 255), (150, 226, 255), (150, 245, 150)]
# (desde, hasta, capa, lugar, qué pasa)
NOTAS = [(5.3, 7, "ANATOMÍA", "PANTORRILLA", "Piel, grasa y músculo"), (7.2, 13, "FISIOLOGÍA", "VENA DE LA PIERNA", "Válvula cerrada:\nla sangre no retrocede"), (13, 21, "FISIOLOGÍA", "VENA DE LA PIERNA", "Gemelo y sóleo aprietan:\nla válvula se abre"),
         (21.2, 25, "FISIOLOGÍA", "CORAZÓN DERECHO", "La válvula tricúspide\ndeja pasar la sangre"), (25, 29, "FISIOLOGÍA", "CORAZÓN DERECHO", "Las cuerdas sostienen\nla válvula"),
         (29.2, 33, "FISIOLOGÍA", "PULMÓN", "Alvéolos:\nbolsitas llenas de aire"), (33, 39, "FISIOLOGÍA", "PULMÓN", "Se carga de oxígeno\nen unos 0,25 segundos"), (39.1, 40, "FISIOLOGÍA", "CORAZÓN IZQUIERDO", "Válvula aórtica cerrada"),
         (40, 48, "FISIOLOGÍA", "AORTA", "El corazón la empuja\na todo el cuerpo"), (48.2, 56, "FISIOLOGÍA", "MÚSCULO", "Con oxígeno, la fibra\nproduce más energía"),
         (60.2, 66, "BIOMECÁNICA", "TOBILLO", None), (66.1, 69, "BIOMECÁNICA", "ERROR", "La cadera se hamaca\ncon cada pierna"), (69, 72, "BIOMECÁNICA", "BIEN", "La pelvis queda quieta,\nla pierna trabaja")]
# (desde, hasta, punto señalado, dónde va el nombre, nombre)
FLECHAS = [(5.35, 6.0, (300, 1420), (250, 1620), "GRASA"), (6.25, 6.95, (760, 1330), (640, 1620), "MÚSCULO"), (10.2, 12.9, (300, 1010), (90, 700), "VÁLVULA"), (22, 22.9, (400, 1020), (90, 700), "TRICÚSPIDE"),
           (25, 26.8, (800, 560), (640, 760), "CUERDAS"), (30, 32.6, (330, 1500), (250, 1690), "ALVÉOLO"), (34, 38.6, (650, 1010), (690, 1130), "GLÓBULO ROJO"), (50, 55.4, (330, 1090), (80, 1190), "CAPILAR"), (50, 55.4, (560, 560), (640, 700), "FIBRA")]
CLIP = Path(os.environ.get("VIAJE_CLIP", Path(__file__).resolve().parents[2] / "clips3d" / "viaje.mp4"))
CLIP2 = Path(os.environ.get("BIOMEC_CLIP", Path(__file__).resolve().parents[2] / "clips3d" / "biomec.mp4"))
PUNTOS = json.loads((Path(__file__).resolve().parents[2] / "clips3d" / "biomec.json").read_text())
LETRA = str(Path(__file__).resolve().parents[2] / "fuentes" / "Inter-Black.otf")


def MUSICA(k):
    p = k.p
    ac = [(0, 3, 7), (-4, 0, 3), (-7, -4, 0), (-2, 2, 5)]
    for g in range(76):
        t = g * p
        if g == 39:
            continue
        c = ac[g // 4 % 4]
        dentro, drop = 5 <= g < 56, 40 <= g < 56
        k.pon(t, "latido", 1.25 if drop else 1.0 if dentro else .5)
        k.pon(t + .30 * p, "latido", .75 if drop else .55 if dentro else .25)
        if g % 4 == 0:
            for x in c:
                k.nota(t, x + 9, 4 * p if g != 36 else 2.9 * p, .15 if drop else .11, "colchon")
            k.nota(t, c[0] - 3, 3.6 * p if g != 36 else 2.6 * p, .42 if drop else .26, "tuba")
        if drop:
            for j in range(4):
                k.nota(t + j * p / 4, c[(g + j) % 3] + 9 + 12 * (j % 2), .32, .17)
            k.nota(t, c[0] - 3, .5 * p, .40, "bajo")
            if g % 2:
                k.pon(t, "caja", .55)
            if g % 4 == 2:
                k.nota(t, c[2] - 3, 1.8 * p, .10, "silbido")
        elif 13 <= g < 39 or g >= 57:
            for j in range(2):
                k.nota(t + j * p / 2, c[(g + 2 * j) % 3] + 9 + (12 if 29 <= g < 39 else 0), .5, .12)


@lru_cache(2)
def _carpeta(CLIP):
    """Separa el clip en fotogramas una sola vez, aunque dibujen varios procesos."""
    e = CLIP.stat()
    d = Path(tempfile.gettempdir()) / f"viaje_{e.st_size}_{int(e.st_mtime)}"
    if not (d / "listo").exists():
        tmp = Path(tempfile.mkdtemp(prefix="viaje_"))
        subprocess.run(["ffmpeg", "-v", "error", "-i", str(CLIP), "-vf", "scale=1080:1920:flags=lanczos,unsharp=5:5:0.45:5:5:0", "-q:v", "2", str(tmp / "%05d.jpg")], check=True)
        (tmp / "listo").write_text("ok")
        try:
            tmp.rename(d)
        except OSError:
            pass
    return d


for _c, _n in ((CLIP, 48 * CUADROS), (CLIP2, 9 * CUADROS)):
    if len(list(_carpeta(_c).glob("*.jpg"))) != _n:
        raise SystemExit(f"{_c}: hacen falta {_n} cuadros")


@lru_cache(5)
def _ruido(i):
    return np.random.default_rng(i).normal(0, 2.6, (H, W, 1)).astype(np.float32)


class _Hoja:
    pass


def escena(t, cam, dentro):
    f = min(max(int(t * CUADROS + 1e-3), 0), int(DUR * CUADROS) - 1)
    b = t / P
    n, c = (f, CLIP) if f < 45 * CUADROS else (f - 45 * CUADROS, CLIP2) if f < 54 * CUADROS else (f - 9 * CUADROS, CLIP)      # la biomecánica entra entre el pulso 60 y el 72
    a = np.asarray(Image.open(_carpeta(c) / f"{n + 1:05d}.jpg").convert("RGB"), np.float32)
    for c, col, an in ((7, (70, 8, 8), .22), (21, (60, 6, 6), .22), (29, (150, 80, 70), .30), (33, (120, 50, 44), .25), (39, (30, 2, 2), .3), (48, (90, 14, 10), .22), (56, (90, 14, 10), .2), (57.5, (235, 190, 150), .2), (60, (255, 250, 240), .16), (66, (255, 250, 240), .12), (72, (255, 250, 240), .12)):
        k = max(0, 1 - abs(b - c) / an)
        if k > 0:
            a = a * (1 - k) + np.array(col, np.float32) * k
    l = _Hoja()
    l.a = np.clip(a + _ruido(f * 30 // CUADROS % 5), 0, 255).astype(np.uint8)
    return l


@lru_cache(32)
def _fuente(n):
    return ImageFont.truetype(LETRA, n)


@lru_cache(128)
def _titulo(lineas, col, n):
    """Letras blancas con la palabra clave de color y una sombra suave: se leen sobre cualquier fondo."""
    im = Image.new("RGBA", (W, 330), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    q = 0
    pos = []
    for i, x in enumerate(lineas):
        w = d.textlength(x, font=_fuente(112))
        pos.append(((W - w) / 2, 20 + i * 128, x, col if i else (255, 255, 255)))
    s = Image.new("L", im.size, 0)
    e = ImageDraw.Draw(s)
    for x, y, z, _ in pos:
        e.text((x, y + 6), z, font=_fuente(112), fill=255, stroke_width=10, stroke_fill=255)
    s = np.asarray(s.filter(ImageFilter.GaussianBlur(16)), np.float32)
    im = Image.merge("RGBA", [Image.new("L", im.size, 0)] * 3 + [Image.fromarray(np.clip(s * .95, 0, 225).astype(np.uint8))])
    d = ImageDraw.Draw(im)
    for x, y, z, c in pos:
        if n > q:
            d.text((x, y), z, font=_fuente(112), fill=(*c, 255), stroke_width=5, stroke_fill=(20, 4, 6, 255))
        q += 1
    return np.asarray(im, np.float32)


def _pega(a, im, x, y, k=1.):
    h, w = im.shape[:2]
    x0, y0, x1, y1 = max(x, 0), max(y, 0), min(x + w, W), min(y + h, H)
    z = im[y0 - y:y1 - y, x0 - x:x1 - x]
    al = z[..., 3:] / 255 * k
    a[y0:y1, x0:x1] = (a[y0:y1, x0:x1] * (1 - al) + z[..., :3] * al).astype(np.uint8)


@lru_cache(1)
def _mapa():
    """Silueta para ubicarse: corazón, pulmones y pierna."""
    im = Image.new("RGBA", (150 * 3, 330 * 3), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    e = lambda *q: tuple(3 * v for v in q)
    c = (255, 255, 255, 120)
    s = Image.new("L", im.size, 0); g = ImageDraw.Draw(s)
    g.ellipse(e(56, 8, 94, 50), fill=255)
    g.rounded_rectangle(e(44, 58, 106, 160), 48, fill=255)
    for x in (30, 108):
        g.rounded_rectangle(e(x, 62, x + 13, 170), 20, fill=255)
    for x in (47, 79):
        g.rounded_rectangle(e(x, 140, x + 24, 318), 34, fill=255)
    f = np.asarray(s.filter(ImageFilter.GaussianBlur(3)), np.float32)
    borde = np.clip(np.asarray(s.filter(ImageFilter.MaxFilter(9)), np.float32) - f, 0, 255)
    o = np.zeros((330 * 3, 150 * 3, 4), np.float32)
    o[..., :3] = 255; o[..., 3] = np.maximum(f * .24, borde * .85)
    return np.asarray(Image.fromarray(o.astype(np.uint8)).resize((150, 330), Image.LANCZOS), np.float32)


RUTA = [(5, 91, 252), (12.5, 91, 244), (14, 90, 222), (16, 90, 196), (18, 88, 168), (20, 78, 135), (21, 72, 104), (28, 74, 98), (29, 86, 84), (33, 94, 86), (38, 90, 90), (39, 80, 96), (41, 76, 72), (43, 74, 100), (45, 76, 140), (47, 88, 190), (48, 91, 246), (57, 91, 252)]
CAPA = {"ANATOMÍA": (255, 176, 120), "FISIOLOGÍA": (150, 226, 255), "BIOMECÁNICA": (150, 245, 150)}


def cartel(a, t, carteles):
    b = t / P
    for i, (t0, t1, ls) in enumerate(carteles):
        if t0 <= t < t1:
            k = float(sua(t, t0, .16) * (1 - sua(t, t1 - .18, .18)))
            n = 1 if t < t0 + .22 else 2
            _pega(a, _titulo(tuple(ls), COLOR[i], n), 0, (290 if i in (0,) else 1270) + int(26 * (1 - sua(t, t0, .22))), k)
    if 5.4 < b < 57:
        k = float(sua(b, 5.4, .6) * (1 - sua(b, 56.3, .6)))
        m = _mapa()
        x, y = 66, 236
        _pega(a, m, x, y, k)
        xs, px, py = zip(*RUTA)
        cx, cy = x + float(np.interp(b, xs, px)), y + float(np.interp(b, xs, py))
        ox = float(np.interp(b, [34, 37.5, 51, 56], [0, 1, 1, .2]))
        col = np.array((150, 20, 40)) * (1 - ox) + np.array((255, 50, 40)) * ox
        g = 40
        Y, X = np.mgrid[-g:g + 1, -g:g + 1]
        r = np.hypot(X, Y)
        lat = 1 + .35 * math.exp(-(b % 1) * 5)
        im = np.zeros((2 * g + 1, 2 * g + 1, 4), np.float32)
        im[..., :3] = np.where((r < 10 * lat - 3)[..., None], col, (255, 236, 226))
        im[..., 3] = 255 * np.clip(10 * lat - r + .5, 0, 1) + 130 * np.exp(-(r / (15 * lat)) ** 2) * (r >= 10 * lat)
        _pega(a, im, int(cx) - g, int(cy) - g, k)
    q = PUNTOS[min(max(int((b - 60) * P * 60 + 1e-3), 0), 539)] if 60 <= b < 72 else None
    if q:
        _biomecanica(a, b, q)
    for b0, b1, capa, lugar, que in NOTAS:
        if b0 <= b < b1:
            k = float(sua(b, b0, .3) * (1 - sua(b, b1 - .15, .15)))
            if que is None:
                que = "Talón abajo:\nel gemelo se estira" if q["k"] > .5 else "Talón arriba:\nel gemelo se acorta"
            _pega(a, _nota(capa, lugar, que), 226 if b < 58 else 52, 232, k)
    for b0, b1, z, w, x in FLECHAS:
        if b0 <= b < b1:
            _flecha(a, z, w, x, float(sua(b, b0, .3) * (1 - sua(b, b1 - .15, .15))))


@lru_cache(64)
def _nota(capa, lugar, que):
    """Ficha de análisis: capa, lugar del cuerpo y qué está pasando."""
    im = Image.new("L", (820, 270), 0)
    d = ImageDraw.Draw(im)
    f1, f2, f3 = _fuente(38), _fuente(50), _fuente(42)
    ys = [(8, capa, f1), (52, lugar, f2)] + [(118 + 52 * i, x, f3) for i, x in enumerate(que.split("\n"))]
    for y, x, f in ys:
        d.text((14, y), x, font=f, fill=255, stroke_width=7, stroke_fill=255)
    s = np.asarray(im.filter(ImageFilter.GaussianBlur(9)), np.float32)
    im = Image.merge("RGBA", [Image.new("L", im.size, 0)] * 3 + [Image.fromarray(np.clip(s * 1.1, 0, 235).astype(np.uint8))])
    d = ImageDraw.Draw(im)
    c = CAPA[capa]
    col = {"ERROR": (255, 104, 92), "BIEN": (150, 245, 150)}.get(lugar, (255, 255, 255))
    for (y, x, f), e in zip(ys, [c, col, (255, 244, 236), (255, 244, 236)]):
        d.text((14, y), x, font=f, fill=(*e, 255), stroke_width=2, stroke_fill=(20, 6, 8, 255))
    return np.asarray(im, np.float32)


def _capa(a, dibuja, k, caja):
    """Dibuja líneas suaves (al doble de tamaño y achicadas) sobre un pedazo del cuadro."""
    x0, y0, x1, y1 = [int(v) for v in (max(caja[0], 0), max(caja[1], 0), min(caja[2], W), min(caja[3], H))]
    if x1 - x0 < 4 or y1 - y0 < 4:
        return
    im = Image.new("RGBA", ((x1 - x0) * 2, (y1 - y0) * 2), (0, 0, 0, 0))
    dibuja(ImageDraw.Draw(im), lambda x, y: ((x - x0) * 2, (y - y0) * 2))
    _pega(a, np.asarray(im.resize((x1 - x0, y1 - y0), Image.BOX), np.float32), x0, y0, k)


def _flecha(a, z, w, x, k=1., c=(255, 255, 255)):
    """Nombre con una línea fina que llega hasta lo que señala."""
    f = _fuente(44)
    n = f.getlength(x)
    q = (w[0] + n / 2, w[1] + (54 if z[1] > w[1] else -6))

    def dib(d, m):
        for g, e in ((10, (20, 6, 8, 190)), (5, (*c, 255))):
            d.line([m(*q), m(*z)], fill=e, width=g)
        X, Y = m(*z)
        d.ellipse([X - 17, Y - 17, X + 17, Y + 17], fill=(20, 6, 8, 200)); d.ellipse([X - 12, Y - 12, X + 12, Y + 12], fill=(*c, 255))
    _capa(a, dib, k, (min(q[0], z[0]) - 20, min(q[1], z[1]) - 20, max(q[0], z[0]) + 20, max(q[1], z[1]) + 20))
    _pega(a, _chico(x, c), int(w[0]) - 14, int(w[1]) - 14, k)


@lru_cache(64)
def _chico(x, c, n=44):
    f = _fuente(n)
    s = Image.new("L", (int(f.getlength(x)) + 34, n + 44), 0)
    ImageDraw.Draw(s).text((14, 14), x, font=f, fill=255, stroke_width=7, stroke_fill=255)
    s = np.asarray(s.filter(ImageFilter.GaussianBlur(7)), np.float32)
    im = Image.merge("RGBA", [Image.new("L", s.shape[::-1], 0)] * 3 + [Image.fromarray(np.clip(s * 1.1, 0, 235).astype(np.uint8))])
    ImageDraw.Draw(im).text((14, 14), x, font=f, fill=(*c, 255), stroke_width=2, stroke_fill=(20, 6, 8, 255))
    return np.asarray(im, np.float32)


def _biomecanica(a, b, q):
    px = lambda n: (q[n][0] * W, q[n][1] * H)
    if b < 66:
        k = float(sua(b, 60.3, .5))
        for n, w, x, c in (("gem", (60, 1040), "GEMELO", (255, 150, 130)), ("sol", (330, 1130), "SÓLEO", (255, 150, 130)), ("aq", (550, 1080), "TENDÓN DE AQUILES", (255, 236, 200))):
            _flecha(a, px(n), w, x, k, c)
        # ángulo del tobillo, entre la tibia y el pie
        T, R_, D = px("tob"), px("rod"), px("dedos")
        a1, a2 = math.degrees(math.atan2(R_[1] - T[1], R_[0] - T[0])) % 360, math.degrees(math.atan2(D[1] - T[1], D[0] - T[0])) % 360

        def dib(d, m):
            for g, e in ((18, (10, 30, 14, 170)), (9, (150, 245, 150, 255))):
                for z, L in ((R_, 210), (D, 190)):
                    n = math.dist(T, z)
                    d.line([m(*T), m(T[0] + (z[0] - T[0]) * L / n, T[1] + (z[1] - T[1]) * L / n)], fill=e, width=g)
                X, Y = m(*T)
                d.arc([X - 220, Y - 220, X + 220, Y + 220], a1, a2, fill=e, width=g)
        _capa(a, dib, k, (T[0] - 230, T[1] - 230, T[0] + 230, T[1] + 230))
        am = math.radians((a1 + ((a2 - a1) % 360) / 2))
        x = "%d°" % round(q["ang"])
        _pega(a, _chico(x, (150, 245, 150), 60), int(T[0] + 178 * math.cos(am) - 70), int(T[1] + 165 * math.sin(am) - 50), k)
    else:
        A, B = px("ca"), px("cb")
        mal = b < 69
        c = (255, 92, 80) if mal else (150, 245, 150)
        u = np.subtract(B, A); u = u / np.linalg.norm(u) * 70
        k = float(sua(b, 66.2, .4))

        def dib(d, m):
            for g, e in ((22, (20, 6, 8, 180)), (11, (*c, 255))):
                d.line([m(A[0] - u[0], A[1] - u[1]), m(B[0] + u[0], B[1] + u[1])], fill=e, width=g)
            for z in (A, B):
                X, Y = m(*z)
                d.ellipse([X - 26, Y - 26, X + 26, Y + 26], fill=(255, 255, 255, 255), outline=(*c, 255), width=9)
        _capa(a, dib, k, (min(A[0], B[0]) - 100, min(A[1], B[1]) - 100, max(A[0], B[0]) + 100, max(A[1], B[1]) + 100))
        _pega(a, _chico("PELVIS", c, 46), int(A[0] - 150), int(A[1] + 40), k)
