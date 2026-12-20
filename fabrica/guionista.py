"""Guionista y verificador con Gemini (sin Claude).

1. EDITOR: entre los candidatos, elige el que más potencial viral tiene y no se haya hecho ya.
2. GUIONISTA: escribe un video de 1 minuto = 6 clips de 10 s, en español e inglés, SOLO con datos del artículo.
3. VERIFICADOR: revisa frase por frase contra el artículo; corrige o elimina lo que no esté respaldado.
4. Comprobaciones automáticas (número de clips, palabras por clip, campos) antes de guardar.
"""
import json
import re
import unicodedata
from datetime import date
from pathlib import Path

from comun import gemini

RAIZ = Path(__file__).resolve().parent.parent
CLIPS = 6
PALABRAS_MIN, PALABRAS_MAX = 16, 25   # lo que se pide a Gemini
TOLERANCIA_MIN, TOLERANCIA_MAX = 12, 30  # lo que se acepta (la voz se ajusta con atempo)
HASHTAGS = {"ia": {"es": "#IA #InteligenciaArtificial #Tecnologia #Ciencia #shorts",
                   "en": "#AI #ArtificialIntelligence #Tech #Science #shorts"},
            "matematicas": {"es": "#Matematicas #Ciencia #IA #Curiosidades #shorts",
                            "en": "#Math #Science #AI #Mathematics #shorts"}}
AVISO_IA = {"es": "Imágenes y voz generadas con IA.", "en": "Images and voice generated with AI."}

ESTILO = {
    "ia": "noticias de inteligencia artificial: lo nuevo, lo sorprendente y por qué importa a la gente normal",
    "matematicas": "problemas matemáticos resueltos: qué era el problema, por qué era tan difícil y cómo se resolvió",
}

PLANTILLA_GUION = """Eres guionista de un canal de YouTube Shorts y TikTok de divulgación ({estilo}).
Escribe un video vertical de UN MINUTO dividido en exactamente {clips} clips de 10 segundos.

FUENTE (usa SOLO estos hechos; no añadas datos, cifras, fechas ni nombres que no estén aquí):
Título: {titulo}
URL: {url}
Fecha: {fecha}
Texto:
\"\"\"{texto}\"\"\"

REGLAS
- Cada clip: un texto en español ("es") y en inglés ("en") de {pmin} a {pmax} palabras (si no, no cabe en 10 s).
- Clip 1: gancho brutal en la primera frase (una pregunta o un dato que choque). Clips 2-5: la historia, con un
  giro o dato sorprendente en el clip 3 o 4. Clip 6: conclusión + "Sígueme para más" / "Follow for more".
- Español neutro, frases cortas, tono enérgico. Números escritos con palabras (la voz los lee mejor).
- Si algo es una afirmación aún no confirmada (por ejemplo, una demostración sin revisar), dilo así:
  "afirma", "según", "todavía se está revisando". Nada de exagerar ni inventar.
- No hables de política ni de personas privadas. No des consejos médicos ni financieros.
- ESCENAS: cada clip se divide en exactamente 3 escenas seguidas. Cada escena es un trozo de la narración
  (es y en, de 4 a 10 palabras cada uno) y lleva SU PROPIA imagen, que aparece justo cuando la voz dice ese
  trozo. El texto del clip es la unión de sus 3 trozos, en orden.
- La IMAGEN de cada escena (prompt en inglés) debe mostrar LITERALMENTE lo que dice ese trozo, como un ejemplo
  visual súper gráfico que un niño entendería al instante: el objeto real del que se habla, una analogía
  física (por ejemplo, "un millón de dólares" = una montaña de billetes; "siglos sin resolver" = pizarra
  polvorienta llena de telarañas; "la IA lo resolvió en horas" = robot frente a una pizarra con un reloj de
  arena casi vacío), escalas y comparaciones (montones, filas, tamaños), diagramas en 3D de colores vivos,
  piezas de rompecabezas, máquinas, mapas... Nada genérico ni abstracto ("glowing network", "quantum energy").
  Describe composición, objetos concretos, colores y luz. SIN letras, palabras, números escritos, logotipos ni
  personas reales reconocibles (las figuras humanas, anónimas o de espaldas).
- ROTULO de cada escena (es y en): el dato clave de ese trozo en 1-3 palabras, máximo 18 caracteres, para
  mostrarlo en grande en pantalla (una cifra con unidades, una palabra fuerte, una comparación: "1 MILLÓN $",
  "300 AÑOS", "¡EN 2 HORAS!", "IA vs HUMANOS"). Aquí sí se pueden usar cifras. Sin emojis.
- Título (es/en): máximo 80 caracteres, con un emoji y #shorts al final.
- Resumen (es/en): 2-3 frases que resuman el video, sin enlaces ni hashtags.

Responde SOLO con este JSON:
{{"slug": "kebab-case-corto-en-español",
  "clips": [{{"escenas": [{{"es": "trozo 1", "en": "chunk 1", "imagen": "prompt", "rotulo": {{"es": "...", "en": "..."}}}},
                          {{...escena 2...}}, {{...escena 3...}}]}}, ... {clips} clips],
  "titulo": {{"es": "...", "en": "..."}},
  "resumen": {{"es": "...", "en": "..."}}}}"""

PLANTILLA_VERIFICAR = """Eres verificador de datos. Compara el GUION con la FUENTE.
Para cada clip, comprueba que cada afirmación (cifras, fechas, nombres, qué se logró) esté respaldada por la
fuente. Si algo no lo está o exagera, reescribe ese clip (es y en, {pmin}-{pmax} palabras) para que sea fiel,
manteniendo el tono. Si una afirmación de la fuente no está confirmada, el guion debe decirlo.
Las cifras deben ser las mismas en todos los clips (nada de "miles" en uno y "cientos" en otro).
Cada ROTULO debe entenderse en su idioma (sin palabras en otro idioma salvo nombres propios) y usar cifras
exactas de la fuente. Revisa también el TÍTULO y el RESUMEN: nada de exageraciones (por ejemplo, "resuelve" si solo lo resolvió en
parte). No cambies lo que ya es correcto.

FUENTE:
\"\"\"{texto}\"\"\"

GUION:
{guion}

Responde SOLO JSON: {{"problemas": ["..."], "guion": <el guion completo corregido, mismo formato>}}"""

PLANTILLA_EDITOR = """Eres el editor de un canal de Shorts/TikTok sobre {estilo}.
Elige UNO de estos candidatos: el que más potencial viral tenga para el gran público (sorpresa, impacto, fácil
de contar en un minuto) y que se pueda explicar con el texto disponible. Evita temas de política, polémicas
legales o anuncios aburridos de producto. No elijas nada parecido a estos temas ya publicados: {hechos}.

CANDIDATOS:
{lista}

Responde SOLO JSON: {{"indice": <número>, "motivo": "..."}}"""

PLANTILLA_MODERAR = """Revisa este guion de un video corto para YouTube y TikTok. ¿Es apto para todo público y cumple las
normas de la plataforma (sin odio, violencia gráfica, contenido sexual, desinformación peligrosa, ataques a
personas, política partidista ni consejos médicos o financieros)?

{guion}

Responde SOLO JSON: {{"ok": true o false, "motivo": "..."}}"""


PLANTILLA_ARTE = """Eres director de arte y de fotografía de videos virales (YouTube Shorts / TikTok) sobre {estilo}.
Para cada escena tienes la frase que dice la voz y una idea de imagen. Escribe el prompt definitivo (en inglés)
para un generador de imágenes fotorrealista (FLUX), de 40 a 80 palabras, que:
- Muestre de forma LITERAL y obvia lo que dice la frase: el objeto o la acción real, o una analogía física
  súper gráfica (cantidades = montones o filas de objetos; tiempo = relojes, calendarios, polvo, telarañas;
  comparación = dos cosas lado a lado; avance = algo rompiéndose, encajando o encendiéndose).
- Tenga escenografía concreta y correcta para el tema (laboratorio real, aula con pizarra, centro de datos,
  quirófano, fondo marino, oficina, ciudad, etc.), con un sujeto principal claro en primer plano.
- Indique cámara (primer plano, plano general, picado, contrapicado, macro), lente y luz, y una paleta viva.
- Sea realista como una foto o un fotograma de película, entretenido y llamativo.
- SIN letras, palabras, números escritos, pantallas con texto, logotipos ni personas reales reconocibles
  (personas anónimas, de espaldas o con las caras fuera de plano).
- EVITA lo que el generador hace mal: pizarras, papeles, libros abiertos o pantallas con escritura (sale texto
  deforme; usa pizarras vacías vistas de lejos, objetos 3D, maquetas o luces en su lugar), primeros planos de
  manos o dedos (usa objetos solos o personas en plano general), y multitudes de caras.
- Mantenga coherencia visual entre escenas (mismo tipo de luz y ambiente en todo el video).

ESCENAS:
{escenas}

Responde SOLO JSON: {{"prompts": ["...", "..."]}} con exactamente {n} prompts en el mismo orden."""


def dirigir_arte(g, categoria):
    """Convierte las ideas de imagen en tomas fotográficas detalladas. Si falla, se quedan las originales."""
    escenas = [e for c in g["clips"] for e in c.get("escenas", [])]
    if not escenas:
        return
    lista = "\n".join(f"{k + 1}. Frase: \"{e.get('es', '')}\" | Idea: {e.get('imagen', '')}"
                       for k, e in enumerate(escenas))
    try:
        r = gemini(PLANTILLA_ARTE.format(estilo=ESTILO[categoria], escenas=lista, n=len(escenas)), temperatura=0.6)
        prompts = r.get("prompts") if isinstance(r, dict) else None
        if isinstance(prompts, list) and len(prompts) == len(escenas) and all(
                isinstance(x, str) and len(x) > 30 for x in prompts):
            for e, nuevo in zip(escenas, prompts):
                e["idea"], e["imagen"] = e.get("imagen", ""), re.sub(r"\s+", " ", nuevo).strip()[:900]
            normalizar(g)
            print("  Director de arte: prompts fotográficos listos")
        else:
            print("  Director de arte: respuesta no válida; uso las ideas originales")
    except RuntimeError as e:
        print(f"  Director de arte no disponible ({e}); uso las ideas originales")


def _slug(s):
    s = unicodedata.normalize("NFKD", s).encode("ascii", "ignore").decode().lower()
    return re.sub(r"[^a-z0-9]+", "-", s).strip("-")[:50] or "tema"


def _desenvolver(g):
    if isinstance(g, dict) and isinstance(g.get("guion"), dict):
        return g["guion"]
    return g


def normalizar(g):
    """El texto de cada clip = unión de los trozos de sus escenas (así voz, imágenes y rótulos cuadran)."""
    if not isinstance(g, dict) or not isinstance(g.get("clips"), list):
        return g
    for c in g["clips"]:
        esc = c.get("escenas") if isinstance(c, dict) else None
        if isinstance(esc, list) and esc and all(isinstance(e, dict) for e in esc):
            for idioma in ("es", "en"):
                c[idioma] = " ".join(str(e.get(idioma, "")).strip() for e in esc).strip()
            c["imagenes"] = [str(e.get("imagen", "")) for e in esc]
    return g


def problemas_formato(g):
    if not isinstance(g, dict):
        return ["la respuesta no es un objeto JSON"]
    normalizar(g)
    errores = []
    clips = g.get("clips") if isinstance(g.get("clips"), list) else []
    if len(clips) != CLIPS:
        errores.append(f"hay {len(clips)} clips, deben ser {CLIPS}")
    for i, c in enumerate(clips):
        if not isinstance(c, dict):
            errores.append(f"clip {i + 1} no es un objeto")
            continue
        for idioma in ("es", "en"):
            n = len(str(c.get(idioma, "")).split())
            if not TOLERANCIA_MIN <= n <= TOLERANCIA_MAX:
                errores.append(f"clip {i + 1} '{idioma}' tiene {n} palabras (deben ser {PALABRAS_MIN}-{PALABRAS_MAX})")
        esc = c.get("escenas")
        if not (isinstance(esc, list) and 2 <= len(esc) <= 4 and all(isinstance(e, dict) for e in esc)):
            errores.append(f"clip {i + 1} necesita 3 escenas")
            continue
        for k, e in enumerate(esc):
            if not (isinstance(e.get("imagen"), str) and len(e["imagen"]) > 15):
                errores.append(f"clip {i + 1} escena {k + 1}: falta el prompt de imagen")
            if not all(isinstance(e.get(x), str) and len(e[x].split()) >= 2 for x in ("es", "en")):
                errores.append(f"clip {i + 1} escena {k + 1}: faltan los trozos de texto es/en")
            r = e.get("rotulo")
            if isinstance(r, dict):
                for x in ("es", "en"):
                    if len(str(r.get(x, ""))) > 24:
                        r[x] = str(r[x])[:24]  # se recorta: no merece repetir el guion por esto
    for k in ("titulo", "resumen"):
        d = g.get(k)
        if not (isinstance(d, dict) and all(isinstance(d.get(i), str) and d.get(i).strip() for i in ("es", "en"))):
            errores.append(f"falta {k} en es/en")
    if isinstance(g.get("titulo"), dict):
        for i in ("es", "en"):
            t = str(g["titulo"].get(i, ""))
            if len(t) > 95 or re.search(r"[<>]|https?://", t):
                errores.append(f"título '{i}' demasiado largo o con caracteres no permitidos (máx. 90, sin < > ni enlaces)")
    return errores


def elegir(categoria, candidatos, hechos):
    if len(candidatos) == 1:
        return candidatos[0]
    lista = "\n".join(f"[{i}] ({c['fuente']}, {c['fecha']}, popularidad {c['popularidad']}) {c['titulo']}\n"
                      f"    {c['texto'][:400]!r}" for i, c in enumerate(candidatos))
    r = gemini(PLANTILLA_EDITOR.format(estilo=ESTILO[categoria], hechos=hechos or "ninguno", lista=lista),
               temperatura=0.3)
    try:
        i = int(r["indice"]) if isinstance(r, dict) else 0
    except (KeyError, TypeError, ValueError):
        i = 0
    if not 0 <= i < len(candidatos):
        i = 0
    r = r if isinstance(r, dict) else {}
    print(f"  Editor: [{i}] {candidatos[i]['titulo']} — {r.get('motivo', '')}")
    return candidatos[i]


def escribir(categoria, c):
    comun = dict(estilo=ESTILO[categoria], clips=CLIPS, pmin=PALABRAS_MIN, pmax=PALABRAS_MAX)
    g = gemini(PLANTILLA_GUION.format(titulo=c["titulo"], url=c["url"], fecha=c["fecha"], texto=c["texto"],
                                      **comun))
    v = gemini(PLANTILLA_VERIFICAR.format(texto=c["texto"], guion=json.dumps(g, ensure_ascii=False), **comun),
               temperatura=0.2)
    if isinstance(v, dict) and v.get("problemas"):
        print("  Verificador corrigió:", *map(str, v["problemas"]), sep="\n   - ")
    if isinstance(v, dict) and isinstance(v.get("guion"), dict) and v["guion"].get("clips"):
        g = v["guion"]
    for _ in range(3):  # hasta 3 rondas para arreglar el formato
        errores = problemas_formato(g)
        if not errores:
            break
        print("  Formato a corregir:", errores)
        g = gemini("Corrige SOLO estos problemas del guion y devuelve el JSON completo con el mismo formato:\n"
                   + "\n".join(errores) + f"\n(Cada texto es/en debe tener {PALABRAS_MIN}-{PALABRAS_MAX} palabras.)"
                   + "\n\nGUION:\n" + json.dumps(g, ensure_ascii=False), temperatura=0.2)
        g = _desenvolver(g)
    errores = problemas_formato(g)
    if errores:
        raise RuntimeError(f"El guion no cumple el formato: {errores}")
    moderar(g)
    return g


def moderar(g):
    texto = json.dumps({"titulo": g["titulo"], "resumen": g["resumen"],
                        "clips": [{"es": c["es"], "en": c["en"]} for c in g["clips"]]}, ensure_ascii=False)
    r = gemini(PLANTILLA_MODERAR.format(guion=texto), temperatura=0)
    if not (isinstance(r, dict) and r.get("ok") is True):
        motivo = r.get("motivo") if isinstance(r, dict) else r
        raise RuntimeError(f"El guion no pasó la moderación: {motivo}")
    print("  Moderación: ok")


def descripcion(g, categoria, url):
    """La descripción la arma el código: resumen sin enlaces + fuente + aviso de IA + hashtags fijos."""
    out = {}
    for i in ("es", "en"):
        resumen = re.sub(r"https?://\S+|www\.\S+|#\w+", "", g["resumen"][i]).strip()
        fuente = "Fuente" if i == "es" else "Source"
        out[i] = f"{resumen}\n\n{fuente}: {url}\n{AVISO_IA[i]}\n\n{HASHTAGS[categoria][i]}"
    return out


def crear_tema(categoria, candidatos):
    temas = sorted((RAIZ / "temas").glob("*.json"))
    hechos = []
    for p in temas[-40:]:
        try:
            hechos.append(json.loads(p.read_text())["titulo"]["es"])
        except (KeyError, TypeError, ValueError):
            pass
    hechos = "; ".join(hechos)
    for intento in range(2):  # si el guion falla, se intenta una vez más desde cero
        c = elegir(categoria, candidatos, hechos)
        try:
            g = escribir(categoria, c)
            break
        except RuntimeError as e:
            if intento:
                raise
            print(f"  Reintento del guion completo: {e}")
    dirigir_arte(g, categoria)
    g["descripcion"] = descripcion(g, categoria, c["url"])
    titulo = g["titulo"]
    for i in ("es", "en"):
        if "#shorts" not in titulo[i].lower():
            titulo[i] = titulo[i].strip() + " #shorts"
    numero = max([int(p.name[:3]) for p in temas if p.name[:3].isdigit()] + [0]) + 1
    g["slug"] = f"{numero:03d}-{_slug(str(g.get('slug') or c['titulo']))}"
    g.update({"categoria": categoria, "fecha": date.today().isoformat(), "fuente_principal": c["url"],
              "fuentes": [c["url"]] + ([c["debate"]] if c.get("debate") else []),
              "verificacion": f"Guion verificado por Gemini contra el texto de {c['fuente']} ({c['url']})."})
    destino = RAIZ / "temas" / f"{g['slug']}.json"
    destino.write_text(json.dumps(g, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"  Tema guardado: {destino.name}")
    return destino
