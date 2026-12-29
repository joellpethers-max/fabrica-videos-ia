#!/usr/bin/env python3
"""Voz explicativa de un tema. El tema trae VOZ = [(desde, hasta, "frase")] en segundos; las frases quedan en voces/NNN/00.mp3...

Uso: python voz.py temas/NNN_tema.py [--voz Puck] [--solo 2,5]
Todo el texto va en un solo pedido a Gemini (gratis, 10 al día por modelo) y se corta en las pausas: así la voz no cambia de una frase a otra.
Con --solo se rehacen algunas frases, una por pedido. Después otro pedido escucha cada frase y la compara con el texto.
"""
import argparse, ast, base64, difflib, json, os, re, subprocess, sys, unicodedata, urllib.error, urllib.request  # noqa: E401
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import numpy as np

SR = 44100
API = "https://generativelanguage.googleapis.com/v1beta/models/"
MODELOS = ["gemini-3.8-flash-tts", "gemini-3.8-flash-lite-tts", "gemini-2.5-flash-preview-tts", "gemini-3.1-flash-tts-preview"]
OIDOS = ["gemini-3.5-flash", "gemini-3.7-flash", "gemini-3.6-flash", "gemini-3.1-flash-lite"]
APURO = 1.16                                                              # más rápido que esto suena atropellado


def pedir(modelos, cuerpo):
    for mo in modelos:
        r = urllib.request.Request(API + mo + ":generateContent", json.dumps(cuerpo).encode(), {"Content-Type": "application/json", "x-goog-api-key": os.environ.get("GEMINI_API_KEY", "proxy")})
        try:
            with urllib.request.urlopen(r, timeout=70) as f:
                return json.load(f)["candidates"][0]["content"]["parts"][0]
        except (OSError, KeyError, IndexError, ValueError) as e:
            print(f"  {mo}: {getattr(e, 'code', type(e).__name__)}")
    raise SystemExit("Gemini sin cupo o sin respuesta")


def decir(texto, voz):
    p = pedir(MODELOS, {"contents": [{"parts": [{"text": texto}]}], "generationConfig": {"responseModalities": ["AUDIO"], "speechConfig": {"voiceConfig": {"prebuiltVoiceConfig": {"voiceName": voz}}}}})["inlineData"]
    ent = [] if "wav" in p["mimeType"] else ["-f", "s16le", "-ar", "24000", "-ac", "1"]
    return leer("-", ent, base64.b64decode(p["data"]))


def leer(ruta, ent=(), datos=None):
    b = subprocess.run(["ffmpeg", "-v", "error", *ent, "-i", str(ruta), "-f", "f32le", "-ac", "1", "-ar", str(SR), "-"], input=datos, capture_output=True, check=True).stdout
    return np.frombuffer(b, np.float32).copy()


def recorta(x):
    """Quita el silencio de las puntas."""
    n = 441
    e = np.sqrt(np.convolve(x ** 2, np.ones(n) / n, "same"))
    i = np.flatnonzero(e > .012 * max(e.max(), 1e-6) + .0008)
    return x[max(i[0] - 900, 0):i[-1] + 5000]


def cortar(x, frases):
    """Corta en las pausas que mejor reparten la duración según las letras; prefiere las pausas largas."""
    n = 1323
    e = np.sqrt(np.convolve(x ** 2, np.ones(n) / n, "same"))
    q = np.concatenate([[0], (e < .02 * e.max()).astype(int), [0]])
    d = np.diff(q)
    pau = [((a + b) / 2, (b - a) / SR) for a, b in zip(np.flatnonzero(d == 1), np.flatnonzero(d == -1)) if b - a > .10 * SR and a > 0 and b < len(x)]
    pes = np.cumsum([len(f) + 6 for f in frases]); esp = pes[:-1] / pes[-1] * len(x)
    k, m = len(esp), len(pau)
    if m < k:
        raise SystemExit("faltan pausas para cortar: usar --solo")
    C = np.full((k + 1, m + 1), 1e9); C[0] = 0; de = np.zeros((k + 1, m + 1), int)
    for i in range(1, k + 1):
        for j in range(i, m + 1):
            c = C[i - 1, j - 1] + abs(pau[j - 1][0] - esp[i - 1]) / SR - 3.0 * min(pau[j - 1][1], 1.)
            C[i, j], de[i, j] = min((C[i, j - 1], de[i, j - 1]), (c, j))
    co, j = [], m
    for i in range(k, 0, -1):
        j = de[i, j]; co.append(int(pau[j - 1][0])); j -= 1
    co = [0, *co[::-1], len(x)]
    return [x[a:b] for a, b in zip(co, co[1:])]


def limpio(s):
    s = unicodedata.normalize("NFD", s.lower())
    return re.findall(r"[a-z0-9]+", "".join(c for c in s if not unicodedata.combining(c)))


def main():
    a = argparse.ArgumentParser(); a.add_argument("tema"); a.add_argument("--voz", default="Charon"); a.add_argument("--solo", default=""); a = a.parse_args()
    voz_ = next(ast.literal_eval(n.value) for n in ast.parse(Path(a.tema).read_text(encoding='utf-8')).body if isinstance(n, ast.Assign) and getattr(n.targets[0], "id", "") == "VOZ")   # sin cargar el tema: puede no estar el clip
    dst = Path(__file__).parent / "voces" / Path(a.tema).name[:3]; dst.mkdir(parents=True, exist_ok=True)
    fr = [f for *_, f in voz_]
    if a.solo:
        partes = {int(i): decir(fr[int(i)], a.voz) for i in a.solo.split(",")}
    else:
        partes = dict(enumerate(cortar(recorta(decir("\n\n".join(fr), a.voz)), fr)))
    for i, x in partes.items():
        x = recorta(x)
        subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "f32le", "-ar", str(SR), "-ac", "1", "-i", "-", "-b:a", "160k", str(dst / f"{i:02d}.mp3")], input=x.tobytes(), check=True)
    def oir(i):
        r = dst / f"{i:02d}.mp3"
        t0, t1, f = voz_[i]
        L = len(leer(r)) / SR
        t = pedir(OIDOS, {"contents": [{"parts": [{"text": "Transcribe exactamente este audio en español. Solo el texto."}, {"inlineData": {"mimeType": "audio/mp3", "data": base64.b64encode(r.read_bytes()).decode()}}]}]}).get("text", "")
        s = difflib.SequenceMatcher(None, limpio(t), limpio(f)).ratio()
        ok = L / (t1 - t0) <= APURO and s > .9
        print(f"{'ok ' if ok else 'MAL'} {i} {L:.2f} s en {t1 - t0:.2f} (x{L / (t1 - t0):.2f}) parecido {s:.2f}: {t.strip()}", flush=True)
        return ok
    with ThreadPoolExecutor(3) as p:
        mal = [i for i, ok in zip(sorted(partes), p.map(oir, sorted(partes))) if not ok]
    sys.exit(bool(mal))


if __name__ == "__main__":
    main()
