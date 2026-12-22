#!/usr/bin/env python3
"""Sube un video a YouTube con la YouTube Data API v3 (subida reanudable).

Uso:  python3 fabrica/subir_youtube.py videos/001-cleopatra-luna-es.mp4 [--privacidad private|unlisted|public]

Lee el título y la descripción de videos/<nombre>.json y las credenciales de las variables
YT_CLIENT_ID, YT_CLIENT_SECRET y YT_REFRESH_TOKEN. Anota cada subida en videos/subidos.json
para no subir dos veces el mismo archivo.
"""
import argparse
import json
import os
import sys
import urllib.parse
import urllib.request
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
REGISTRO = RAIZ / "videos" / "subidos.json"


def token_acceso():
    faltan = [v for v in ("YT_CLIENT_ID", "YT_CLIENT_SECRET", "YT_REFRESH_TOKEN") if not os.environ.get(v)]
    if faltan:
        sys.exit(f"Faltan variables de entorno: {', '.join(faltan)}")
    datos = urllib.parse.urlencode({
        "client_id": os.environ["YT_CLIENT_ID"].strip(),
        "client_secret": os.environ["YT_CLIENT_SECRET"].strip(),
        "refresh_token": os.environ["YT_REFRESH_TOKEN"].strip(),
        "grant_type": "refresh_token",
    }).encode()
    try:
        with urllib.request.urlopen("https://oauth2.googleapis.com/token", data=datos, timeout=30) as r:
            return json.load(r)["access_token"]
    except urllib.error.HTTPError as e:
        sys.exit(f"Google rechazó las credenciales ({e.code}): {e.read().decode()[:300]}")


def subir(video: Path, privacidad: str, publicar_en=None, realista=True):
    """publicar_en: hora UTC (ISO 8601) para que YouTube lo haga público solo. realista=False: dibujo animado, sin aviso de IA realista."""
    registro = json.loads(REGISTRO.read_text()) if REGISTRO.exists() else {}
    clave = f"youtube:{video.name}"
    if clave in registro:
        print(f"Ya subido: https://youtu.be/{registro[clave]['id']}")
        return registro[clave]["id"]

    meta = json.loads(video.with_suffix(".json").read_text(encoding="utf-8"))
    idioma = "es" if video.stem.endswith("-es") else "en"
    cuerpo = {
        "snippet": {
            "title": meta["titulo"][:100],
            "description": meta["descripcion"][:5000],
            "tags": [t.lstrip("#") for t in meta["descripcion"].split() if t.startswith("#")][:15],
            "categoryId": "27",  # Educación
            "defaultLanguage": idioma,
            "defaultAudioLanguage": idioma,
        },
        "status": {
            "privacyStatus": privacidad,
            "selfDeclaredMadeForKids": False,
            "containsSyntheticMedia": realista,  # aviso obligatorio de contenido IA realista
        },
    }
    if publicar_en and privacidad == "public":  # YouTube exige subirlo privado con publishAt
        cuerpo["status"].update(privacyStatus="private", publishAt=publicar_en)
    token = token_acceso()
    inicio = urllib.request.Request(
        "https://www.googleapis.com/upload/youtube/v3/videos?uploadType=resumable&part=snippet,status",
        data=json.dumps(cuerpo).encode(), method="POST",
        headers={"Authorization": f"Bearer {token}", "Content-Type": "application/json; charset=UTF-8",
                 "X-Upload-Content-Type": "video/mp4", "X-Upload-Content-Length": str(video.stat().st_size)})
    try:
        with urllib.request.urlopen(inicio, timeout=60) as r:
            destino = r.headers["Location"]
        subida = urllib.request.Request(destino, data=video.read_bytes(), method="PUT",
                                        headers={"Authorization": f"Bearer {token}", "Content-Type": "video/mp4"})
        with urllib.request.urlopen(subida, timeout=600) as r:
            res = json.load(r)
    except urllib.error.HTTPError as e:
        sys.exit(f"YouTube rechazó la subida ({e.code}): {e.read().decode()[:500]}")

    vid = res["id"]
    registro[clave] = {"id": vid, "privacidad": res["status"]["privacyStatus"], "titulo": meta["titulo"],
                       **({"publica": publicar_en} if publicar_en else {})}
    REGISTRO.write_text(json.dumps(registro, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"SUBIDO ({res['status']['privacyStatus']}): https://youtu.be/{vid}")
    return vid


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("video", type=Path)
    ap.add_argument("--privacidad", default="private", choices=["private", "unlisted", "public"])
    a = ap.parse_args()
    subir(a.video, a.privacidad)
