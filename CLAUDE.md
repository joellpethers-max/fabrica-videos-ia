# Fábrica de videos IA: instrucciones para Claude

Canal de **novedades de inteligencia artificial** y **problemas matemáticos resueltos**.
Cada tema = un video vertical de **1 minuto (6 clips de 10 s)** en **español y en inglés**.
Responde al usuario en español.

## Formato principal desde el 22-12-2026: "por dentro" (con Pipo y voz explicativa, solo español)
`.github/workflows/pordentro.yml` publica **3 videos al día, a las 13:00, 18:00 y 21:00 de Argentina** (16:00, 21:00 y 00:00 UTC). Sin Claude y gratis.
- `fabrica/pixel/motor.py`: dibujo, personaje Pipo, carteles, sonido y controles. Imagen y sonido salen de la misma lista EVENTOS. **El ritmo no se repite: cada tema elige BPM, DUR, DROP y puede traer su propia `MUSICA(k)`, según cómo se mueve lo que muestra** (pedido del usuario).
- `fabrica/pixel/cuerpo.py`: cuerpo articulado de Pipo (piel y rayos X), reformer, mini-Pipos y lupa, para los videos de pilates.
- `fabrica/pixel/anatomia.py`: primeros planos con nombres, sarcómero, nervios y vectores (capas 1 anatomía, 2 fisiología, 3 biomecánica).
- **Desde el 24/12/2026 el canal publica solo análisis de ejercicios de pilates reformer** (pedido del usuario). La lista está en `fabrica/pixel/pilates.txt`; `generar_solo: false` en `config.json` evita que Gemini publique otros temas.
- **Desde el 24/12/2026 todos los videos nuevos van con el estilo "lámina" en alta de `010_reformer_puente.py`** (pedido del usuario): mismo nivel de detalle o más, con Pipo, las tres capas y ritmo propio. El estilo de 270x480 queda solo para lo ya publicado.
- `fabrica/pixel/tejidos.py`: estilo "lámina" en alta (360x640 x3, `LIENZO` en el tema): cuerpo por dentro y por fuera pintado una vez y doblado sobre el esqueleto, cabeza de Pipo en alta, letras de píxeles. Ejemplo: `010_reformer_puente.py`.
- `fabrica/pixel/taller.py`: piezas listas para esos temas: `estudio` (sala, un color distinto por video), reformers (aluminio, madera, torre), láminas extra (hombro de costado, omóplato, brazo, pelvis y muslo de frente), `huso` (músculo que se estira), primer plano de Pipo y `Montaje` (tomas, cortes digitales y letras). Ejemplos: 011, 012 y 013. También `auto`, `eje_ang` (cuerpo por rumbos), `rumbo_en`, `escalado`, `hueso_frente`, `rodilla` (dónde cae la rodilla) y `barra_pies`: ver 014 a 019. Terminación de los videos nuevos (ver 017 a 019): `pulido` (luz y viñeta por toma), `reflejo`, `sombra`, `aura`, `cabeza_rx` (cerebro y cuello por dentro) y `ruta` + `senal`: los nervios van SIEMPRE por dentro del cuerpo. Cada video lleva una idea visual única pero seria y realista (pedido del usuario: nada de fantasía).
- **Viaje 3D ultra realista** (tema `020_reformer_running_viaje.py`, pedido del usuario): Blender (`pip install bpy scipy scikit-image`, Python 3.13). `fabrica/viaje3d.py` (recorrido real de la sangre), `sala3d.py` (Pipo y reformer; piernas, brazos y manos lisos y anatómicos), `biomec3d.py` (pierna transparente con huesos, músculos y ángulo del tobillo) y `formas3d.py`. Los clips se calculan en GitHub (`viaje3d.yml`, `biomec3d.yml`, 1080x1920) al cambiar esos archivos y quedan en `fabrica/clips3d/`; no publica nada. El tema les suma carteles, fichas de las tres capas y sonido. Todo video de viaje lleva también el análisis anatómico, fisiológico y biomecánico, y ninguna piel con bultos ni bordes rotos: mirar primeros planos antes de calcular.
- **Viajes 3D 021 a 023** (mismo método, pedido del usuario "HD, dinámico, divertido y viral"): cada video tiene `fabrica/viaje_NNN.py` (escenas; `puntos(b)` da dónde caen huesos y músculos en pantalla) sobre `fabrica/cine3d.py` (piezas comunes: cristal, correas, luces, halos, cámara). Los carteles, fichas, nombres y ángulos van con `fabrica/pixel/visor3d.py`. Pasos: `python fabrica/viaje_NNN.py fabrica/clips3d --puntos`, borrador con `--ancho 432 --alto 768 --muestras 8 --cuadros 0:N:15`, `CLIP_VIAJE_NNN=borrador.mp4 python motor.py ... --probar`, y el Full HD con el workflow a mano `cine3d.yml` (unas 6 h para tres videos; no publica). Si se toca `sala3d.py` mientras corre `viaje3d.yml`, el commit lleva `[skip ci]`.
- **Viajes 3D: se publican a 30 cuadros por segundo reales, fluidos** (`CUADROS = 30`; el 26/12/2026 el usuario pidió 60 y después lo simple). Para 60 existe `cine60.yml` (`MITAD=1`, `CUADROS = 60`): intercala con los artefactos de `cine3d.yml`, que duran 3 días. Los `.json` de puntos van a 60. El tema se niega a armar el video si el clip no tiene todos los cuadros.
- Si a una parte de un viaje 3D no le alcanza el tiempo (las máquinas de GitHub varían de 120 a más de 200 s por cuadro): `rescate3d.yml` calcula solo los cuadros faltantes en tandas cortas y arma el clip con los artefactos de las otras corridas.
- **Desde el 26/12/2026 todos los videos nuevos son viajes 3D como 020 a 023** (pedido del usuario: "desde ahora crearás ese estilo de videos para subirlo"; autorizó crearlos, sumarles lo que ayude a que sean virales y subirlos con la revisión hecha). Antes de escribir un video se completa su ficha psicológica en `fabrica/pixel/psicologia.md`: por qué alguien lo miraría, terminaría y compartiría.
- **Desde el 29/12/2026 todos los videos nuevos llevan una voz que explica todo** (pedido del usuario; del 030 en adelante). El tema trae `VOZ = [(desde, hasta, "frase")]` en segundos, una frase por escena, y `python voz.py temas/NNN_….py` (carpeta `fabrica/pixel`) la graba con Gemini (voz Charon, sale con acento argentino) en `voces/NNN/`, que se guarda en el repo. `motor.py` la mezcla y baja la música. `--solo 2,5` rehace frases sueltas. Unas 14 letras por segundo. Revisar siempre lo que se oye: a veces cambia palabras ("mové" por "mueve", "músculo" por "lóbulo"); si insiste, escribir la frase de otra manera.
- Antes de publicar un viaje 3D: `fluidez` (cuadros repetidos, cortes) y mirar de cerca cada escena del cuerpo. Dos partes del cuerpo que se tocan se funden y la piel queda rota (pasó en 023): separarlas. Leer los carteles sueltos buscando doble sentido.
- Viajes 3D 027 a 029: con varios cristales uno detrás de otro va `CAPAS = 20` en la escena (si no, aparecen manchas negras). Si las piernas se tocan y una es de cristal, usar `pierna_entera` de `viaje_029.py` para que a la otra no le falte piel. En `rescate3d.yml`, si dos corridas tienen el mismo cuadro, gana la primera de la lista.
- Se puede programar hasta 56 h por adelantado (`hueco_libre` en `publicar.py`); los temas se suben a `temas/` de a uno, esperando que termine cada corrida.
- `fabrica/pixel/por_aprobar/`: videos hechos que el usuario todavía no aprobó. No se publican; mientras haya alguno y no quede cola, no se generan otros. Al aprobarlos se mueven a `temas/` de a uno.
- `fabrica/pixel/temas/NNN_*.py`: un video por archivo. `001_inodoro.py` es el ejemplo aprobado por el dueño y el que imita Gemini.
- `fabrica/pixel/generador.py`: idea (`ideas.txt`, en orden) → fuentes de Wikipedia → plan → verificación → código → pruebas → nota visual (mínimo 8).
  El código de Gemini pasa una lista blanca (AST) y corre sin claves. Si no llega a la nota, no se publica.
- `fabrica/pixel/publicar.py`: `videos/calendario.json` y subida programada (`publishAt`). Un tema hecho y sin publicar tiene prioridad sobre crear uno nuevo.
- Video extra: lanzar `pordentro.yml` con la casilla "Publicar apenas esté listo", o subir un archivo `videos/publicar_ya.txt`. Se borra solo al publicar.
- TikTok: `fabrica/subir_buffer.py` lo programa público con Buffer (secreto `BUFFER_API_KEY`). Si falla, va por `subir_tiktok.py` (bandeja o privado).
  `buffer.yml` comprueba la conexión sin publicar.
- Probar: `python motor.py temas/NNN.py salida --probar` (numpy, scipy, Pillow, ffmpeg).
El inglés está suspendido (`config.json` → `idiomas`). El video narrado de abajo ya no tiene horario: solo se lanza a mano.

## Video narrado (a mano)
Corre en **GitHub Actions** (`.github/workflows/diario.yml`). No necesita a Claude: todo lo hace `python3 fabrica/diario.py` con Gemini (gratis).

| Paso | Archivo | Qué hace |
|---|---|---|
| 1. Investigar | `fabrica/investigar.py` | Hacker News (lo más votado de 14 días), Quanta Magazine y, si no hay noticias de matemáticas, un problema clásico de Wikipedia. Descarga el texto del artículo. |
| 2. Guion | `fabrica/guionista.py` | Gemini elige el candidato más viral, escribe 6 clips ES/EN solo con datos del artículo, otro Gemini lo verifica contra la fuente (incluido el título), se comprueba el formato y se pasa una moderación. La descripción la arma el código (resumen + fuente + aviso de IA + hashtags). |
| 3. Video | `fabrica/crear_video.py` | Un medio por escena, lo más real posible: animación exacta (`animaciones.py`, Manim), foto real (`medios.py`: Wikipedia/Wikimedia Commons), video real (Pixabay, con `PIXABAY_API_KEY`) o imagen IA (Cloudflare flux-2-klein-4b, ≈60 imágenes/día gratis; flux-2-dev y klein-9b gastan 10-35 veces más cupo → Pollinations). Gemini revisa cada medio mirándolo. Voz Gemini TTS (respaldo ElevenLabs), subtítulos palabra a palabra, transiciones, música, 1080x1920. Créditos de fotos/videos reales en la descripción. |
| 4. Subir | `fabrica/subir_youtube.py`, `fabrica/subir_tiktok.py` | YouTube público (`config.json` → `youtube_publico`); TikTok privado hasta que aprueben la app. |

**Formato del tema:** cada clip tiene 3 `escenas`. Cada escena trae su trozo de narración (`es`/`en`),
una `imagen` que muestra literalmente ese trozo con un ejemplo visual concreto, y un `rotulo` (el dato clave en grande).
La imagen y el rótulo cambian justo cuando la voz empieza ese trozo (marcas de tiempo por palabra).
El director de arte (Gemini) añade a cada escena `visual` (`animacion`/`foto`/`video`/`ia`) y sus datos:
`animacion` = spec de datos (numero, ecuacion, grafica, barras, figura; nunca código), `foto` = título del
artículo de Wikipedia o búsqueda de Commons, `video` = palabras para Pixabay. Si un medio falla, se usa la imagen IA.
Escenas 3D (`visual: "3d"`, `escena3d: nombre`): `fabrica/escenas3d.py` las construye con Blender (`pip install bpy`, Python 3.13) y
`.github/workflows/escenas3d.yml` las calcula en 36 máquinas al cambiar ese archivo y guarda los clips en `fabrica/clips3d/`. No publica nada.
`desde3d` (opcional) salta los primeros segundos del clip. De momento solo las usa el tema 007; el guionista diario aún no las elige.
Mejoras virales: gancho en la primera escena, bucle final que enlaza con el inicio, 5 títulos y se elige el mejor.

La categoría alterna por día (par: IA, impar: matemáticas). Los mp4 quedan 30 días como artefacto del run;
el tema (`temas/`) y el registro de subidas (`videos/subidos.json`) se guardan en el repo.

## Si Claude trabaja en una sesión
- Probar sin subir: `python3 fabrica/diario.py --categoria ia --sin-subir`
- Rehacer un video de un tema ya escrito: `python3 fabrica/crear_video.py temas/NNN-slug.json`
- Revisar: hoja de fotogramas con ffmpeg (`select`+`tile`) para ver que imágenes y subtítulos encajan.
- Lanzar el workflow a mano: pestaña Actions → "Fábrica diaria de videos" → Run workflow.

## Cupos gratis
- Gemini texto: unas 6 peticiones por video, con 5 modelos de reserva.
- Gemini TTS: 10 peticiones al día por modelo (4 modelos); un video = 12 peticiones (6 clips × 2 idiomas).
  Es solo texto: no añadas instrucciones de estilo, porque las lee en voz alta.
- ElevenLabs (respaldo): 10.000 caracteres al mes.
- Pollinations: 1 imagen cada 45 s → 18 imágenes ≈ 15 min (con `POLLINATIONS_API_KEY` no hay espera).

## Credenciales (no las escribas nunca en archivos ni commits)
- GitHub Actions: secretos del repo `GEMINI_API_KEY`, `ELEVENLABS_API_KEY` (opcional), `YT_CLIENT_ID`,
  `YT_CLIENT_SECRET`, `YT_REFRESH_TOKEN`.
- Sesión de Claude: Gemini y ElevenLabs los inyecta el proxy; YouTube va en variables del entorno `fabrica-videos-ia`.
- TikTok: `fabrica/subir_tiktok.py` (Content Posting API, Direct Post). Secretos `TIKTOK_CLIENT_KEY`, `TIKTOK_CLIENT_SECRET`, `TIKTOK_REFRESH_TOKEN` . TikTok cambia el refresh token en cada uso: el vigente va cifrado (con el client secret) en `videos/tiktok_token.enc`, que el workflow actualiza y sube; `--conectar CODIGO` lo crea. No refresques el token en una sesión sin hacer commit de ese archivo. Sin auditar la app, TikTok solo deja publicar en privado (`tiktok_privacidad` en `config.json`).
