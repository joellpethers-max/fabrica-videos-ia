"""Animaciones exactas con Manim para escenas de números, fórmulas, gráficas y comparaciones.

Seguridad: Gemini solo da DATOS (tipo + valores); aquí no se ejecuta código escrito por la IA.
Las funciones de las gráficas se leen con un analizador que solo acepta x, números, + - * / ** y unas
pocas funciones matemáticas.

Tipos (spec JSON):
  {"tipo": "numero",   "desde": 0, "hasta": 300, "unidad": {"es": "AÑOS", "en": "YEARS"}}
  {"tipo": "ecuacion", "texto": "a² + b² = c²"}
  {"tipo": "grafica",  "funcion": "x**2", "xmin": -3, "xmax": 3, "etiqueta": {"es": "...", "en": "..."}}
  {"tipo": "barras",   "valores": [{"nombre": {"es": "Humanos", "en": "Humans"}, "valor": 300}, ...]}
  {"tipo": "figura",   "forma": "circulo|triangulo|cuadrado|hexagono|red|espiral"}

Uso interno: render(spec, idioma, destino_mp4, segundos) -> True si salió el video.
"""
import ast
import json
import math
import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

TIPOS = {"numero", "ecuacion", "grafica", "barras", "figura"}
FORMAS = {"circulo", "triangulo", "cuadrado", "hexagono", "red", "espiral"}
_FUNCIONES = {"sin": math.sin, "cos": math.cos, "tan": math.tan, "exp": math.exp, "log": math.log,
              "sqrt": math.sqrt, "abs": abs}
_CONSTANTES = {"pi": math.pi, "e": math.e}


def _texto(v, idioma):
    if isinstance(v, dict):
        v = v.get(idioma) or v.get("es") or v.get("en") or ""
    return str(v or "").strip()[:40]


def _num(v, defecto=0.0):
    try:
        x = float(v)
        return x if math.isfinite(x) else defecto
    except (TypeError, ValueError):
        return defecto


def compilar_funcion(expr):
    """Expresión de x segura -> función de Python, o None si no es válida."""
    expr = str(expr or "").replace("^", "**").strip()[:80]
    try:
        arbol = ast.parse(expr, mode="eval")
    except SyntaxError:
        return None
    permitidos = (ast.Expression, ast.BinOp, ast.UnaryOp, ast.Constant, ast.Name, ast.Call, ast.Load,
                  ast.Add, ast.Sub, ast.Mult, ast.Div, ast.Pow, ast.USub, ast.UAdd)
    for n in ast.walk(arbol):
        if not isinstance(n, permitidos):
            return None
        if isinstance(n, ast.Constant) and not isinstance(n.value, (int, float)):
            return None
        if isinstance(n, ast.Name) and n.id != "x" and n.id not in _FUNCIONES and n.id not in _CONSTANTES:
            return None
        if isinstance(n, ast.Call) and not (isinstance(n.func, ast.Name) and n.func.id in _FUNCIONES
                                            and len(n.args) == 1 and not n.keywords):
            return None
        if isinstance(n, ast.BinOp) and isinstance(n.op, ast.Pow) and isinstance(n.right, ast.Constant) \
                and abs(n.right.value) > 6:
            return None

    def ev(n, x):
        if isinstance(n, ast.Expression):
            return ev(n.body, x)
        if isinstance(n, ast.Constant):
            return float(n.value)
        if isinstance(n, ast.Name):
            return x if n.id == "x" else _CONSTANTES[n.id]
        if isinstance(n, ast.UnaryOp):
            v = ev(n.operand, x)
            return -v if isinstance(n.op, ast.USub) else v
        if isinstance(n, ast.Call):
            return _FUNCIONES[n.func.id](ev(n.args[0], x))
        a, b = ev(n.left, x), ev(n.right, x)
        return {ast.Add: lambda: a + b, ast.Sub: lambda: a - b, ast.Mult: lambda: a * b,
                ast.Div: lambda: a / b, ast.Pow: lambda: a ** b}[type(n.op)]()

    def f(x):
        try:
            y = ev(arbol, x)
            return y if isinstance(y, float) and math.isfinite(y) else float("nan")
        except (ValueError, ZeroDivisionError, OverflowError, TypeError):
            return float("nan")
    return f


def valida(spec):
    """Devuelve la spec limpia o None si no sirve."""
    if not isinstance(spec, dict) or spec.get("tipo") not in TIPOS:
        return None
    t = spec["tipo"]
    if t == "numero":
        if not math.isfinite(_num(spec.get("hasta"), float("nan"))):
            return None
    elif t == "ecuacion":
        if not 1 <= len(str(spec.get("texto", "")).strip()) <= 40:
            return None
    elif t == "grafica":
        f = compilar_funcion(spec.get("funcion"))
        a, b = _num(spec.get("xmin"), -3), _num(spec.get("xmax"), 3)
        if not f or not a < b or b - a > 100:
            return None
        ys = [f(a + (b - a) * k / 60) for k in range(61)]
        if sum(math.isfinite(y) for y in ys) < 30:
            return None
    elif t == "barras":
        v = spec.get("valores")
        if not (isinstance(v, list) and 2 <= len(v) <= 4 and all(isinstance(x, dict) for x in v)):
            return None
        if max(_num(x.get("valor")) for x in v) <= 0:
            return None
    elif t == "figura" and spec.get("forma") not in FORMAS:
        return None
    return spec


def _python_manim():
    """Python con Manim instalado (en una sesión puede ser un venv: variable MANIM_PYTHON)."""
    for py in (os.environ.get("MANIM_PYTHON"), sys.executable):
        if py and subprocess.run([py, "-c", "import manim"], capture_output=True).returncode == 0:
            return py
    return None


def render(spec, idioma, destino, segundos=3.5):
    spec = valida(spec)
    py = _python_manim()
    if not spec or not py:
        return False
    with tempfile.TemporaryDirectory() as tmp:
        datos = Path(tmp) / "spec.json"
        datos.write_text(json.dumps({"spec": spec, "idioma": idioma, "segundos": segundos}, ensure_ascii=False))
        r = subprocess.run([py, "-m", "manim", "render", "-q", "h", "--fps", "30", "-r", "1080,1920",
                            "--format", "mp4", "--disable_caching", "--media_dir", tmp, "-o", "anim",
                            str(Path(__file__).resolve()), "Animacion"],
                           capture_output=True, text=True, timeout=300,
                           env={**os.environ, "FABRICA_ANIM": str(datos)})
        hechos = list(Path(tmp).rglob("anim.mp4"))
        if r.returncode or not hechos:
            print(f"  Manim falló: {(r.stderr or r.stdout)[-300:]}")
            return False
        shutil.copyfile(hechos[0], destino)
    return True


# ---------- Escena de Manim (solo se carga cuando la ejecuta el CLI de Manim) ----------
if os.environ.get("FABRICA_ANIM"):
    from manim import (BLUE_C, DOWN, LEFT, RIGHT, UP, Axes, Circle, Create, Dot,
                       FadeIn, GrowFromEdge, Line, LaggedStart, Rectangle, RegularPolygon, Scene,
                       Square, Text, Triangle, ValueTracker, VGroup, Write, always_redraw, config, linear,
                       smooth)
    from manim import ParametricFunction

    import manimpango
    for _f in (Path(__file__).resolve().parent / "fuentes").glob("*.otf"):
        manimpango.register_font(str(_f))  # Inter Black incluida en el repo
    _D = json.loads(Path(os.environ["FABRICA_ANIM"]).read_text())
    config.frame_height, config.frame_width = 16.0, 9.0
    config.background_color = "#0B1020"
    AMARILLO, CIAN, ROSA, BLANCO = "#FFE500", "#22D3EE", "#F472B6", "#F8FAFC"
    FUENTE = "Inter Black"
    CENTRO = UP * 0.9  # zona libre entre el rótulo (arriba) y los subtítulos (abajo)

    class Animacion(Scene):
        def construct(self):
            s, idioma, seg = _D["spec"], _D["idioma"], float(_D["segundos"])
            getattr(self, "_" + s["tipo"])(s, idioma, max(1.5, seg - 0.6))
            self.wait(0.6)

        def _ajusta(self, m, ancho=7.4, alto=5.0):
            if m.width > ancho:
                m.scale_to_fit_width(ancho)
            if m.height > alto:
                m.scale_to_fit_height(alto)
            return m.move_to(CENTRO)

        def _numero(self, s, idioma, t):
            desde, hasta = _num(s.get("desde"), 0), _num(s.get("hasta"))
            dec = 0 if float(hasta).is_integer() and float(desde).is_integer() else 1
            fmt = (lambda v: f"{v:,.0f}") if dec == 0 else (lambda v: f"{v:,.1f}")
            if idioma == "es":
                f0 = fmt
                fmt = lambda v: f0(v).replace(",", "_").replace(".", ",").replace("_", ".")  # noqa: E731
            valor = ValueTracker(desde)
            uni = Text(_texto(s.get("unidad"), idioma).upper(), font=FUENTE, font_size=60, color=BLANCO)
            muestra = Text(fmt(max(abs(desde), abs(hasta))), font=FUENTE, font_size=170)
            escala = min(1.0, 5.2 / muestra.width)

            def cifra():
                return Text(fmt(valor.get_value()), font=FUENTE, font_size=170, color=AMARILLO).scale(escala) \
                    .move_to(CENTRO + UP * 0.5)
            n = always_redraw(cifra)
            if uni.width > 5.4:
                uni.scale_to_fit_width(5.4)
            uni.move_to(CENTRO + DOWN * 1.1)
            anillo = Circle(radius=3.0, color=CIAN, stroke_width=8).move_to(CENTRO)
            self.add(n)
            self.play(Create(anillo), FadeIn(uni, shift=UP * 0.3), run_time=0.5)
            self.play(valor.animate.set_value(hasta), run_time=max(0.8, t - 0.9), rate_func=smooth)
            self.play(anillo.animate.scale(1.08).set_stroke(color=ROSA), run_time=0.4)

        def _ecuacion(self, s, idioma, t):
            eq = self._ajusta(Text(str(s["texto"]).strip()[:40], font=FUENTE, font_size=110,
                                   color=AMARILLO))
            caja = Rectangle(width=eq.width + 1.0, height=eq.height + 1.0, color=CIAN, stroke_width=6).move_to(eq)
            self.play(Create(caja), run_time=0.5)
            self.play(Write(eq), run_time=max(0.8, t - 0.9))
            self.play(caja.animate.set_stroke(color=ROSA, width=10), run_time=0.4)

        def _grafica(self, s, idioma, t):
            f = compilar_funcion(s["funcion"])
            a, b = _num(s.get("xmin"), -3), _num(s.get("xmax"), 3)
            ys = [y for y in (f(a + (b - a) * k / 200) for k in range(201)) if math.isfinite(y)]
            lo, hi = min(ys), max(ys)
            if hi - lo < 1e-9:
                lo, hi = lo - 1, hi + 1
            ejes = Axes(x_range=[a, b, (b - a) / 6], y_range=[lo, hi, (hi - lo) / 5], x_length=7.6, y_length=6,
                        tips=False, axis_config={"color": BLANCO, "stroke_width": 4, "include_ticks": False})
            curva = ParametricFunction(lambda x: ejes.c2p(x, min(max(f(x), lo), hi) if math.isfinite(f(x)) else lo),
                                       t_range=[a, b], color=AMARILLO, stroke_width=10,
                                       discontinuities=None, use_smoothing=True)
            grupo = VGroup(ejes, curva)
            etiqueta = _texto(s.get("etiqueta"), idioma)
            if etiqueta:
                grupo.add(Text(etiqueta, font=FUENTE, font_size=52, color=CIAN).next_to(ejes, DOWN, 0.4))
            self._ajusta(grupo, 7.8, 5.4)
            self.play(Create(ejes), *(FadeIn(m) for m in grupo[2:]), run_time=0.6)
            self.play(Create(curva), run_time=max(0.8, t - 0.6), rate_func=linear)

        def _barras(self, s, idioma, t):
            vals = s["valores"][:4]
            mx = max(_num(v.get("valor")) for v in vals) or 1
            colores = [AMARILLO, CIAN, ROSA, BLUE_C]
            barras = VGroup()
            for k, v in enumerate(vals):
                val = max(_num(v.get("valor")), 0)
                alto = max(0.08, 5.0 * val / mx)
                r = Rectangle(width=1.4, height=alto, fill_color=colores[k], fill_opacity=1, stroke_width=0)
                cifra = Text(f"{val:,.0f}" if val >= 10 or float(val).is_integer() else f"{val:g}", font=FUENTE,
                             weight="BOLD", font_size=46, color=BLANCO).next_to(r, UP, 0.2)
                nombre = Text(_texto(v.get("nombre"), idioma), font=FUENTE, font_size=40,
                              color=colores[k])
                if nombre.width > 2.0:
                    nombre.scale_to_fit_width(2.0)
                nombre.next_to(r, DOWN, 0.3)
                barras.add(VGroup(r, cifra, nombre))
            barras.arrange(RIGHT, buff=0.6, aligned_edge=DOWN)
            self._ajusta(barras, 7.8, 5.4)
            base = Line(barras.get_corner(DOWN + LEFT) + LEFT * 0.3, barras.get_corner(DOWN + RIGHT) + RIGHT * 0.3,
                        color=BLANCO).shift(UP * barras[0][2].height + UP * 0.3)
            self.play(Create(base), *(FadeIn(b[2]) for b in barras), run_time=0.4)
            self.play(LaggedStart(*(GrowFromEdge(b[0], DOWN) for b in barras), lag_ratio=0.35),
                      run_time=max(0.8, t - 0.9))
            self.play(*(FadeIn(b[1], shift=UP * 0.2) for b in barras), run_time=0.4)

        def _figura(self, s, idioma, t):
            forma = s["forma"]
            if forma in ("circulo", "triangulo", "cuadrado", "hexagono"):
                m = {"circulo": Circle(radius=2.6), "triangulo": Triangle().scale(3),
                     "cuadrado": Square(side_length=4.6), "hexagono": RegularPolygon(6).scale(2.8)}[forma]
                m.set_stroke(AMARILLO, 12).set_fill(CIAN, opacity=0.15).move_to(CENTRO)
                self.play(Create(m), run_time=max(0.8, t - 0.5))
                self.play(m.animate.set_fill(ROSA, opacity=0.35), run_time=0.5)
            elif forma == "espiral":
                esp = ParametricFunction(lambda u: [0.08 * u * math.cos(u), 0.08 * u * math.sin(u), 0],
                                         t_range=[0, 34], color=AMARILLO, stroke_width=8).move_to(CENTRO)
                self.play(Create(esp), run_time=max(0.8, t), rate_func=linear)
            else:  # red: nodos conectados (redes neuronales, conexiones)
                import random
                rnd = random.Random(7)
                puntos = [CENTRO + RIGHT * rnd.uniform(-3.6, 3.6) + UP * rnd.uniform(-2.6, 2.6) for _ in range(14)]
                nodos = VGroup(*(Dot(p, radius=0.16, color=CIAN) for p in puntos))
                lineas = VGroup(*(Line(puntos[i], puntos[j], color=AMARILLO, stroke_width=3, stroke_opacity=0.7)
                                  for i in range(14) for j in range(i + 1, 14)
                                  if math.dist(puntos[i], puntos[j]) < 2.6))
                self.play(LaggedStart(*(FadeIn(n, scale=0.3) for n in nodos), lag_ratio=0.08), run_time=0.8)
                self.play(LaggedStart(*(Create(x) for x in lineas), lag_ratio=0.05), run_time=max(0.8, t - 0.8))
