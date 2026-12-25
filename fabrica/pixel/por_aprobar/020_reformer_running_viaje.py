"""Running en reformer: el viaje de un glóbulo rojo en 3D realista. Las imágenes salen de fabrica/viaje3d.py (clip en fabrica/clips3d/viaje.mp4)."""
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
DUR = 64 * P
DROP = (40 * P, 56 * P)
DESTELLO = False
CORTES = (-2, -1, DUR + 1, DUR + 2)
PULSO, CAJA = "latido", "golpe"
SUBIDA = (30 * P, 39 * P)
SACUDIDA = 0
AMBIENTE = (60, 420, [0, 3.6, 5.2, 28.8, 29.3, 30, 42, 43.2, 48], [.02, .02, .30, .34, .0, .40, .36, .02, .02])
_e = [(0, "talones quietos", "tope"), (1, "mira", "gota"), (2, "tensa", "suspiro"), (3, "se acerca la cámara", "barrido"), (4, "llega a la pantorrilla", "aire"), (5, "atraviesa la piel", "splash"), (6, "atraviesa el músculo", "glug"),
      (7, "entra a la vena", "burbuja"), (8, "la sangre flota", "latido"), (9, "se frena", "suspiro"), (10, "válvula cerrada", "tope"), (11, "retrocede", "latido"), (12, "espera", "aire")]
_e += [(b, "la pantorrilla aprieta y abre", "glup") if b % 2 else (b, "la válvula se cierra", "tope") for b in range(13, 21)]
_e += [(21, "entra al corazón", "barrido"), (22, "late", "latido"), (23, "se abre la tricúspide", "glug"), (24, "cruza la válvula", "soplido"), (25, "entre las cuerdas", "latido"), (26, "late", "latido"), (27, "se contrae", "golpe"), (28, "sale hacia el pulmón", "soplido"),
       (29, "aparecen los alvéolos", "aire"), (30, "respira", "aire"), (31, "avanza", "burbuja"), (32, "respira", "aire"), (33, "entra al capilar", "corte"), (34, "toma oxígeno", "tic"), (35, "más rojo", "tic"), (36, "toma oxígeno", "tic"), (37, "rojo vivo", "tic"), (38, "sale", "tic"),
       (40, "se abre la aorta", "drop")]
_e += [(b, "empuje del corazón", "golpe" if b % 2 else "soplido") for b in range(41, 48)] + [(b, "la fibra se contrae", "glug" if b % 2 else "latido") for b in range(48, 56)]
_e += [(56, "sale por la piel", "barrido"), (57, "afuera", "pop"), (58, "baja un talón", "estirar"), (59, "baja el otro", "estirar"), (60, "sonríe", "campana"), (61, "guiño", "gota"), (62, "otra vez", "estirar"), (63, "frena", "tope")]
EVENTOS = [(b * P, q, s) for b, q, s in _e]
CARTELES = [(.3 * P, 3.8 * P, ["SEGUÍ", "ESTA GOTA"]), (8.2 * P, 12.4 * P, ["¿CÓMO SUBE", "LA SANGRE?"]), (13.5 * P, 19.6 * P, ["EL TALÓN", "LA BOMBEA"]), (33.8 * P, 38.4 * P, ["AQUÍ TOMA", "OXÍGENO"]),
            (41 * P, 46.8 * P, ["¡A TODO", "EL CUERPO!"]), (49 * P, 55.4 * P, ["TU MÚSCULO", "RESPIRA"])]
CAMARA = [(0, 540, 960, 1), (DUR, 540, 960, 1)]
COLOR = [(255, 92, 84), (255, 214, 120), (255, 214, 120), (150, 226, 255), (255, 92, 84), (150, 226, 255)]
LUGAR = [(7, 21, "VENA DE LA PIERNA"), (21, 29, "CORAZÓN DERECHO"), (29, 39, "PULMÓN"), (39, 40, "CORAZÓN IZQUIERDO"), (40, 48, "AORTA"), (48, 56, "MÚSCULO")]
CLIP = Path(os.environ.get("VIAJE_CLIP", Path(__file__).resolve().parents[2] / "clips3d" / "viaje.mp4"))
LETRA = str(Path(__file__).resolve().parents[2] / "fuentes" / "Inter-Black.otf")


def MUSICA(k):
    p = k.p
    ac = [(0, 3, 7), (-4, 0, 3), (-7, -4, 0), (-2, 2, 5)]
    for g in range(64):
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


@lru_cache(1)
def _carpeta():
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


_carpeta()


@lru_cache(5)
def _ruido(i):
    return np.random.default_rng(i).normal(0, 2.6, (H, W, 1)).astype(np.float32)


class _Hoja:
    pass


def escena(t, cam, dentro):
    f = min(max(int(t * 30 + 1e-3), 0), int(DUR * 30) - 1)
    a = np.asarray(Image.open(_carpeta() / f"{f + 1:05d}.jpg").convert("RGB"), np.float32)
    b = t / P
    for c, col, an in ((7, (70, 8, 8), .22), (21, (60, 6, 6), .22), (29, (150, 80, 70), .30), (33, (120, 50, 44), .25), (39, (30, 2, 2), .3), (48, (90, 14, 10), .22), (56, (90, 14, 10), .2), (57.5, (235, 190, 150), .2)):
        k = max(0, 1 - abs(b - c) / an)
        if k > 0:
            a = a * (1 - k) + np.array(col, np.float32) * k
    l = _Hoja()
    l.a = np.clip(a + _ruido(f % 5), 0, 255).astype(np.uint8)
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
    for b0, b1, x in LUGAR:
        if b0 <= b < b1:
            k = float(sua(b, b0 + .15, .35) * (1 - sua(b, b1 - .2, .2)))
            _pega(a, _rotulo(x), 236, 262, k)


@lru_cache(8)
def _rotulo(x):
    f = _fuente(40)
    w = int(f.getlength(x)) + 60
    s = Image.new("L", (w, 90), 0)
    ImageDraw.Draw(s).text((14, 18), x, font=f, fill=255, stroke_width=6, stroke_fill=255)
    s = s.filter(ImageFilter.GaussianBlur(8))
    im = Image.merge("RGBA", [Image.new("L", s.size, 0)] * 3 + [s])
    d = ImageDraw.Draw(im)
    d.text((14, 18), x, font=f, fill=(255, 244, 236, 255))
    return np.asarray(im, np.float32)
