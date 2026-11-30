# Cómo volver a generar el vídeo «La Reforma Agraria»

Vídeo vertical de 1080×1920 a 30 fps hecho con HyperFrames (HTML + GSAP renderizado a MP4).
Dura exactamente lo que dura la voz: 2:47 (167 s). La versión anterior de 50 s tiene su guion en `guion-v1.txt`.

## Requisitos

- Node 22 o superior, Python 3 y ffmpeg.
- Voz gratis: `pip install kokoro-onnx soundfile`.
- Las herramientas del generador: `cd tools && npm install && cd ..` (instala GSAP y los iconos Phosphor).

Todos los comandos se ejecutan dentro de `video-reforma-agraria/`.

## 1. Voz

```bash
npx hyperframes tts guion.txt --voice ef_dora --lang es --speed 0.81 -o voz_raw.wav
python3 tools/recortar_silencios.py voz_raw.wav voz.wav 0.3  # silencios de 0,3 s como máximo, sin acelerar
npx hyperframes transcribe voz.wav --language es --model large-v3 --engine whisper
```

En audios largos, Whisper a veces se inventa frases. Si la transcripción no coincide con el guion, transcribe solo ese tramo y pégalo encima:

```bash
python3 tools/parchear_transcripcion.py 86.5 91 unidad=United    # tramo en segundos y correcciones opcionales
```

En esta versión se parchearon dos tramos: 86,5–91 s y 144,8–150,3 s. La voz estaba bien; el error era solo de la transcripción.

- `guion.txt` tiene una frase por línea y los números escritos en letra, para que la voz los lea bien.
- La transcripción se guarda en `transcript.json` con el momento exacto de cada palabra.
- Compara siempre la transcripción con el guion antes de animar.

## 2. Animación y sonido

```bash
node tools/generar.mjs          # escribe index.html, compositions/ y tools/sonido.json
python3 tools/mezclar.py        # voz + música + efectos → assets/audio/mezcla.wav (−14 LUFS)
npx hyperframes check
```

- `tools/estaciones.mjs` es el índice de escenas. Cada escena («estación») ocupa un recuadro de una rejilla gigante (`tools/comun.mjs`) y la cámara viaja entre ellas por un camino de tierra que se dibuja solo:
  - `e1.mjs`: gancho, 1944 (Ubico, ley de vagancia, revolución), democracia y Árbenz, 2 %/70 % y «el pulpo».
  - `e2.mjs`: bloque 1, la ley (Decreto 900, finca, tierra ociosa, bonos), y bloque 2, el reparto y los créditos.
  - `e3.mjs`: bloque 3, el choque (United Fruit, negociación, Washington, los Dulles, la campaña).
  - `e4.mjs`: bloque 4, el golpe (PBSuccess, Honduras, la radio falsa, aviones, renuncia, anulación).
  - `e5.mjs`: la tierra vuelve, la guerra, las víctimas, el perdón de 2011 y el final.
- Cada personaje solo se ve mientras la cámara está en su escena.
- Todo se sincroniza con `P("palabra", n)`, que devuelve cuándo empieza la n-ésima vez que se dice esa palabra. Si cambias la voz o una frase, basta con repetir los pasos 1 y 2.
- `tools/runtime.js` es el motor: cámara única, personajes SVG que respiran, parpadean y andan, y fondo con paralaje.
- `tools/subtitulos.mjs` crea los subtítulos y define las palabras clave y sus colores.
- `tools/sonido.mjs` coloca los efectos de forma automática: whoosh en los viajes de cámara, pop en cada aparición, teclado en cada texto que se escribe y golpe en cada sello. Los golpes de los momentos clave se añaden a mano.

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
- Hay que comprobar con una fuente antes de publicar estos datos: 2 % / 70 %, la ley de vagancia, 600 000 ha, 100 000 familias, los créditos, la oferta de 600 000 USD y la exigencia de unos 16 millones de USD, el bufete de los Dulles, los «cientos» de hombres de Castillo Armas, los campesinos expulsados y las 200 000 víctimas.
