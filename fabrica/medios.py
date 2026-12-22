"""Medios reales para las escenas: fotos de Wikimedia Commons y clips de video de Pixabay.

Cada búsqueda devuelve candidatos; crear_video.py elige el primero que Gemini (mirándolo) aprueba como
fiel a la narración. Se guardan los créditos para la descripción del video.
- Wikimedia Commons: gratis, sin clave. Licencias libres (CC0, dominio público, CC BY, CC BY-SA): se cita
  autor y licencia en la descripción.
- Pixabay: gratis con PIXABAY_API_KEY (secreto). Licencia de Pixabay: uso libre, se cita "Pixabay".
"""
import html
import json
import os
import re
import time
import urllib.error
import urllib.parse
import urllib.request

AGENTE = "fabrica-videos-ia/1.0 (https://github.com/joellpethers-max/fabrica-videos-ia; bot educativo)"
LICENCIAS_OK = re.compile(r"^(cc0|public domain|pd|cc by(-sa)?( \d\.\d)?|cc-by(-sa)?-\d\.\d)", re.I)


def _get(url, limite=40_000_000, timeout=60):
    for intento in range(4):  # Wikimedia limita por IP (429 + Retry-After): esperar y repetir
        req = urllib.request.Request(url, headers={"User-Agent": AGENTE})
        try:
            with urllib.request.urlopen(req, timeout=timeout) as r:
                return r.read(limite)
        except urllib.error.HTTPError as e:
            if e.code != 429 or intento == 3:
                raise
            time.sleep(min(30, int(e.headers.get("Retry-After") or 5) + 2 * intento))


def _limpiar(s):
    return re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", "", str(s or "")))).strip()[:80]


def _info_commons(archivo):
    """Licencia y autor de un archivo de Commons (sin usar el buscador). None si no es de Commons o no es libre."""
    q = urllib.parse.urlencode({"action": "query", "format": "json", "titles": "File:" + archivo,
                                "prop": "imageinfo", "iiprop": "url|size|mime|extmetadata", "iiurlwidth": 1280})
    try:
        d = json.loads(_get("https://commons.wikimedia.org/w/api.php?" + q, 3_000_000))
    except (urllib.error.URLError, OSError, ValueError):
        return None
    for p in (d.get("query") or {}).get("pages", {}).values():
        if "missing" in p:
            return None
        return p
    return None


def _candidato(p):
    info = (p.get("imageinfo") or [{}])[0]
    meta = info.get("extmetadata") or {}
    lic = _limpiar((meta.get("LicenseShortName") or {}).get("value"))
    if info.get("mime") not in ("image/jpeg", "image/png") or info.get("width", 0) < 500 \
            or not LICENCIAS_OK.match(lic):
        return None
    autor = _limpiar((meta.get("Artist") or {}).get("value")) or "Wikimedia Commons"
    if "unknown author" in autor.lower():
        autor = "autor desconocido"
    datos = b""
    for url in (info.get("thumburl"), info.get("url") if info.get("size", 0) < 15_000_000 else None):
        if not url:
            continue
        try:
            datos = _get(url)
            break
        except (urllib.error.URLError, OSError):
            continue
    if len(datos) < 20000:
        return None
    return datos, f"{p.get('title', '').removeprefix('File:')[:60]} — {autor} ({lic}), Wikimedia Commons"


def foto_wikipedia(articulo):
    """Foto principal del artículo de Wikipedia en inglés, si es libre y está en Commons."""
    try:
        d = json.loads(_get("https://en.wikipedia.org/api/rest_v1/page/summary/"
                            + urllib.parse.quote(articulo.strip().replace(" ", "_")), 2_000_000))
    except (urllib.error.URLError, OSError, ValueError):
        return None
    fuente = (d.get("originalimage") or {}).get("source", "")
    if "/commons/" not in fuente:
        return None  # imágenes locales de Wikipedia suelen no ser libres
    archivo = urllib.parse.unquote(fuente.split("?", 1)[0].rsplit("/", 1)[-1])
    p = _info_commons(archivo)
    return _candidato(p) if p else None


def fotos_wikimedia(busqueda, maximo=4):
    """[(bytes_jpg, credito)] de fotos de Commons para algo real y concreto (persona, lugar, objeto)."""
    if not busqueda:
        return []
    salida = []
    principal = foto_wikipedia(busqueda)
    if principal:
        salida.append(principal)
    q = urllib.parse.urlencode({
        "action": "query", "format": "json", "generator": "search", "gsrnamespace": 6, "gsrlimit": 10,
        "gsrsearch": f"{busqueda} filetype:bitmap", "prop": "imageinfo",
        "iiprop": "url|size|mime|extmetadata", "iiurlwidth": 1280})
    d = {}
    for intento in range(3):
        try:
            d = json.loads(_get("https://commons.wikimedia.org/w/api.php?" + q, 5_000_000))
        except (urllib.error.URLError, OSError, ValueError) as e:
            print(f"  Wikimedia no disponible: {e}")
            return salida
        if "too-busy" not in str((d.get("error") or {}).get("code", "")):
            break
        time.sleep(6 * (intento + 1))  # el buscador de Commons está saturado: esperar un poco
    if d.get("error"):
        print(f"  Wikimedia: {d['error'].get('info', d['error'])}")
        return salida
    paginas = sorted((d.get("query") or {}).get("pages", {}).values(), key=lambda p: p.get("index", 99))
    for p in paginas:
        c = _candidato(p)
        if c:
            salida.append(c)
        if len(salida) >= maximo:
            break
    return salida


def videos_pixabay(busqueda, maximo=3):
    """[(bytes_mp4, credito)] de clips reales de Pixabay. Sin clave devuelve []."""
    clave = os.environ.get("PIXABAY_API_KEY", "").strip()
    if not (clave and busqueda):
        return []
    q = urllib.parse.urlencode({"key": clave, "q": busqueda[:90], "per_page": 8, "safesearch": "true",
                                "video_type": "film"})
    try:
        d = json.loads(_get("https://pixabay.com/api/videos/?" + q, 5_000_000))
    except (urllib.error.URLError, OSError, ValueError) as e:
        print(f"  Pixabay no disponible: {e}")
        return []
    salida = []
    for h in d.get("hits", []):
        v = h.get("videos") or {}
        mejor = next((v[k] for k in ("large", "medium") if (v.get(k) or {}).get("url")
                      and 1200 <= (v[k].get("width") or 0) <= 2600), None) or v.get("medium")
        if not (mejor and mejor.get("url")) or (h.get("duration") or 0) < 3:
            continue
        try:
            datos = _get(mejor["url"], 60_000_000, timeout=120)
        except (urllib.error.URLError, OSError):
            continue
        salida.append((datos, f"Video de {h.get('user', 'Pixabay')} en Pixabay ({h.get('pageURL', '')})"))
        if len(salida) >= maximo:
            break
    return salida
