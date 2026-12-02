# Cómo rehacer el vídeo «Hazte revendedor de Samuel Store»

Vídeo vertical 1080×1920, 30 fps, 100 % animado con HyperFrames (HTML + GSAP → MP4).
Vídeo para captar revendedores: gancho, 4 pasos numerados (solicitar, formulario, precios exclusivos, panel «Mi negocio»),
clímax con la meta del mes al 100 % y llamada a la acción. Un solo mundo con una sola cámara.
Todo se genera desde `guion.txt` y los tiempos de la voz: si cambias una frase o la voz, se recoloca solo.

## Requisitos

- Node 22 o superior, Python 3, ffmpeg
- `pip install numpy` y una API key de ElevenLabs (plan gratuito: 10.000 caracteres/mes)
- `npx hyperframes skills` y `npx hyperframes doctor` para comprobar el entorno

## Archivos

| Archivo | Qué es |
|---|---|
| `guion.txt` | Guion, una frase por línea. Es también el texto de los subtítulos. |
| `voz.wav` | Voz en off: ElevenLabs, voz **Liam**, modelo Eleven v4, pausas de 0,25 s como máximo. |
| `voz-elevenlabs-original.mp3` | Audio tal como lo devuelve ElevenLabs (sirve para reajustar pausas sin gastar caracteres). |
| `transcript.json` | Tiempos de cada palabra (whisper `large-v3`). |
| `generar.py` | Script generador: escribe `index.html`, `compositions/mundo.html`, `compositions/subtitulos.html`, `palabras.json` y `sonidos.json`. |
| `musica.py` | Fondo musical suave generado por código (sin derechos de terceros). |
| `mezclar.py` | Mezcla voz + música + efectos con ffmpeg y normaliza a −14 LUFS. |
| `assets/` | Logo, iconos Lucide y efectos de sonido (Pixabay, ver `assets/sfx/CREDITS.md`). |

## Pasos (desde esta carpeta)

```bash
# 1. Voz de Liam (solo si cambias el guion). Desde la raíz del repositorio:
ELEVENLABS_API_KEY=tu_clave python3 herramientas-video/voz_elevenlabs.py video-revendedores/
#    reajustar pausas sin volver a pedir el audio: añade --solo-recortar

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

- **Un solo mundo (2600×8200 px) y una sola cámara.** Un camino azul une el gancho (móvil con mensajes de amigos),
  el logo con la insignia REVENDEDOR, los nodos 1-4 con sus pantallas y el escenario final.
- **Todo pegado a la voz.** Cada aparición usa `P("palabra", n)`: el momento en que empieza la n-ésima vez
  que se dice esa palabra. Ejemplo: `P("cuando", 2)` es «Y cuando llegas a tu meta».
- **Datos reales de la web:** botón «Solicitar ser revendedor»; formulario con nombre, edad, WhatsApp y ventas
  estimadas; requisitos 18+ y Q200 al mes; precios exclusivos en el catálogo; panel «Mi negocio» con pedidos,
  cuentas de streaming y meta mensual («¡Alcanzaste la meta de compras de este mes!»).
- **Sin cifras de precios ni promesas de ganancias.** Los datos del formulario (Carlos Méndez, 19, 300) son de
  ejemplo y el WhatsApp va tapado.
- **Subtítulos:** palabras clave en azul y lo exclusivo de revendedor en dorado («revendedor», «18», «Q200 al mes»…).

## Cambios típicos

- **Textos de las pantallas:** funciones `s1()` … `s4()` en `generar.py`; datos del formulario en `S2_VALUES`.
- **Tarjetas del catálogo:** lista `CAT` en `generar.py`.
- **Volumen de la música:** `MUSIC_GAIN_DB` en `mezclar.py`.
- **Efectos de sonido:** función `sfx_cues()` en `generar.py`.
