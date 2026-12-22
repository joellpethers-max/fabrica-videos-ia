#!/usr/bin/env python3
"""Ejecución diaria completa, sin Claude: investigar -> guion -> verificar -> video ES/EN -> YouTube.

Uso:  python3 fabrica/diario.py [--categoria ia|matematicas] [--sin-subir] [--tema temas/NNN-slug.json]

La categoría alterna por día (pares: IA, impares: matemáticas) salvo que se indique.
Si falla algo, termina con código de error (GitHub avisa por correo).
"""
import argparse
import json
import os
import sys
import traceback
from datetime import date
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import crear_video  # noqa: E402
import guionista  # noqa: E402
import investigar  # noqa: E402
import subir_tiktok  # noqa: E402
import subir_youtube  # noqa: E402

RAIZ = Path(__file__).resolve().parent.parent


def resumen(lineas):
    texto = "\n".join(lineas)
    print("\n" + texto)
    if os.environ.get("GITHUB_STEP_SUMMARY"):
        with open(os.environ["GITHUB_STEP_SUMMARY"], "a", encoding="utf-8") as f:
            f.write(texto + "\n")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--categoria", choices=["ia", "matematicas"])
    ap.add_argument("--sin-subir", action="store_true")
    ap.add_argument("--tema", help="producir y subir un tema ya escrito (video especial) en vez de investigar")
    a = ap.parse_args()
    os.chdir(RAIZ)

    if os.environ.get("GITHUB_ACTIONS"):
        necesarios = ["GEMINI_API_KEY", "CF_ACCOUNT_ID", "CF_API_TOKEN"]
        if not a.sin_subir:
            necesarios += ["YT_CLIENT_ID", "YT_CLIENT_SECRET", "YT_REFRESH_TOKEN"]
        faltan = [n for n in necesarios if not os.environ.get(n, "").strip()]
        if faltan:
            raise RuntimeError("Faltan estos secretos en GitHub (Settings → Secrets and variables → Actions → "
                               "pestaña Secrets → New repository secret): " + ", ".join(faltan))
    config = json.loads((RAIZ / "config.json").read_text())
    if a.tema:
        ruta = (RAIZ / a.tema).resolve()
        if ruta.parent != RAIZ / "temas" or not ruta.exists():
            raise RuntimeError(f"El tema debe ser un archivo existente de temas/: {a.tema}")
        tema = json.loads(ruta.read_text())
        print(f"== Video especial: {tema['titulo']['es']}")
    else:
        categoria = a.categoria or ("ia" if date.today().toordinal() % 2 == 0 else "matematicas")
        usados = [json.loads(p.read_text()).get("fuente_principal", "") for p in (RAIZ / "temas").glob("*.json")]

        print(f"== Investigando: {categoria}")
        cands = investigar.candidatos(categoria, usados)
        if not cands:
            otra = "matematicas" if categoria == "ia" else "ia"
            print(f"  Sin candidatos de {categoria}; pruebo {otra}")
            categoria, cands = otra, investigar.candidatos(otra, usados)
        if not cands:
            raise RuntimeError("No encontré ningún tema con un artículo legible")

        print(f"== Escribiendo guion ({len(cands)} candidatos)")
        ruta = guionista.crear_tema(categoria, cands)
        tema = json.loads(ruta.read_text())

    print("== Produciendo videos")
    videos = crear_video.producir(ruta, config.get("idiomas", ["es"]))

    enlaces = {}
    if not a.sin_subir:
        privacidad = "public" if config.get("youtube_publico") else "private"
        for idioma, mp4 in videos.items():
            print(f"== Subiendo a YouTube ({idioma}, {privacidad})")
            enlaces[idioma] = f"https://youtu.be/{subir_youtube.subir(mp4, privacidad)}"

    if not a.sin_subir and os.environ.get("TIKTOK_REFRESH_TOKEN", "").strip():
        for idioma in config.get("tiktok_idiomas", ["es"]):
            if idioma not in videos:
                continue
            print(f"== Subiendo a TikTok ({idioma})")
            try:  # TikTok nunca debe tumbar el día: YouTube ya está subido
                subir_tiktok.subir(videos[idioma], config.get("tiktok_privacidad", "SELF_ONLY"))
                enlaces[f"tiktok-{idioma}"] = "subido (míralo en la app de TikTok)"
            except Exception as e:  # noqa: BLE001
                print(f"  TikTok falló: {e}")
                enlaces[f"tiktok-{idioma}"] = f"falló: {str(e)[:200]}"

    resumen([f"### {tema['titulo']['es']}",
             f"- Categoría: {tema.get('categoria', '?')} · Fuente: {tema['fuente_principal']}",
             *[f"- {'YouTube ' + k if '-' not in k else k}: {v}" for k, v in enlaces.items()],
             f"- Archivos: {', '.join(str(v.relative_to(RAIZ)) for v in videos.values())}"])


if __name__ == "__main__":
    try:
        main()
    except SystemExit:
        raise
    except Exception:  # noqa: BLE001
        traceback.print_exc()
        resumen(["### ❌ La fábrica falló hoy", "```", traceback.format_exc()[-1500:], "```"])
        sys.exit(1)
