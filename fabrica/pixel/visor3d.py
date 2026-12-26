"""Lo que va encima de los viajes 3D: carteles, fichas de las tres capas, nombres con línea, ángulos y mapa del cuerpo.

El tema define P, DUR, CLIP3D (nombre en fabrica/clips3d), CARTELES, COLOR, NOTAS, FLECHAS, CORTES3D y, si quiere, RUTA y medidas(a, b, q),
y termina con  escena, cartel = visor3d.armar(globals())
"""
import json
import math
import os
import subprocess
import tempfile
from functools import lru_cache
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

W, H = 1080, 1920
CARPETA = Path(__file__).resolve().parents[1] / "clips3d"
LETRA = str(Path(__file__).resolve().parents[1] / "fuentes" / "Inter-Black.otf")
CAPA = {"ANATOMÍA": (255, 176, 120), "FISIOLOGÍA": (150, 226, 255), "BIOMECÁNICA": (150, 245, 150)}
ROJO, VERDE, CREMA = (255, 104, 92), (150, 245, 150), (255, 236, 200)


def sua(t, a, d):
    x = min(max((t - a) / d, 0), 1)
    return x * x * (3 - 2 * x)


@lru_cache(4)
def _cuadros(ruta):
    """Separa el clip en fotogramas una sola vez, aunque dibujen varios procesos."""
    e = Path(ruta).stat()
    d = Path(tempfile.gettempdir()) / f"viaje_{e.st_size}_{int(e.st_mtime)}"
    if not (d / "listo").exists():
        tmp = Path(tempfile.mkdtemp(prefix="viaje_"))
        subprocess.run(["ffmpeg", "-v", "error", "-i", str(ruta), "-vf", "scale=1080:1920:flags=lanczos,unsharp=5:5:0.45:5:5:0", "-q:v", "2", str(tmp / "%05d.jpg")], check=True)
        (tmp / "listo").write_text("ok")
        try:
            tmp.rename(d)
        except OSError:
            pass
    return d


@lru_cache(5)
def _grano(i):
    return np.random.default_rng(i).normal(0, 2.4, (H, W, 1)).astype(np.float32)


@lru_cache(64)
def fuente(n):
    return ImageFont.truetype(LETRA, n)


def pega(a, im, x, y, k=1.):
    h, w = im.shape[:2]
    x0, y0, x1, y1 = max(x, 0), max(y, 0), min(x + w, W), min(y + h, H)
    if x1 <= x0 or y1 <= y0 or k <= 0:
        return
    z = im[y0 - y:y1 - y, x0 - x:x1 - x]
    al = z[..., 3:] / 255 * k
    a[y0:y1, x0:x1] = (a[y0:y1, x0:x1] * (1 - al) + z[..., :3] * al).astype(np.uint8)


def _sombra(L, r, g=1.1):
    s = np.asarray(L.filter(ImageFilter.GaussianBlur(r)), np.float32)
    return Image.merge("RGBA", [Image.new("L", L.size, 0)] * 3 + [Image.fromarray(np.clip(s * g, 0, 235).astype(np.uint8))])


@lru_cache(200)
def _palabra(x, c, n):
    f = fuente(n)
    L = Image.new("L", (int(f.getlength(x)) + 90, n + 90), 0)
    ImageDraw.Draw(L).text((45, 34), x, font=f, fill=255, stroke_width=11, stroke_fill=255)
    im = _sombra(L, 13, 1.15)
    ImageDraw.Draw(im).text((45, 28), x, font=f, fill=(*c, 255), stroke_width=6, stroke_fill=(18, 6, 10, 255))
    return im


def titulo(a, t, t0, t1, lineas, col, y):
    """Cada palabra entra con un salto; la última línea va en color."""
    k = 1 - sua(t, t1 - .16, .16)
    i = 0
    for r, x in enumerate(lineas):
        n = 116
        f = fuente(n)
        while f.getlength(x) > W - 110:
            n -= 4; f = fuente(n)
        px = (W - f.getlength(x)) / 2
        for p in x.split():
            dt = t - t0 - .11 * i
            i += 1
            if dt > 0:
                e = 1 + .35 * math.exp(-dt * 11) * math.cos(dt * 26) - .45 * math.exp(-dt * 30)
                im = _palabra(p, col if r == len(lineas) - 1 else (255, 255, 255), n)
                m = im if abs(e - 1) < .004 else im.resize((max(2, int(im.width * e)), max(2, int(im.height * e))), Image.BICUBIC)
                q = f.getlength(p)
                pega(a, np.asarray(m, np.float32), int(px + q / 2 - m.width / 2), int(y + r * 130 + 70 - m.height / 2), k)
            px += f.getlength(p + " ")


@lru_cache(64)
def _ficha(capa, lugar, que, col):
    L = Image.new("L", (980, 300), 0)
    d = ImageDraw.Draw(L)
    ys = [(8, capa, fuente(40)), (56, lugar, fuente(56))] + [(130 + 56 * i, x, fuente(46)) for i, x in enumerate(que.split("\n"))]
    for y, x, f in ys:
        d.text((40, y), x, font=f, fill=255, stroke_width=8, stroke_fill=255)
    im = _sombra(L, 10)
    d = ImageDraw.Draw(im)
    d.rounded_rectangle([12, 14, 21, ys[-1][0] + 50], 4, fill=(*CAPA[capa], 255))
    for (y, x, f), e in zip(ys, [CAPA[capa], col, (255, 244, 236), (255, 244, 236)]):
        d.text((40, y), x, font=f, fill=(*e, 255), stroke_width=2, stroke_fill=(20, 6, 8, 255))
    return np.asarray(im, np.float32)


@lru_cache(300)
def chico(x, c, n=44):
    f = fuente(n)
    L = Image.new("L", (int(f.getlength(x)) + 34, n + 44), 0)
    ImageDraw.Draw(L).text((14, 14), x, font=f, fill=255, stroke_width=7, stroke_fill=255)
    im = _sombra(L, 7)
    ImageDraw.Draw(im).text((14, 14), x, font=f, fill=(*c, 255), stroke_width=2, stroke_fill=(20, 6, 8, 255))
    return np.asarray(im, np.float32)


def capa(a, dibuja, k, caja):
    """Líneas suaves (al doble y achicadas) sobre un pedazo del cuadro."""
    x0, y0, x1, y1 = [int(v) for v in (max(caja[0], 0), max(caja[1], 0), min(caja[2], W), min(caja[3], H))]
    if x1 - x0 < 4 or y1 - y0 < 4:
        return
    im = Image.new("RGBA", ((x1 - x0) * 2, (y1 - y0) * 2), (0, 0, 0, 0))
    dibuja(ImageDraw.Draw(im), lambda x, y: ((x - x0) * 2, (y - y0) * 2))
    pega(a, np.asarray(im.resize((x1 - x0, y1 - y0), Image.BOX), np.float32), x0, y0, k)


def px(p):
    return p[0] * W, p[1] * H


def flecha(a, z, w, x, k=1., c=(255, 255, 255)):
    """Nombre x en w con una línea fina hasta el punto z."""
    f = fuente(46)
    n = f.getlength(x)
    q = (min(max(z[0], w[0] + 20), w[0] + n - 20), w[1] + (58 if z[1] > w[1] else -6))

    def dib(d, m):
        for g, e in ((11, (20, 6, 8, 190)), (5, (*c, 255))):
            d.line([m(*q), m(*z)], fill=e, width=g)
        X, Y = m(*z)
        d.ellipse([X - 18, Y - 18, X + 18, Y + 18], fill=(20, 6, 8, 200)); d.ellipse([X - 12, Y - 12, X + 12, Y + 12], fill=(*c, 255))
    capa(a, dib, k, (min(q[0], z[0]) - 20, min(q[1], z[1]) - 20, max(q[0], z[0]) + 20, max(q[1], z[1]) + 20))
    pega(a, chico(x, c, 46), int(w[0]) - 14, int(w[1]) - 14, k)


def linea(a, pts, c, k=1., g=11, puntas=True, guion=False):
    xs, ys = zip(*pts)

    def dib(d, m):
        q = [m(*p) for p in pts]
        for w, e in ((2 * g + 10, (20, 6, 8, 170)), (2 * g, (*c, 255))):
            if guion:
                for i in range(0, len(q) - 1, 2):
                    d.line([q[i], q[i + 1]], fill=e, width=w)
            else:
                d.line(q, fill=e, width=w, joint="curve")
        for X, Y in ((q[0], q[-1]) if puntas else ()):
            d.ellipse([X - 2 * g - 4, Y - 2 * g - 4, X + 2 * g + 4, Y + 2 * g + 4], fill=(255, 255, 255, 255), outline=(*c, 255), width=8)
    capa(a, dib, k, (min(xs) - 40, min(ys) - 40, max(xs) + 40, max(ys) + 40))


def tira(a, p0, p1, c, k=1., g=12):
    """Flecha con punta de p0 a p1 (fuerza o sentido del movimiento)."""
    v = np.subtract(p1, p0); L = float(np.hypot(*v))
    if L < 8:
        return
    v = v / L; n = np.array((-v[1], v[0])); b = np.array(p1) - v * 42

    def dib(d, m):
        for e, h in (((20, 6, 8, 180), 7), ((*c, 255), 0)):
            d.line([m(*p0), m(*b)], fill=e, width=int(2 * g + 2 * h))
            d.polygon([m(*(np.array(p1) + v * h * 1.6)), m(*(b + n * (34 + h) - v * h * .6)), m(*(b - n * (34 + h) - v * h * .6))], fill=e)
    capa(a, dib, k, (min(p0[0], p1[0]) - 60, min(p0[1], p1[1]) - 60, max(p0[0], p1[0]) + 60, max(p0[1], p1[1]) + 60))


def angulo(a, T, A, B, x, c, k=1., r=120, lados=(190, 190)):
    """Ángulo entre TA y TB con su arco y el número."""
    a1, a2 = (math.degrees(math.atan2(z[1] - T[1], z[0] - T[0])) % 360 for z in (A, B))
    if (a2 - a1) % 360 > 180:
        a1, a2 = a2, a1

    def dib(d, m):
        for g, e in ((18, (10, 30, 14, 170)), (9, (*c, 255))):
            for z, L in zip((A, B), lados):
                n = math.dist(T, z) + 1e-6
                d.line([m(*T), m(T[0] + (z[0] - T[0]) * L / n, T[1] + (z[1] - T[1]) * L / n)], fill=e, width=g)
            X, Y = m(*T)
            d.arc([X - 2 * r, Y - 2 * r, X + 2 * r, Y + 2 * r], a1, a1 + (a2 - a1) % 360, fill=e, width=g)
    R = max(max(lados), r) + 30
    capa(a, dib, k, (T[0] - R, T[1] - R, T[0] + R, T[1] + R))
    am = math.radians(a1 + ((a2 - a1) % 360) / 2)
    im = chico(x, c, 62)
    pega(a, im, int(T[0] + (r + 82) * math.cos(am) - im.shape[1] / 2), int(T[1] + (r + 68) * math.sin(am) - im.shape[0] / 2), k)


@lru_cache(1)
def _mapa():
    """Silueta para ubicarse."""
    im = Image.new("L", (450, 990), 0)
    g = ImageDraw.Draw(im)
    e = lambda *q: tuple(3 * v for v in q)
    g.ellipse(e(56, 8, 94, 50), fill=255)
    g.rounded_rectangle(e(44, 58, 106, 160), 48, fill=255)
    for x in (30, 108):
        g.rounded_rectangle(e(x, 62, x + 13, 170), 20, fill=255)
    for x in (47, 79):
        g.rounded_rectangle(e(x, 140, x + 24, 318), 34, fill=255)
    f = np.asarray(im.filter(ImageFilter.GaussianBlur(3)), np.float32)
    borde = np.clip(np.asarray(im.filter(ImageFilter.MaxFilter(9)), np.float32) - f, 0, 255)
    o = np.zeros((990, 450, 4), np.float32)
    o[..., :3] = 255; o[..., 3] = np.maximum(f * .24, borde * .85)
    return np.asarray(Image.fromarray(o.astype(np.uint8)).resize((150, 330), Image.LANCZOS), np.float32)


def punto_mapa(a, b, ruta, col, k):
    x, y = 60, 236
    pega(a, _mapa(), x, y, k)
    xs, qx, qy = zip(*ruta)
    cx, cy = x + float(np.interp(b, xs, qx)), y + float(np.interp(b, xs, qy))
    g = 40
    Y, X = np.mgrid[-g:g + 1, -g:g + 1]
    r = np.hypot(X, Y)
    lat = 1 + .35 * math.exp(-(b % 1) * 5)
    im = np.zeros((2 * g + 1, 2 * g + 1, 4), np.float32)
    im[..., :3] = np.where((r < 10 * lat - 3)[..., None], col, (255, 246, 236))
    im[..., 3] = 255 * np.clip(10 * lat - r + .5, 0, 1) + 130 * np.exp(-(r / (15 * lat)) ** 2) * (r >= 10 * lat)
    pega(a, im, int(cx) - g, int(cy) - g, k)


class _Hoja:
    pass


def armar(m):
    """Devuelve escena(t, cam, dentro) y cartel(a, t, carteles) para el motor."""
    P, DUR = m["P"], m["DUR"]
    clip = os.environ.get("CLIP_" + m["CLIP3D"].upper(), str(CARPETA / (m["CLIP3D"] + ".mp4")))
    json_ = CARPETA / (m["CLIP3D"] + ".json")
    puntos = json.loads(json_.read_text()) if json_.exists() else []
    fps = m.get("CUADROS", 30)
    total = round(DUR * fps)
    hay = len(list(_cuadros(clip).glob("*.jpg")))
    if hay != total:
        raise SystemExit(f"{clip}: tiene {hay} cuadros y hacen falta {total}")
    saltos = m.get("SALTOS", ())                             # pulsos en los que la imagen da un golpe de acercamiento

    def escena(t, cam, dentro):
        f = min(max(int(t * fps + 1e-3), 0), total - 1)
        b = t / P
        im = Image.open(_cuadros(clip) / f"{f + 1:05d}.jpg").convert("RGB")
        z = max([math.exp(-(b - s) * 3.4) for s in saltos if 0 <= b - s < 2] + [0]) * m.get("FUERZA", .05)
        if z > .002:
            w, h = W / (1 + z), H / (1 + z)
            im = im.resize((W, H), Image.BILINEAR, ((W - w) / 2, (H - h) / 2, (W + w) / 2, (H + h) / 2))
        a = np.asarray(im, np.float32)
        for c, col, an in m["CORTES3D"]:
            k = .8 * max(0, 1 - abs(b - c) / an)
            if k > 0:
                a = a * (1 - k) + np.array(col, np.float32) * k
        l = _Hoja()
        l.a = np.clip(a + _grano(f * 30 // fps % 5), 0, 255).astype(np.uint8)
        return l

    def cartel(a, t, carteles):
        b = t / P
        q = puntos[min(int(t * 60 + 1e-3), len(puntos) - 1)] if puntos else {}
        if q and "medidas" in m:
            m["medidas"](a, b, q)
        if m.get("RUTA"):
            r = m["RUTA"]
            k = sua(b, r[0][0], .6) * (1 - sua(b, r[-1][0] - .5, .5))
            if k > 0:
                punto_mapa(a, b, r, np.array(m["PUNTO"](b), float), k)
        for b0, b1, cp, lugar, que, *alto in m["NOTAS"]:
            if b0 <= b < b1:
                k = sua(b, b0, .3) * (1 - sua(b, b1 - .15, .15))
                que = que(q) if callable(que) else que
                col = ROJO if lugar.startswith("ERROR") else VERDE if lugar.startswith("BIEN") else (255, 255, 255)
                mapa = m.get("RUTA") and m["RUTA"][0][0] <= b < m["RUTA"][-1][0]
                pega(a, _ficha(cp, lugar, que, col), (210 if mapa else 46) - int(40 * (1 - sua(b, b0, .3))), alto[0] if alto else 232, k)
        for b0, b1, z, w, x in m["FLECHAS"]:
            if b0 <= b < b1:
                flecha(a, z, w, x, sua(b, b0, .3) * (1 - sua(b, b1 - .15, .15)))
        for i, (t0, t1, ls) in enumerate(carteles):
            if t0 <= t < t1:
                titulo(a, t, t0, t1, ls, m["COLOR"][i], m.get("ALTURA", {}).get(i, 1290))
    return escena, cartel
