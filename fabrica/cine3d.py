"""Piezas comunes de los viajes 3D nuevos: poses del reformer, correas, cuerpo de cristal, túneles con ramas y puntos en pantalla.

Cada video es un archivo viaje_NNN.py con BPM, PULSOS, tomar(b) y, si dibuja medidas encima, puntos(b).
Uso de esos archivos: python viaje_021.py CARPETA --cuadros 0:1200:20 [--ancho 1080 --alto 1920 --muestras 16]
                      python viaje_021.py CARPETA --puntos      escribe la posición en pantalla de lo que se señala
"""
import argparse
import json
import math
from functools import lru_cache
from pathlib import Path

import numpy as np

import biomec3d as BM
import formas3d as F
import sala3d as SA
import viaje3d as V
from formas3d import cable, esfera, ruido, tri  # noqa: F401
from viaje3d import mez, sua, tramo

v3 = lambda *q: np.array(q, float)


def uni(v):
    v = np.asarray(v, float)
    return v / np.linalg.norm(v)


def onda(b, a, d, c, e):
    """Sube entre a y a+d y baja entre c y c+e."""
    return float(sua(b, a, d) * (1 - sua(b, c, e)))


# ---------- Poses ----------
def pierna_aire(h, a1, a2, abre=0., punta=62., l1=.43, l2=.41):
    """Pierna en el aire: a1 y a2 son los rumbos del muslo y de la tibia en grados (0 hacia la barra, 90 hacia el techo)."""
    s = 1 if h[1] > 0 else -1
    d = lambda a: v3(math.cos(math.radians(a)) * math.cos(abre), s * math.sin(abre), math.sin(math.radians(a)) * math.cos(abre))
    r = h + l1 * d(a1)
    t = r + l2 * d(a2)
    return pie(dict(h=h, r=r, t=t, k=.35), punta)


def pie(z, punta):
    """Agrega el pie. punta: 0 en ángulo recto, 90 estirado del todo."""
    e = uni(z["t"] - z["r"])
    nn = uni((e[2], 0, -e[0]))
    f = math.radians(punta)
    p, su = math.sin(f) * e - math.cos(f) * nn, math.cos(f) * e + math.sin(f) * nn
    z.update(e=e, nn=nn, tal=z["t"] + .052 * uni(su * .9 - p * .45), bola=z["t"] + .152 * uni(p + su * .10), ded=z["t"] + .152 * uni(p + su * .10) + .058 * uni(p - su * .15))
    return z


def brazo_libre(ho, co, u2, s):
    """Codo dado y rumbo del antebrazo: la palma mira hacia abajo cuando el brazo va a lo largo del cuerpo."""
    u2 = uni(u2)
    mu = co + .2185 * u2
    n = uni((u2[2] + 1e-6, 0, -u2[0]))
    return ho, co, mu, u2, n


def correas(E, q, lados=(-1, 1)):
    """Sogas desde la polea de la cabecera hasta una manija que abraza la palma."""
    ps, ms = [], []
    for s in lados:
        ho, co, mu, u, n = q["bz"][s]
        n = uni(n - u * (u @ n))
        l = np.cross(n, u)
        c = mu + u * .058 + n * .004
        w = np.linspace(0, 2 * np.pi, 50)
        # manija: cinta ovalada alrededor de la palma
        x, y = .056 * np.cos(w), .0245 * np.sin(w)
        P = c + x[:, None] * l + y[:, None] * n
        T = np.gradient(P, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True)
        N = np.cross(T, u)
        g = np.linspace(0, 2 * np.pi, 13)
        q2 = P[:, None] + (.013 * np.cos(g))[None, :, None] * u + (.0032 * np.sin(g))[None, :, None] * N[:, None]
        ms.append((q2.reshape(-1, 3), tri(50, 13)))
        a, b = c - n * .026, v3(-1.56, s * .36, .94)
        t = np.linspace(0, 1, 60)[:, None]
        d = a + (b - a) * t + v3(0, 0, -.02) * np.sin(np.pi * t)
        ps.append(cable(d, .0052, 12)[::2])
    E.malla("sogas", *SA.junta(ps), E.m("soga", lambda: V.liso("soga", (.62, .56, .44), .85, tela=.4, relieve=.5, escala=420.)))
    E.malla("manijas", *SA.junta(ms), E.m("manija", lambda: V.liso("manija", tuple(SA.COLOR["media"]), .8, tela=.6, relieve=.3, escala=400.)))


def luces(E, k=1.):
    E.foco("vent", (-.6, 1.95, 1.9), 95 * k, (.86, .93, 1.), 1.7, (.2, 0, .7), "AREA")
    E.foco("clave", (-1.6, -2.6, 3.0), 120 * k, (1., .88, .74), 1.2, (.5, 0, .8), "AREA")
    E.foco("canto", (2.6, .9, 2.2), 60 * k, (1., .74, .52), .6, (.8, 0, .9), "AREA")


class Cristal:
    """Vuelve transparentes las piezas elegidas de lo que dibuja la sala; las de `fuera` no se dibujan."""
    def __init__(self, E, vidrio=(), fuera=(), tono="vidrio"):
        self.E, self.v, self.f, self.tono = E, tuple(vidrio), tuple(fuera), tono

    def __getattr__(self, k):
        return getattr(self.E, k)

    def malla(self, k, P, ix, m, U=None, C=None):
        if k in self.f:
            return None
        if k in self.v:
            return self.E.malla("vid_" + k, P, ix, self.E.m(self.tono, lambda: cristal(self.tono)))
        return self.E.malla(k, P, ix, m, U, C)


def cristal(nombre, col=(1., .46, .16), borde=.62):
    q = V.Nodos(nombre)
    k = q.rampa(q("LayerWeight", 1, Blend=.30), .30, 1., .035, borde)
    b = q.b.inputs
    b["Base Color"].default_value, b["Roughness"].default_value, b["Coat Weight"].default_value = (*col, 1), .25, 1.
    b["Emission Color"].default_value, b["Emission Strength"].default_value = (*col, 1), .25
    return q.fin(q("MixShader", i0=k, i1=q("BsdfTransparent", Color=(1., .97, .94)), i2=q.b.outputs[0]), (0, 0, 0), 0)


def marco_cabeza(q, giro=0.):
    """Centro, ejes (de lado, hacia arriba, hacia la cara) y tamaño de la cabeza, iguales a los de sala3d.cabeza."""
    al = q.get("alza", 0.)
    c = q["hom"] + v3(-.235 * math.cos(al) + .055 * math.sin(al), 0, .055 * math.cos(al) + .235 * math.sin(al))
    f = uni((.16, -.72, .67)); up = v3(-1, -.05, .12); up = uni(up - f * (up @ f)); x = np.cross(up, f)
    f, x = math.cos(giro) * f + math.sin(giro) * x, math.cos(giro) * x - math.sin(giro) * f
    c_, s_ = math.cos(al), math.sin(al)
    A = np.array(((c_, 0, s_), (0, 1, 0), (-s_, 0, c_)))
    return c, np.stack([A @ x, A @ up, A @ f], 1), .165


def luz(nombre, col, fuerza):
    return V.liso(nombre, col, brillo=fuerza)


def halo(nombre, col, fuerza):
    """Resplandor: un globo que solo suma luz, más fuerte en el centro."""
    q = V.Nodos(nombre)
    k = q.mate("POWER", q.mate("SUBTRACT", 1., q("LayerWeight", 1, Blend=.5)), 7.)
    s = q("AddShader", i0=q("BsdfTransparent", Color=(1, 1, 1)), i1=q("Emission", Color=col, Strength=q.mate("MULTIPLY", k, fuerza)))
    return q.fin(s, (0, 0, 0), 0)


def fondo(E, col, fuerza=1.):
    """Color del espacio vacío (y luz general) en las escenas microscópicas."""
    E.fondo.inputs[0].default_value, E.fondo.inputs[1].default_value = (*col, 1), fuerza


def bola(E, k, c, r, m, col=(1, 1, 1)):
    M = np.eye(4) * r; M[3, 3] = 1; M[:3, 3] = c
    return E.copia(k, ("bola", V._mbola), M, col, m)


# ---------- Túneles con ramas (la vía aérea, los sacos de aire) ----------
def hueco(conos, d, suave=.0, margen=.6, k=.25, extra=None):
    """Pared de un espacio hueco hecho de conos fundidos. Devuelve puntos y triángulos mirando hacia adentro."""
    from scipy.ndimage import gaussian_filter
    p = np.array([c[i] for c in conos for i in (0, 1)], float)
    m = max(max(c[2:]) for c in conos) + margen
    lo = p.min(0) - m
    G = SA.grilla(lo, p.max(0) + m, d)
    D = SA.campo(G, lo, d, conos, k, margen)
    if extra is not None:
        D = extra(G, D)
    P, ix = SA.malla_lisa(gaussian_filter(np.clip(D, -1., margen), 1. + suave), d, lo)
    return P, ix[:, ::-1]


# ---------- Pantalla ----------
def proyecta(o, f, up, fov):
    z = uni(np.subtract(f, o)); x = uni(np.cross(z, up)); y = np.cross(x, z)
    F_ = 1 / math.tan(math.radians(fov) / 2)

    def pr(p):
        d = np.asarray(p, float) - o
        w = d @ z
        return [round(float(.5 + .5 * (d @ x) / w * F_ * 16 / 9), 4), round(float(.5 - .5 * (d @ y) / w * F_), 4)]
    return pr


def principal(m):
    ap = argparse.ArgumentParser()
    ap.add_argument("carpeta")
    ap.add_argument("--cuadros", default="")
    ap.add_argument("--puntos", action="store_true")
    ap.add_argument("--ancho", type=int, default=1080)
    ap.add_argument("--alto", type=int, default=1920)
    ap.add_argument("--muestras", type=int, default=16)
    a = ap.parse_args()
    V.P = 60 / m["BPM"]
    total = round(m["PULSOS"] * V.P * V.FPS)
    Path(a.carpeta).mkdir(parents=True, exist_ok=True)
    if a.puntos:
        q = [m["puntos"](f / 2 / V.FPS / V.P) for f in range(total * 2)]      # a 60 por segundo
        (Path(a.carpeta) / (m["NOMBRE"] + ".json")).write_text(json.dumps(q))
        return
    c = a.cuadros or f"0:{total}:1"
    c = range(*map(int, c.split(":"))) if ":" in c else [int(x) for x in c.split(",")]
    V.tomar = m["tomar"]
    V.CAPAS = m.get("CAPAS", V.CAPAS)
    V.calcular(a.carpeta, c, a.ancho, a.alto, a.muestras)
