# Cómo rehacer el anuncio para revendedores de 30 s (recargas + streaming, para anuncios de WhatsApp)

Vídeo vertical 1080×1920, 30 fps, 100 % animado con HyperFrames (HTML + GSAP → MP4).
Un solo anuncio que une el vídeo de recargas («Buscamos revendedores») y el de streaming («Revende streaming»):
un gancho, 7 pasos seguidos y un final con la web, el botón «Solicitar ser revendedor», requisitos y WhatsApp.

Versión compacta de `video-anuncio-revendedores` (1 minuto): mismos 7 pasos con frases cortas, pausas de 0,12 s
y 1,4 s de cola tras la voz para leer el cierre. La duración total se limita a 30,0 s (`DUR` en `generar.py`).
Los requisitos (18+, Q200/mes) se muestran en pantalla, no se dicen.

## Requisitos

- Node 22 o superior, Python 3, ffmpeg
- `pip install numpy` y una API key de ElevenLabs (plan gratuito: 10.000 caracteres/mes)
- `npx hyperframes skills` y `npx hyperframes doctor` para comprobar el entorno

## Archivos

| Archivo | Qué es |
|---|---|
| `guion.txt` | Guion, una frase por línea. Es también el texto de los subtítulos. |
| `guion-voz.txt` | El guion escrito como se pronuncia («Samuel Stor») solo para la voz. |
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
ELEVENLABS_API_KEY=tu_clave python3 herramientas-video/voz_elevenlabs.py video-anuncio-30s/ --vibi --pausa=0.12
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

# 8. Comprobaciones del MP4
ffmpeg -i video-FINAL.mp4 -vf blackdetect=d=0.1:pix_th=0.05 -an -f null -   # sin fotogramas negros
ffmpeg -i video-FINAL.mp4 -af ebur128=peak=true -f null -                    # ~ -14 LUFS
```

Para ver y retocar la animación en el navegador: `npx hyperframes preview`.

## Cómo está hecho

- **Un solo mundo y una sola cámara**, 7 estaciones: 1 recargas de juegos, 2 streaming, 3 saldo y entrega al instante,
  4 copiar o enviar los datos, 5 anotar el cliente, 6 Mi negocio (pedidos, meta, por vencer, renovar +30 días),
  7 chat de WhatsApp. Final en dos encuadres: web + «Solicitar ser revendedor» + requisitos, y luego WhatsApp + logo + aviso.
- **Voz:** Liam (Eleven v4) por Vibi, ≈ 57,6 s: `python3 herramientas-video/voz_elevenlabs.py video-anuncio-30s/ --vibi --pausa=0.12 --vibi`.
- **Ojo con las palabras repetidas:** `P("para", 2)` es «Para empezar» (la primera es «es para un solo dispositivo»);
  `P("recargas", 3)` es «Recargas saldo»; `P("perfil", 2)` es el campo «el perfil».
- **Datos de ejemplo:** Q150 de saldo, cliente «Ana», meta al 60 % y «+30 días»; datos de acceso tapados.
- **Solo se renderiza la versión con subtítulos** (`video-FINAL.mp4`).
- **Normas de anuncios:** incluir reventa de cuentas de streaming puede chocar con las normas de Meta/WhatsApp.

## Cambios típicos

- **Textos de las pantallas:** funciones `s1()` … `s7()` y `final_stage()` en `generar.py`.
- **Si cambias una frase con «Samuel Store»:** cámbiala en `guion.txt` y en `guion-voz.txt` (con «Samuel Stor»).
- **Volumen de la música:** `MUSIC_GAIN_DB` en `mezclar.py`.
- **Efectos de sonido:** función `sfx_cues()` en `generar.py`.
