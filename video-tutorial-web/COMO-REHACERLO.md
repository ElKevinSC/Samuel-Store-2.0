# Cómo rehacer el tutorial «Cómo comprar en Samuel Store» (web real)

Vídeo vertical 1080×1920, 30 fps, ~54 s. Se monta sobre **capturas de la web real** (samuelstore.online) tomadas con un
móvil virtual (iPhone 13) y animadas con HyperFrames: zoom y desplazamiento a cada elemento, toques, resaltados,
subtítulos y voz de Liam (ElevenLabs).

## Requisitos

- Node 22 o superior (con Playwright), Python 3 con `numpy`, ffmpeg
- Una API key de ElevenLabs (plan gratuito: 10.000 caracteres/mes)
- Una **cuenta de cliente de prueba** en la tienda (correo y contraseña en un JSON fuera del repositorio)

## Archivos

| Archivo | Qué es |
|---|---|
| `guion.txt` / `guion-voz.txt` | Guion (subtítulos) y el mismo guion escrito como se pronuncia («Samuel Stor») para la voz. |
| `voz.wav`, `transcript.json` | Voz de Liam y tiempos de cada palabra. |
| `capturar_web.cjs` | Captura la web real paso a paso y guarda `assets/web/*.png` y `assets/web/manifest.json` (posición de cada botón). |
| `generar.py` | Escribe la composición: pantallas, cámara, toques, resaltados, subtítulos y lista de efectos. |
| `musica.py`, `mezclar.py` | Música propia y mezcla a −14 LUFS. |

## Pasos (desde esta carpeta)

```bash
# 1. Capturas de la web real (cuenta de prueba en un JSON fuera del repo: {"email": "...", "password": "..."})
node capturar_web.cjs /ruta/segura/cuenta-demo.json

# 2. Voz de Liam y tiempos de cada palabra (desde la raíz del repositorio)
ELEVENLABS_API_KEY=tu_clave python3 herramientas-video/voz_elevenlabs.py video-tutorial-web/
npx hyperframes transcribe voz.wav --language es --model large-v3 --engine whisper

# 3. Composición, música y mezcla
python3 generar.py
python3 musica.py $(python3 -c "import json;print(json.load(open('sonidos.json'))['duracion'])")
python3 mezclar.py

# 4. Comprobación y render (con y sin subtítulos)
npx hyperframes check
npx hyperframes render -o renders/con-subs.mp4 --quality delivery
ffmpeg -y -i renders/con-subs.mp4 -i mezcla.wav -map 0:v -map 1:a -c:v copy -c:a aac -b:a 192k -shortest video-FINAL.mp4
python3 generar.py --sin-subtitulos
npx hyperframes render -o renders/sin-subs.mp4 --quality delivery
ffmpeg -y -i renders/sin-subs.mp4 -i mezcla.wav -map 0:v -map 1:a -c:v copy -c:a aac -b:a 192k -shortest video-SIN-SUBTITULOS.mp4
python3 generar.py
```

## Qué hace la captura (y qué no)

- **Precios ilustrativos:** sustituye los precios reales en las capturas (tabla `PRICES` en `capturar_web.cjs`); la web
  no se modifica. En el vídeo aparece la etiqueta «Precios ilustrativos».
- **Cuentas bancarias:** difumina número y titular en «Datos para depositar».
- **Limpieza:** oculta el sello «Powered by Netlify» y el aviso de almacenamiento; en capturas de página completa oculta
  los botones flotantes para que no aparezcan a mitad de la lista.
- **Nunca pulsa «Confirmar pedido»:** no se crea ningún pedido. El toque en el vídeo es solo animación.

## Cambios típicos

- **La web cambió (diseño, productos):** vuelve a ejecutar el paso 1 y luego `python3 generar.py`.
- **Otra frase o voz:** pasos 2 a 4. Cada aparición usa `P("palabra", n)`; los momentos están en `build_world_timeline()`.
- **Otros precios ilustrativos:** edita `PRICES` en `capturar_web.cjs` y repite el paso 1.
