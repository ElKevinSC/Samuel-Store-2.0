# Cómo rehacer el vídeo «Comprar en Samuel Store»

Vídeo vertical 1080×1920, 30 fps, 100 % animado con HyperFrames (HTML + GSAP → MP4).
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
| `generar.py` | Script generador: lee guion + tiempos y escribe `index.html`, `compositions/mundo.html`, `compositions/subtitulos.html`, `palabras.json` y `sonidos.json`. |
| `musica.py` | Fondo musical suave generado por código (sin derechos de terceros). |
| `mezclar.py` | Mezcla voz + música + efectos con ffmpeg y normaliza a −14 LUFS. |
| `assets/` | Logo, mascota de referencia, iconos Lucide, efectos de sonido (Pixabay, ver `assets/sfx/CREDITS.md`). |

## Pasos (desde esta carpeta)

```bash
# 1. Voz (solo si cambias el guion)
npx hyperframes tts guion.txt --voice em_alex --lang es -o voz.wav

# 2. Tiempos de cada palabra
npx hyperframes transcribe voz.wav --language es --model large-v3 --engine whisper
#    (escribe transcript.json; compáralo con guion.txt antes de seguir)

# 3. Composición (con subtítulos) + lista de efectos
python3 generar.py

# 4. Música y mezcla final de audio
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
ffmpeg -i video-FINAL.mp4 -vf blackdetect=d=0.1:pix_th=0.05 -an -f null -        # sin fotogramas negros
ffmpeg -i video-FINAL.mp4 -af ebur128=peak=true -f null -                         # volumen ~ -14 LUFS
```

Para ver y retocar la animación en el navegador: `npx hyperframes preview`.

## Cómo está hecho

- **Un solo mundo y una sola cámara.** Todas las escenas viven en un lienzo de 4800×7300 px
  (`#world`). La cámara es `cam(cx, cy, escala)`, que pone el punto `(cx, cy)` del mundo en el centro
  de la zona útil. Un camino une el gancho, los nodos 1-2-3, las tiendas, la estantería de streaming, la web, el chat y el final, y
  cada tramo se enciende en azul cuando la cámara viaja por él (con un poco de desenfoque).
- **Todo pegado a la voz.** Cada aparición usa `P("palabra", n)`: el momento en que empieza la
  n-ésima vez que se dice esa palabra (sin tildes ni mayúsculas). Ejemplo: `P("paso", 2)` es «Paso dos».
- **Texto bien escrito.** Los subtítulos salen del guion, no de la transcripción (whisper oyó «Free Fade»
  o «Bloodstreak»), así que se leen bien escritos: «Free Fire», «Blood Strike», «samuelstore.online», y con su nombre
  comercial: «Disney+», «Prime Video», «Paramount+» (lista `DISPLAY_MERGE` en `generar.py`).
- **Personajes SVG.** La mascota (robot con gorra, cascos, sudadera y móvil) y el amigo (sudadera verde,
  gorra gris) tienen cabeza, cuerpo, brazos con antebrazo y piernas articulados, respiran y parpadean.
- **Zonas seguras.** Nada importante en los 220 px de arriba, los 420 px de abajo ni a menos de 60 px de
  los lados. Los subtítulos van justo debajo de la zona superior, sobre un degradado oscuro fijo.
- **Contenido.** Sin precios ni revendedores: el vídeo manda a ver los precios en samuelstore.online y a
  escribir por WhatsApp al +502 3782 0004. Los logotipos de productos
  son tarjetas tipográficas ilustrativas.

## Cambios típicos

- **Cambiar una frase:** edita `guion.txt`, rehaz los pasos 1 a 7. Si añades una palabra nueva que deba
  disparar algo, añade su animación en `build_world_timeline()` con `P("palabra")`.
- **Juegos y plataformas:** listas `GAMES` y `STREAMS` en `generar.py` (nombre, color y palabra que los hace aparecer).
- **Cambiar colores:** constantes `BLUE`, `BLUE_DK`, `GREEN`, `RED` al principio de `generar.py`.
- **Volumen de la música:** `MUSIC_GAIN_DB` en `mezclar.py` (más negativo = más baja).
- **Efectos de sonido:** función `sfx_cues()` en `generar.py`.
