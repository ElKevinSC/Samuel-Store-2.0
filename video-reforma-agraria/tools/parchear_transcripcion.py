"""Sustituye un tramo de transcript.json por una transcripción hecha solo de ese tramo.
Whisper a veces se inventa palabras en audios largos; transcribir el tramo suelto lo corrige.
Uso: python3 tools/parchear_transcripcion.py INICIO FIN [corrección=palabra ...]"""
import json, subprocess, sys, tempfile, shutil
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
a, b = float(sys.argv[1]), float(sys.argv[2])
fixes = dict(x.split("=", 1) for x in sys.argv[3:])
tmp = Path(tempfile.mkdtemp())
subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", str(a), "-to", str(b), "-i", str(ROOT / "voz.wav"), str(tmp / "t.wav")], check=True)
subprocess.run(["npx", "hyperframes", "transcribe", "t.wav", "--language", "es", "--model", "large-v3", "--engine", "whisper"],
               cwd=tmp, check=True, capture_output=True)
seg = json.loads((tmp / "transcript.json").read_text())
shutil.rmtree(tmp)
words = json.loads((ROOT / "transcript.json").read_text())
keep_before = [w for w in words if w["start"] < a]
keep_after = [w for w in words if w["start"] >= b]
new = [{"text": fixes.get(w["text"], w["text"]), "start": round(w["start"] + a, 3), "end": round(w["end"] + a, 3)} for w in seg]
out = keep_before + new + keep_after
for i, w in enumerate(out):
    w["id"] = f"w{i}"
(ROOT / "transcript.json").write_text(json.dumps(out, ensure_ascii=False, indent=1))
print(f"{a}-{b}s: {' '.join(w['text'] for w in new)}")
