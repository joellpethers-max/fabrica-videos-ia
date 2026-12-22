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
AVISO_IA = {"es": "Voz y parte de las imágenes generadas con IA.", "en": "Voice and some images generated with AI."}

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
- GANCHO (lo que decide si la gente se queda): la PRIMERA escena del clip 1 es la frase más impactante de
  todo el video, en 4-8 palabras, dicha desde el primer segundo, sin saludos ni "¿sabías que…?". Un dato que
  choque o una promesa ("Una IA acaba de hacer lo que nadie logró en 300 años"). Su rótulo, la cifra clave.
- Clips 2-5: la historia, con un giro o dato sorprendente en el clip 3 o 4 ("pero hay un problema…").
  Cada clip termina abriendo una pregunta que el siguiente responde (que nadie quiera irse).
- Clip 6: la conclusión y "Sígueme para más" / "Follow for more" en la escena 2. La ÚLTIMA escena es una frase
  que enlaza con la primera, para que al repetirse el video suene continuo (bucle): por ejemplo, si el video
  empieza "Una IA acaba de resolver…", terminar con "…y todo empezó porque".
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
- Título (es/en): máximo 80 caracteres, con un emoji y #shorts al final (después se elige el mejor de 5).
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
IMPORTANTE: el guion cuenta una noticia RECIENTE (puede ser posterior a lo que tú sabes) y ya fue verificado
frase a frase contra el artículo original. NO juzgues si los hechos son ciertos según tu conocimiento: no lo
rechaces por "no conocer" un descubrimiento. Solo rechaza por las normas de arriba.

{guion}

Responde SOLO JSON: {{"ok": true o false, "motivo": "..."}}"""


PLANTILLA_ARTE = """Eres director de arte y de fotografía de videos virales (YouTube Shorts / TikTok) sobre {estilo}.
Para cada escena tienes la frase que dice la voz y una idea de imagen. Decide el MEJOR medio para que el
espectador vea exactamente lo que se dice, de lo más real y exacto a lo menos:
- "animacion": cuando la frase da una cifra, una fórmula, una comparación de cantidades, una curva o una forma
  geométrica. Es exacta y muy clara. Úsala sobre todo en matemáticas (2 a 5 por video), y en IA para cifras.
  Tipos (da SOLO datos, nada de código):
    {{"tipo": "numero", "desde": 0, "hasta": 300, "unidad": {{"es": "años sin resolver", "en": "years unsolved"}}}}
    {{"tipo": "ecuacion", "texto": "x² + y² = z²"}}  (símbolos unicode, máximo 30 caracteres)
    {{"tipo": "grafica", "funcion": "x**2 - 2", "xmin": -3, "xmax": 3, "etiqueta": {{"es": "...", "en": "..."}}}}
       (funcion solo con x, números, + - * / ** y sin cos tan exp log sqrt abs)
    {{"tipo": "barras", "valores": [{{"nombre": {{"es": "Humanos", "en": "Humans"}}, "valor": 300}},
                                   {{"nombre": {{"es": "IA", "en": "AI"}}, "valor": 2}}]}}  (2 a 4 barras)
    {{"tipo": "figura", "forma": "circulo|triangulo|cuadrado|hexagono|red|espiral"}}
  Las cifras deben ser EXACTAMENTE las de la frase.
- "foto": cuando la frase nombra algo REAL y concreto que existe en fotos (una persona famosa, un matemático
  histórico, una universidad, un lugar, un objeto o chip concreto). "foto" = el título EXACTO del artículo de
  Wikipedia en inglés sobre eso (por ejemplo "Henri Poincaré", "Princeton University", "Nvidia").
- "video": cuando sirve una toma real genérica en movimiento (gente programando, centro de datos, laboratorio,
  ciudad, cohete, cerebro en resonancia, estudiantes en clase). "video" = 2-4 palabras en inglés para buscar
  en un banco de videos (por ejemplo "data center servers", "scientist laboratory").
- "ia": lo imaginado o simbólico que no existe en foto ni video (un robot resolviendo un problema, una esfera
  de 4 dimensiones, una analogía visual).
Usa una mezcla variada: no repitas el mismo medio más de 3 escenas seguidas.

Además, para TODAS las escenas escribe "prompt": el prompt definitivo en inglés para un generador de imágenes
fotorrealista (FLUX), de 40 a 80 palabras, que se usará si el medio elegido no está disponible:
- Muestra de forma LITERAL y obvia lo que dice la frase (objeto, acción o analogía física súper gráfica).
- Escenografía concreta y correcta, sujeto principal claro, cámara, lente, luz y paleta viva; realista.
- SIN letras, palabras, números escritos, pantallas con texto, logotipos ni personas reales reconocibles.
- EVITA pizarras, papeles o pantallas con escritura, primeros planos de manos y multitudes de caras.
- Coherencia visual entre escenas.

ESCENAS:
{escenas}

Responde SOLO JSON: {{"escenas": [{{"visual": "animacion|foto|video|ia", "animacion": {{...}} o null,
  "foto": "..." o "", "video": "..." o "", "prompt": "..."}}, ...]}} con exactamente {n} escenas en orden."""

PLANTILLA_TITULOS = """Eres experto en títulos virales de YouTube Shorts y TikTok de divulgación sobre {estilo}.
Este es el video (resumen y primera frase):
Resumen: {resumen}
Gancho: {gancho}
Hechos de la fuente (no exageres más allá de esto): {hechos}

Escribe 5 títulos distintos en español y 5 en inglés (máximo 70 caracteres sin contar el emoji), usando
técnicas probadas: curiosidad ("lo que nadie esperaba"), una cifra concreta, contraste (humanos vs IA),
urgencia ("acaba de"). Prohibido mentir o prometer más de lo que el video cuenta. Con 1 emoji, sin hashtags.
Después elige el que más clics conseguiría sin ser engañoso.

Responde SOLO JSON: {{"es": ["...", ...], "en": ["...", ...], "mejor_es": <índice 0-4>, "mejor_en": <índice 0-4>}}"""


def dirigir_arte(g, categoria):
    """Elige el medio de cada escena (animación, foto real, video real o imagen IA) y escribe el prompt de IA.
    Si falla, todas las escenas se quedan con imagen IA y la idea original."""
    escenas = [e for c in g["clips"] for e in c.get("escenas", [])]
    if not escenas:
        return
    lista = "\n".join(f"{k + 1}. Frase: \"{e.get('es', '')}\" | Idea: {e.get('imagen', '')}"
                       for k, e in enumerate(escenas))
    try:
        r = gemini(PLANTILLA_ARTE.format(estilo=ESTILO[categoria], escenas=lista, n=len(escenas)), temperatura=0.5)
        nuevas = r.get("escenas") if isinstance(r, dict) else None
        if not (isinstance(nuevas, list) and len(nuevas) == len(escenas) and all(isinstance(x, dict) for x in nuevas)):
            print("  Director de arte: respuesta no válida; uso las ideas originales")
            return
        cuenta = {}
        for e, n in zip(escenas, nuevas):
            prompt = n.get("prompt")
            if isinstance(prompt, str) and len(prompt) > 30:
                e["idea"], e["imagen"] = e.get("imagen", ""), re.sub(r"\s+", " ", prompt).strip()[:900]
            visual = n.get("visual") if n.get("visual") in ("animacion", "foto", "video", "ia") else "ia"
            e["visual"] = visual
            if visual == "animacion" and isinstance(n.get("animacion"), dict):
                e["animacion"] = n["animacion"]
            elif visual == "foto" and isinstance(n.get("foto"), str) and n["foto"].strip():
                e["foto"] = n["foto"].strip()[:80]
            elif visual == "video" and isinstance(n.get("video"), str) and n["video"].strip():
                e["video"] = n["video"].strip()[:60]
            else:
                e["visual"] = "ia"
            cuenta[e["visual"]] = cuenta.get(e["visual"], 0) + 1
        normalizar(g)
        print("  Director de arte:", ", ".join(f"{v} {k}" for k, v in cuenta.items()))
    except RuntimeError as e:
        print(f"  Director de arte no disponible ({e}); uso las ideas originales")


PLANTILLA_TITULOS_VERIFICAR = """Eres verificador de datos. Para cada TÍTULO, decide si es fiel a la FUENTE: no afirma más de
lo que la fuente dice (por ejemplo, "resolvió" cuando solo avanzó, "rompe" cuando solo debilita, cifras o
protagonistas que no aparecen). Un título llamativo está bien si es verdad.
Título verificado de referencia: {referencia}

FUENTE:
\"\"\"{texto}\"\"\"

TÍTULOS:
{lista}

Responde SOLO JSON: {{"fieles": [<números de los títulos fieles>]}}"""


def titulos_virales(g, categoria, texto_fuente):
    """Genera 5 títulos por idioma y se queda con el mejor. Si falla, se mantiene el del guion."""
    try:
        gancho = g["clips"][0]["escenas"][0]
        r = gemini(PLANTILLA_TITULOS.format(estilo=ESTILO[categoria], resumen=g["resumen"]["es"],
                                            gancho=gancho.get("es", ""), hechos=texto_fuente[:2500]),
                   temperatura=0.8)
        for i in ("es", "en"):
            opciones = r.get(i) if isinstance(r, dict) else None
            k = r.get(f"mejor_{i}") if isinstance(r, dict) else None
            if not (isinstance(opciones, list) and opciones):
                continue
            opciones = [re.sub(r"#\w+|https?://\S+|[<>]", "", str(t)).strip() for t in opciones[:5]]
            # otro Gemini comprueba que no exageren; el elegido debe estar entre los fieles
            v = gemini(PLANTILLA_TITULOS_VERIFICAR.format(
                referencia=g["titulo"][i], texto=texto_fuente[:6000],
                lista="\n".join(f"{n}. {t}" for n, t in enumerate(opciones))), temperatura=0)
            fieles = [n for n in (v.get("fieles") if isinstance(v, dict) else []) or []
                      if isinstance(n, int) and 0 <= n < len(opciones) and 10 <= len(opciones[n]) <= 85]
            if not fieles:
                print(f"  Títulos {i}: ninguno pasó la verificación; uso el del guion")
                continue
            elegido = k if k in fieles else fieles[0]
            print(f"  Título {i}: {opciones[elegido]}")
            g["titulo"][i] = opciones[elegido]
    except (RuntimeError, KeyError, IndexError, TypeError) as e:
        print(f"  Títulos virales no disponibles ({e}); uso los del guion")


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
    titulos_virales(g, categoria, c["texto"])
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
