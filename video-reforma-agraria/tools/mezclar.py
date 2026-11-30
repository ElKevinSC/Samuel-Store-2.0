"""Mezcla voz + música de fondo + efectos y normaliza a -14 LUFS.
Lee tools/sonido.json (lo escribe generar.mjs) y escribe assets/audio/mezcla.wav.
Uso: python3 tools/mezclar.py [--sin-efectos] [--sin-musica]"""
import json, subprocess, sys, re
from pathlib import Path
import numpy as np, soundfile as sf

ROOT = Path(__file__).resolve().parent.parent
SR = 48000
args = set(sys.argv[1:])


def load(path):
    """Decodifica cualquier audio a float32 estéreo 48 kHz con ffmpeg."""
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", str(path), "-f", "f32le", "-ac", "2", "-ar", str(SR), "-"],
                         capture_output=True, check=True).stdout
    return np.frombuffer(raw, dtype=np.float32).reshape(-1, 2).copy()


def resample(x, rate):
    if rate == 1:
        return x
    n = int(len(x) / rate)
    src = np.arange(n) * rate
    return np.stack([np.interp(src, np.arange(len(x)), x[:, c]) for c in range(2)], axis=1).astype(np.float32)


def peak_time(x):
    win = int(0.01 * SR)
    m = np.abs(x).mean(axis=1)
    n = len(m) // win
    env = m[: n * win].reshape(n, win).mean(axis=1)
    return int(np.argmax(env)) * win


def musica(dur):
    """Colchón musical suave (pad de acordes La m - Fa - Do - Sol), sintetizado: sin derechos."""
    t = np.arange(int(dur * SR)) / SR
    chords = [[57, 60, 64, 69], [53, 57, 60, 65], [48, 55, 60, 64], [55, 59, 62, 67]]  # MIDI
    bar = 4.0
    out = np.zeros((len(t), 2), np.float32)
    for i in range(int(dur / bar) + 2):
        notes = chords[i % 4]
        t0 = i * bar - 0.6
        seg = (t >= t0) & (t < t0 + bar + 1.2)
        tt = t[seg] - t0
        env = np.clip(tt / 0.9, 0, 1) * np.clip((bar + 1.2 - tt) / 1.0, 0, 1)
        for j, n in enumerate(notes):
            f = 440 * 2 ** ((n - 69) / 12)
            for det, pan in ((0.997, 0.3), (1.003, 0.7)):
                w = np.sin(2 * np.pi * f * det * tt) + 0.25 * np.sin(2 * np.pi * 2 * f * det * tt)
                w *= env * (0.8 + 0.2 * np.sin(2 * np.pi * 0.25 * tt + j))
                out[seg, 0] += (1 - pan) * w
                out[seg, 1] += pan * w
        # bajo suave
        fb = 440 * 2 ** ((notes[0] - 12 - 69) / 12)
        b = np.sin(2 * np.pi * fb * tt) * env * 0.9
        out[seg] += b[:, None]
    # pulso ligero de corcheas (para que tenga movimiento)
    beat = 60 / 112 / 2
    ph = (t % beat) / beat
    tick = np.exp(-ph * 30) * np.sin(2 * np.pi * 1800 * t) * 0.05
    out += tick[:, None]
    fade = np.clip(t / 0.4, 0, 1) * np.clip((dur - t) / 1.5, 0, 1)
    out *= fade[:, None]
    return out / (np.abs(out).max() + 1e-9)


def main():
    cfg = json.loads((ROOT / "tools/sonido.json").read_text())
    D = cfg["D"]
    N = int(round(D * SR))
    voz = load(ROOT / "voz.wav")[:N]
    mix = np.zeros((N, 2), np.float32)
    mix[: len(voz)] += voz

    if "--sin-musica" not in args:
        m = musica(D)[:N]
        sf.write(ROOT / "assets/audio/musica.wav", m * 0.5, SR)
        mix += m * 0.045  # muy baja: se nota que hay algo, pero no compite con la voz

    if "--sin-efectos" not in args:
        cache = {}
        for c in cfg["cues"]:
            key = (c["f"], c["rate"])
            if key not in cache:
                cache[key] = resample(load(ROOT / "assets/sfx" / f"{c['f']}.mp3"), c["rate"])
            x = cache[key]
            if c["f"] == "riser":  # solo los 2,5 s anteriores a su pico, terminando en el golpe
                p = peak_time(x)
                x = x[max(0, p - int(2.5 * SR)): p]
                start = int((c["t"]) * SR) - len(x)
            elif c["f"] == "typing":
                start = int(c["t"] * SR)
            else:  # pico 1 fotograma después de la imagen
                start = int((c["t"] + 1 / 30) * SR) - peak_time(x)
            a, b = max(0, start), min(N, start + len(x))
            if b > a:
                mix[a:b] += x[a - start: b - start] * c["v"]

    pre = ROOT / "assets/audio/premezcla.wav"
    sf.write(pre, mix, SR, subtype="FLOAT")
    # loudnorm en dos pasadas → -14 LUFS, pico real -1,5 dBTP
    dyn = "acompressor=threshold=-20dB:ratio=2.5:attack=8:release=150:makeup=1,alimiter=limit=0.6:attack=3:release=60:level=false,"
    r = subprocess.run(["ffmpeg", "-hide_banner", "-i", str(pre), "-af", dyn + "loudnorm=I=-14:TP=-1.5:LRA=11:print_format=json", "-f", "null", "-"],
                       capture_output=True, text=True).stderr
    j = json.loads(re.findall(r"\{[^{}]*\}", r)[-1])
    af = dyn + (f"loudnorm=I=-14:TP=-1.5:LRA=11:measured_I={j['input_i']}:measured_TP={j['input_tp']}:"
          f"measured_LRA={j['input_lra']}:measured_thresh={j['input_thresh']}:offset={j['target_offset']}:linear=true")
    out = ROOT / "assets/audio/mezcla.wav"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(pre), "-af", af, "-ar", str(SR), "-t", f"{D:.3f}", str(out)], check=True)
    pre.unlink()
    print(f"OK · {len(cfg['cues'])} efectos · {out.relative_to(ROOT)}")


main()
