#!/usr/bin/env python3
"""Crea solo un video "por dentro": idea -> fuentes -> plan -> verificación -> código -> pruebas -> nota visual.

Uso: python3 generador.py CARPETA [--idea "..."] [--intentos 6]
Gemini (gratis) escribe un módulo para motor.py. El código se revisa por AST y se ejecuta en un proceso aparte sin
ninguna clave. Si no llega a NOTA_MINIMA no se entrega nada: mejor un hueco que un video malo.
"""
import argparse
import ast
import json
import os
import re
import subprocess
import sys
import tempfile
import time
import unicodedata
import urllib.parse
from pathlib import Path

AQUI = Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI.parent))
from comun import gemini, http_json  # noqa: E402

TEMAS = AQUI / "temas"
BORRADORES = AQUI / "borradores"  # mejores intentos sin aprobar: la próxima ejecución los retoma (en GitHub viven en la caché)
PY = os.environ.get("PIXEL_PYTHON", sys.executable)
NOTA_MINIMA = 8
CODIGO = ["gemini-3.8-flash", "gemini-3.5-flash", "gemini-flash-latest", "gemini-3-flash-preview"]
VISION = ["gemini-3.5-flash", "gemini-3-flash-preview", "gemini-flash-latest", "gemini-3.1-flash-lite"]
UA = {"User-Agent": "fabrica-videos-ia/1.0 (bot educativo)"}

# ---------- 1. Idea y fuentes ----------
def usadas():
    t = [re.search(r"^IDEA = (.+)$", p.read_text(encoding="utf-8"), re.M) for p in TEMAS.glob("*.py")]
    return {ast.literal_eval(x.group(1)) for x in t if x}


def borradores():
    """{idea: datos} de lo que quedó a medias."""
    ds = [json.loads(p.read_text(encoding="utf-8")) for p in sorted(BORRADORES.glob("*.json"))]
    return {d["idea"]: d for d in ds}


def guardar_borrador(idea, **datos):
    BORRADORES.mkdir(exist_ok=True)
    (BORRADORES / f"{slug(idea)}.json").write_text(json.dumps({"idea": idea, **datos}, ensure_ascii=False), encoding="utf-8")


def ideas():
    u = usadas()
    lineas = [x.strip() for x in (AQUI / "ideas.txt").read_text(encoding="utf-8").splitlines()]
    bs = borradores()
    # fuera las descartadas y las que ya gastaron 3 ejecuciones sin aprobar
    u |= {i for i, d in bs.items() if d.get("descartada") or d.get("veces", 0) >= 3}
    pend = [x for x in lineas if x and not x.startswith("#") and x not in u]
    pend.sort(key=lambda x: -bs.get(x, {}).get("nota", 0))  # primero lo que está más cerca de aprobar
    if len(pend) < 5:  # se acaba la lista: Gemini inventa más
        nuevas = gemini("Inventá 10 ideas de videos cortos que muestren cómo funciona algo POR DENTRO (objetos, cuerpo, animales raros, IA, "
                        "espacio, naturaleza). Que tengan un mecanismo real y verificable, un problema que crece y una resolución visual. "
                        "Nada peligroso de imitar. En español rioplatense, máximo 12 palabras cada una. No repitas: " + "; ".join(sorted(u)) +
                        '\nJSON: {"ideas": ["..."]}')
        pend += [str(x) for x in nuevas.get("ideas", []) if x not in u]
    return pend


def fuentes(idea):
    """Textos reales de Wikipedia (inglés) sobre el mecanismo: hacen falta al menos dos."""
    r = gemini(f'Para explicar "{idea}", decime los títulos EXACTOS de 5 artículos de la Wikipedia en inglés que describan el mecanismo, '
               'del más específico al más general. JSON: {"articulos": ["..."]}', temperatura=0.2)
    out = []
    for a in r.get("articulos", [])[:5]:
        q = urllib.parse.urlencode({"action": "query", "prop": "extracts", "explaintext": 1, "redirects": 1, "format": "json", "titles": a})
        pg = {}
        for espera in (30, 60, 120, 0):  # Wikipedia limita por ráfagas: se espera y se vuelve a pedir
            try:
                pg = next(iter(http_json(f"https://en.wikipedia.org/w/api.php?{q}", cabeceras=UA)["query"]["pages"].values()))
                break
            except Exception as e:  # noqa: BLE001
                print(f"  fuente '{a}': {e}")
                if "429" not in str(e):
                    break
                time.sleep(espera)
        time.sleep(3)
        url = "https://en.wikipedia.org/wiki/" + urllib.parse.quote(pg.get("title", "").replace(" ", "_"))
        if len(pg.get("extract", "")) > 1500 and url not in [u for u, _ in out]:  # dos títulos pueden llevar al mismo artículo
            out.append((url, pg["extract"][:9000]))
        if len(out) == 3:
            break
    return out


# ---------- 2. Plan y verificación ----------
PLAN = """Sos el director de una fábrica de videos verticales SIN NARRADOR que muestran cómo funcionan las cosas por dentro, en pixel art.
La historia se entiende con imagen, ritmo y carteles mínimos. Idea de hoy: "{idea}".
Protagonista fijo: Pipo, un bicho naranja redondo con turbante de toalla rosa. Humor visual, exagerado, sorprendente.

El ritmo sale de lo que pasa en el video, no siempre el mismo: "bpm" es 60 si lo que se muestra es lento, pesado o enorme (menos golpes y más largos; sin golpes en 21.0 ni 21.5) y 120 si es rápido o nervioso.
Estructura base (32 s): 0-2 gancho cotidiano, algo sale mal; 2-6 zoom y corte transversal; 6-14 mecanismo paso a paso, una acción
por golpe (cada 0,5 s); 14-21,5 el problema crece y se intensifica; 21,5-22 silencio; 22-28 el mecanismo lo resuelve (drop);
El drop SIEMPRE muestra el mecanismo funcionando bien a la vista (la llave correcta gira, el agua se va, la IA acierta), nunca solo el fracaso.
28-32 remate gracioso que vuelve EXACTAMENTE a la situación del primer cuadro (loop).
Si es algo abstracto o invisible (IA, física, internet), inventá una máquina o un mundo físico que lo represente sin falsearlo.
Hechos: usá SOLO lo que digan las fuentes. Lo simplificado no puede quedar falso.
Elegí UNA vista interior clara, con 4 a 7 piezas grandes y reconocibles que se mueven.

FUENTES:
{textos}

Devolvé JSON: {{"bpm": 120, "titulo": "pregunta corta y curiosa que NOMBRE el objeto o fenómeno, español rioplatense, con 1 emoji, sin doble sentido, máximo 60 caracteres",
"descripcion": "2 líneas separadas por \\n; la segunda aclara cualquier simplificación",
"hashtags": "5 hashtags separados por espacios, incluí #PorDentro y #Shorts",
"mecanismo": ["3 a 5 hechos reales, cada uno con la frase de la fuente que lo respalda"],
"piezas": [{{"nombre": "", "forma": "cómo se dibuja con polígonos, elipses y líneas", "posicion": "dónde", "movimiento": ""}}],
"problema": "", "resolucion": "", "remate": "cómo vuelve al primer cuadro",
"golpes": [{{"t": 0.0, "accion": "acción visible", "sonido": ""}}],
"carteles": [{{"ini": 0.5, "fin": 2.0, "lineas": ["MÁXIMO DOS", "LÍNEAS"]}}]}}
"golpes": 30 a 55, todos múltiplos de 0.5, uno exacto en 22.0 y ninguno en 21.5. Sonidos permitidos: {sonidos}.
Carteles: máximo 6, máximo 4 palabras cada uno, MAYÚSCULAS con tildes, 13 letras por línea como mucho, al menos 1,5 s, y nombran lo que se ve en ese instante."""

VERIFICAR = """Sos un verificador estricto. Compará el plan de un video educativo con las fuentes.
Marcá todo hecho, causa, orden de pasos, título, cartel o descripción que sea falso o que las fuentes contradigan. La exageración cómica del
personaje y las metáforas visuales están bien si no enseñan algo falso.
PLAN: {plan}
FUENTES: {textos}
JSON: {{"correcto": true/false, "errores": ["qué está mal y cómo corregirlo"], "peligroso": true/false}}"""


def planificar(idea, sonidos):
    fs = fuentes(idea)
    if len(fs) < 2:
        raise RuntimeError(f"solo {len(fs)} fuentes legibles")
    textos = "\n\n".join(f"[{u}]\n{t}" for u, t in fs)
    pedido = PLAN.format(idea=idea, textos=textos, sonidos=", ".join(sonidos))
    plan = gemini(pedido, temperatura=0.9)
    for _ in range(3):
        v = gemini(VERIFICAR.format(plan=json.dumps(plan, ensure_ascii=False), textos=textos), temperatura=0.1, modelos=VISION)
        if v.get("peligroso"):
            guardar_borrador(idea, descartada=True)
            raise RuntimeError("tema peligroso de imitar")
        if v.get("correcto") and not v.get("errores"):
            return plan, [u for u, _ in fs]
        print("  verificación:", "; ".join(map(str, v.get("errores", [])))[:300])
        plan = gemini(pedido + "\n\nTu plan anterior tenía errores. Corregilos y devolvé el JSON completo.\nPLAN: " +
                      json.dumps(plan, ensure_ascii=False) + "\nERRORES: " + json.dumps(v.get("errores", []), ensure_ascii=False), temperatura=0.4)
    raise RuntimeError("el plan no pasó la verificación de datos")


# ---------- 3. Código ----------
PEDIDO = """Escribí un módulo de Python que dibuje este video con nuestro motor de pixel art. Devolvé SOLO el código, sin explicaciones.

=== MOTOR (motor.py, ya existe; solo podés usar lo que exporta __all__) ===
{motor}

=== EJEMPLO APROBADO (igualá o superá este nivel de detalle) ===
{ejemplo}

=== SEGUNDO EJEMPLO APROBADO (corte con giro sobre bisagra, enemigo que se acerca, explosión) ===
{ejemplo2}

=== PLAN DEL VIDEO NUEVO ===
{plan}

REGLAS
- Únicos imports: `import math`, `import numpy as np`, `from motor import *`. Nada de archivos, clases, nombres con guion bajo inicial ni azar.
- El primer argumento de pinta() es la máscara y el segundo una RAMPA de C() con varios colores, nunca un color suelto (para eso está l.color(mascara, (r, g, b))).
- Definí TITULO, DESCRIPCION, HASHTAGS, DUR=32, BPM (60 o 120, el del plan), DROP=(22, 28), CORTES, PULSO, CAJA, SUBIDA, AMBIENTE (o None), EVENTOS, CARTELES, CAMARA y escena(t, cam, interior).
- Mundo: x de 0 a 270, y de 0 a 480, y crece hacia abajo. La cámara es (t, centro_x, centro_y, zoom): primera y última idénticas, zoom de 0.8 a 2.
- Orden: todo se pinta de atrás hacia adelante. escena() crea un Lienzo nuevo en cada llamada. Siempre con máscaras (poli, elipse, linea, caja) y l.pinta(mascara, RAMPA, luz).
- Exterior: ambiente propio del tema, vivo y con detalles, distinto del baño del ejemplo (cambiá colores de cuarto() con C("hex hex hex")). Interior: oscurecer(l) y las piezas en colores vivos.
- Las piezas interiores ocupan la mayor parte de la pantalla (y entre 120 y 440) y son reconocibles. Pipo se ve también dentro del corte, reaccionando, sin tapar el mecanismo y ENTERO: con zoom z y centro (cx, cy) se ve x de cx-135/z a cx+135/z, y de cy-240/z a cy+240/z; Pipo mide 58x80. Comprobalo en cada tramo de la cámara.
- Los carteles van arriba (y de 30 a 105 de la pantalla): no pongas ahí la cara de Pipo ni piezas del mecanismo; dentro del corte ese tramo queda liso y oscuro.
- Cada evento de EVENTOS tiene un cambio visible en ese instante exacto: usá sua(t, golpe, .1-.3) y escalones(). Nunca una imagen quieta: Pipo respira, parpadea y gesticula siempre, y el fondo tiene algo vivo (también en 0-2 y 28-32).
- Entre 21.5 y 22 todo se congela. En 22 pasa algo grande.
- El cuadro de t=31.97 debe ser casi idéntico al de t=0: mismas posiciones, animaciones cíclicas con periodo que divida a 32.
- Rápido: menos de 100 máscaras por cuadro, sin bucles por píxel."""

NP_OK = set("array zeros ones zeros_like ones_like full arange linspace clip abs sin cos tan sqrt exp log floor ceil round sign minimum maximum where hypot arctan2 "
            "pi mod power square sum mean max min any all stack concatenate float32 float64 uint8 int32 bool_ logical_and logical_or logical_not roll mgrid "
            "cumsum interp dot broadcast_to radians degrees tanh cosh sinh heaviside argmin argmax cross outer tile repeat fmod pad flip".split())
PROHIBIDO = set("eval exec compile open input globals locals vars getattr setattr delattr breakpoint memoryview type super object help dir id exit quit print classmethod".split())


def revisar_codigo(src):
    """Lista blanca: el código lo escribe un modelo y no debe tocar nada fuera del dibujo."""
    try:
        arbol = ast.parse(src)
    except SyntaxError as e:
        return [f"SyntaxError línea {e.lineno}: {e.msg}"]
    f = []
    for n in ast.walk(arbol):
        if isinstance(n, ast.Import):
            if any((a.name, a.asname) not in (("math", None), ("numpy", "np")) for a in n.names):
                f.append(f"import no permitido en la línea {n.lineno}")
        elif isinstance(n, ast.ImportFrom):
            if n.module != "motor" or n.level:
                f.append(f"import no permitido en la línea {n.lineno}")
        elif isinstance(n, ast.Attribute):
            if n.attr.startswith("_") or n.attr in ("tofile", "dump", "dumps", "ctypes", "format", "format_map"):
                f.append(f"atributo no permitido: {n.attr}")
            if isinstance(n.value, ast.Name) and n.value.id == "np" and n.attr not in NP_OK:
                f.append(f"np.{n.attr} no permitido")
        elif isinstance(n, ast.Name) and (n.id.startswith("__") or n.id in PROHIBIDO):
            f.append(f"nombre no permitido: {n.id}")
        elif isinstance(n, (ast.ClassDef, ast.AsyncFunctionDef, ast.With, ast.Global)):
            f.append(f"{type(n).__name__} no permitido en la línea {n.lineno}")
    return sorted(set(f))


def probar(ruta, carpeta):
    """Corre controles y hoja de fotogramas en un proceso sin claves. Devuelve la lista de fallos."""
    limpio = {"PATH": "/usr/bin:/bin:/usr/local/bin", "HOME": tempfile.gettempdir(), "LANG": "C.UTF-8"}
    try:
        r = subprocess.run([PY, str(AQUI / "motor.py"), str(ruta), str(carpeta), "--probar"], env=limpio, capture_output=True, text=True, timeout=240)
    except subprocess.TimeoutExpired:
        return ["tarda demasiado: simplificá el dibujo"]
    if r.returncode == 0:
        return []
    return [(r.stdout + "\n" + r.stderr).strip()[-1800:]]


MIRAR = """Sos el director de arte más exigente de videos virales. Esta hoja tiene 16 fotogramas en orden (2 filas de 8, uno cada {paso:.0f} segundos) de un
video SIN VOZ en pixel art que debe explicar: "{titulo}". Plan: {plan}
Puntuá de 0 a 10 con honestidad; 8 = lo publicarías hoy en un canal profesional. Bajá la nota si: no se entiende qué objeto es o cómo funciona, las piezas parecen
manchas o formas sueltas, algo tapa el mecanismo o los carteles, Pipo o una pieza clave sale cortado por el borde, en los segundos 22-28 no se ve el mecanismo cumpliendo su función, faltan detalles, los fotogramas se parecen demasiado, hay errores de dibujo o algo no coincide con el plan.
JSON: {{"nota": 0, "se_entiende": true/false, "que_veo": "qué se entiende sin leer el plan", "problemas": ["problema concreto, en qué fotograma y cómo arreglarlo en el dibujo"]}}"""


def limpiar(x):
    m = re.search(r"```(?:python)?\s*\n(.*?)```", x, re.S)
    return (m.group(1) if m else x).strip() + "\n"


def slug(s):
    s = unicodedata.normalize("NFKD", s).encode("ascii", "ignore").decode().lower()
    return "_".join(re.findall(r"[a-z0-9]+", s)[:6])


def crear(idea, carpeta, intentos):
    print(f"== Idea: {idea}")
    motor = (AQUI / "motor.py").read_text(encoding="utf-8")
    sonidos = re.search(r"SONIDOS = \((.*?)\)\.split", motor, re.S).group(1).replace('"', "").split()
    b = borradores().get(idea, {})
    plan, urls = (b["plan"], b["urls"]) if b.get("plan") else planificar(idea, sonidos)
    if b.get("nota"):
        print(f"  retomo el borrador que sacó {b['nota']}")
    print(f"  plan: {plan['titulo']} · {len(plan['golpes'])} golpes · fuentes: {', '.join(urls)}")
    visible = motor[:motor.index("# ---------- Sonido ----------")] + "\nSONIDOS = " + repr(sonidos) + '\nPULSO: gota, tic, metal, laser o tecla. CAJA: chorro, caja, metal, soplido o zap.\n'
    base = PEDIDO.format(motor=visible, ejemplo=(TEMAS / "001_inodoro.py").read_text(encoding="utf-8"),
                         ejemplo2=(TEMAS / "003_camaron_pistola.py").read_text(encoding="utf-8"), plan=json.dumps(plan, ensure_ascii=False, indent=1))
    n = max([int(p.name[:3]) for p in TEMAS.glob("[0-9][0-9][0-9]_*.py")] or [0]) + 1
    nombre = f"{n:03d}_{slug(plan['titulo'])}"
    trabajo = Path(tempfile.mkdtemp())
    src, notas, nota_src, veces = b.get("src"), b.get("notas", ""), b.get("nota", 0), b.get("veces", 0) + 1
    guardar = lambda: guardar_borrador(idea, plan=plan, urls=urls, src=src, notas=notas, nota=nota_src, veces=veces)
    guardar()
    aprobado = None
    for i in range(intentos):
        pedido = base if src is None else f"{base}\n\n=== TU VERSIÓN ANTERIOR ===\n{src}\n\n=== QUÉ CORREGIR (conservá lo que ya funciona; devolvé el módulo completo) ===\n{notas}"
        nuevo = limpiar(gemini(pedido, esquema_json=False, temperatura=0.6 if src is None else 0.4, modelos=CODIGO))
        ruta = trabajo / f"{nombre}.py"
        ruta.write_text(nuevo + f"\n\nIDEA = {idea!r}\nFUENTES = {urls!r}\n", encoding="utf-8")
        fallos = revisar_codigo(nuevo) or probar(ruta, trabajo)
        foto = trabajo / f"{nombre}.jpg"
        if fallos:
            print(f"  intento {i + 1}: {' '.join(fallos)[-260:]}")
            if nota_src == 0:  # si ya había una versión que andaba, se vuelve a partir de esa
                src, notas = nuevo, "\n".join(fallos)
            continue
        v = gemini(MIRAR.format(paso=2, titulo=plan["titulo"], plan=json.dumps({k: plan[k] for k in ("mecanismo", "problema", "resolucion", "remate")}, ensure_ascii=False)),
                   temperatura=0.2, imagenes=[foto.read_bytes()], modelos=VISION)
        nota = float(v.get("nota", 0)) if v.get("se_entiende") else min(float(v.get("nota", 0)), 5)
        print(f"  intento {i + 1}: nota {nota} · {v.get('que_veo', '')[:140]}")
        (Path(carpeta) / f"{nombre}-intento{i + 1}.jpg").write_bytes(foto.read_bytes())
        if nota >= NOTA_MINIMA:
            aprobado = ruta.read_text(encoding="utf-8")
            nota_src = nota
            break
        if nota >= nota_src:  # se sigue siempre desde la mejor versión
            src, notas, nota_src = nuevo, "\n".join(map(str, v.get("problemas", []))), nota
            guardar()
    if not aprobado:
        raise RuntimeError(f"no llegó a la nota mínima (mejor: {nota_src}); queda como borrador")
    final = TEMAS / f"{nombre}.py"
    final.write_text(aprobado, encoding="utf-8")
    print(f"  APROBADO con {nota_src}: {final.name}")
    return final


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("carpeta")
    ap.add_argument("--idea")
    ap.add_argument("--intentos", type=int, default=6)
    a = ap.parse_args()
    Path(a.carpeta).mkdir(parents=True, exist_ok=True)
    for idea in ([a.idea] if a.idea else ideas()[:3]):
        try:
            print("TEMA=" + str(crear(idea, a.carpeta, a.intentos)))
            return
        except Exception as e:  # noqa: BLE001  una idea que no sale no tumba el día
            print(f"  descartada: {e}")
            if "Ningún modelo" in str(e):
                sys.exit("Se acabó el cupo de Gemini por ahora: sigo en la próxima pasada")
    sys.exit("Ninguna idea llegó a la nota mínima")


if __name__ == "__main__":
    main()
