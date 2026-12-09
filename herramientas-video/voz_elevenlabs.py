#!/usr/bin/env python3
"""Genera voz.wav con la voz Liam (modelo Eleven v4) a partir de guion.txt.

Proveedor: ElevenLabs directo (por defecto) o Vibi (api.vibi.pro, que da acceso a las mismas voces de ElevenLabs)
con la opción --vibi. La clave de Vibi va en la variable VIBI_API_KEY (o la inyecta el proxy).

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

_args = [a for a in sys.argv[1:] if not a.startswith("--")]
ROOT = Path(_args[0]).resolve() if _args else Path.cwd()
VOICE_ID = "TX3LPaxmHKxFdv7VOQHJ"  # Liam - Energetic, Social Media Creator
MODEL_ID = "eleven_v4"
PAUSA_MAX = next((float(a.split("=", 1)[1]) for a in sys.argv if a.startswith("--pausa=")), 0.25)  # silencio máximo entre frases (s); --pausa=0.15 para anuncios cortos

# guion-voz.txt (opcional): el mismo guion escrito como se pronuncia (p. ej. «Samuel Stor»).
# Los subtítulos siempre salen de guion.txt, bien escritos.
_fuente = ROOT / "guion-voz.txt" if (ROOT / "guion-voz.txt").exists() else ROOT / "guion.txt"
texto = " ".join(l.strip() for l in _fuente.read_text(encoding="utf-8").splitlines() if l.strip())
body = json.dumps({
    "text": texto,
    "model_id": MODEL_ID,
    "language_code": "es",
    # tono enérgico y parejo de principio a fin
    "voice_settings": {"stability": 0.5, "similarity_boost": 0.8, "style": 0.35, "use_speaker_boost": True},
}).encode()
req = urllib.request.Request(
    f"https://api.elevenlabs.io/v1/text-to-speech/{VOICE_ID}?output_format=mp3_44100_128",
    data=body,
    headers={"xi-api-key": os.environ.get("ELEVENLABS_API_KEY", "proxy-injected"), "Content-Type": "application/json"},
    method="POST",
)
MP3 = ROOT / "voz-elevenlabs-original.mp3"


def vibi_tts():
    """Vibi: crea la tarea, espera a que termine y descarga el MP3."""
    import time
    key = os.environ.get("VIBI_API_KEY", "proxy-injected")
    base = "https://api.vibi.pro"
    ua = {"User-Agent": "curl/8.5.0", "Accept": "*/*"}
    payload = json.loads(body)
    payload["provider"] = "elevenlabs"
    r = urllib.request.Request(f"{base}/v1/text-to-speech/{VOICE_ID}", data=json.dumps(payload).encode(),
                               headers={"xi-api-key": key, "Content-Type": "application/json", **ua}, method="POST")
    with urllib.request.urlopen(r, timeout=120) as resp:
        task = json.loads(resp.read())
    tid = task["id"]
    for _ in range(120):
        time.sleep(3)
        q = urllib.request.Request(f"{base}/v1/history/{tid}", headers={"xi-api-key": key, **ua})
        with urllib.request.urlopen(q, timeout=60) as resp:
            d = json.loads(resp.read())
        if d.get("status") == "completed":
            url = d["result"]["audio_url"]
            url = url if url.startswith("http") else base + url
            with urllib.request.urlopen(urllib.request.Request(url, headers={"xi-api-key": key, **ua}), timeout=120) as a:
                MP3.write_bytes(a.read())
            print(f"Vibi: {d.get('credits_deducted')} créditos")
            return
        if d.get("status") == "failed":
            sys.exit(f"Vibi falló: {d.get('error')}")
    sys.exit("Vibi: la tarea no terminó a tiempo")


if "--solo-recortar" not in sys.argv:  # --solo-recortar: reprocesa el MP3 ya descargado sin gastar caracteres
    try:
        if "--vibi" in sys.argv:
            vibi_tts()
        else:
            with urllib.request.urlopen(req, timeout=180) as r:
                MP3.write_bytes(r.read())
    except urllib.error.HTTPError as e:
        sys.exit(f"El servicio de voz respondió {e.code}: {e.read()[:300]!r}")

# MP3 -> WAV y recorte de pausas: cada silencio (< -40 dBFS) de más de PAUSA_MAX se deja en PAUSA_MAX.
# Solo se quitan muestras de silencio: la voz no se acelera.
import wave
import numpy as np

tmp = ROOT / "voz-tmp.wav"
subprocess.run(["ffmpeg", "-y", "-hide_banner", "-loglevel", "error", "-i", str(MP3), "-ar", "44100", "-ac", "1",
                str(tmp)], check=True)
with wave.open(str(tmp)) as w:
    sr = w.getframerate()
    x = np.frombuffer(w.readframes(w.getnframes()), dtype=np.int16).astype(np.float32) / 32768
tmp.unlink()
hop = int(sr * 0.01)
n = len(x) // hop
rms = np.sqrt(np.mean(x[: n * hop].reshape(n, hop) ** 2, axis=1) + 1e-12)
quiet = 20 * np.log10(rms) < -40
keep = np.ones(len(x), dtype=bool)
i = 0
while i < n:
    if quiet[i]:
        j = i
        while j < n and quiet[j]:
            j += 1
        start, end = i * hop, j * hop
        is_edge = i == 0 or j == n
        limit = 0.08 if is_edge else PAUSA_MAX
        if (end - start) / sr > limit:
            half = int(limit * sr / 2)
            cut0 = start + (0 if i == 0 else half)
            cut1 = end - (0 if j == n else half)
            keep[cut0:cut1] = False
        i = j
    else:
        i += 1
y = x[keep]
pcm = (np.clip(y, -1, 1) * 32767).astype(np.int16)
with wave.open(str(ROOT / "voz.wav"), "wb") as w:
    w.setnchannels(1)
    w.setsampwidth(2)
    w.setframerate(sr)
    w.writeframes(pcm.tobytes())
dur = subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0",
                               str(ROOT / "voz.wav")]).decode().strip()
print(f"voz.wav ({float(dur):.1f}s) · voz Liam · {MODEL_ID}{' · vía Vibi' if '--vibi' in sys.argv else ''}")
