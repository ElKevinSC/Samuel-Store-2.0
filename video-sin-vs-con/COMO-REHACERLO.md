# Cómo rehacer el vídeo «Sin vs. Con Samuel Store»

Vídeo vertical 1080×1920, 30 fps, 100 % animado con HyperFrames (HTML + GSAP → MP4).
Cuatro duelos «Sin Samuel Store» (rojo) contra «Con Samuel Store» (verde) en un solo mundo con una sola cámara.
Todo se genera desde `guion.txt` y los tiempos de la voz: si cambias una frase o la voz, se recoloca solo.

## Requisitos

- Node 22 o superior, Python 3, ffmpeg
- `pip install kokoro-onnx soundfile numpy` (voz gratis local)
- `npx hyperframes skills` y `npx hyperframes doctor` para comprobar el entorno

## Archivos

| Archivo | Qué es |
|---|---|
| `guion.txt` | Guion, una frase por línea. Es también el texto de los subtítulos. |
| `voz.wav` | Voz en off (Kokoro, voz de hombre `em_alex`). |
| `transcript.json` | Tiempos de cada palabra (whisper `large-v3`). |
| `generar.py` | Script generador: escribe `index.html`, `compositions/mundo.html`, `compositions/subtitulos.html`, `palabras.json` y `sonidos.json`. |
| `musica.py` | Fondo musical suave generado por código (sin derechos de terceros). |
| `mezclar.py` | Mezcla voz + música + efectos con ffmpeg y normaliza a −14 LUFS. |
| `assets/` | Logo, iconos Lucide y efectos de sonido (Pixabay, ver `assets/sfx/CREDITS.md`). |

## Pasos (desde esta carpeta)

```bash
# 1. Voz (solo si cambias el guion)
npx hyperframes tts guion.txt --voice em_alex --lang es -o voz.wav

# 2. Tiempos de cada palabra (compáralos con guion.txt antes de seguir)
npx hyperframes transcribe voz.wav --language es --model large-v3 --engine whisper

# 3. Composición con subtítulos + lista de efectos
python3 generar.py

# 4. Música y mezcla final
python3 musica.py $(python3 -c "import json;print(json.load(open('sonidos.json'))['duracion'])")
python3 mezclar.py                      # -> mezcla.wav a -14 LUFS

# 5. Comprobación
npx hyperframes check

# 6. Render con subtítulos
npx hyperframes render -o renders/con-subs.mp4 --quality delivery
ffmpeg -y -i renders/con-subs.mp4 -i mezcla.wav -map 0:v -map 1:a -c:v copy -c:a aac -b:a 192k -shortest video-FINAL.mp4

# 7. Render sin subtítulos
python3 generar.py --sin-subtitulos
npx hyperframes render -o renders/sin-subs.mp4 --quality delivery
ffmpeg -y -i renders/sin-subs.mp4 -i mezcla.wav -map 0:v -map 1:a -c:v copy -c:a aac -b:a 192k -shortest video-SIN-SUBTITULOS.mp4
python3 generar.py                      # deja el proyecto otra vez con subtítulos

# 8. Comprobaciones del MP4
ffmpeg -i video-FINAL.mp4 -vf blackdetect=d=0.1:pix_th=0.05 -an -f null -   # sin fotogramas negros
ffmpeg -i video-FINAL.mp4 -af ebur128=peak=true -f null -                    # ~ -14 LUFS
```

Para ver y retocar la animación en el navegador: `npx hyperframes preview`.

## Cómo está hecho

- **Un solo mundo (2400×9200 px) y una sola cámara.** Columna izquierda = SIN (rojo), derecha = CON (verde).
  Cada duelo es una fila: la cámara cruza de SIN a CON con desenfoque, y al acabar cada duelo se aleja para
  verlo entero y baja al siguiente. Un camino azul se dibuja por donde viaja.
- **Todo pegado a la voz.** Cada aparición usa `P("palabra", n)`: el momento en que empieza la n-ésima vez
  que se dice esa palabra. Ejemplo: `P("sin", 3)` es el «Sin» del duelo 3.
- **Final:** la cámara enseña el mundo entero y todo lo SIN se vuelve verde «CON Samuel Store»; el jugador
  frustrado (sudadera gris) acaba con la sudadera azul de Samuel Store.
- **Subtítulos:** «Sin» en recuadro rojo, «Con» en verde, el resto de palabras clave en azul. Nombres comerciales
  con `DISPLAY_MERGE` («Disney+», «Paramount+», «samuelstore.online»).
- **Contenido:** sin precios ni revendedores. Web samuelstore.online y WhatsApp +502 3782 0004.
  Los pasos de «Mis pedidos» (Pedido recibido · Pago verificado · Entregado) son ilustrativos.

## Cambios típicos

- **Juegos o plataformas:** listas `GAMES` y `STREAMS` en `generar.py`.
- **Textos de los paneles:** funciones `d1_sin()` … `d4_con()` en `generar.py`.
- **Volumen de la música:** `MUSIC_GAIN_DB` en `mezclar.py`.
- **Efectos de sonido:** función `sfx_cues()` en `generar.py`.
