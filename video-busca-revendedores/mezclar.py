#!/usr/bin/env python3
"""Mezcla voz + música baja + efectos con ffmpeg y normaliza a -14 LUFS.

Uso: python3 mezclar.py  ->  mezcla.wav   (lee voz.wav, assets/musica.wav, sonidos.json)
"""
import json
import re
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parent
cues = json.loads((ROOT / "sonidos.json").read_text())
dur = cues["duracion"]
MUSIC_GAIN_DB = -27  # la música queda muy por debajo de la voz, pero nunca hay silencio total

inputs = ["-i", "voz.wav", "-stream_loop", "-1", "-i", "assets/musica.wav"]
filters = [
    "[0:a]aformat=sample_rates=48000:channel_layouts=stereo,apad,atrim=0:%.3f[voz]" % dur,
    "[1:a]aformat=sample_rates=48000:channel_layouts=stereo,atrim=0:%.3f,volume=%ddB,"
    "afade=t=out:st=%.3f:d=1.2[mus]" % (dur, MUSIC_GAIN_DB, dur - 1.2),
]
labels = ["[voz]", "[mus]"]
for i, c in enumerate(cues["efectos"]):
    inputs += ["-i", f"assets/sfx/{c['sfx']}.mp3"]
    idx = i + 2
    trim = ""
    if "dur" in c:
        trim = f",atrim=0:{c['dur']:.3f},afade=t=out:st={max(0, c['dur'] - 0.12):.3f}:d=0.12"
    ms = int(round(c["t"] * 1000))
    filters.append(
        f"[{idx}:a]aformat=sample_rates=48000:channel_layouts=stereo{trim},volume={c['vol']},"
        f"adelay={ms}|{ms}[s{i}]"
    )
    labels.append(f"[s{i}]")
filters.append("".join(labels) + f"amix=inputs={len(labels)}:normalize=0:dropout_transition=0,atrim=0:{dur:.3f},acompressor=threshold=-20dB:ratio=3:attack=5:release=120:makeup=2,alimiter=limit=0.85[pre]")
graph = ";".join(filters)

subprocess.run(["ffmpeg", "-y", "-hide_banner", "-loglevel", "error", *inputs, "-filter_complex", graph,
                "-map", "[pre]", "-ar", "48000", "mezcla-previa.wav"], cwd=ROOT, check=True)
# loudnorm en dos pasadas a -14 LUFS
r = subprocess.run(["ffmpeg", "-hide_banner", "-i", "mezcla-previa.wav", "-af",
                    "loudnorm=I=-14:TP=-1.5:LRA=11:print_format=json", "-f", "null", "-"],
                   cwd=ROOT, capture_output=True, text=True)
m = json.loads(re.search(r"\{[^{}]*\"input_i\"[^{}]*\}", r.stderr).group(0))
af = ("loudnorm=I=-14:TP=-1.5:LRA=11:measured_I={input_i}:measured_TP={input_tp}:measured_LRA={input_lra}:"
      "measured_thresh={input_thresh}:offset={target_offset}:linear=true").format(**m)
subprocess.run(["ffmpeg", "-y", "-hide_banner", "-loglevel", "error", "-i", "mezcla-previa.wav", "-af", af,
                "-ar", "48000", "mezcla.wav"], cwd=ROOT, check=True)
(ROOT / "mezcla-previa.wav").unlink()
print("Mezcla: mezcla.wav")
