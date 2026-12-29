#!/usr/bin/env python3
"""Programa un video público en TikTok a través de Buffer (plan gratis: hasta 10 en cola por canal).

Uso: python3 subir_buffer.py --comprobar VIDEO    sube VIDEO, crea un borrador y lo borra: no publica nada
Clave: variable BUFFER_API_KEY, con permisos de cuenta, posts y assets (leer y escribir).
"""
import argparse
import base64
import json
import sys
import time
import urllib.error
import urllib.request
from pathlib import Path

from comun import clave

ERROR_CLAVE = ("la clave de Buffer no sirve o le faltan permisos: regenerala en https://publish.buffer.com/settings/api "
               "marcando account, posts y assets (leer y escribir)")
CREAR = """mutation($i: CreatePostInput!) { createPost(input: $i) {
  ... on PostActionSuccess { post { id status dueAt } } ... on MutationError { message } } }"""


def _pedir(url, datos, cabeceras, timeout=60):
    req = urllib.request.Request(url, data=datos, method="POST",
                                 headers={"Authorization": f"Bearer {clave('BUFFER_API_KEY')}", "User-Agent": "fabrica-videos-ia/1.0", **cabeceras})
    try:
        with urllib.request.urlopen(req, timeout=timeout) as r:
            return json.loads(r.read())
    except urllib.error.HTTPError as e:
        if e.code in (401, 403):
            raise RuntimeError(f"{ERROR_CLAVE} (HTTP {e.code})") from None
        raise RuntimeError(f"Buffer HTTP {e.code}: {e.read()[:300].decode('utf-8', 'replace')}") from None


def _gql(consulta, **variables):
    d = _pedir("https://api.buffer.com", json.dumps({"query": consulta, "variables": variables}).encode(), {"Content-Type": "application/json"})
    if d.get("errors"):
        codigos = [e.get("extensions", {}).get("code") for e in d["errors"]]
        extra = f" ({ERROR_CLAVE})" if {"UNAUTHORIZED", "FORBIDDEN"} & set(codigos) else ""
        raise RuntimeError(f"Buffer: {d['errors'][0].get('message')}{extra}")
    return d["data"]


def canal_tiktok():
    """(organización, canal) del TikTok conectado."""
    for org in _gql("{ account { organizations { id } } }")["account"]["organizations"]:
        for c in _gql("query($o: OrganizationId!) { channels(input: {organizationId: $o}) { id service isQueuePaused } }", o=org["id"])["channels"]:
            if c["service"] == "tiktok":
                if c["isQueuePaused"]:
                    print("::warning::La cola de TikTok está en pausa en Buffer: reactivala en https://publish.buffer.com")
                return org["id"], c["id"]
    raise RuntimeError("no hay ningún TikTok conectado en Buffer: https://publish.buffer.com/channels")


def _subir_archivo(org, video):
    b64 = lambda x: base64.b64encode(x.encode()).decode()
    a = _pedir("https://uploads.buffer.com/uploads", video.read_bytes(),
               {"Tus-Resumable": "1.0.0", "Content-Type": "application/offset+octet-stream", "Upload-Length": str(video.stat().st_size),
                "Upload-Metadata": f"filename {b64('video.mp4')},organizationId {b64(org)}"}, timeout=600)
    if a.get("status") != "ready":
        raise RuntimeError(f"Buffer no pudo leer el video: {json.dumps(a)[:200]}")
    return a["id"]


def _crear(entrada):
    r = _gql(CREAR, i=entrada)["createPost"]
    if "post" not in r:
        raise RuntimeError(f"Buffer rechazó la publicación: {r.get('message')}")
    return r["post"]


def texto(meta):
    tags = " ".join(t for t in meta["descripcion"].split() if t.startswith("#") and t.lower() != "#shorts")
    return (meta["titulo"].replace("#shorts", "").strip() + " " + tags + " #fyp").strip()


def programar(video: Path, cuando: str, borrador=False):
    """Deja el video programado en TikTok, público, a la hora `cuando` (UTC, ISO 8601). Devuelve el id de Buffer."""
    meta = json.loads(video.with_suffix(".json").read_text(encoding="utf-8")) if not borrador else {"titulo": "Prueba", "descripcion": ""}
    org, canal = canal_tiktok()
    post = _crear({"text": texto(meta), "channelId": canal, "schedulingType": "automatic", "mode": "customScheduled", "dueAt": cuando,
                   "saveToDraft": borrador, "metadata": {"tiktok": {"isAiGenerated": True}},
                   "assets": [{"video": {"id": _subir_archivo(org, video), "metadata": {"thumbnailOffset": 0 if borrador else 1500}}}]})
    print(f"BUFFER: {post['status']} para {post['dueAt']}")
    return post["id"]


def borrar(pid):
    r = _gql("mutation($i: DeletePostInput!) { deletePost(input: $i) { __typename ... on MutationError { message } } }", i={"id": pid})["deletePost"]
    if r["__typename"] != "DeletePostSuccess":
        raise RuntimeError(f"Buffer no borró {pid}: {r}")


def reemplazar(video: Path):
    """Cambia un TikTok ya programado (y todavía sin publicar) por la versión nueva del mismo tema, a la misma hora."""
    ruta = Path(__file__).resolve().parent.parent / "videos" / "calendario.json"
    cal = json.loads(ruta.read_text(encoding="utf-8"))
    hora, v = next((h, v) for h, v in cal.items() if v["tema"] == video.stem.removesuffix("-es"))
    viejo = v["buffer"]
    if hora < time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime(time.time() + 420)):
        raise RuntimeError(f"{v['tema']} sale a las {hora}: no queda tiempo para cambiarlo")
    estado = _gql("query($i: PostInput!) { post(input: $i) { status } }", i={"id": viejo})["post"]["status"]
    if estado != "scheduled":
        raise RuntimeError(f"{v['tema']} está en estado {estado}: no lo toco")
    nuevo = programar(video, hora)
    try:
        borrar(viejo)
    except RuntimeError:
        borrar(nuevo)  # nunca dos veces el mismo video
        raise
    v["buffer"] = nuevo
    ruta.write_text(json.dumps(cal, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"REEMPLAZADO en TikTok {hora} {v['tema']}: {viejo} -> {nuevo}")


def comprobar(video):
    pid = programar(video, time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime(time.time() + 7 * 86400)), borrador=True)
    r = _gql("mutation($i: DeletePostInput!) { deletePost(input: $i) { __typename ... on MutationError { message } } }", i={"id": pid})["deletePost"]
    print("Borrador de prueba borrado" if r["__typename"] == "DeletePostSuccess" else f"No se pudo borrar el borrador: {r}")
    print("BUFFER LISTO: clave, permisos y TikTok conectados")


def estados():
    """Estado real en TikTok de los últimos videos enviados a Buffer."""
    cal = json.loads((Path(__file__).resolve().parent.parent / "videos" / "calendario.json").read_text(encoding="utf-8"))
    for hora, v in [x for x in sorted(cal.items()) if x[1].get("buffer")][-6:]:
        try:
            q = _gql("query($i: PostInput!) { post(input: $i) { status externalLink error { message } } }", i={"id": v["buffer"]})["post"]
            print(f"TIKTOK {hora} {v['tema']}: {q['status']} {q.get('externalLink') or ''} {(q.get('error') or {}).get('message', '')}")
        except RuntimeError as e:
            print(f"TIKTOK {hora} {v['tema']}: no se pudo consultar ({e})")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--comprobar", metavar="VIDEO")
    ap.add_argument("--estados", action="store_true", help="cómo salieron los últimos videos en TikTok")
    ap.add_argument("--reemplazar", metavar="VIDEO", help="cambia el TikTok ya programado de ese tema por VIDEO")
    a = ap.parse_args()
    try:
        if a.reemplazar:
            reemplazar(Path(a.reemplazar))
        if a.estados:
            estados()
        if a.comprobar:
            comprobar(Path(a.comprobar))
    except (RuntimeError, OSError) as e:
        sys.exit(f"::error::{e}")
