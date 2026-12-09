#!/usr/bin/env python3
"""Fondo musical suave generado por código (sin derechos de terceros).

Pad de acordes La m - Fa - Do - Sol a 100 BPM con bombo suave y hi-hat muy bajo.
Uso: python3 musica.py <duración_en_segundos>  ->  assets/musica.wav
"""
import sys
import wave
from pathlib import Path

import numpy as np

SR = 44100
dur = float(sys.argv[1]) if len(sys.argv) > 1 else 40.0
n = int(SR * (dur + 0.5))
t = np.arange(n) / SR
bpm = 100
beat = 60 / bpm
bar = beat * 4

notes = {"A2": 110.0, "F2": 87.31, "C3": 130.81, "G2": 98.0}
chords = [  # raíz + tríada una octava arriba
    (110.0, [220.0, 261.63, 329.63]),   # La m
    (87.31, [174.61, 220.0, 261.63]),   # Fa
    (130.81, [261.63, 329.63, 392.0]),  # Do
    (98.0, [196.0, 246.94, 293.66]),    # Sol
]
out = np.zeros(n)
rng = np.random.default_rng(7)
nbars = int(np.ceil((dur + 0.5) / bar))
for b in range(nbars):
    root, triad = chords[b % 4]
    s0 = int(b * bar * SR)
    s1 = min(n, int((b + 1) * bar * SR) + int(0.4 * SR))
    tt = np.arange(s1 - s0) / SR
    env = np.minimum(1, tt / 0.35) * np.exp(-tt * 0.25)
    env[-int(0.4 * SR):] *= np.linspace(1, 0, int(0.4 * SR))
    pad = np.zeros_like(tt)
    for f in triad:
        for det in (-0.6, 0.6):
            pad += np.sin(2 * np.pi * (f + det) * tt) * 0.10
    pad += np.sin(2 * np.pi * root * tt) * 0.16
    out[s0:s1] += pad * env
    # arpegio suave en corcheas
    for k in range(8):
        a0 = s0 + int(k * beat / 2 * SR)
        if a0 >= n:
            break
        f = triad[k % 3] * 2
        ln = min(n - a0, int(0.35 * SR))
        ta = np.arange(ln) / SR
        out[a0:a0 + ln] += np.sin(2 * np.pi * f * ta) * np.exp(-ta * 9) * 0.05
# bombo suave en 1 y 3, hi-hat en contratiempos
for k in range(int((dur + 0.5) / beat)):
    s0 = int(k * beat * SR)
    if k % 2 == 0:
        ln = min(n - s0, int(0.3 * SR))
        tk = np.arange(ln) / SR
        f = 55 + 60 * np.exp(-tk * 30)
        out[s0:s0 + ln] += np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-tk * 12) * 0.28
    h0 = s0 + int(beat / 2 * SR)
    if h0 < n:
        ln = min(n - h0, int(0.05 * SR))
        noise = rng.standard_normal(ln)
        noise = np.diff(np.concatenate([[0], noise]))  # agudos
        out[h0:h0 + ln] += noise * np.exp(-np.arange(ln) / SR * 80) * 0.02
# suavizado, fundidos y normalización
out = np.convolve(out, np.ones(3) / 3, mode="same")
fi, fo = int(0.25 * SR), int(1.2 * SR)
out[:fi] *= np.linspace(0, 1, fi)
out[-fo:] *= np.linspace(1, 0, fo)
out = out / np.max(np.abs(out)) * 0.8
st = np.stack([out, np.roll(out, 220)], axis=1)
pcm = (st * 32767).astype(np.int16)
dst = Path(__file__).resolve().parent / "assets/musica.wav"
with wave.open(str(dst), "wb") as w:
    w.setnchannels(2)
    w.setsampwidth(2)
    w.setframerate(SR)
    w.writeframes(pcm.tobytes())
print(f"Música: {dst} ({dur + 0.5:.1f}s)")
