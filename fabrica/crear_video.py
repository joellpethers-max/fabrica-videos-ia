#!/usr/bin/env python3
"""Fábrica de videos cortos: un tema JSON -> video vertical (N clips de 10 s) por idioma.

Uso:  python3 fabrica/crear_video.py temas/NNN-slug.json [--idiomas es,en]

Pasos por tema:
  1. Imágenes IA (Pollinations, gratis) -> 2 por clip, compartidas entre idiomas.
  2. Voz: Gemini TTS (gratis) y, si se agota, ElevenLabs.
  3. Cada clip: 2 imágenes con zoom lento + voz ajustada a 10 s + subtítulos palabra a palabra.
  4. Une los clips con transición, música ambiente y "whoosh" -> salida/<slug>/<slug>-<idioma>.mp4
"""
import argparse
import base64
import json
import os
import random
import re
import subprocess
import sys
import time
import urllib.parse
import urllib.request
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from comun import clave  # noqa: E402

RAIZ = Path(__file__).resolve().parent.parent
W, H, FPS = 1080, 1920, 30
CLIP = 10.0          # segundos por clip
TRANS = 0.4          # duración de la transición entre clips
VOCES = {
    "es": "nPczCjzI2devNBz1zQrb",  # Brian – grave, multilingüe (voz premade: plan gratis)
    "en": "JBFqnCBsd6RMkjVDRZzb",  # George – narrador, inglés
}
ESTILO = (", vivid saturated colors, high contrast, one clear main subject, cinematic lighting, ultra detailed, "
          "3D render, vertical composition, no text, no letters, no watermark")
FUENTE = "Inter Black"
FUENTES_DIR = Path(__file__).resolve().parent / "fuentes"  # Inter incluida: igual en GitHub y aquí


def sh(*args):
    r = subprocess.run(args, capture_output=True, text=True)
    if r.returncode:
        raise RuntimeError(f"Falló: {' '.join(map(str, args))[:300]}\n{r.stderr[-2000:]}")
    return r.stdout


def duracion(f):
    return float(sh("ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(f)))


# ---------- 1. Imágenes ----------
POLLINATIONS_PAUSA = 47  # plan gratis: 1 imagen cada 45 s por red
_ultima_imagen = [0.0]


def imagen_respaldo(destino, seed):
    """Si Pollinations no responde: fondo fractal (Mandelbrot) generado con ffmpeg, distinto en cada seed."""
    rnd = random.Random(seed)
    zonas = [(-0.743643887, 0.131825904), (-0.7453, 0.1127), (-1.25066, 0.02012), (-0.1592, -1.0317),
             (0.2549, 0.0005), (-1.7685, 0.0017), (-0.7269, 0.1889), (0.3015, -0.0200)]
    x, y = rnd.choice(zonas)
    escala = 10 ** rnd.uniform(-4.5, -1.5)
    sh("ffmpeg", "-y", "-loglevel", "error", "-f", "lavfi", "-i",
       f"mandelbrot=s=1080x1920:start_x={x}:start_y={y}:start_scale={escala:.8f}:maxiter=1500:inner=period",
       "-vf", f"hue=h={rnd.randint(0, 359)}:s=0.75,eq=brightness=-0.22:contrast=1.25:gamma=0.8,"
       "gblur=sigma=0.8,vignette=PI/3.5",
       "-frames:v", "1", "-q:v", "2", str(destino))
    print(f"  AVISO: imagen de respaldo (fractal) para {destino.name}")


def imagen(prompt, destino, seed):
    if destino.exists():
        return
    url = ("https://image.pollinations.ai/prompt/" + urllib.parse.quote((prompt[:300] + ESTILO), safe="")
           + f"?width=1080&height=1920&nologo=true&seed={seed}")
    cabeceras = {"User-Agent": "fabrica-videos-ia"}
    if os.environ.get("POLLINATIONS_API_KEY"):
        cabeceras["Authorization"] = "Bearer " + os.environ["POLLINATIONS_API_KEY"].strip()
    for intento in range(int(os.environ.get("INTENTOS_IMAGEN", "6"))):
        espera = _ultima_imagen[0] + POLLINATIONS_PAUSA - time.time()
        if espera > 0:
            time.sleep(espera)
        _ultima_imagen[0] = time.time()
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers=cabeceras), timeout=180) as r:
                datos = r.read(30_000_000)
            if len(datos) > 20000:
                destino.write_bytes(datos)
                return
            print(f"  imagen demasiado pequeña ({len(datos)} bytes), reintento")
        except urllib.error.HTTPError as e:
            cuerpo = e.read(2000).decode("utf-8", "replace")
            m = re.search(r"Retry after (\d+)", cuerpo)
            print(f"  imagen reintento {intento + 1}: HTTP {e.code}")
            if m:
                time.sleep(int(m.group(1)) + 2)
        except Exception as e:  # noqa: BLE001
            print(f"  imagen reintento {intento + 1}: {e}")
            time.sleep(10)
    imagen_respaldo(destino, seed)


# ---------- 2. Voz ----------
# Cada modelo tiene su propio cupo gratis (10 peticiones/día); se prueban en orden.
# Solo texto: los modelos nuevos leen en voz alta cualquier instrucción de estilo.
GEMINI_TTS = ["gemini-3.8-flash-tts", "gemini-3.8-flash-lite-tts", "gemini-2.5-flash-preview-tts",
              "gemini-3.1-flash-tts-preview"]
GEMINI_VOZ = {"es": "Charon", "en": "Charon"}


def tiempos_estimados(texto, duracion_voz, inicio=0.0):
    """Gemini no da marcas de tiempo: reparte la duración por letras, con pausa extra en la puntuación."""
    palabras = [p for p in (re.sub(r"[{}\\]", "", w) for w in texto.split()) if p]
    pesos = [len(p) + 1.5 + (4 if p[-1] in ".?!:" else 2 if p[-1] in ",;" else 0) for p in palabras]
    escala = duracion_voz / sum(pesos)
    res, t = [], inicio
    for p, w in zip(palabras, pesos):
        dur = w * escala
        pausa = (4 if p[-1] in ".?!:" else 2 if p[-1] in ",;" else 0) * escala
        res.append([p, t, t + dur - pausa])
        t += dur
    return res


def voz_gemini(texto, idioma, destino_mp3):
    cuerpo = json.dumps({
        "contents": [{"parts": [{"text": texto}]}],
        "generationConfig": {"responseModalities": ["AUDIO"], "speechConfig": {
            "voiceConfig": {"prebuiltVoiceConfig": {"voiceName": GEMINI_VOZ[idioma]}}}},
    }).encode()
    parte = None
    for modelo in GEMINI_TTS:
        req = urllib.request.Request(
            f"https://generativelanguage.googleapis.com/v1beta/models/{modelo}:generateContent",
            data=cuerpo, headers={"Content-Type": "application/json", "x-goog-api-key": clave("GEMINI_API_KEY")})
        try:
            with urllib.request.urlopen(req, timeout=180) as r:
                parte = json.load(r)["candidates"][0]["content"]["parts"][0]["inlineData"]
            if parte.get("data"):
                break
            parte = None
        except urllib.error.HTTPError as e:
            print(f"  {modelo}: {e.code}, pruebo el siguiente")
        except (urllib.error.URLError, OSError, KeyError, IndexError, TypeError, ValueError) as e:
            print(f"  {modelo}: respuesta no válida ({type(e).__name__}), pruebo el siguiente")
            parte = None
    if parte is None:
        raise RuntimeError("todos los modelos de voz de Gemini sin cupo hoy")
    crudo = destino_mp3.with_suffix(".raw")
    crudo.write_bytes(base64.b64decode(parte["data"]))
    entrada = ["-i", str(crudo)] if "wav" in parte["mimeType"] else ["-f", "s16le", "-ar", "24000", "-ac", "1",
                                                                    "-i", str(crudo)]
    # quita el silencio del principio y del final para que los subtítulos cuadren
    try:
        sh("ffmpeg", "-y", "-loglevel", "error", *entrada, "-af",
           "silenceremove=start_periods=1:start_threshold=-45dB,areverse,"
           "silenceremove=start_periods=1:start_threshold=-45dB,areverse",
           "-ar", "44100", "-b:a", "192k", str(destino_mp3))
    finally:
        crudo.unlink(missing_ok=True)
    dur = duracion(destino_mp3)
    return {"motor": "gemini", "palabras": alinear_con_pausas(tiempos_estimados(texto, dur), destino_mp3, dur)}


def alinear_con_pausas(palabras, mp3, dur):
    """Corrige la estimación: cada palabra con puntuación se ancla a la pausa real más cercana."""
    r = subprocess.run(["ffmpeg", "-hide_banner", "-i", str(mp3), "-af", "silencedetect=n=-35dB:d=0.12",
                        "-f", "null", "-"], capture_output=True, text=True)
    silencios = [float(x) for x in re.findall(r"silence_start: ([0-9.]+)", r.stderr)]
    anclas, usados = [(0.0, 0.0)], set()
    for _, _, fin in [p for p in palabras if p[0][-1] in ",.?!:;"]:
        cand = [s for s in silencios if abs(s - fin) < 0.8 and s not in usados and s > anclas[-1][1]]
        if cand:
            s = min(cand, key=lambda s: abs(s - fin))
            if fin > anclas[-1][0]:
                anclas.append((fin, s))
                usados.add(s)
    anclas.append((max(dur, anclas[-1][0] + 0.01), max(dur, anclas[-1][1] + 0.01)))

    def mapa(t):
        for (a0, b0), (a1, b1) in zip(anclas, anclas[1:]):
            if t <= a1:
                return b0 + (t - a0) * (b1 - b0) / (a1 - a0)
        return t
    return [[p, mapa(i), mapa(f)] for p, i, f in palabras]


def voz(texto, idioma, destino_mp3):
    """Devuelve lista de palabras [(palabra, inicio, fin)] y guarda el mp3.
    Voz principal: Gemini TTS (gratis). Respaldo: ElevenLabs (con marcas de tiempo exactas)."""
    meta = destino_mp3.with_suffix(".json")
    if not meta.exists():
        try:
            res = voz_gemini(texto, idioma, destino_mp3)
            meta.write_text(json.dumps(res, ensure_ascii=False))
            return res["palabras"]
        except Exception as e:  # noqa: BLE001
            print(f"  Gemini TTS falló ({e}); uso ElevenLabs")
        cuerpo = json.dumps({
            "text": texto,
            "model_id": "eleven_multilingual_v2",
            "voice_settings": {"stability": 0.45, "similarity_boost": 0.8, "style": 0.35},
        }).encode()
        req = urllib.request.Request(
            f"https://api.elevenlabs.io/v1/text-to-speech/{VOCES[idioma]}/with-timestamps"
            "?output_format=mp3_44100_128",
            data=cuerpo, headers={"Content-Type": "application/json", "xi-api-key": clave("ELEVENLABS_API_KEY")})
        with urllib.request.urlopen(req, timeout=120) as r:
            d = json.load(r)
        destino_mp3.write_bytes(base64.b64decode(d["audio_base64"]))
        meta.write_text(json.dumps(d["alignment"]))
    al = json.loads(meta.read_text())
    if "palabras" in al:
        return al["palabras"]
    palabras, actual, ini = [], "", None
    for ch, t0, t1 in zip(al["characters"], al["character_start_times_seconds"],
                          al["character_end_times_seconds"]):
        if ch.isspace():
            if actual:
                palabras.append([actual, ini, fin])
            actual, ini = "", None
            continue
        if ini is None:
            ini = t0
        actual += ch
        fin = t1
    if actual:
        palabras.append([actual, ini, fin])
    return palabras


# ---------- 3. Subtítulos ----------
def ass_tiempo(t):
    t = max(t, 0)
    return f"{int(t // 3600)}:{int(t % 3600 // 60):02d}:{t % 60:05.2f}"


def subtitulos(palabras, factor, destino, rotulos=()):
    """Grupos de hasta 3 palabras; la palabra que se dice en amarillo.
    rotulos: [(texto, inicio, fin)] = dato clave grande arriba, uno por escena, con animación de entrada."""
    cab = f"""[Script Info]
ScriptType: v4.00+
PlayResX: {W}
PlayResY: {H}

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: S,{FUENTE},92,&H00FFFFFF,&H00FFFFFF,&H00000000,&H64000000,1,0,0,0,100,100,0,0,1,7,3,5,60,60,0,1
Style: R,{FUENTE},104,&H00111111,&H00111111,&H0000E5FF,&H00000000,1,0,0,0,100,100,1,0,3,22,0,5,80,80,0,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
    lineas = []
    palabras = [[re.sub(r"[{}\\]", "", p), i, f] for p, i, f in palabras]
    palabras = [w for w in palabras if w[0]]
    grupos, actual = [], []
    for w in palabras:  # hasta 3 palabras, sin mezclar dos frases en un mismo grupo
        actual.append(w)
        if len(actual) == 3 or w[0][-1] in ".?!:;":
            grupos.append(actual)
            actual = []
    if actual:
        grupos.append(actual)
    for g in grupos:
        for j, (_, ini, fin) in enumerate(g):
            sig = g[j + 1][1] if j + 1 < len(g) else fin + 0.05
            txt = " ".join(
                ("{\\c&H00E5FF&\\fscx110\\fscy110}" + p.upper() + "{\\r}") if k == j else p.upper()
                for k, (p, _, _) in enumerate(g))
            lineas.append(f"Dialogue: 0,{ass_tiempo(ini * factor)},{ass_tiempo(sig * factor)},S,,0,0,0,,"
                          "{\\pos(" + f"{W // 2},{int(H * 0.68)}" + ")}" + txt)
    for k, (txt, ini, fin) in enumerate(rotulos):
        txt = re.sub(r"[{}\\]", "", txt or "").strip().upper()[:26]
        if not txt:
            continue
        giro = -2 if k % 2 else 2
        lineas.append(f"Dialogue: 1,{ass_tiempo(ini + 0.05)},{ass_tiempo(fin - 0.05)},R,,0,0,0,,"
                      "{\\pos(" + f"{W // 2},{int(H * 0.2)}" + f")\\frz{giro}\\fad(60,120)\\fscx40\\fscy40"
                      "\\t(0,160,\\fscx108\\fscy108)\\t(160,260,\\fscx100\\fscy100)}" + txt)
    destino.write_text(cab + "\n".join(lineas) + "\n", encoding="utf-8")


# ---------- 4. Clips ----------
def toma(img, segundos, destino, acercar):
    """Una imagen con zoom lento (Ken Burns). Recorta la marca de agua inferior."""
    n = int(round(segundos * FPS))
    z = f"1+0.12*on/{n}" if acercar else f"1.12-0.12*on/{n}"
    filtro = (f"crop=iw*0.94:ih*0.94:iw*0.03:0,scale={W * 2}:{H * 2}:force_original_aspect_ratio=increase,"
              f"crop={W * 2}:{H * 2},zoompan=z='{z}':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)'"
              f":d={n}:s={W}x{H}:fps={FPS},format=yuv420p")
    sh("ffmpeg", "-y", "-loglevel", "error", "-i", str(img), "-vf", filtro, "-frames:v", str(n),
       "-c:v", "libx264", "-preset", "veryfast", "-crf", "18", str(destino))


def _palabras_limpias(texto):
    return [p for p in (re.sub(r"[{}\\]", "", w) for w in str(texto).split()) if p]


def cortes(escenas, idioma, palabras, factor, largo):
    """Momento (en el clip) en que empieza cada escena: cuando la voz dice su primera palabra."""
    n = len(escenas)
    if all(e.get(idioma) for e in escenas) and palabras:
        tiempos, idx = [0.0], 0
        for e in escenas[:-1]:
            idx += len(_palabras_limpias(e[idioma]))
            t = palabras[min(idx, len(palabras) - 1)][1] * factor + 0.15 - 0.12
            tiempos.append(t)
    else:
        tiempos = [largo * k / n for k in range(n)]
    tiempos.append(largo)
    # cada escena dura al menos 1 s y el orden se respeta
    for k in range(1, n):
        tiempos[k] = min(max(tiempos[k], tiempos[k - 1] + 1.0), largo - (n - k) * 1.0)
    return tiempos


def clip(i, escenas, imgs, palabras, mp3, trabajo, idioma, ultimo):
    dur_voz = duracion(mp3)
    objetivo = CLIP - 0.5
    tempo = max(1.0, dur_voz / objetivo)          # acelera si la voz no cabe
    if tempo > 1.25:
        print(f"  AVISO clip {i + 1}: la voz dura {dur_voz:.1f}s, conviene acortar el texto")
    factor = 1 / tempo
    largo = CLIP + (0 if ultimo else TRANS)
    t = cortes(escenas, idioma, palabras, factor, largo)
    tomas = []
    for k, img in enumerate(imgs):
        dest = trabajo / f"t_{idioma}_{i}_{k}.mp4"
        toma(img, t[k + 1] - t[k], dest, (i + k) % 2 == 0)
        tomas.append(dest)
    rotulos = [((e.get("rotulo") or {}).get(idioma, "") if isinstance(e.get("rotulo"), dict) else "",
                t[k], t[k + 1]) for k, e in enumerate(escenas)]
    ass = trabajo / f"sub_{idioma}_{i}.ass"
    subtitulos(palabras, factor, ass, rotulos)
    salida = trabajo / f"clip_{idioma}_{i}.mp4"
    entradas = sum((["-i", str(x)] for x in tomas), [])
    n = len(tomas)
    sh("ffmpeg", "-y", "-loglevel", "error", *entradas, "-i", str(mp3),
       "-filter_complex",
       "".join(f"[{k}:v]" for k in range(n)) + f"concat=n={n}:v=1[v0];[v0]ass={ass}:fontsdir={FUENTES_DIR}[v];"
       f"[{n}:a]atempo={tempo:.4f},adelay=150|150,apad,atrim=0:{CLIP},asetpts=N/SR/TB[a]",
       "-map", "[v]", "-map", "[a]", "-c:v", "libx264", "-preset", "veryfast", "-crf", "20",
       "-c:a", "aac", "-b:a", "192k", "-ar", "44100", str(salida))
    return salida


def unir(clips, destino, trabajo):
    """Transición entre clips + música ambiente sintetizada + whoosh en cada corte."""
    total = CLIP * len(clips)
    entradas = sum((["-i", str(c)] for c in clips), [])
    f, ult = [], "[0:v]"
    for k in range(1, len(clips)):
        f.append(f"{ult}[{k}:v]xfade=transition=slideup:duration={TRANS}:offset={CLIP * k:.4f}[x{k}]")
        ult = f"[x{k}]"
    voz = "".join(f"[{k}:a]" for k in range(len(clips))) + f"concat=n={len(clips)}:v=0:a=1[voz]"
    musica = (f"aevalsrc='0.05*sin(2*PI*55*t)*(0.6+0.4*sin(2*PI*0.1*t))"
              f"+0.035*sin(2*PI*82.41*t)*(0.6+0.4*sin(2*PI*0.13*t+1))"
              f"+0.025*sin(2*PI*110*t)*(0.5+0.5*sin(2*PI*0.07*t+2))':s=44100:d={total},"
              f"afade=t=in:d=1.5,afade=t=out:st={total - 2}:d=2[mus]")
    whoosh = "".join(
        f"anoisesrc=d=0.6:c=pink:a=0.5,highpass=f=600,lowpass=f=5000,afade=t=in:d=0.25,"
        f"afade=t=out:st=0.25:d=0.35,adelay={int((CLIP * k - 0.3) * 1000)}|{int((CLIP * k - 0.3) * 1000)}[w{k}];"
        for k in range(1, len(clips)))
    mezcla = ("[voz][mus]" + "".join(f"[w{k}]" for k in range(1, len(clips)))
              + f"amix=inputs={1 + len(clips)}:duration=first:normalize=0,"
              "loudnorm=I=-14:TP=-1.5:LRA=11[a]")
    grafo = ";".join(f + [voz, musica]) + ";" + whoosh + mezcla
    sh("ffmpeg", "-y", "-loglevel", "error", *entradas, "-filter_complex", grafo,
       "-map", ult, "-map", "[a]", "-t", f"{total}", "-c:v", "libx264", "-preset", "medium",
       "-crf", "20", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart",
       str(destino))


def escenas_de(c):
    """Formato nuevo: clip con 'escenas' (frase es/en + imagen + rótulo). Antiguo: 2 'imagenes' a partes iguales."""
    if c.get("escenas"):
        return c["escenas"]
    return [{"imagen": p} for p in c["imagenes"]]


def producir(ruta_tema, idiomas=("es", "en")):
    """Crea los videos de un tema. Devuelve {idioma: ruta_mp4}."""
    tema = json.loads(Path(ruta_tema).read_text(encoding="utf-8"))
    slug = tema["slug"]
    trabajo = RAIZ / "trabajo" / slug
    salida = RAIZ / "salida" / slug
    trabajo.mkdir(parents=True, exist_ok=True)
    salida.mkdir(parents=True, exist_ok=True)

    rnd = random.Random(slug)
    escenas = [escenas_de(c) for c in tema["clips"]]
    imgs = []
    for i, esc in enumerate(escenas):
        par = []
        for j, e in enumerate(esc):
            dest = trabajo / f"img{i}{j}.jpg"
            print(f"Imagen {i + 1}.{j + 1}: {e['imagen'][:60]}…")
            imagen(e["imagen"], dest, rnd.randint(1, 999999))
            par.append(dest)
        imgs.append(par)

    resultado = {}
    for idioma in idiomas:
        clips = []
        for i, c in enumerate(tema["clips"]):
            print(f"[{idioma}] clip {i + 1}: voz…")
            mp3 = trabajo / f"voz_{idioma}_{i}.mp3"
            texto = " ".join(e[idioma] for e in escenas[i]) if all(e.get(idioma) for e in escenas[i]) else c[idioma]
            palabras = voz(texto, idioma, mp3)
            clips.append(clip(i, escenas[i], imgs[i], palabras, mp3, trabajo, idioma,
                              i == len(tema["clips"]) - 1))
        final = salida / f"{slug}-{idioma}.mp4"
        unir(clips, final, trabajo)
        (salida / f"{slug}-{idioma}.json").write_text(json.dumps({
            "titulo": tema["titulo"][idioma], "descripcion": tema["descripcion"][idioma]},
            ensure_ascii=False, indent=2), encoding="utf-8")
        print(f"LISTO: {final} ({duracion(final):.1f}s)")
        resultado[idioma] = final
    return resultado


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("tema")
    ap.add_argument("--idiomas", default="es,en")
    args = ap.parse_args()
    producir(args.tema, args.idiomas.split(","))


if __name__ == "__main__":
    main()
