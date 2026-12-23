#!/usr/bin/env python3
"""Calendario y publicación de los videos "por dentro".

  python3 publicar.py --hueco                 dice qué hacer: HUECO=... y TEMA=... (tema ya hecho y sin publicar)
  python3 publicar.py --subir CARPETA         sube el video de CARPETA y lo programa en el próximo hueco libre
"""
import argparse
import json
import os
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path

AQUI = Path(__file__).resolve().parent
RAIZ = AQUI.parent.parent
CALENDARIO = RAIZ / "videos" / "calendario.json"
YA = RAIZ / "videos" / "publicar_ya.txt"  # si existe, el próximo video sale enseguida, además de los horarios fijos
HORAS_UTC = (16, 21, 0)  # 13:00, 18:00 y 21:00 de Argentina (11:00/16:00/19:00 Colombia y Perú, 10:00/15:00/18:00 México)
MARGEN = timedelta(minutes=20)


def calendario():
    return json.loads(CALENDARIO.read_text()) if CALENDARIO.exists() else {}


def hueco_libre(ahora=None, horas=26):
    """Próximo horario sin video dentro de las próximas `horas`, o None."""
    ahora = ahora or datetime.now(timezone.utc)
    if YA.exists():
        return (ahora + timedelta(minutes=12)).strftime("%Y-%m-%dT%H:%M:%SZ")
    dia, cal = ahora.replace(hour=0, minute=0, second=0, microsecond=0), calendario()
    for h in sorted(dia + timedelta(days=d, hours=x) for d in range(3) for x in HORAS_UTC):
        if ahora + MARGEN <= h <= ahora + timedelta(hours=horas) and h.strftime("%Y-%m-%dT%H:%M:%SZ") not in cal:
            return h.strftime("%Y-%m-%dT%H:%M:%SZ")
    return None


def pendiente():
    """Primer tema ya hecho que todavía no está en el calendario."""
    hechos = {v["tema"] for v in calendario().values()}
    return next((p for p in sorted((AQUI / "temas").glob("[0-9]*.py")) if p.stem not in hechos), None)


def subir(carpeta):
    sys.path.insert(0, str(AQUI.parent))
    import subir_buffer
    import subir_tiktok
    import subir_youtube
    mp4 = next(Path(carpeta).glob("*-es.mp4"))
    if mp4.stem.removesuffix("-es") in {v["tema"] for v in calendario().values()}:
        print("Este video ya está en el calendario: no lo repito")
        return
    hueco = hueco_libre()
    if not hueco:
        print("No queda ningún hueco libre: no subo nada")
        return
    config = json.loads((RAIZ / "config.json").read_text())
    vid = subir_youtube.subir(mp4, "public" if config.get("youtube_publico") else "private", publicar_en=hueco, realista=False)
    cal = calendario()
    cal[hueco] = {"tema": mp4.stem.removesuffix("-es"), "youtube": vid}
    guardar = lambda: CALENDARIO.write_text(json.dumps(dict(sorted(cal.items())), ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    guardar()
    YA.unlink(missing_ok=True)
    if os.environ.get("BUFFER_API_KEY", "").strip():
        try:  # vía principal: Buffer lo publica en TikTok, público y a la misma hora que YouTube
            cal[hueco]["buffer"] = subir_buffer.programar(mp4, hueco)
            cal[hueco]["tiktok"] = "programado con Buffer"
        except Exception as e:  # noqa: BLE001
            print(f"::warning::Buffer falló: {e}")
        guardar()
    if "buffer" not in cal[hueco] and os.environ.get("TIKTOK_REFRESH_TOKEN", "").strip():
        try:  # TikTok nunca debe tumbar YouTube
            subir_tiktok.subir(mp4, config.get("tiktok_privacidad", "SELF_ONLY"))
            reg = json.loads(subir_youtube.REGISTRO.read_text()).get(f"tiktok:{mp4.name}", {})
            cal[hueco]["tiktok"] = "en la bandeja: falta tocar Publicar" if reg.get("privacidad") == "BANDEJA" else "subido"
        except (Exception, SystemExit) as e:  # noqa: BLE001
            print(f"::warning::TikTok falló: {e}")
            cal[hueco]["tiktok"] = f"falló: {str(e)[:150]}"
        guardar()
    print(f"PROGRAMADO {hueco}: https://youtu.be/{vid}")
    if os.environ.get("GITHUB_STEP_SUMMARY"):  # la bandeja de TikTok no recibe el texto: se deja listo para copiar
        meta = json.loads(mp4.with_suffix(".json").read_text(encoding="utf-8"))
        texto = meta["titulo"] + "\n" + meta["descripcion"].split("\n\n")[-1]
        with open(os.environ["GITHUB_STEP_SUMMARY"], "a", encoding="utf-8") as f:
            f.write(f"### Texto para TikTok\n```\n{texto}\n```\nTikTok: {cal[hueco].get('tiktok', 'sin subir')} · YouTube: https://youtu.be/{vid} ({hueco})\n")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--hueco", action="store_true")
    ap.add_argument("--subir", metavar="CARPETA")
    a = ap.parse_args()
    if a.hueco:
        p = pendiente()
        # sin cola no se genera nada, salvo que config.json diga "generar_solo": true y no haya videos esperando el visto bueno
        solo = json.loads((RAIZ / "config.json").read_text()).get("generar_solo", False)
        espera = not p and (not solo or any((AQUI / "por_aprobar").glob("*.py")))
        print(f"HUECO={'' if espera else hueco_libre() or ''}")
        print(f"TEMA={p.relative_to(AQUI) if p else ''}")
    elif a.subir:
        subir(a.subir)
