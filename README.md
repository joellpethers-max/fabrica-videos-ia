# Fábrica de videos IA: curiosidades e historias (ES/EN)

Cada tema produce un **video vertical de 30 s** (3 clips de 10 s editados y unidos) en **español** e **inglés**,
para YouTube Shorts y TikTok.

## Cómo funciona
1. **Tema** (`temas/NNN-slug.json`): guion de 3 clips por idioma, prompts de imágenes, fuentes y verificación de datos, título y descripción.
2. **Imágenes IA**: Pollinations (gratis), 2 por clip, compartidas entre idiomas.
3. **Voz IA**: ElevenLabs con marcas de tiempo (Brian en ES y George en EN, voces premade del plan gratis).
4. **Edición** (ffmpeg): zoom lento, subtítulos palabra a palabra, voz ajustada a 10 s por clip, transición, música ambiente, whoosh y volumen normalizado a -14 LUFS.

```bash
python3 fabrica/crear_video.py temas/001-cleopatra-luna.json   # -> salida/<slug>/<slug>-es.mp4 y -en.mp4
```

## Reglas del canal
- Solo temas **concretos, interesantes y verificables**, con 2 o más fuentes en el JSON.
- Guion original: no se copian videos de otros. Gancho en la primera frase.
- Cada clip lleva unas 22-26 palabras, para que quepa en 10 s sin acelerar más de un 15 %.
- La descripción incluye "Imágenes y voz generadas con IA".
- ElevenLabs gratis da 10.000 caracteres al mes (unos 11 temas ES+EN).

## Pendiente
- Subida automática a YouTube (OAuth de la YouTube Data API).
- Subida a TikTok (Content Posting API, requiere aprobación de la app).
