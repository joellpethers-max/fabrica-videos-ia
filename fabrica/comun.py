"""Utilidades compartidas: HTTP, claves y Gemini (texto) con modelos de reserva.

Las claves se leen de variables de entorno (GitHub Actions). Si no existen, se envía
"proxy-injected": en una sesión de Claude el proxy pone la clave real.
"""
from http.client import HTTPException
import json
import os
import re
import time
import urllib.error
import urllib.request
from html import unescape

UA = "Mozilla/5.0 (fabrica-videos-ia; +https://joellpethers-max.github.io/fabrica-videos/)"

# Modelos de texto, en orden. Cada uno tiene su propio cupo gratis.
GEMINI_TEXTO = ["gemini-3-flash-preview", "gemini-3.5-flash", "gemini-3.8-flash", "gemini-flash-latest",
                "gemini-3.1-flash-lite"]


def clave(nombre):
    return os.environ.get(nombre, "").strip() or "proxy-injected"


def http(url, datos=None, cabeceras=None, timeout=60, metodo=None, maximo=20_000_000):
    if not url.startswith("https://"):
        raise ValueError(f"solo se permiten URLs https: {url[:80]}")
    req = urllib.request.Request(url, data=datos, method=metodo,
                                 headers={"User-Agent": UA, **(cabeceras or {})})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        if not r.geturl().startswith("https://"):
            raise ValueError("redirección a una URL no https")
        return r.read(maximo)


def http_json(url, **kw):
    return json.loads(http(url, **kw))


def texto_de_html(html, limite=12000):
    """Extrae el texto legible de un artículo (sin dependencias externas)."""
    html = re.sub(r"(?is)<(script|style|noscript|svg|header|footer|nav|aside|form)[^>]*>.*?</\1>", " ", html)
    parrafos = re.findall(r"(?is)<(?:p|h1|h2|h3|li|blockquote)[^>]*>(.*?)</(?:p|h1|h2|h3|li|blockquote)>", html)
    texto = "\n".join(unescape(re.sub(r"<[^>]+>", "", p)).strip() for p in parrafos)
    texto = re.sub(r"[ \t]+", " ", texto)
    texto = "\n".join(l for l in texto.splitlines() if len(l.split()) >= 6)
    return texto[:limite]


def gemini(prompt, esquema_json=True, temperatura=0.7, intentos_por_modelo=2, imagenes=(), modelos=None):
    """Llama a Gemini probando los modelos en orden. Devuelve dict (si JSON) o texto.
    imagenes: bytes JPEG/PNG que Gemini debe mirar (revisión visual)."""
    import base64
    partes_in = [{"inlineData": {"mimeType": "image/jpeg", "data": base64.b64encode(b).decode()}} for b in imagenes]
    cuerpo = {"contents": [{"parts": partes_in + [{"text": prompt}]}],
              "generationConfig": {"temperature": temperatura}}
    if esquema_json:
        cuerpo["generationConfig"]["responseMimeType"] = "application/json"
    ultimo = None
    for modelo in (modelos or GEMINI_TEXTO):
        for intento in range(intentos_por_modelo):
            try:
                d = http_json(f"https://generativelanguage.googleapis.com/v1beta/models/{modelo}:generateContent",
                              datos=json.dumps(cuerpo).encode(), timeout=240,
                              cabeceras={"Content-Type": "application/json",
                                         "x-goog-api-key": clave("GEMINI_API_KEY")})
                partes = d["candidates"][0]["content"]["parts"]
                texto = "".join(p.get("text", "") for p in partes if not p.get("thought"))
                if not esquema_json:
                    return texto
                texto = re.sub(r"^```(?:json)?\s*|\s*```$", "", texto.strip())
                return json.loads(texto)
            except urllib.error.HTTPError as e:
                ultimo = f"{modelo}: HTTP {e.code}"
                if e.code in (400, 403, 404):
                    break  # este modelo no sirve; pasa al siguiente
                time.sleep(10 * (intento + 1))
            except (KeyError, IndexError, TypeError, ValueError, OSError, HTTPException,
                    urllib.error.URLError) as e:
                ultimo = f"{modelo}: {type(e).__name__} {e}"
                time.sleep(5)
        print(f"  Gemini {ultimo}; pruebo el siguiente modelo")
    raise RuntimeError(f"Ningún modelo de Gemini respondió ({ultimo})")
