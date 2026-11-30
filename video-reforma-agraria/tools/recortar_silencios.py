"""Acorta los silencios de la voz a un máximo (por defecto 0,25 s) sin acelerar la voz.
Uso: python3 tools/recortar_silencios.py voz_raw.wav voz.wav [max_s] [cola_s]"""
import sys, numpy as np, soundfile as sf
src, dst = sys.argv[1], sys.argv[2]
max_s = float(sys.argv[3]) if len(sys.argv) > 3 else 0.25
tail_s = float(sys.argv[4]) if len(sys.argv) > 4 else 0.6
x, sr = sf.read(src)
mono = x if x.ndim == 1 else x.mean(axis=1)
win = int(sr * 0.01)
n = len(mono) // win
rms = np.sqrt((mono[: n * win].reshape(n, win) ** 2).mean(axis=1) + 1e-12)
silent = 20 * np.log10(rms) < -40
# segmentos de silencio
segs, i = [], 0
while i < n:
    if silent[i]:
        j = i
        while j < n and silent[j]:
            j += 1
        segs.append((i, j)); i = j
    else:
        i += 1
keep, pos = [], 0
for a, b in segs:
    a_s, b_s = a * win, b * win
    if a == 0:  # silencio inicial: dejar 0,05 s
        pos = max(0, b_s - int(0.05 * sr)); continue
    if b >= n:  # silencio final
        break
    dur = (b_s - a_s) / sr
    if dur > max_s:
        half = int(max_s * sr / 2)
        keep.append(x[pos:a_s + half]); pos = b_s - half
keep.append(x[pos:a_s if segs and segs[-1][1] >= n else len(x)])
out = np.concatenate(keep)
out = np.concatenate([out, np.zeros((int(tail_s * sr),) + out.shape[1:])])
sf.write(dst, out, sr)
print(f"{len(x)/sr:.2f}s -> {len(out)/sr:.2f}s")
