#!/usr/bin/env python3
"""Sube un video a TikTok con la Content Posting API (Direct Post).

Uso:
  python3 fabrica/subir_tiktok.py salida/<slug>/<slug>-es.mp4
  python3 fabrica/subir_tiktok.py --conectar CODIGO     # una vez: cambia el código de autorización por el refresh token

Claves (secretos de GitHub o variables de entorno):
  TIKTOK_CLIENT_KEY, TIKTOK_CLIENT_SECRET, TIKTOK_REFRESH_TOKEN

Mientras TikTok no apruebe la app, solo se puede publicar como privado (SELF_ONLY): config.json
"tiktok_privacidad". Cuando la aprueben, cambiarlo a "PUBLIC_TO_EVERYONE".
"""
import argparse
import json
import os
import subprocess
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
REGISTRO = RAIZ / "videos" / "subidos.json"
API = "https://open.tiktokapis.com/v2"
# TikTok cambia el refresh token en cada uso y anula el anterior: el vigente se guarda aquí,
# cifrado con TIKTOK_CLIENT_SECRET (el repositorio es público). El secreto TIKTOK_REFRESH_TOKEN
# solo se usa si este archivo no existe o su token ya no vale.
TOKEN_CIFRADO = RAIZ / "videos" / "tiktok_token.enc"
REDIRECCION = "https://joellpethers-max.github.io/fabrica-videos/tiktok.html"


def _pedir(url, datos=None, cabeceras=None, metodo=None, timeout=120):
    req = urllib.request.Request(url, data=datos, method=metodo, headers=cabeceras or {})
    try:
        with urllib.request.urlopen(req, timeout=timeout) as r:
            cuerpo = r.read()
    except urllib.error.HTTPError as e:
        cuerpo = e.read()
        raise RuntimeError(f"TikTok HTTP {e.code}: {cuerpo[:400].decode('utf-8', 'replace')}") from None
    return json.loads(cuerpo) if cuerpo else {}


def _token(datos):
    d = _pedir(f"{API}/oauth/token/", urllib.parse.urlencode(datos).encode(),
               {"Content-Type": "application/x-www-form-urlencoded"}, "POST")
    if "access_token" not in d:
        raise RuntimeError(f"TikTok no dio token: {d.get('error')} {d.get('error_description')}")
    return d


def _claves():
    k, s = os.environ.get("TIKTOK_CLIENT_KEY", "").strip(), os.environ.get("TIKTOK_CLIENT_SECRET", "").strip()
    if not (k and s):
        raise RuntimeError("Faltan TIKTOK_CLIENT_KEY y TIKTOK_CLIENT_SECRET")
    return k, s


def _openssl(datos: bytes, descifrar: bool) -> bytes:
    _, secreto = _claves()
    orden = ["openssl", "enc", "-aes-256-cbc", "-pbkdf2", "-iter", "200000", "-salt", "-a", "-A",
             "-pass", "env:TT_PASE"] + (["-d"] if descifrar else [])
    r = subprocess.run(orden, input=datos, capture_output=True, env={**os.environ, "TT_PASE": secreto})
    if r.returncode:
        raise RuntimeError("No se pudo " + ("descifrar" if descifrar else "cifrar") + " el token de TikTok")
    return r.stdout


def guardar_refresh(token: str):
    TOKEN_CIFRADO.parent.mkdir(exist_ok=True)
    TOKEN_CIFRADO.write_bytes(_openssl(token.encode(), False) + b"\n")


def conectar(codigo):
    """Cambia el código de la página tiktok.html por el refresh token (válido 365 días)."""
    k, s = _claves()
    d = _token({"client_key": k, "client_secret": s, "code": codigo.strip(),
                "grant_type": "authorization_code", "redirect_uri": REDIRECCION})
    guardar_refresh(d["refresh_token"])
    print("Cuenta conectada (open_id", d.get("open_id", "?")[:8] + "…). Token guardado cifrado en",
          TOKEN_CIFRADO.relative_to(RAIZ), "(haz commit de ese archivo).")


def acceso():
    k, s = _claves()
    candidatos = []
    if TOKEN_CIFRADO.exists():
        try:
            candidatos.append(_openssl(TOKEN_CIFRADO.read_bytes().strip(), True).decode().strip())
        except RuntimeError as e:
            print(f"  {e}; pruebo con el secreto TIKTOK_REFRESH_TOKEN")
    env = os.environ.get("TIKTOK_REFRESH_TOKEN", "").strip()
    if env and env not in candidatos:
        candidatos.append(env)
    if not candidatos:
        raise RuntimeError("Falta el token de TikTok: conecta la cuenta con --conectar CODIGO")
    ultimo = None
    for r in candidatos:
        try:
            d = _token({"client_key": k, "client_secret": s, "grant_type": "refresh_token", "refresh_token": r})
        except RuntimeError as e:
            ultimo = e
            continue
        if d.get("refresh_token") and d["refresh_token"] != r:
            guardar_refresh(d["refresh_token"])  # el anterior ya no vale: guardar el nuevo
        return d["access_token"]
    raise RuntimeError(f"{ultimo}. Hay que volver a conectar la cuenta de TikTok (--conectar CODIGO)")


def subir(video: Path, privacidad="SELF_ONLY"):
    registro = json.loads(REGISTRO.read_text()) if REGISTRO.exists() else {}
    clave = f"tiktok:{video.name}"
    if clave in registro:
        print(f"Ya estaba en TikTok: {video.name}")
        return registro[clave]["publish_id"]
    meta = json.loads(video.with_suffix(".json").read_text(encoding="utf-8"))
    token = acceso()
    auth = {"Authorization": f"Bearer {token}", "Content-Type": "application/json; charset=UTF-8"}

    info = _pedir(f"{API}/post/publish/creator_info/query/", b"{}", auth, "POST").get("data", {})
    opciones = info.get("privacy_level_options") or ["SELF_ONLY"]
    if privacidad not in opciones:
        print(f"  TikTok no permite '{privacidad}' todavía (opciones: {opciones}); uso SELF_ONLY")
        privacidad = "SELF_ONLY" if "SELF_ONLY" in opciones else opciones[0]

    # TikTok: título = texto del post (máx. 2200). Se usa título + hashtags de la descripción.
    tags = " ".join(t for t in meta["descripcion"].split() if t.startswith("#") and t.lower() != "#shorts")
    texto = (meta["titulo"].replace("#shorts", "").strip() + " " + tags + " #fyp").strip()[:2200]
    tam = video.stat().st_size
    origen = {"source": "FILE_UPLOAD", "video_size": tam, "chunk_size": tam, "total_chunk_count": 1}
    try:
        init = _pedir(f"{API}/post/publish/video/init/", json.dumps({
            "post_info": {"title": texto, "privacy_level": privacidad, "disable_duet": False,
                          "disable_comment": False, "disable_stitch": False, "video_cover_timestamp_ms": 1500,
                          "is_aigc": True},
            "source_info": origen,
        }).encode(), auth, "POST")
    except RuntimeError as e:
        if "unaudited_client" not in str(e):
            raise
        # App sin auditar + cuenta pública: va a la bandeja de TikTok y el dueño lo publica con un toque.
        print("  TikTok aún no permite publicar directo: lo mando a la bandeja como borrador")
        privacidad = "BANDEJA"
        init = _pedir(f"{API}/post/publish/inbox/video/init/", json.dumps({"source_info": origen}).encode(), auth, "POST")
    if init.get("error", {}).get("code", "ok") != "ok":
        raise RuntimeError(f"TikTok init: {init['error']}")
    publish_id, url = init["data"]["publish_id"], init["data"]["upload_url"]

    _pedir(url, video.read_bytes(), {"Content-Type": "video/mp4", "Content-Length": str(tam),
                                     "Content-Range": f"bytes 0-{tam - 1}/{tam}"}, "PUT", timeout=600)
    estado = "?"
    for _ in range(40):  # TikTok procesa el video: hasta ~10 min
        time.sleep(15)
        d = _pedir(f"{API}/post/publish/status/fetch/", json.dumps({"publish_id": publish_id}).encode(),
                   auth, "POST").get("data", {})
        estado = d.get("status", "?")
        if estado in ("PUBLISH_COMPLETE", "SEND_TO_USER_INBOX", "FAILED"):
            if estado == "FAILED":
                raise RuntimeError(f"TikTok rechazó el video: {d.get('fail_reason')}")
            break
    registro[clave] = {"publish_id": publish_id, "privacidad": privacidad, "estado": estado,
                       "titulo": meta["titulo"]}
    REGISTRO.parent.mkdir(exist_ok=True)
    REGISTRO.write_text(json.dumps(registro, ensure_ascii=False, indent=2))
    print(f"SUBIDO A TIKTOK ({privacidad}, {estado}): {video.name}")
    return publish_id


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("video", nargs="?")
    ap.add_argument("--conectar", metavar="CODIGO")
    ap.add_argument("--privacidad", default="SELF_ONLY")
    a = ap.parse_args()
    try:
        conectar(a.conectar) if a.conectar else subir(Path(a.video), a.privacidad)
    except RuntimeError as e:
        sys.exit(str(e))
