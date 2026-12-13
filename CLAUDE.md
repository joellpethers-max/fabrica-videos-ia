# Fábrica de videos IA: instrucciones para Claude

Canal de **curiosidades e historias**. Cada tema = un video vertical de **30 s (3 clips de 10 s)** en **español y en inglés**.
Responde al usuario en español.

## Rutina de cada ejecución (tarea programada)
1. **Elegir tema.** Busca en la web qué curiosidades o historias están teniendo tracción estas semanas
   (YouTube Shorts y TikTok: historia, misterios, ciencia, récords, "sabías que"). Elige UN dato concreto,
   sorprendente y **verificable** que no esté ya en `temas/` (revisa los slugs). Nada de política, tragedias
   recientes, salud con consejos médicos ni personas privadas.
2. **Verificar.** Confirma el dato con 2 o más fuentes fiables (enciclopedias, museos, agencias, prensa seria).
   Si no se puede verificar, elige otro tema.
3. **Escribir `temas/NNN-slug.json`** con la misma estructura que `temas/001-cleopatra-luna.json`:
   3 clips; cada clip con 2 prompts de imagen en inglés (descriptivos y cinematográficos, sin texto en la imagen)
   y el texto `es` y `en` de **18 a 24 palabras** (cabe en 10 s). Clip 1 = gancho fuerte en la primera frase.
   Escribe los números en palabras en `es`/`en` (la voz los lee mejor). Título con emoji y `#shorts`.
   La descripción termina con "Imágenes y voz generadas con IA." / "Images and voice generated with AI." y hashtags.
4. **Producir.** `python3 fabrica/crear_video.py temas/NNN-slug.json`
   Si sale un AVISO de voz demasiado larga, acorta ese texto y vuelve a ejecutar.
5. **Revisar.** Saca una hoja de fotogramas (ffmpeg `select`+`tile`) y mírala: imágenes coherentes con el texto
   y subtítulos legibles. Si una imagen no encaja, cambia su prompt, borra `trabajo/<slug>/imgXY.jpg` y repite.
6. **Guardar.** Copia `salida/<slug>/*` a `videos/`.
7. **Subir a YouTube.** `python3 fabrica/subir_youtube.py videos/<slug>-es.mp4` y lo mismo con `-en`
   (privacidad por defecto `private`; usa `--privacidad public` solo cuando la app de YouTube esté auditada:
   mira `config.json`).
8. **Commit y push** a `main` con un mensaje claro: tema, enlaces de YouTube.
9. **Resumen** de 3 líneas al usuario: tema, enlaces, qué voz se usó (Gemini o ElevenLabs, sale en la consola)
   y caracteres de ElevenLabs que quedan (`curl -s https://api.elevenlabs.io/v1/user/subscription`).

## Voz
- Principal: **Gemini TTS** (gratis, 10 peticiones al día por modelo; la fábrica prueba varios modelos en orden).
  Un tema = 6 peticiones. Es solo texto: no añadas instrucciones de estilo, porque las lee en voz alta.
- Respaldo automático: **ElevenLabs** (10.000 caracteres al mes). Si Gemini no tiene cupo y a ElevenLabs le quedan
  menos de 900 caracteres, no produzcas ese día y avísalo en el resumen.

## Credenciales (no las escribas nunca en archivos ni commits)
- ElevenLabs y Gemini: las inyecta el proxy (no hace falta variable).
- YouTube: variables `YT_CLIENT_ID`, `YT_CLIENT_SECRET`, `YT_REFRESH_TOKEN` del entorno `fabrica-videos-ia`.
- TikTok: pendiente. Los videos quedan en `videos/` para subirlos a mano desde el móvil.
