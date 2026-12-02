#!/usr/bin/env python3
"""Genera voz.wav con ElevenLabs (voz Liam, modelo Eleven v4) a partir de guion.txt.

La clave NO se guarda en ningún archivo: se lee de la variable ELEVENLABS_API_KEY
(o, en el entorno en la nube de Claude, la inyecta el proxy en la cabecera xi-api-key).

Uso:  ELEVENLABS_API_KEY=tu_clave python3 herramientas-video/voz_elevenlabs.py <carpeta-del-video>
Después, en esa carpeta: npx hyperframes transcribe voz.wav --language es --model large-v3 --engine whisper
"""
import json
import os
import subprocess
import sys
import urllib.request
from pathlib import Path

ROOT = Path(sys.argv[1]).resolve() if len(sys.argv) > 1 else Path.cwd()
VOICE_ID = "TX3LPaxmHKxFdv7VOQHJ"  # Liam - Energetic, Social Media Creator
MODEL_ID = "eleven_v4"
PAUSA_MAX = 0.25  # segundos de silencio máximo entre frases

texto = " ".join(l.strip() for l in (ROOT / "guion.txt").read_text(encoding="utf-8").splitlines() if l.strip())
body = json.dumps({
    "text": texto,
    "model_id": MODEL_ID,
    "language_code": "es",
    # tono enérgico y parejo de principio a fin
    "voice_settings": {"stability": 0.5, "similarity_boost": 0.8, "style": 0.35, "use_speaker_boost": True},
}).encode()
req = urllib.request.Request(
    f"https://api.elevenlabs.io/v1/text-to-speech/{VOICE_ID}?output_format=mp3_44100_192",
    data=body,
    headers={"xi-api-key": os.environ.get("ELEVENLABS_API_KEY", "proxy-injected"), "Content-Type": "application/json"},
    method="POST",
)
try:
    with urllib.request.urlopen(req, timeout=180) as r:
        (ROOT / "voz-elevenlabs.mp3").write_bytes(r.read())
except urllib.error.HTTPError as e:
    sys.exit(f"ElevenLabs respondió {e.code}: {e.read()[:300]!r}")

# MP3 -> WAV, recortando silencios largos (deja como mucho PAUSA_MAX) sin acelerar la voz
subprocess.run([
    "ffmpeg", "-y", "-hide_banner", "-loglevel", "error", "-i", str(ROOT / "voz-elevenlabs.mp3"),
    "-af", f"silenceremove=start_periods=1:start_threshold=-45dB:start_silence=0.05:"
           f"stop_periods=-1:stop_duration={PAUSA_MAX}:stop_threshold=-45dB:stop_silence={PAUSA_MAX},"
           "areverse,silenceremove=start_periods=1:start_threshold=-45dB:start_silence=0.15,areverse",
    "-ar", "44100", "-ac", "1", str(ROOT / "voz.wav"),
], check=True)
(ROOT / "voz-elevenlabs.mp3").unlink()
dur = subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0",
                               str(ROOT / "voz.wav")]).decode().strip()
print(f"voz.wav ({float(dur):.1f}s) · voz Liam · {MODEL_ID}")
