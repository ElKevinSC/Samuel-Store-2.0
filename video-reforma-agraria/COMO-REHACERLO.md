# Cómo volver a generar el vídeo «La Reforma Agraria»

Vídeo vertical de 1080×1920 a 30 fps hecho con HyperFrames (HTML + GSAP renderizado a MP4).
Dura exactamente lo que dura la voz: 50,3 s.

## Requisitos

- Node 22 o superior, Python 3 y ffmpeg.
- Voz gratis: `pip install kokoro-onnx soundfile`.
- Las herramientas del generador: `cd tools && npm install && cd ..` (instala GSAP y los iconos Phosphor).

Todos los comandos se ejecutan dentro de `video-reforma-agraria/`.

## 1. Voz

```bash
npx hyperframes tts guion.txt --voice ef_dora --lang es --speed 0.85 -o voz_raw.wav
python3 tools/recortar_silencios.py voz_raw.wav voz.wav      # silencios de 0,25 s como máximo, sin acelerar
npx hyperframes transcribe voz.wav --language es --model large-v3 --engine whisper
```

- `guion.txt` tiene una frase por línea y los números escritos en letra, para que la voz los lea bien.
- La transcripción se guarda en `transcript.json` con el momento exacto de cada palabra.
- Compara siempre la transcripción con el guion antes de animar.

## 2. Animación y sonido

```bash
node tools/generar.mjs          # escribe index.html, compositions/ y tools/sonido.json
python3 tools/mezclar.py        # voz + música + efectos → assets/audio/mezcla.wav (−14 LUFS)
npx hyperframes check
```

- `tools/estaciones.mjs` contiene el gancho y el contexto.
- `tools/estaciones2.mjs` contiene los bloques 1–3, el clímax y el final.
- Todo se sincroniza con `P("palabra", n)`, que devuelve cuándo empieza la n-ésima vez que se dice esa palabra. Si cambias la voz o una frase, basta con repetir los pasos 1 y 2.
- `tools/runtime.js` es el motor: cámara única, personajes SVG que respiran, parpadean y andan, y fondo con paralaje.
- `tools/subtitulos.mjs` crea los subtítulos y define las palabras clave y sus colores.
- `tools/sonido.mjs` define dónde suena cada efecto. Los whoosh salen solos de los viajes de cámara.

## 3. Render

```bash
node tools/generar.mjs && npx hyperframes render -o video-FINAL.mp4 --quality delivery
node tools/generar.mjs --sin-subtitulos && npx hyperframes render -o video-SIN-SUBTITULOS.mp4 --quality delivery
node tools/generar.mjs          # deja el proyecto otra vez con subtítulos
```

Para una prueba rápida de un tramo: `npx hyperframes render --start 0 --end 10 -o prueba.mp4`.

## 4. Comprobaciones

```bash
ffmpeg -i video-FINAL.mp4 -vf blackdetect=d=0.05:pix_th=0.05 -af ebur128=peak=true -f null -   # negros y volumen
ffprobe -v error -show_entries format=duration -of csv=p=0 video-FINAL.mp4                       # duración
npx hyperframes snapshot --at 0.3,4.6,8.8,14.5,22.9,29.5,39.4,45.7,49.8 --output snaps/revision # capturas
```

## Créditos y notas

- Los efectos de sonido (`assets/sfx/`) son de Pixabay, con la Pixabay Content License (ver `assets/sfx/CREDITOS-PIXABAY.md`).
- La música de fondo está sintetizada por `tools/mezclar.py`, así que no tiene derechos de autor. Para usar otra pista, sustituye la función `musica()` por la carga de tu archivo.
- Hay que comprobar con una fuente antes de publicar estas cifras: 2 % / 70 %, 600 000 ha, 100 000 familias, la oferta de 600 000 USD y la exigencia de unos 16 millones de USD.
