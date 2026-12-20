# Fábrica de videos IA: novedades de IA y problemas matemáticos resueltos (ES/EN)

Cada día, sin intervención humana, GitHub Actions investiga lo más comentado, escribe y verifica un guion,
produce un **video vertical de 1 minuto** (6 clips de 10 s) en **español** e **inglés** y lo sube a **YouTube Shorts**.

## Cómo funciona
1. **Investigar**: Hacker News (últimos 14 días, por votos y comentarios), Quanta Magazine y, como respaldo,
   problemas clásicos ya resueltos (Wikipedia). Se descarga el texto del artículo.
2. **Guion** (Gemini, gratis): un editor elige el tema más viral; un guionista escribe 6 clips ES/EN solo con
   hechos de la fuente; un verificador revisa cada afirmación y el título; se comprueba el formato y se pasa una moderación.
3. **Video**: imágenes de Pollinations, voz de Gemini TTS (respaldo ElevenLabs), subtítulos palabra a palabra,
   zoom lento, transiciones, música ambiente y volumen a -14 LUFS (ffmpeg).
4. **Subida** a YouTube con aviso de contenido sintético. Privado hasta que se apruebe la auditoría de la app.

```bash
python3 fabrica/diario.py --categoria matematicas --sin-subir   # todo el flujo, sin subir
python3 fabrica/crear_video.py temas/NNN-slug.json            # solo el video de un tema ya escrito
```

## Configuración (una vez)
Secretos del repositorio (Settings → Secrets and variables → Actions):
`GEMINI_API_KEY`, `YT_CLIENT_ID`, `YT_CLIENT_SECRET`, `YT_REFRESH_TOKEN` y, opcional, `ELEVENLABS_API_KEY`.

Horario: 23:38 UTC (17:38 en Ciudad de México). Se cambia en `.github/workflows/diario.yml`.
Para publicar en abierto: tras la auditoría de YouTube, poner `"youtube_publico": true` en `config.json`.

## Pendiente
- Subida a TikTok (Content Posting API: falta el scope `video.publish` y la revisión de la app).
