"""Busca temas virales de las últimas semanas, sin claves:
  - IA: historias de Hacker News con más votos/comentarios (API pública de Algolia).
  - Matemáticas: Quanta Magazine (RSS) y Hacker News; si no hay noticias, problemas famosos ya resueltos
    (verificables en Wikipedia).
Cada candidato trae el texto del artículo, para que el guion se base solo en lo que dice la fuente.
"""
import json
import re
import sys
import time
import urllib.parse
from pathlib import Path

from comun import http, http_json, texto_de_html

DIAS = 14
CONSULTAS = {
    "ia": ["AI", "LLM", "OpenAI", "Anthropic", "Gemini", "DeepMind", "AI model", "robot"],
    "matematicas": ["mathematicians", "proof", "conjecture", "theorem", "math problem", "Lean proof"],
}
# Respaldo atemporal: problemas matemáticos famosos ya resueltos (artículo de Wikipedia en inglés).
CLASICOS = [
    "Fermat's Last Theorem", "Poincaré conjecture", "Four color theorem", "Kepler conjecture",
    "Catalan's conjecture", "Sensitivity conjecture", "Boolean Pythagorean triples problem",
    "Happy ending problem", "Seven Bridges of Königsberg", "Squaring the circle", "Weak Goldbach conjecture",
    "Green–Tao theorem", "Erdős discrepancy problem", "Kakeya conjecture", "Bieberbach conjecture",
    "Fundamental lemma (Langlands program)", "Fermat's theorem on sums of two squares", "Einstein problem",
    "Moving sofa problem", "Bunkbed conjecture",
]
NO_FETCH = ("twitter.com", "x.com", "youtube.com", "reddit.com", "news.ycombinator.com", "facebook.com")


def texto_articulo(url):
    try:
        return texto_de_html(http(url, timeout=30, maximo=3_000_000).decode("utf-8", "replace"))
    except Exception as e:  # noqa: BLE001
        print(f"  no pude leer {url[:70]}: {e}")
        return ""


def hacker_news(categoria):
    desde = int(time.time()) - DIAS * 86400
    vistos, res = set(), []
    for q in CONSULTAS[categoria]:
        url = ("https://hn.algolia.com/api/v1/search?" + urllib.parse.urlencode({
            "query": q, "tags": "story", "hitsPerPage": 20,
            "numericFilters": f"created_at_i>{desde},points>80"}))
        try:
            hits = http_json(url, timeout=30)["hits"]
        except Exception as e:  # noqa: BLE001
            print(f"  HN '{q}' falló: {e}")
            continue
        for h in hits:
            u, oid, titulo = h.get("url") or "", h.get("objectID"), h.get("title") or ""
            if not (u.startswith("https://") and oid and titulo) or oid in vistos or any(d in u for d in NO_FETCH):
                continue
            vistos.add(oid)
            res.append({"titulo": titulo, "url": u, "fuente": "Hacker News",
                        "popularidad": (h.get("points") or 0) + 2 * (h.get("num_comments") or 0),
                        "fecha": (h.get("created_at") or "")[:10],
                        "debate": f"https://news.ycombinator.com/item?id={oid}"})
    return res


def quanta():
    try:
        xml = http("https://www.quantamagazine.org/feed/", timeout=30).decode("utf-8", "replace")
    except Exception as e:  # noqa: BLE001
        print(f"  Quanta falló: {e}")
        return []
    res = []
    for it in re.findall(r"(?s)<item>(.*?)</item>", xml):
        cats = re.findall(r"<category><!\[CDATA\[(.*?)\]\]>", it)
        if "Mathematics" not in cats and "Computer Science" not in cats:
            continue
        try:
            titulo = re.search(r"(?s)<title>(.*?)</title>", it).group(1).strip()
            res.append({"titulo": re.sub(r"<!\[CDATA\[|\]\]>", "", titulo),
                        "url": re.search(r"<link>(.*?)</link>", it).group(1).strip(),
                        "fuente": "Quanta Magazine", "popularidad": 1500,  # Quanta es la referencia: prioridad alta
                        "fecha": re.search(r"<pubDate>(.*?)</pubDate>", it).group(1)[5:16]})
        except AttributeError:
            continue
    return res


def clasico(usados):
    for nombre in CLASICOS:
        titulo = urllib.parse.quote(nombre.replace(" ", "_"))
        if any(titulo in u or nombre.replace(" ", "_") in urllib.parse.unquote(u) for u in usados):
            continue
        try:
            d = http_json(f"https://en.wikipedia.org/api/rest_v1/page/summary/{titulo}", timeout=30)
            html = http(f"https://en.wikipedia.org/api/rest_v1/page/html/{titulo}", timeout=30).decode()
        except Exception as e:  # noqa: BLE001
            print(f"  Wikipedia '{nombre}' falló: {e}")
            continue
        if d["content_urls"]["desktop"]["page"] in usados:
            continue
        return {"titulo": d.get("title", nombre), "url": d["content_urls"]["desktop"]["page"],
                "fuente": "Wikipedia", "popularidad": 0, "fecha": "clásico",
                "texto": (d.get("extract", "") + "\n" + texto_de_html(html, 10000))[:12000]}
    return None


def candidatos(categoria, usados, maximo=5, intentos=25, presupuesto_s=360):
    """Devuelve los mejores candidatos con texto suficiente, el más popular primero."""
    lista = hacker_news(categoria) + (quanta() if categoria == "matematicas" else [])
    lista = [c for c in lista if not any(c["url"] in u for u in usados)]
    lista.sort(key=lambda c: -c["popularidad"])
    buenos, inicio = [], time.time()
    for c in lista[:intentos]:
        if len(buenos) >= maximo or time.time() - inicio > presupuesto_s:
            break
        c["texto"] = texto_articulo(c["url"])
        if len(c["texto"]) >= 1500:
            buenos.append(c)
    if categoria == "matematicas" and len(buenos) < 3:
        c = clasico(usados)
        if c:
            buenos.append(c)
    return buenos


if __name__ == "__main__":
    cat = sys.argv[1] if len(sys.argv) > 1 else "ia"
    usados = [json.loads(p.read_text()).get("fuente_principal", "") for p in Path("temas").glob("*.json")]
    for c in candidatos(cat, usados):
        print(c["popularidad"], c["fuente"], c["fecha"], c["titulo"][:80], len(c["texto"]), "chars")
