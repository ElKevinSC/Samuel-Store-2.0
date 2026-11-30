#!/usr/bin/env python3
"""Generador del vídeo «Comprar en Samuel Store».

Lee guion.txt + transcript.json (tiempos por palabra) y escribe la composición
HyperFrames: index.html, compositions/mundo.html y compositions/subtitulos.html.

Uso:
  python3 generar.py                  # con subtítulos
  python3 generar.py --sin-subtitulos # sin subtítulos

Si cambias una frase o la voz: regenera voz.wav, vuelve a transcribir y ejecuta
este script. Todo se recoloca solo porque cada aparición usa P("palabra", n).
"""
import difflib
import json
import re
import subprocess
import sys
import unicodedata
from pathlib import Path

ROOT = Path(__file__).resolve().parent
SIN_SUBS = "--sin-subtitulos" in sys.argv

W, H = 1080, 1920
CY = 960  # centro vertical de la zona útil (entre 420 y 1500 px)
BLUE = "#00A3FF"
BLUE_DK = "#0071CE"  # azul de marca oscurecido para texto blanco encima (contraste AA)
GREEN = "#22C55E"
RED = "#EF4444"

# ---------------------------------------------------------------- palabras


def norm(s: str) -> str:
    s = unicodedata.normalize("NFD", s.lower())
    s = "".join(c for c in s if unicodedata.category(c) != "Mn")
    s = re.sub(r"[^a-z0-9]", "", s)
    return {"1": "uno", "2": "dos", "3": "tres"}.get(s, s)


def split_merged(tokens):
    """Whisper a veces junta dos frases: «PIN.¿Quieres» -> «PIN.» + «¿Quieres»."""
    out = []
    for t in tokens:
        parts = [p for p in re.split(r"(?=¿)", t["text"]) if p]
        if len(parts) == 1:
            out.append(dict(t))
            continue
        total = sum(len(p) for p in parts)
        cur = t["start"]
        span = t["end"] - t["start"]
        for p in parts:
            d = span * len(p) / total
            out.append({"text": p, "start": cur, "end": cur + d})
            cur += d
    return out


def align():
    script = (ROOT / "guion.txt").read_text(encoding="utf-8").split()
    trans = split_merged(json.loads((ROOT / "transcript.json").read_text(encoding="utf-8")))
    a = [norm(w) for w in script]
    b = [norm(t["text"]) for t in trans]
    words = [None] * len(script)
    sm = difflib.SequenceMatcher(None, a, b, autojunk=False)
    for tag, i1, i2, j1, j2 in sm.get_opcodes():
        if tag == "equal":
            for k in range(i2 - i1):
                t = trans[j1 + k]
                words[i1 + k] = (t["start"], t["end"])
        elif i2 > i1:
            if j2 > j1:  # sustitución: reparte el tramo entre las palabras del guion
                s0, s1 = trans[j1]["start"], trans[j2 - 1]["end"]
            else:  # palabra que whisper no oyó: hueco entre vecinas
                prev = trans[j1 - 1] if j1 > 0 else {"start": 0, "end": 0}
                s0 = (prev["start"] + prev["end"]) / 2
                s1 = trans[j1]["start"] if j1 < len(trans) else prev["end"]
            n = i2 - i1
            for k in range(n):
                words[i1 + k] = (s0 + (s1 - s0) * k / n, s0 + (s1 - s0) * (k + 1) / n)
    return [
        {"text": w, "norm": norm(w), "start": round(s, 3), "end": round(e, 3)}
        for w, (s, e) in zip(script, words)
    ]


WORDS = align()


def P(word: str, n: int = 1) -> float:
    """Momento en que se dice `word` por n-ésima vez (empieza la palabra)."""
    key = norm(word)
    hits = [w for w in WORDS if w["norm"] == key]
    if len(hits) < n:
        raise SystemExit(f'P("{word}", {n}): solo aparece {len(hits)} veces en el guion')
    return hits[n - 1]["start"]


def E(word: str, n: int = 1) -> float:
    key = norm(word)
    return [w for w in WORDS if w["norm"] == key][n - 1]["end"]


DUR = float(
    subprocess.check_output(
        ["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(ROOT / "voz.wav")]
    )
)
DUR = round(DUR, 3)

# ---------------------------------------------------------------- iconos (Lucide)


def icon(name, size, color="currentColor", stroke=2.2, extra=""):
    svg = (ROOT / "assets/icons" / f"{name}.svg").read_text(encoding="utf-8")
    inner = re.search(r"<svg[^>]*>(.*)</svg>", svg, re.S).group(1)
    inner = re.sub(r"<!--.*?-->", "", inner, flags=re.S)
    return (
        f'<svg {extra} width="{size}" height="{size}" viewBox="0 0 24 24" fill="none" stroke="{color}" '
        f'stroke-width="{stroke}" stroke-linecap="round" stroke-linejoin="round">{inner.strip()}</svg>'
    )


# ---------------------------------------------------------------- personajes SVG


def mascota(pid: str) -> str:
    """Robot Samuel Store en 2D: casco, visor, gorra, cascos, sudadera y móvil."""
    return f"""
<svg id="{pid}-rig" class="rig" viewBox="0 0 300 500" width="300" height="500" overflow="visible" style="transform-origin:150px 490px">
  <ellipse cx="150" cy="494" rx="95" ry="12" fill="rgba(0,163,255,.35)"/>
  <g id="{pid}-legL" data-o="122 335">
    <rect x="104" y="330" width="38" height="96" rx="18" fill="#eef3f9"/>
    <rect x="108" y="372" width="30" height="16" rx="6" fill="{BLUE}"/>
    <path d="M78 486 Q74 440 112 428 L146 428 Q154 452 150 486 Z" fill="#0d1117" stroke="#f4f7fb" stroke-width="7"/>
    <rect x="86" y="470" width="58" height="9" rx="4" fill="{BLUE}"/>
  </g>
  <g id="{pid}-legR" data-o="178 335">
    <rect x="158" y="330" width="38" height="96" rx="18" fill="#eef3f9"/>
    <rect x="162" y="372" width="30" height="16" rx="6" fill="{BLUE}"/>
    <path d="M150 486 Q146 452 154 428 L188 428 Q226 440 222 486 Z" fill="#0d1117" stroke="#f4f7fb" stroke-width="7"/>
    <rect x="156" y="470" width="58" height="9" rx="4" fill="{BLUE}"/>
  </g>
  <g id="{pid}-armL" data-o="92 236">
    <rect x="58" y="226" width="44" height="84" rx="21" fill="#f4f7fb"/>
    <rect x="62" y="262" width="36" height="12" rx="5" fill="{BLUE}"/>
    <g id="{pid}-foreL" data-o="80 304">
      <rect x="60" y="296" width="40" height="64" rx="19" fill="#f4f7fb"/>
      <g id="{pid}-thumb" opacity="0"><line x1="80" y1="372" x2="60" y2="406" stroke="{BLUE}" stroke-width="26" stroke-linecap="round"/><line x1="80" y1="372" x2="60" y2="406" stroke="#0d1117" stroke-width="16" stroke-linecap="round"/></g>
      <circle cx="80" cy="370" r="25" fill="#0d1117" stroke="{BLUE}" stroke-width="4"/>
    </g>
  </g>
  <g id="{pid}-body" data-o="150 345">
    <rect x="84" y="214" width="132" height="134" rx="42" fill="#0b0e14" stroke="#1f2a3a" stroke-width="4"/>
    <path d="M128 222 L132 262 M172 222 L168 262" stroke="{BLUE}" stroke-width="5" stroke-linecap="round"/>
    <image href="assets/logo-transparente.png" x="104" y="262" width="92" height="66" preserveAspectRatio="xMidYMid meet"/>
  </g>
  <g id="{pid}-armR" data-o="208 236">
    <rect x="198" y="226" width="44" height="84" rx="21" fill="#f4f7fb"/>
    <rect x="202" y="262" width="36" height="12" rx="5" fill="{BLUE}"/>
    <g id="{pid}-foreR" data-o="220 304">
      <rect x="200" y="296" width="40" height="64" rx="19" fill="#f4f7fb"/>
      <g id="{pid}-phone">
        <rect x="228" y="330" width="40" height="70" rx="8" fill="#0d1117" stroke="#c9d6e6" stroke-width="4"/>
        <rect x="234" y="338" width="28" height="52" rx="4" fill="{BLUE}"/>
      </g>
      <circle cx="222" cy="370" r="25" fill="#0d1117" stroke="{BLUE}" stroke-width="4"/>
    </g>
  </g>
  <g id="{pid}-head" data-o="150 214">
    <circle cx="64" cy="140" r="30" fill="#f4f7fb"/><circle cx="64" cy="140" r="17" fill="none" stroke="{BLUE}" stroke-width="7"/>
    <circle cx="236" cy="140" r="30" fill="#f4f7fb"/><circle cx="236" cy="140" r="17" fill="none" stroke="{BLUE}" stroke-width="7"/>
    <rect x="66" y="52" width="168" height="162" rx="74" fill="#f4f7fb"/>
    <rect x="82" y="80" width="136" height="110" rx="48" fill="#04060b"/>
    <g id="{pid}-eyesH" data-o="150 132">
      <path d="M104 140 Q120 112 136 140" stroke="#38d4ff" stroke-width="11" fill="none" stroke-linecap="round"/>
      <path d="M164 140 Q180 112 196 140" stroke="#38d4ff" stroke-width="11" fill="none" stroke-linecap="round"/>
    </g>
    <g id="{pid}-eyesS" style="transform-origin:150px 132px" opacity="0">
      <circle cx="120" cy="130" r="15" fill="#38d4ff"/><circle cx="180" cy="130" r="15" fill="#38d4ff"/>
    </g>
    <path id="{pid}-smile" d="M132 162 Q150 176 168 162" stroke="#38d4ff" stroke-width="7" fill="none" stroke-linecap="round"/>
    <ellipse id="{pid}-oh" cx="150" cy="167" rx="10" ry="12" fill="#38d4ff" opacity="0"/>
    <path d="M70 100 Q150 6 230 100 Z" fill="#0b0e14"/>
    <path d="M196 96 Q262 86 286 104 Q244 116 196 108 Z" fill="{BLUE}"/>
    <image href="assets/logo-s.png" x="122" y="46" width="56" height="34" preserveAspectRatio="xMidYMid meet"/>
  </g>
</svg>"""


def amigo(pid: str) -> str:
    """Amigo: humano 2D con sudadera verde y gorra gris."""
    return f"""
<svg id="{pid}-rig" class="rig" viewBox="0 0 300 500" width="300" height="500" overflow="visible" style="transform-origin:150px 490px">
  <ellipse cx="150" cy="494" rx="90" ry="12" fill="rgba(34,197,94,.30)"/>
  <g id="{pid}-legL" data-o="124 340">
    <rect x="106" y="334" width="38" height="110" rx="16" fill="#334155"/>
    <path d="M84 488 Q82 452 112 446 L146 446 Q152 466 148 488 Z" fill="#f8fafc"/>
  </g>
  <g id="{pid}-legR" data-o="176 340">
    <rect x="156" y="334" width="38" height="110" rx="16" fill="#334155"/>
    <path d="M152 488 Q148 466 154 446 L188 446 Q218 452 216 488 Z" fill="#f8fafc"/>
  </g>
  <g id="{pid}-armL" data-o="94 236">
    <rect x="62" y="228" width="40" height="80" rx="19" fill="#16a34a"/>
    <g id="{pid}-foreL" data-o="82 302">
      <rect x="64" y="294" width="36" height="62" rx="17" fill="#16a34a"/>
      <circle cx="82" cy="366" r="21" fill="#c68a5b"/>
    </g>
  </g>
  <g id="{pid}-body" data-o="150 345">
    <rect x="86" y="216" width="128" height="134" rx="40" fill="{GREEN}"/>
    <path d="M118 300 H182" stroke="#15803d" stroke-width="10" stroke-linecap="round"/>
  </g>
  <g id="{pid}-armR" data-o="206 236">
    <rect x="198" y="228" width="40" height="80" rx="19" fill="#16a34a"/>
    <g id="{pid}-foreR" data-o="218 302">
      <rect x="200" y="294" width="36" height="62" rx="17" fill="#16a34a"/>
      <g id="{pid}-phone">
        <rect x="222" y="326" width="40" height="70" rx="8" fill="#0d1117" stroke="#c9d6e6" stroke-width="4"/>
        <rect id="{pid}-screen" x="228" y="334" width="28" height="52" rx="4" fill="#1e293b"/>
      </g>
      <circle cx="218" cy="366" r="21" fill="#c68a5b"/>
    </g>
  </g>
  <g id="{pid}-head" data-o="150 216">
    <rect x="136" y="186" width="28" height="34" rx="10" fill="#b57a4e"/>
    <circle cx="150" cy="130" r="72" fill="#c68a5b"/>
    <g id="{pid}-eyesH" data-o="150 132">
      <circle cx="124" cy="134" r="10" fill="#111827"/><circle cx="176" cy="134" r="10" fill="#111827"/>
    </g>
    <g id="{pid}-eyesS" opacity="0"></g>
    <path id="{pid}-smile" d="M126 164 Q150 184 174 164" stroke="#111827" stroke-width="7" fill="none" stroke-linecap="round"/>
    <ellipse id="{pid}-oh" cx="150" cy="170" rx="9" ry="11" fill="#111827" opacity="0"/>
    <path d="M76 116 Q150 20 224 116 Z" fill="#6b7280"/>
    <path d="M200 110 Q262 100 284 118 Q240 128 200 122 Z" fill="#9ca3af"/>
  </g>
</svg>"""


# ---------------------------------------------------------------- mundo (coordenadas)
# Un único lienzo. Cámara: cam(cx, cy, s) pone el punto (cx, cy) del mundo en (540, 960).
WORLD_W, WORLD_H = 4800, 7300

FRIEND = (2080, 6980)  # centro de los pies del amigo en el final
HOOK = dict(phone=(560, 560, 440, 800), masc=(130, 860))  # mascota 300x500
NODES = {1: (540, 2250), 2: (1800, 2250), 3: (3060, 2250)}
NODE_R = 170
S1 = (70, 2900, 940, 1180)
S2 = (1330, 2900, 940, 1180)
S3 = (2590, 2900, 940, 1180)
LOGO_HUB = (1080, 330, 1440, 1032)  # x, y, w, h (logo 1132x811)
WEB = (1330, 4550, 940, 960)
CHAT = (2400, 4550, 940, 960)
SHELF = (3700, 2900, 940, 640)  # estantería de streaming, a la derecha de «Recibe»
FINAL = (1330, 6020, 940, 1180)
# Posiciones de la mascota (centro de los pies): gancho, nodos, junto a cada tienda, web y final
MPOS = {"n1": (230, 2420), "s1": (1200, 3700), "n2": (1500, 2420), "s2": (2460, 3700),
        "n3": (2760, 2420), "web": (1170, 5480), "fin": (1520, 6980)}


def mpos(key):
    cx, fy = MPOS[key]
    return dict(x=cx - 150 - HOOK["masc"][0], y=fy - 500 - HOOK["masc"][1])


def cam(cx, cy, s):
    return dict(x=round(540 - cx * s, 1), y=round(CY - cy * s, 1), scale=s)


# ---------------------------------------------------------------- HTML del mundo


def phone_hook():
    x, y, w, h = HOOK["phone"]
    return f"""
<div id="hk-phone" class="device" style="left:{x}px;top:{y}px;width:{w}px;height:{h}px">
  <div class="screen game">
    <div class="hud">
      <div id="hk-gems" class="hud-gems">{icon('gem', 64, '#7dd3fc', 2.4)}<span id="hk-count" class="count red">0</span></div>
      <div class="hud-hp"><div id="hk-hp" class="hp-fill"></div></div>
    </div>
    <div class="arena">
      <div class="radar"><div class="ring r1"></div><div class="ring r2"></div><div id="hk-sweep" class="sweep" data-layout-ignore></div>
        <div id="hk-enemy" class="enemy"></div></div>
      <div id="hk-timer" class="timer">02:14</div>
    </div>
    <div id="hk-toast" class="toast red-bg">{icon('triangle-alert', 52, '#fff', 2.6)}<span>Sin diamantes</span></div>
  </div>
</div>"""


# Juegos de la pantalla de Videojuegos: (id, nombre, fondo, palabra que lo dispara)
GAMES = [
    ("rb", "Roblox", "linear-gradient(135deg,#3f3f46,#111114)", ("roblox", 1)),
    ("cr", "Clash Royale", "linear-gradient(135deg,#1d4ed8,#0c2a6b)", ("clash", 1)),
    ("coc", "Clash of Clans", "linear-gradient(135deg,#b45309,#5c2b05)", ("clash", 2)),
    ("bs", "Brawl Stars", "linear-gradient(135deg,#7e22ce,#3b0a63)", ("brawl", 1)),
    ("ff", "Free Fire", "linear-gradient(135deg,#ea580c,#9d174d)", ("free", 1)),
    ("bls", "Blood Strike", "linear-gradient(135deg,#b91c1c,#3f0a0a)", ("blood", 1)),
    ("fc", "FC Mobile", "linear-gradient(135deg,#047857,#064e3b)", ("fc", 1)),
]
# Plataformas de streaming (nombre comercial en pantalla)
STREAMS = [
    ("sp", "Spotify", "linear-gradient(135deg,#15803d,#064e1f)", ("spotify", 1)),
    ("nf", "Netflix", "linear-gradient(135deg,#dc2626,#5b0408)", ("netflix", 1)),
    ("dp", "Disney+", "linear-gradient(135deg,#1e3a8a,#0b1640)", ("disney", 1)),
    ("pv", "Prime Video", "linear-gradient(135deg,#0369a1,#0b2f4f)", ("prime", 1)),
    ("pp", "Paramount+", "linear-gradient(135deg,#1d4ed8,#0a1f5c)", ("paramount", 1)),
]


def shelf_window():
    x, y, w, h = SHELF
    tiles = "".join(
        f'<div id="st-{cid}" class="pcard{" wide" if cid == "pp" else ""}" style="background:{bg}"><span>{name}</span></div>'
        for cid, name, bg, _ in STREAMS
    )
    return f"""
<div id="st-win" class="window" style="left:{x}px;top:{y}px;width:{w}px;height:{h}px">
  <div class="win-head"><div class="tile">{icon('tv', 58, '#fff', 2.4)}</div><span class="win-title">Streaming</span></div>
  <div class="grid4 st-grid">{tiles}</div>
</div>"""


def store_window():
    x, y, w, h = S1
    card_html = "".join(
        f'<div id="s1-card-{cid}" class="pcard{" wide" if cid == "fc" else ""}" style="background:{bg}"><span>{name}</span></div>'
        for cid, name, bg, _ in GAMES
    )
    return f"""
<div id="s1-win" class="window" style="left:{x}px;top:{y}px;width:{w}px;height:{h}px">
  <div class="win-head">
    <img src="assets/logo-s.png" class="win-logo" alt="Samuel Store"/>
    <span class="win-title">Samuel Store</span>
    <div id="s1-cart" class="cart">{icon('shopping-cart', 62, '#fff', 2.4)}<span id="s1-badge" class="badge">{roller('s1-bn', 1, 56)}</span></div>
  </div>
  <div class="tabs">
    <div id="s1-tab1" class="tab"><div id="s1-tab1-fill" class="tab-fill"></div><span>Videojuegos</span></div>
    <div id="s1-tab2" class="tab"><div id="s1-tab2-fill" class="tab-fill"></div><span>Streaming</span></div>
  </div>
  <div class="grid4">{card_html}</div>
  <div id="s1-input" class="input"><span id="s1-ph" class="ph">ID de jugador</span><span id="s1-typed" class="typed"></span><span id="s1-caret" class="caret"></span></div>
  <div id="s1-btn" class="btn">{icon('shopping-cart', 52, '#fff', 2.6)}<span>Agregar al carrito</span></div>
</div>"""


def nodes_html():
    labels = {1: "ELIGE", 2: "PAGA", 3: "RECIBE"}
    out = []
    for n, (cx, cy) in NODES.items():
        out.append(
            f'<div id="node{n}" class="node" style="left:{cx-NODE_R}px;top:{cy-NODE_R}px;width:{2*NODE_R}px;height:{2*NODE_R}px">'
            f'<div id="node{n}-fill" class="node-fill"></div><span class="node-num">{n}</span></div>'
            f'<div id="node{n}-label" class="node-label" style="left:{cx+NODE_R+40}px;top:{cy-60}px">{labels[n]}</div>'
        )
    return "".join(out)


def path_d():
    # Camino: móvil del gancho -> nodo 1 -> nodo 2 -> nodo 3
    px, py, pw, ph = HOOK["phone"]
    sx, sy = px + pw / 2, py + ph
    n1, n2, n3 = NODES[1], NODES[2], NODES[3]
    return (
        f"M{sx} {sy} C{sx} {sy+200} {n1[0]} {n1[1]-360} {n1[0]} {n1[1]-NODE_R} "
        f"M{n1[0]+NODE_R} {n1[1]} L{n2[0]-NODE_R} {n2[1]} "
        f"M{n2[0]+NODE_R} {n2[1]} L{n3[0]-NODE_R} {n3[1]} "
        + " ".join(f"M{n[0]} {n[1]+NODE_R} L{n[0]} {st[1]}" for n, st in ((n1, S1), (n2, S2), (n3, S3)))
    )


def hi_segments():
    """Tramos del camino que se encienden en azul cuando la cámara viaja por ellos."""
    px, py, pw, ph = HOOK["phone"]
    sx, sy = px + pw / 2, py + ph
    n1, n2, n3 = NODES[1], NODES[2], NODES[3]
    return {
        "hook-n1": f"M{sx} {sy} C{sx} {sy+200} {n1[0]} {n1[1]-360} {n1[0]} {n1[1]-NODE_R}",
        "n1-s1": f"M{n1[0]} {n1[1]+NODE_R} L{n1[0]} {S1[1]}",
        "n1-n2": f"M{n1[0]+NODE_R} {n1[1]} L{n2[0]-NODE_R} {n2[1]}",
        "n2-s2": f"M{n2[0]} {n2[1]+NODE_R} L{n2[0]} {S2[1]}",
        "n2-n3": f"M{n2[0]+NODE_R} {n2[1]} L{n3[0]-NODE_R} {n3[1]}",
        "n3-s3": f"M{n3[0]} {n3[1]+NODE_R} L{n3[0]} {S3[1]}",
        "s3-shelf": f"M{S3[0]+S3[2]} {SHELF[1]+SHELF[3]/2} L{SHELF[0]} {SHELF[1]+SHELF[3]/2}",
        "s3-web": f"M{n3[0]} {S3[1]+S3[3]} L{n3[0]} {WEB[1]-230} L{WEB[0]+WEB[2]/2} {WEB[1]-230} L{WEB[0]+WEB[2]/2} {WEB[1]}",
        "web-chat": f"M{WEB[0]+WEB[2]} {WEB[1]+WEB[3]/2} L{CHAT[0]} {CHAT[1]+CHAT[3]/2}",
        "web-fin": f"M{WEB[0]+WEB[2]/2} {WEB[1]+WEB[3]} L{WEB[0]+WEB[2]/2} {FINAL[1]}",
    }


def roller(rid, ndig, size, color="inherit"):
    """Números que giran como un rodillo: una columna 0-9 por cifra."""
    cols = "".join(
        f'<span class="rcol" id="{rid}-{i}">'
        + "".join(f'<span style="height:{size}px;line-height:{size}px">{d}</span>' for d in range(10))
        + "</span>"
        for i in range(ndig)
    )
    return f'<span class="roller" id="{rid}" data-layout-ignore style="height:{size}px;font-size:{int(size*0.9)}px;color:{color}">{cols}</span>'


def s1_extras():
    x, y, w, h = S1
    return (
        f'<div id="s1-chip" class="chip warn" style="left:{x+420}px;top:{y+712}px" data-layout-allow-overlap>'
        f'{icon("triangle-alert", 54, "#1f1300", 2.6)}<span>Revisa tu ID</span></div>'
        f'<div id="s1-fly" class="fly" style="left:0px;top:0px">{icon("gem", 70, "#fff", 2.4)}</div>'
    )


def s2_window():
    x, y, w, h = S2
    return f"""
<div id="s2-win" class="window" style="left:{x}px;top:{y}px;width:{w}px;height:{h}px">
  <div class="win-head"><div class="tile">{icon('landmark', 58, '#fff', 2.4)}</div><span class="win-title">Paga tu pedido</span></div>
  <div id="s2-amount" class="amount">
    <span class="amt-label">Monto exacto de tu pedido</span>
    <div class="amt-row"><span class="amt-q">Q</span><span id="s2-dots" class="amt-dots">••••</span>
      <div id="s2-ok" class="okchip">{icon('check', 50, '#fff', 3)}<span>Exacto</span></div></div>
  </div>
  <div id="s2-drop" class="drop">
    <div id="s2-drop-in" class="drop-in">{icon('camera', 84, '#475569', 2.2)}<span>Sube tu comprobante</span></div>
    <div id="s2-receipt" class="receipt">{icon('receipt', 70, '#0071CE', 2.2)}<div class="rlines"><i></i><i></i><i class="short"></i></div>
      <div class="rstamp">{icon('upload', 46, '#fff', 2.6)}</div></div>
  </div>
  <div class="prog"><div id="s2-bar" class="bar"></div></div>
  <div class="status"><span id="s2-st1" class="st1">Subiendo…</span>
    <span id="s2-st2" class="st2">{icon('badge-check', 58, '#15803d', 2.4)}Pedido registrado</span></div>
</div>"""


def s3_window():
    x, y, w, h = S3
    fields = [("mail", "Correo", "correo"), ("lock", "Contraseña", "contrasena"), ("user", "Perfil", "perfil"),
              ("key-round", "PIN", "pin")]
    fhtml = "".join(f'<div id="s3-f-{k}" class="field">{icon(ic, 48, "#0071CE", 2.4)}<span>{lab}</span></div>'
                    for ic, lab, k in fields)
    return f"""
<div id="s3-win" class="window" style="left:{x}px;top:{y}px;width:{w}px;height:{h}px">
  <div class="win-head"><div class="tile">{icon('bell', 58, '#fff', 2.4)}</div><span class="win-title">Tu pedido</span></div>
  <div class="notifs">
    <div id="s3-n1" class="notif">{icon('shield-check', 58, GREEN, 2.4)}<span>Pago verificado</span></div>
    <div id="s3-n2" class="notif">{icon('zap', 58, '#facc15', 2.4)}<span>Recarga enviada</span></div>
  </div>
  <div id="s3-counter" class="counter">{icon('gem', 86, '#0071CE', 2.2)}{roller('s3-cnt', 3, 120)}<span class="cnt-lab">diamantes</span></div>
  <div id="s3-subs" class="subs">
    <div id="s3-subs-t" class="subs-t">{icon('tv', 54, '#0b0e14', 2.4)}<span>Mis suscripciones</span></div>
    <div id="s3-row" class="subrow"><span class="dot"></span><span>Netflix · 1 perfil</span></div>
    <div class="fields">{fhtml}</div>
    <div id="s3-copy" class="copybtn"><div id="s3-copy-fill" class="copy-fill"></div>
      <span class="copy-in">{icon('copy', 50, '#fff', 2.6)}<span id="s3-copy-t1">Copiar datos</span></span></div>
  </div>
</div>"""


def web_window():
    x, y, w, h = WEB
    tiles = [("Roblox", "linear-gradient(135deg,#3f3f46,#111114)"), ("Free Fire", "linear-gradient(135deg,#ea580c,#9d174d)"),
             ("Netflix", "linear-gradient(135deg,#dc2626,#5b0408)"), ("Disney+", "linear-gradient(135deg,#1e3a8a,#0b1640)")]
    th = "".join(f'<div id="web-t{i}" class="wtile" style="background:{bg}">{n}</div>' for i, (n, bg) in enumerate(tiles))
    return f"""
<div id="web-ring" class="web-ring" style="left:{x + w/2 - 700}px;top:{y + h/2 - 700}px"></div>
<div id="web-win" class="window browser" style="left:{x}px;top:{y}px;width:{w}px;height:{h}px">
  <div class="bchrome"><i style="background:#ef4444"></i><i style="background:#f59e0b"></i><i style="background:#22c55e"></i></div>
  <div id="web-addr" class="addr">{icon('globe', 56, '#0071CE', 2.4)}<span id="web-url" class="url"></span><span id="web-caret" class="caret"></span></div>
  <div id="web-page" class="page">
    <div id="web-hero" class="hero"><img src="assets/logo-s.png" alt="" class="hero-logo"/><span>Catálogo completo</span></div>
    <div class="wtiles">{th}</div>
    <div id="web-btn" class="wbtn">{icon('search', 50, '#fff', 2.6)}<span>Ver todos los precios</span></div>
  </div>
</div>"""


def chat_window():
    x, y, w, h = CHAT
    return f"""
<div id="ch-win" class="window chat" style="left:{x}px;top:{y}px;width:{w}px;height:{h}px">
  <div class="ch-head">{icon('message-circle', 64, '#fff', 2.4)}<div class="ch-ht"><span class="ch-name">WhatsApp</span><span class="ch-sub">Samuel Store</span></div></div>
  <div class="ch-body">
    <div id="ch-out" class="bub out"><span id="ch-out-t"></span></div>
    <div id="ch-in1" class="bub in">¡Hola! ¿En qué te ayudamos?</div>
    <div id="ch-num" class="ch-num">{icon('smartphone', 54, '#fff', 2.4)}<span>+502 3782 0004</span></div>
  </div>
</div>"""


def final_stage():
    x, y, w, h = FINAL
    return f"""
<img id="fin-logo" class="fin-logo" src="assets/logo-transparente.png" alt="Samuel Store" style="left:{x + 70}px;top:{y}px;width:800px;height:573px"/>
<div id="fin-web" class="fchip" style="left:{x}px;top:{y + 990}px;width:{w}px">{icon('globe', 56, '#fff', 2.4)}<span>samuelstore.online</span></div>
<div id="fin-wa" class="fchip wa" style="left:{x}px;top:{y + 1092}px;width:{w}px">{icon('message-circle', 56, '#fff', 2.4)}<span>WhatsApp +502 3782 0004</span></div>
<div id="fin-send" class="fly" style="left:0px;top:0px">{icon('send', 84, BLUE, 2.6)}</div>"""


def particles():
    # Gemas que flotan en el fondo del mundo (posiciones fijas, sin azar)
    pts = [(260, 420), (1180, 1260), (2400, 600), (3300, 1100), (900, 3500), (2900, 3600), (3500, 2700),
           (420, 4400), (2700, 4900), (1500, 1500), (3600, 400), (200, 3000)]
    return "".join(
        f'<div id="gem{i}" class="float-gem" style="left:{x}px;top:{y}px">{icon("gem", 90, "#38bdf8", 1.6)}</div>'
        for i, (x, y) in enumerate(pts)
    )


def cursor_html():
    return (
        f'<div id="cursor" class="cursor" style="left:0px;top:0px">'
        f'<div id="cursor-ring" class="cursor-ring"></div>{icon("mouse-pointer-2", 96, "#0b0e14", 1.6, "class=\"cursor-svg\"")}</div>'
    )


# ---------------------------------------------------------------- línea de tiempo


class TL:
    def __init__(self):
        self.lines = []

    def add(self, js):
        self.lines.append(js)

    def to(self, sel, t, dur, ease="power2.out", **props):
        self.add(f"tl.to({json.dumps(sel)}, {js_obj(props, dur, ease)}, {t:.3f});")

    def fromto(self, sel, t, dur, frm, to, ease="power2.out"):
        self.add(f"tl.fromTo({json.dumps(sel)}, {json.dumps(frm)}, {js_obj(to, dur, ease)}, {t:.3f});")

    def set(self, sel, t, **props):
        self.add(f"tl.set({json.dumps(sel)}, {json.dumps(props)}, {t:.3f});")


def js_obj(props, dur, ease):
    d = dict(props)
    d["duration"] = round(dur, 3)
    d["ease"] = ease
    return json.dumps(d)


def build_world_timeline():
    tl = TL()
    a = tl.add

    # --- vida permanente: respiración, parpadeo, gemas flotando, radar
    a(f'breathe("#m", 0, {DUR});')
    a(f'blinkAll("#m", {json.dumps([0.9, 3.4, 5.9, 8.6, 11.3, 14.2, 17.0, 19.9, 22.6, 25.5, 28.3, 31.2, 34.0, 36.9])});')
    a(f"floatGems({DUR});")
    a(f'tl.fromTo("#hk-sweep", {{rotation: 0}}, {{rotation: 360 * {int(DUR/1.6)}, duration: {DUR}, ease: "none"}}, 0);')

    # --- GANCHO: el primer fotograma ya es el móvil a 0 diamantes; golpe de zoom
    t_dia = P("diamantes")
    t_plena = P("plena")
    tl.set("#world", 0, **cam(760, 960, 1.14))
    tl.to("#world", 0.0, 0.9, "power3.out", **cam(560, 960, 1.0))
    # mascota entra corriendo y frena en seco en «diamantes»
    mx, my = HOOK["masc"]
    tl.set("#m", 0, x=-700, y=0)
    a(f'run("#m", 0.0, {t_dia - 0.05:.3f});')
    tl.to("#m", 0.0, t_dia, "power2.out", x=0)
    a(f'brake("#m", {t_dia:.3f});')
    a(f'scared("#m", {t_dia:.3f});')
    # el contador tiembla en rojo y cae el aviso
    tl.fromto("#hk-count", t_dia, 0.5, {"scale": 1.6}, {"scale": 1}, "elastic.out(1,0.4)")
    a(f'shake("#hk-gems", {t_dia:.3f}, 0.55, 12);')
    tl.fromto("#hk-toast", t_dia + 0.1, 0.45, {"y": 160, "opacity": 0}, {"y": 0, "opacity": 1}, "back.out(1.6)")
    # «plena partida»: el tiempo corre y la barra de vida baja
    a(f'timer({t_plena:.3f});')
    tl.fromto("#hk-hp", t_plena, 1.0, {"scaleX": 0.85}, {"scaleX": 0.25}, "power1.in")
    tl.fromto("#hk-enemy", t_plena, 0.5, {"scale": 0, "opacity": 0}, {"scale": 1, "opacity": 1}, "back.out(2)")

    # --- «Esto se arregla en tres pasos»: la cámara se aleja y se dibuja el camino
    t_esto = P("esto")
    a(f'happy("#m", {t_esto:.3f});')
    tl.to("#world", t_esto, 1.05, "power2.inOut", **cam(1680, 1370, 0.3))
    a(f'travelBlur({t_esto:.3f}, 1.05);')
    tl.fromto("#path-base", t_esto + 0.15, 1.1, {"strokeDashoffset": 1}, {"strokeDashoffset": 0}, "power2.inOut")
    for i, w in ((1, ("tres", 1)), (2, ("pasos", 1)), (3, ("pasos", 1))):
        t = P(*w) + (0.0 if i < 3 else 0.22)
        if i == 1:
            t = P("tres") - 0.05
        tl.fromto(f"#node{i}", t, 0.5, {"scale": 0, "rotation": -40}, {"scale": 1, "rotation": 0}, "back.out(2.2)")

    # --- «Con Samuel Store»: el logo cae en su sitio y la mascota levanta el pulgar
    t_sam = P("samuel")
    tl.fromto("#hub-logo", P("con") + 0.05, t_sam - P("con") - 0.05,
              {"scale": 2.4, "opacity": 0, "y": -500}, {"scale": 1, "opacity": 1, "y": 0}, "power4.in")
    tl.fromto("#hub-ring", t_sam, 0.7, {"scale": 0.4, "opacity": 0.9}, {"scale": 1.7, "opacity": 0, "immediateRender": False}, "power2.out")
    a(f'shake("#hub", {t_sam:.3f}, 0.35, 18);')
    a(f'thumbsUp("#m", {P("store"):.3f}, 0.9);')

    # --- PASO 1 · ELIGE
    t_paso1 = P("paso", 1)
    tl.to("#world", t_paso1, 0.95, "power2.inOut", **cam(640, 2330, 0.9))
    a(f'travelBlur({t_paso1:.3f}, 0.95);')
    tl.fromto("#hi-hook-n1", t_paso1, 0.95, {"strokeDashoffset": 1}, {"strokeDashoffset": 0}, "power2.inOut")
    # la mascota corre por el camino hasta el nodo 1
    tl.to("#m", t_paso1, 0.95, "power2.inOut", x=80 - mx, y=(NODES[1][1] + NODE_R - 500) - my, scale=0.82)
    a(f'run("#m", {t_paso1:.3f}, {t_paso1 + 0.9:.3f});')
    a(f'brake("#m", {t_paso1 + 0.95:.3f});')
    tl.fromto("#node1-fill", P("uno"), 0.4, {"scale": 0}, {"scale": 1}, "power2.out")
    tl.to("#node1", P("uno"), 0.1, "power2.out", scale=1.25)
    tl.to("#node1", P("uno") + 0.1, 0.45, "elastic.out(1,0.5)", scale=1)
    tl.fromto("#node1-label", P("elige"), 0.45, {"x": -60, "opacity": 0}, {"x": 0, "opacity": 1}, "back.out(1.8)")
    a(f'point("#m", {P("elige"):.3f}, 1.2);')

    # «Entra a Videojuegos o Streaming»: la tienda crece desde el nodo
    t_entra = P("entra", 1)
    tl.fromto("#s1-win", t_entra - 0.15, 0.55, {"scaleY": 0, "scaleX": 0.3, "opacity": 0},
              {"scaleY": 1, "scaleX": 1, "opacity": 1}, "back.out(1.2)")
    tl.to("#world", t_entra - 0.15, 0.8, "power2.inOut", **cam(540, S1[1] + S1[3] / 2, 0.9))
    tl.fromto("#hi-n1-s1", t_entra - 0.3, 0.35, {"strokeDashoffset": 1}, {"strokeDashoffset": 0}, "power1.in")
    # cursor: entra y hace clic en cada pestaña cuando se nombra
    tab1 = (S1[0] + 40 + 205, S1[1] + 150 + 50)
    tab2 = (S1[0] + 40 + 410 + 40 + 205, S1[1] + 150 + 50)
    tl.set("#cursor", 0, x=S1[0] + 900, y=S1[1] + 700, opacity=0)
    tl.to("#cursor", t_entra + 0.1, 0.25, "power1.out", opacity=1)
    a(f"click({t_entra + 0.1:.3f}, {P('videojuegos'):.3f}, {tab1[0]}, {tab1[1]});")
    tl.fromto("#s1-tab1-fill", P("videojuegos"), 0.35, {"scaleX": 0}, {"scaleX": 1}, "power3.out")
    tl.fromto("#s1-tab2-fill", 0, 0.01, {"scaleX": 0}, {"scaleX": 0}, "none")

    # «Free Fire, PUBG, Netflix, Spotify»: una tarjeta por palabra
    for cid, _, _, word in GAMES:
        tl.fromto(f"#s1-card-{cid}", P(*word), 0.45, {"scale": 0, "rotation": -8, "opacity": 0},
                  {"scale": 1, "rotation": 0, "opacity": 1}, "back.out(2)")

    # «Escribe bien tu ID de jugador»: el cursor entra al campo y se escribe letra a letra
    x1, y1, w1, h1 = S1
    t_esc = P("escribe")
    tl.to("#world", t_esc - 0.35, 0.6, "power2.inOut", **cam(540, y1 + 568, 0.95))
    a(f"click({t_esc - 0.6:.3f}, {t_esc:.3f}, {x1 + 300}, {y1 + 880});")
    tl.to("#s1-ph", t_esc, 0.12, "power1.out", opacity=0)
    tl.to("#s1-input", t_esc, 0.2, "power1.out", borderColor=BLUE_DK)
    a(f'blinkCaret("#s1-caret", {t_esc:.3f}, {P("agregalo"):.3f});')
    a(f'typeText("#s1-typed", "51284739", {t_esc + 0.08:.3f}, {P("jugador") + 0.3:.3f});')
    tl.fromto("#s1-chip", P("bien"), 0.4, {"scale": 0, "rotation": -10, "opacity": 0},
              {"scale": 1, "rotation": -3, "opacity": 1}, "back.out(2.4)")
    a(f'shake("#s1-chip", {P("id") :.3f}, 0.3, 8);')
    tl.to("#s1-chip", P("agregalo") - 0.1, 0.25, "power2.in", opacity=0, scale=0.8)
    # la mascota se coloca junto a la tienda (fuera de cuadro en el primer plano)
    tl.to("#m", t_esc, 1.0, "power2.inOut", **mpos("s1"))
    a(f'run("#m", {t_esc:.3f}, {t_esc + 1.0:.3f});')

    # «Y agrégalo al carrito»: clic, la gema vuela al carrito y el contador gira de 0 a 1
    t_agr = P("agregalo")
    tl.to("#world", t_agr - 0.15, 0.5, "power2.inOut", **cam(540, y1 + h1 / 2, 0.9))
    bx, by = x1 + 470, y1 + 1034
    cx_, cy_ = x1 + 852, y1 + 82
    a(f"click({t_agr - 0.15:.3f}, {t_agr + 0.12:.3f}, {bx - 20}, {by - 10});")
    tl.fromto("#s1-btn", t_agr + 0.12, 0.3, {"scale": 0.94}, {"scale": 1}, "back.out(3)")
    tl.fromto("#s1-fly", t_agr + 0.15, 0.08, {"x": bx - 45, "y": by - 45, "opacity": 0, "scale": 0.4},
              {"x": bx - 45, "y": by - 45, "opacity": 1, "scale": 1}, "power1.out")
    t_car = P("carrito")
    tl.to("#s1-fly", t_agr + 0.23, t_car - t_agr - 0.23, "power1.inOut", x=cx_ - 45)
    tl.to("#s1-fly", t_agr + 0.23, t_car - t_agr - 0.23, "back.in(1.4)", y=cy_ - 45)
    tl.to("#s1-fly", t_car, 0.12, "power1.in", opacity=0, scale=0.3)
    a(f'roll("#s1-bn", 56, "0", "1", {t_car:.3f}, 0.35);')
    tl.fromto("#s1-cart", t_car, 0.45, {"scale": 1.3}, {"scale": 1}, "elastic.out(1,0.4)")
    tl.to("#cursor", t_car + 0.1, 0.2, "power1.in", opacity=0)
    # se aleja para enseñar el bloque 1 entero, con la mascota celebrando
    t_pb1 = min(P("carrito") + 0.3, P("paso", 2) - 0.42)
    tl.to("#world", t_pb1, 0.4, "power2.inOut", **cam(700, 3150, 0.5))
    a(f'celebrate("#m", {P("carrito") + 0.05:.3f}, {mpos("s1")["y"]});')

    # --- PASO 2 · PAGA
    t_p2 = P("paso", 2)
    tl.to("#world", t_p2, 0.8, "power2.inOut", **cam(1860, 2330, 0.9))
    a(f'travelBlur({t_p2:.3f}, 0.8);')
    tl.fromto("#hi-n1-n2", t_p2, 0.9, {"strokeDashoffset": 1}, {"strokeDashoffset": 0}, "power2.inOut")
    tl.to("#m", t_p2, 0.9, "power2.inOut", **mpos("n2"))
    a(f'run("#m", {t_p2:.3f}, {t_p2 + 0.88:.3f});')
    a(f'brake("#m", {t_p2 + 0.9:.3f});')
    tl.fromto("#node2-fill", P("dos"), 0.4, {"scale": 0}, {"scale": 1}, "power2.out")
    tl.to("#node2", P("dos"), 0.1, "power2.out", scale=1.25)
    tl.to("#node2", P("dos") + 0.1, 0.45, "elastic.out(1,0.5)", scale=1)
    tl.fromto("#node2-label", P("paga"), 0.45, {"x": -60, "opacity": 0}, {"x": 0, "opacity": 1}, "back.out(1.8)")
    a(f'point("#m", {P("paga"):.3f}, 0.6);')

    x2, y2, w2, h2 = S2
    t_dep = P("deposita")
    tl.fromto("#hi-n2-s2", t_dep - 0.3, 0.35, {"strokeDashoffset": 1}, {"strokeDashoffset": 0}, "power1.in")
    tl.fromto("#s2-win", t_dep - 0.15, 0.55, {"scaleY": 0, "scaleX": 0.3, "opacity": 0},
              {"scaleY": 1, "scaleX": 1, "opacity": 1}, "back.out(1.2)")
    tl.to("#world", t_dep - 0.15, 0.75, "power2.inOut", **cam(1800, y2 + h2 / 2, 0.9))
    tl.fromto("#s2-amount", t_dep, 0.4, {"scale": 0.85, "opacity": 0}, {"scale": 1, "opacity": 1}, "back.out(1.8)")
    tl.fromto("#s2-dots", P("monto"), 0.5, {"scale": 1.3, "color": "#facc15"}, {"scale": 1, "color": "#ffffff"}, "elastic.out(1,0.5)")
    tl.fromto("#s2-ok", P("exacto"), 0.4, {"scale": 0, "opacity": 0}, {"scale": 1, "opacity": 1}, "back.out(2.4)")
    tl.to("#s2-drop", P("sube"), 0.3, "power1.out", borderColor=BLUE_DK)
    tl.fromto("#s2-receipt", P("foto"), 0.5, {"y": -420, "rotation": -14, "opacity": 0},
              {"y": 0, "rotation": -3, "opacity": 1}, "back.out(1.4)")
    tl.to("#s2-drop-in", P("foto"), 0.3, "power1.out", opacity=0)
    t_reg = P("registrado")
    tl.fromto("#s2-st1", P("comprobante"), 0.25, {"opacity": 0, "y": 20}, {"opacity": 1, "y": 0}, "power2.out")
    tl.fromto("#s2-bar", P("comprobante"), t_reg - P("comprobante"), {"scaleX": 0}, {"scaleX": 0.85}, "power1.inOut")
    tl.to("#s2-bar", t_reg, 0.25, "power2.out", scaleX=1, backgroundColor="#15803d")
    tl.to("#s2-st1", t_reg, 0.15, "power1.in", opacity=0)
    tl.fromto("#s2-st2", t_reg, 0.4, {"opacity": 0, "scale": 0.6}, {"opacity": 1, "scale": 1}, "back.out(2.2)")
    tl.to("#s2-drop", t_reg, 0.3, "power1.out", borderColor="#15803d")
    tl.to("#m", P("deposita"), 0.9, "power2.inOut", **mpos("s2"))
    a(f'run("#m", {P("deposita"):.3f}, {P("deposita") + 0.9:.3f});')
    t_pb2 = min(t_reg + 0.25, P("paso", 3) - 0.42)
    tl.to("#world", t_pb2, 0.4, "power2.inOut", **cam(1960, 3150, 0.5))
    a(f'thumbsUp("#m", {t_pb2 + 0.05:.3f}, 0.3);')

    # --- PASO 3 · RECIBE
    t_p3 = P("paso", 3)
    tl.to("#world", t_p3, 0.8, "power2.inOut", **cam(3170, 2330, 0.86))
    a(f'travelBlur({t_p3:.3f}, 0.8);')
    tl.fromto("#hi-n2-n3", t_p3, 0.8, {"strokeDashoffset": 1}, {"strokeDashoffset": 0}, "power2.inOut")
    tl.to("#m", t_p3, 0.8, "power2.inOut", **mpos("n3"))
    a(f'run("#m", {t_p3:.3f}, {t_p3 + 0.78:.3f});')
    a(f'brake("#m", {t_p3 + 0.8:.3f});')
    tl.fromto("#node3-fill", P("tres", 2), 0.4, {"scale": 0}, {"scale": 1}, "power2.out")
    tl.to("#node3", P("tres", 2), 0.1, "power2.out", scale=1.25)
    tl.to("#node3", P("tres", 2) + 0.1, 0.45, "elastic.out(1,0.5)", scale=1)
    tl.fromto("#node3-label", P("recibe"), 0.45, {"x": -60, "opacity": 0}, {"x": 0, "opacity": 1}, "back.out(1.8)")
    a(f'point("#m", {P("recibe"):.3f}, 0.5);')

    x3, y3, w3, h3 = S3
    t_ver = P("verificamos")
    tl.fromto("#hi-n3-s3", t_ver - 0.35, 0.35, {"strokeDashoffset": 1}, {"strokeDashoffset": 0}, "power1.in")
    tl.fromto("#s3-win", t_ver - 0.2, 0.55, {"scaleY": 0, "scaleX": 0.3, "opacity": 0},
              {"scaleY": 1, "scaleX": 1, "opacity": 1}, "back.out(1.2)")
    tl.to("#world", t_ver - 0.2, 0.7, "power2.inOut", **cam(3060, y3 + 400, 0.95))
    tl.fromto("#s3-n1", t_ver, 0.45, {"y": -140, "opacity": 0}, {"y": 0, "opacity": 1}, "back.out(1.8)")
    a(f'roll("#s3-cnt", 120, "000", "110", {P("hacemos"):.3f}, 0.7);')
    tl.fromto("#s3-counter", P("recarga"), 0.35, {"backgroundColor": "#eef2f7"}, {"backgroundColor": "#dcfce7"}, "power1.out")
    tl.fromto("#s3-cnt", P("recarga"), 0.5, {"scale": 1.25, "color": "#0b0e14"}, {"scale": 1, "color": "#15803d"}, "elastic.out(1,0.5)")
    tl.fromto("#s3-n2", P("recarga"), 0.45, {"y": -140, "opacity": 0}, {"y": 0, "opacity": 1}, "back.out(1.8)")
    # «¿También quieres streaming? Hay Spotify, Netflix, Disney+, Prime Video y Paramount+»
    xs, ys, ws, hs = SHELF
    t_tam = P("también")
    tl.fromto("#hi-s3-shelf", t_tam - 0.1, 0.4, {"strokeDashoffset": 1}, {"strokeDashoffset": 0}, "power1.in")
    tl.to("#world", t_tam, 0.7, "power2.inOut", **cam(xs + ws / 2, ys + hs / 2 + 40, 0.95))
    a(f'travelBlur({t_tam:.3f}, 0.7);')
    tl.fromto("#st-win", P("streaming", 1) - 0.1, 0.5, {"scaleY": 0, "scaleX": 0.3, "opacity": 0},
              {"scaleY": 1, "scaleX": 1, "opacity": 1}, "back.out(1.2)")
    for cid, _, _, word in STREAMS:
        tl.fromto(f"#st-{cid}", P(*word), 0.4, {"scale": 0, "rotation": -8, "opacity": 0},
                  {"scale": 1, "rotation": 0, "opacity": 1}, "back.out(2)")
    # «Si es streaming…»: la cámara vuelve al panel de Mis suscripciones
    tl.to("#world", P("si"), 0.7, "power2.inOut", **cam(3060, y3 + 1000, 0.95))
    a(f'travelBlur({P("si"):.3f}, 0.7);')
    tl.fromto("#s3-row", P("aparecen"), 0.35, {"x": -80, "opacity": 0}, {"x": 0, "opacity": 1}, "back.out(1.6)")
    tl.fromto("#s3-subs", P("mis"), 0.4, {"borderColor": "#e2e8f0"}, {"borderColor": BLUE_DK}, "power1.out")
    tl.fromto("#s3-subs-t", P("mis"), 0.4, {"scale": 1.08}, {"scale": 1}, "back.out(2)")
    for k in ("correo", "contrasena", "perfil", "pin"):
        tl.fromto(f"#s3-f-{k}", P(k), 0.35, {"scale": 0.4, "opacity": 0}, {"scale": 1, "opacity": 1}, "back.out(2.4)")
    tl.set("#cursor", P("perfil"), x=x3 + 900, y=y3 + 1200, opacity=0)
    tl.to("#cursor", P("perfil"), 0.2, "power1.out", opacity=1)
    t_cp = P("pin") + 0.2
    a(f"click({P('perfil') + 0.05:.3f}, {t_cp:.3f}, {x3 + 470}, {y3 + 1010});")
    tl.fromto("#s3-copy-fill", t_cp, 0.3, {"scaleX": 0}, {"scaleX": 1}, "power2.out")
    tl.set("#s3-copy-t1", t_cp + 0.15, textContent="Copiado")
    tl.to("#cursor", P("quieres", 2), 0.2, "power1.in", opacity=0)

    # --- CLÍMAX: la web. Primero se aleja para ver los tres pasos juntos
    t_q = P("quieres", 2)
    tl.to("#world", t_q, 0.9, "power2.inOut", **cam(2355, 3100, 0.21))
    tl.to("#m", t_q, 1.9, "power1.inOut", **mpos("web"))
    a(f'run("#m", {t_q:.3f}, {t_q + 1.9:.3f});')
    t_pr = P("precios")
    xw, yw, ww, hw = WEB
    tl.fromto("#hi-s3-web", t_q + 0.4, t_pr - t_q, {"strokeDashoffset": 1}, {"strokeDashoffset": 0}, "power1.inOut")
    tl.to("#world", t_pr, 0.75, "power2.inOut", **cam(1800, yw + hw / 2, 0.9))
    a(f'travelBlur({t_pr:.3f}, 0.75);')
    tl.fromto("#web-win", t_pr + 0.1, 0.5, {"scaleY": 0, "scaleX": 0.3, "opacity": 0},
              {"scaleY": 1, "scaleX": 1, "opacity": 1}, "back.out(1.2)")
    t_en = P("entra", 2)
    tl.set("#cursor", t_pr + 0.3, x=xw + 820, y=yw + 600, opacity=0)
    tl.to("#cursor", t_pr + 0.4, 0.2, "power1.out", opacity=1)
    a(f"click({t_pr + 0.45:.3f}, {t_en:.3f}, {xw + 300}, {yw + 160});")
    tl.to("#web-addr", t_en, 0.2, "power1.out", backgroundColor="#dbeafe")
    a(f'blinkCaret("#web-caret", {t_en:.3f}, {E("online") + 0.4:.3f});')
    a(f'typeText("#web-url", "samuelstore", {P("samuelstore"):.3f}, {P("punto") - 0.05:.3f});')
    tl.set("#web-url", P("punto"), textContent="samuelstore.")
    tl.set("#web-url", P("online"), textContent="samuelstore.on")
    tl.set("#web-url", P("online") + 0.12, textContent="samuelstore.onli")
    tl.set("#web-url", P("online") + 0.24, textContent="samuelstore.online")
    t_hit = P("online") + 0.12
    # golpe del clímax: la página carga de golpe
    tl.fromto("#web-win", t_hit, 0.5, {"scale": 1.06}, {"scale": 1}, "elastic.out(1,0.45)")
    tl.fromto("#web-ring", t_hit, 0.8, {"scale": 0.5, "opacity": 0.9}, {"scale": 1.4, "opacity": 0, "immediateRender": False}, "power2.out")
    tl.fromto("#web-hero", t_hit, 0.35, {"y": 40, "opacity": 0}, {"y": 0, "opacity": 1}, "back.out(2)")
    for i in range(4):
        tl.fromto(f"#web-t{i}", t_hit + 0.08 * (i + 1), 0.35, {"scale": 0.5, "opacity": 0}, {"scale": 1, "opacity": 1}, "back.out(2)")
    tl.fromto("#web-btn", t_hit + 0.45, 0.35, {"y": 40, "opacity": 0}, {"y": 0, "opacity": 1}, "back.out(2)")
    tl.to("#cursor", t_hit + 0.3, 0.2, "power1.in", opacity=0)
    a(f'point("#m", {t_hit:.3f}, 0.8);')

    # «¿Dudas? Escríbenos por WhatsApp»
    t_du = P("escribenos") - 0.3  # la web sigue en pantalla durante «¿Dudas?»
    xc, yc, wc, hc = CHAT
    tl.fromto("#hi-web-chat", t_du - 0.1, 0.3, {"strokeDashoffset": 1}, {"strokeDashoffset": 0}, "power1.in")
    tl.to("#world", t_du, 0.6, "power2.inOut", **cam(xc + wc / 2, yc + hc / 2, 0.9))
    tl.fromto("#ch-win", t_du + 0.05, 0.5, {"scale": 0.3, "opacity": 0, "rotation": -6},
              {"scale": 1, "opacity": 1, "rotation": 0}, "back.out(1.6)")
    tl.fromto("#ch-out", P("escribenos") + 0.05, 0.25, {"scale": 0.6, "opacity": 0}, {"scale": 1, "opacity": 1}, "back.out(2)")
    a(f'typeText("#ch-out-t", "Hola, quiero recargar", {P("escribenos") + 0.05:.3f}, {P("whatsapp") - 0.05:.3f});')
    tl.fromto("#ch-in1", P("whatsapp"), 0.4, {"y": -60, "opacity": 0}, {"y": 0, "opacity": 1}, "back.out(2)")
    tl.fromto("#ch-num", P("whatsapp") + 0.25, 0.4, {"y": -60, "opacity": 0, "scale": 0.8}, {"y": 0, "opacity": 1, "scale": 1}, "back.out(2)")

    # --- FINAL: se aleja al mundo entero y entra al escenario del logo
    t_co = P("compra")
    tl.to("#world", t_co, 0.6, "power2.inOut", **cam(2400, 3750, 0.156))
    tl.fromto("#hi-web-fin", t_co, 0.6, {"strokeDashoffset": 1}, {"strokeDashoffset": 0}, "power1.inOut")
    t_sa = P("samuel", 2)
    tl.to("#world", t_sa - 0.05, 0.7, "power3.inOut", **cam(1800, FINAL[1] + 590, 0.9))
    a(f'travelBlur({t_sa - 0.05:.3f}, 0.7);')
    tl.to("#m", t_co, t_sa + 0.4 - t_co, "power1.inOut", **mpos("fin"), scale=0.78)
    a(f'run("#m", {t_co:.3f}, {t_sa + 0.4:.3f});')
    tl.fromto("#fin-logo", t_sa, 0.55, {"scale": 1.7, "opacity": 0, "y": -200}, {"scale": 1, "opacity": 1, "y": 0}, "power4.in")
    a(f'thumbsUp("#m", {P("store", 2):.3f}, 0.9);')
    tl.fromto("#fin-web", P("store", 2) + 0.15, 0.4, {"y": 40, "opacity": 0}, {"y": 0, "opacity": 1}, "back.out(2)")
    tl.fromto("#fin-wa", P("store", 2) + 0.35, 0.4, {"y": 40, "opacity": 0}, {"y": 0, "opacity": 1}, "back.out(2)")
    # el amigo entra andando y recibe el envío
    t_env = P("envíaselo")
    tl.set("#f", 0, x=900, scale=0.78)
    tl.to("#f", t_env - 0.25, P("amigo") - t_env + 0.25, "power2.out", x=0)
    a(f'run("#f", {t_env - 0.25:.3f}, {P("amigo"):.3f});')
    mxp, myp = MPOS["fin"][0] + 74, MPOS["fin"][1] - 112
    fxp, fyp = FRIEND[0] + 72, FRIEND[1] - 116
    tl.fromto("#fin-send", t_env, 0.12, {"x": mxp - 45, "y": myp - 45, "opacity": 0, "scale": 0.4},
              {"x": mxp - 45, "y": myp - 45, "opacity": 1, "scale": 1}, "power1.out")
    tl.to("#fin-send", t_env + 0.12, P("amigo") - t_env + 0.1, "power1.inOut", x=fxp - 45)
    tl.to("#fin-send", t_env + 0.12, (P("amigo") - t_env + 0.1) / 2, "power2.out", y=myp - 260)
    tl.to("#fin-send", t_env + 0.12 + (P("amigo") - t_env + 0.1) / 2, (P("amigo") - t_env + 0.1) / 2, "power2.in", y=fyp - 45)
    tl.to("#fin-send", P("amigo") + 0.22, 0.12, "power1.in", opacity=0, scale=0.3)
    tl.to("#f-screen", P("amigo") + 0.22, 0.2, "power1.out", attr={"fill": GREEN})
    a(f'celebrate("#f", {P("recargar"):.3f}, 0);')
    a(f'celebrate("#m", {P("recargar") + 0.1:.3f}, {mpos("fin")["y"]});')
    a(f'breathe("#f", 0, {DUR});')
    a(f'blinkAll("#f", {json.dumps([1.7, 4.4, 7.2, 10.1, 13.0, 15.8, 18.7, 21.5, 24.4, 27.2, 30.1, 33.0, 35.6, 37.3])});')

    return "\n    ".join(tl.lines)


def world_html():
    hx, hy = HOOK["masc"]
    lx, ly, lw, lh = LOGO_HUB
    return f"""
<div id="grid" class="grid"></div>
<div id="world" class="world" style="width:{WORLD_W}px;height:{WORLD_H}px">
  {particles()}
  <svg class="paths" width="{WORLD_W}" height="{WORLD_H}" viewBox="0 0 {WORLD_W} {WORLD_H}">
    <path id="path-base" d="{path_d()}" pathLength="1" stroke="rgba(148,163,184,.45)" stroke-width="22" fill="none" stroke-linecap="butt" stroke-dasharray="1 1" stroke-dashoffset="1"/>
    {"".join(f'<path id="hi-{k}" d="{d}" pathLength="1" stroke="{BLUE}" stroke-width="24" fill="none" stroke-linecap="butt" stroke-dasharray="1 1" stroke-dashoffset="1"/>' for k, d in hi_segments().items())}
  </svg>
  <div id="hub" class="hub" style="left:{lx}px;top:{ly}px;width:{lw}px;height:{lh}px">
    <div id="hub-ring" class="hub-ring"></div>
    <img id="hub-logo" src="assets/logo-transparente.png" alt="Samuel Store" style="width:{lw}px;height:{lh}px"/>
  </div>
  {nodes_html()}
  {phone_hook()}
  {store_window()}
  {s1_extras()}
  {s2_window()}
  {s3_window()}
  {shelf_window()}
  {web_window()}
  {chat_window()}
  {final_stage()}
  <div id="f" class="actor" style="left:{FRIEND[0] - 150}px;top:{FRIEND[1] - 500}px">{amigo('f')}</div>
  <div id="m" class="actor" style="left:{hx}px;top:{hy}px">{mascota('m')}</div>
  {cursor_html()}
</div>
<div class="glow"></div>
<div class="topfade" data-layout-ignore></div>
"""


WORLD_CSS = f"""
#mundo {{ position:absolute; inset:0; overflow:hidden; background:#05070c; font-family:Inter, sans-serif; }}
#mundo * {{ box-sizing:border-box; }}
.grid {{ position:absolute; left:-1600px; top:-1600px; width:5000px; height:6000px;
  background-image:linear-gradient(rgba(255,255,255,.045) 2px, transparent 2px),
                   linear-gradient(90deg, rgba(255,255,255,.045) 2px, transparent 2px);
  background-size:90px 90px; }}
.glow {{ position:absolute; left:-200px; right:-200px; bottom:-520px; height:1100px; pointer-events:none;
  background:radial-gradient(ellipse at 50% 50%, rgba(0,163,255,.42), rgba(0,163,255,.10) 45%, transparent 70%); }}
.topfade {{ position:absolute; left:0; right:0; top:0; height:470px; pointer-events:none;
  background:linear-gradient(180deg, #05070c 0%, rgba(5,7,12,.92) 62%, rgba(5,7,12,0) 100%); }}
.world {{ position:absolute; left:0; top:0; transform-origin:0 0; }}
.paths {{ position:absolute; left:0; top:0; overflow:visible; }}
.float-gem {{ position:absolute; opacity:.16; }}
.actor {{ position:absolute; width:300px; height:500px; transform-origin:150px 500px; }}
.rig {{ overflow:visible; filter:drop-shadow(0 0 22px rgba(0,163,255,.55)); }}
.hub {{ position:absolute; }}
.hub img {{ position:absolute; left:0; top:0; }}
.hub-ring {{ position:absolute; left:50%; top:50%; width:1200px; height:1200px; margin:-600px 0 0 -600px;
  border-radius:50%; border:40px solid {BLUE}; opacity:0; }}
.node {{ position:absolute; border-radius:50%; background:#0f1624; border:18px solid #2a3a55;
  display:flex; align-items:center; justify-content:center; overflow:hidden; }}
.node-fill {{ position:absolute; inset:0; border-radius:50%; background:{BLUE_DK}; }}
.node-num {{ position:relative; font-weight:900; font-size:210px; color:#fff; line-height:1; }}
.node-label {{ position:absolute; font-weight:900; font-size:100px; color:#fff; letter-spacing:.02em; opacity:0;
  text-shadow:0 0 30px rgba(0,163,255,.6); }}
.device {{ position:absolute; border-radius:64px; background:#0b0e14; border:16px solid #1e293b;
  box-shadow:0 0 0 4px #334155, 0 30px 80px rgba(0,0,0,.6), 0 0 60px rgba(0,163,255,.25); overflow:hidden; }}
.screen {{ position:absolute; inset:0; display:flex; flex-direction:column; }}
.game {{ background:linear-gradient(180deg,#14223a,#0a1220 60%,#0b1a12); }}
.hud {{ display:flex; align-items:center; justify-content:space-between; padding:34px 30px 10px; }}
.hud-gems {{ display:flex; align-items:center; gap:12px; background:rgba(0,0,0,.45); padding:10px 22px; border-radius:999px; }}
.count {{ font-weight:900; font-size:96px; line-height:1; display:inline-block; }}
.red {{ color:{RED}; }}
.hud-hp {{ width:120px; height:26px; border-radius:13px; background:#1f2937; overflow:hidden; }}
.hp-fill {{ width:100%; height:100%; background:{GREEN}; transform-origin:0 50%; }}
.arena {{ flex:1; display:flex; flex-direction:column; align-items:center; justify-content:center; gap:26px; }}
.radar {{ position:relative; width:280px; height:280px; border-radius:50%; background:rgba(34,197,94,.08); border:4px solid rgba(34,197,94,.5); }}
.ring {{ position:absolute; border-radius:50%; border:3px solid rgba(34,197,94,.35); }}
.r1 {{ inset:46px; }} .r2 {{ inset:96px; }}
.sweep {{ position:absolute; left:140px; top:140px; width:140px; height:4px; margin-top:-2px; background:linear-gradient(90deg,rgba(34,197,94,.9),transparent);
  transform-origin:0 50%; }}
.enemy {{ position:absolute; left:180px; top:70px; width:30px; height:30px; border-radius:50%; background:{RED}; box-shadow:0 0 20px {RED}; }}
.timer {{ font-weight:900; font-size:64px; color:#fff; font-variant-numeric:tabular-nums; }}
.toast {{ margin:0 22px 34px; padding:18px 20px; border-radius:26px; display:flex; align-items:center; gap:14px;
  font-weight:900; font-size:48px; color:#fff; opacity:0; }}
.red-bg {{ background:{RED}; }}
.window {{ position:absolute; border-radius:44px; background:#ffffff; padding:34px 40px; transform-origin:50% 0;
  box-shadow:0 40px 120px rgba(0,0,0,.55), 0 0 0 6px rgba(0,163,255,.25); opacity:0; }}
.win-head {{ display:flex; align-items:center; gap:18px; height:96px; }}
.win-logo {{ height:70px; width:auto; filter:drop-shadow(0 0 1px #000) brightness(.9); }}
.win-title {{ font-weight:900; font-size:52px; color:#0b0e14; flex:1; }}
.cart {{ position:relative; width:96px; height:96px; border-radius:28px; background:#0b0e14; display:flex; align-items:center; justify-content:center; }}
.badge {{ position:absolute; right:-14px; top:-14px; min-width:56px; height:56px; border-radius:28px; background:{RED};
  color:#fff; font-weight:900; font-size:46px; display:flex; align-items:center; justify-content:center; overflow:hidden; }}
.tabs {{ display:flex; gap:40px; margin-top:22px; }}
.tab {{ position:relative; width:410px; height:100px; border-radius:50px; background:#eef2f7; overflow:hidden;
  display:flex; align-items:center; justify-content:center; font-weight:900; font-size:48px; color:#0b0e14; }}
.tab span {{ position:relative; }}
.tab-fill {{ position:absolute; inset:0; background:{BLUE_DK}; transform-origin:0 50%; }}
.grid4 {{ display:grid; grid-template-columns:1fr 1fr; gap:14px 16px; margin-top:38px; }}
.st-grid {{ margin-top:30px; gap:16px; }}
.st-grid .pcard {{ height:118px; border-radius:26px; display:flex; align-items:center; padding:0 22px; color:#fff; font-weight:900;
  font-size:46px; letter-spacing:-.01em; white-space:nowrap; opacity:0; box-shadow:0 10px 24px rgba(0,0,0,.18); }}
.pcard {{ height:236px; border-radius:34px; display:flex; flex-direction:column; align-items:flex-start; justify-content:space-between;
  padding:28px 30px; color:#fff; font-weight:900; font-size:56px; opacity:0; box-shadow:0 14px 30px rgba(0,0,0,.18); }}
.input {{ position:relative; margin-top:34px; height:110px; border-radius:28px; border:5px solid #cbd5e1; display:flex; align-items:center; padding:0 32px; }}
.ph {{ position:absolute; left:32px; font-weight:700; font-size:48px; color:#64748b; }}
.typed {{ font-weight:900; font-size:56px; color:#0b0e14; letter-spacing:.04em; }}
.caret {{ width:6px; height:62px; background:{BLUE}; margin-left:6px; opacity:0; }}
.btn {{ margin-top:30px; height:112px; border-radius:30px; background:{BLUE_DK}; display:flex; align-items:center; justify-content:center; gap:20px;
  font-weight:900; font-size:52px; color:#fff; }}
.roller {{ display:inline-flex; overflow:hidden; font-weight:900; font-variant-numeric:tabular-nums; line-height:1; }}
.rcol {{ display:flex; flex-direction:column; text-align:center; }}
.chip {{ position:absolute; display:flex; align-items:center; gap:14px; padding:18px 30px; border-radius:999px; font-weight:900;
  font-size:50px; opacity:0; z-index:5; box-shadow:0 18px 40px rgba(0,0,0,.35); white-space:nowrap; }}
.warn {{ background:#facc15; color:#1f1300; }}
.fly {{ position:absolute; width:90px; height:90px; display:flex; align-items:center; justify-content:center; opacity:0; z-index:40;
  filter:drop-shadow(0 0 18px rgba(0,163,255,.9)); }}
#s1-fly {{ background:{BLUE_DK}; border-radius:50%; }}
.tile {{ width:96px; height:96px; border-radius:28px; background:{BLUE_DK}; display:flex; align-items:center; justify-content:center; }}
.amount {{ margin-top:30px; height:300px; border-radius:32px; background:#0b0e14; padding:30px 36px; display:flex; flex-direction:column; justify-content:space-between; }}
.amt-label {{ font-weight:700; font-size:46px; color:#cbd5e1; }}
.amt-row {{ display:flex; align-items:center; gap:20px; }}
.amt-q {{ font-weight:900; font-size:120px; color:#fff; line-height:1; }}
.amt-dots {{ font-weight:900; font-size:120px; color:#fff; line-height:1; letter-spacing:.06em; display:inline-block; }}
.okchip {{ margin-left:auto; display:flex; align-items:center; gap:10px; background:#15803d; color:#fff; font-weight:900; font-size:48px;
  padding:14px 26px; border-radius:999px; opacity:0; }}
.drop {{ position:relative; margin-top:30px; height:360px; border-radius:32px; border:7px dashed #94a3b8; }}
.drop-in {{ position:absolute; inset:0; display:flex; flex-direction:column; align-items:center; justify-content:center; gap:16px;
  font-weight:900; font-size:50px; color:#334155; }}
.receipt {{ position:absolute; left:220px; top:30px; width:400px; height:286px; border-radius:26px; background:#fff; opacity:0;
  box-shadow:0 20px 50px rgba(15,23,42,.28); padding:26px 30px; display:flex; gap:22px; }}
.rlines {{ flex:1; display:flex; flex-direction:column; gap:22px; padding-top:10px; }}
.rlines i {{ display:block; height:24px; border-radius:12px; background:#cbd5e1; }}
.rlines i.short {{ width:60%; }}
.rstamp {{ position:absolute; right:-22px; bottom:-22px; width:84px; height:84px; border-radius:50%; background:{BLUE_DK};
  display:flex; align-items:center; justify-content:center; }}
.prog {{ margin-top:34px; height:40px; border-radius:20px; background:#e2e8f0; overflow:hidden; }}
.bar {{ width:100%; height:100%; background:{BLUE_DK}; transform-origin:0 50%; }}
.status {{ position:relative; margin-top:22px; height:72px; }}
.st1, .st2 {{ position:absolute; left:0; top:0; display:flex; align-items:center; gap:14px; font-weight:900; font-size:52px; opacity:0; }}
.st1 {{ color:#475569; }} .st2 {{ color:#15803d; }}
.notifs {{ margin-top:20px; display:flex; flex-direction:column; gap:14px; }}
.notif {{ height:100px; border-radius:26px; background:#0b0e14; display:flex; align-items:center; gap:20px; padding:0 28px;
  font-weight:900; font-size:50px; color:#fff; opacity:0; }}
.counter {{ margin-top:20px; height:150px; border-radius:30px; background:#eef2f7; display:flex; align-items:center; gap:22px; padding:0 32px;
  color:#0b0e14; }}
.cnt-lab {{ font-weight:900; font-size:52px; color:#334155; }}
.subs {{ margin-top:20px; border-radius:30px; border:5px solid #e2e8f0; padding:20px 24px; }}
.subs-t {{ display:flex; align-items:center; gap:16px; font-weight:900; font-size:52px; color:#0b0e14; }}
.subrow {{ margin-top:10px; height:70px; display:flex; align-items:center; gap:16px; font-weight:700; font-size:48px; color:#0b0e14; opacity:0; }}
.dot {{ width:22px; height:22px; border-radius:50%; background:#e50914; }}
.fields {{ margin-top:12px; display:grid; grid-template-columns:1fr 1fr; gap:12px; }}
.field {{ height:84px; border-radius:22px; background:#eef6ff; border:4px solid #bfdbfe; display:flex; align-items:center; gap:12px; padding:0 18px;
  font-weight:900; font-size:46px; color:#0b0e14; opacity:0; }}
.copybtn {{ position:relative; margin-top:14px; height:92px; border-radius:24px; background:{BLUE_DK}; overflow:hidden; }}
.copy-fill {{ position:absolute; inset:0; background:#15803d; transform-origin:0 50%; }}
.copy-in {{ position:absolute; inset:0; display:flex; align-items:center; justify-content:center; gap:16px; font-weight:900; font-size:50px; color:#fff; }}
.browser {{ padding:22px 34px; }}
.bchrome {{ display:flex; gap:16px; height:40px; align-items:center; }}
.bchrome i {{ width:26px; height:26px; border-radius:50%; display:block; }}
.addr {{ margin-top:16px; height:110px; border-radius:55px; background:#eef2f7; display:flex; align-items:center; gap:16px; padding:0 30px; }}
.url {{ font-weight:900; font-size:56px; color:#0b0e14; white-space:nowrap; }}
.page {{ margin-top:28px; }}
.hero {{ display:flex; align-items:center; gap:20px; height:110px; font-weight:900; font-size:58px; color:#0b0e14; opacity:0; }}
.hero-logo {{ height:90px; width:auto; filter:brightness(.9); }}
.wtiles {{ margin-top:22px; display:grid; grid-template-columns:1fr 1fr; gap:20px; }}
.wtile {{ height:160px; border-radius:28px; color:#fff; font-weight:900; font-size:54px; display:flex; align-items:flex-end; padding:22px 26px; opacity:0; }}
.wbtn {{ margin-top:24px; height:110px; border-radius:30px; background:#15803d; display:flex; align-items:center; justify-content:center; gap:18px;
  font-weight:900; font-size:52px; color:#fff; opacity:0; }}
.web-ring {{ position:absolute; width:1400px; height:1400px; border-radius:50%; border:46px solid {BLUE}; opacity:0; }}
.chat {{ padding:0; overflow:hidden; background:#e9efe9; }}
.ch-head {{ height:140px; background:#0e7a43; display:flex; align-items:center; gap:22px; padding:0 34px; }}
.ch-ht {{ display:flex; flex-direction:column; color:#fff; }}
.ch-name {{ font-weight:900; font-size:56px; line-height:1.05; }}
.ch-sub {{ font-weight:700; font-size:46px; opacity:.92; }}
.ch-body {{ position:relative; padding:36px 34px; display:flex; flex-direction:column; gap:28px; }}
.bub {{ max-width:760px; padding:24px 30px; border-radius:30px; font-weight:800; font-size:52px; color:#0b0e14; opacity:0;
  box-shadow:0 6px 14px rgba(0,0,0,.08); min-height:110px; }}
.out {{ align-self:flex-end; background:#d4f8c8; border-bottom-right-radius:8px; }}
.in {{ align-self:flex-start; background:#fff; border-bottom-left-radius:8px; }}
.ch-num {{ align-self:center; margin-top:20px; display:flex; align-items:center; gap:16px; background:#0e7a43; color:#fff; font-weight:900;
  font-size:56px; padding:22px 36px; border-radius:999px; opacity:0; }}
.fin-logo {{ position:absolute; opacity:0; }}
.fchip {{ position:absolute; height:86px; display:flex; align-items:center; justify-content:center; gap:16px; font-weight:900; font-size:56px;
  color:#fff; opacity:0; }}
.fchip.wa span {{ background:#0e7a43; padding:4px 22px; border-radius:18px; }}
.fchip:not(.wa) span {{ background:{BLUE_DK}; padding:4px 22px; border-radius:18px; }}
.cursor {{ position:absolute; width:96px; height:96px; z-index:50; }}
.cursor-svg {{ position:absolute; left:0; top:0; fill:#fff; filter:drop-shadow(0 6px 10px rgba(0,0,0,.45)); }}
.cursor-ring {{ position:absolute; left:-40px; top:-40px; width:100px; height:100px; border-radius:50%; border:8px solid {BLUE}; opacity:0; }}
"""

WORLD_JS_HELPERS = r"""
    const D = (s) => document.querySelector(s);
    // Articulaciones: cada pieza gira sobre su punto (coordenadas del SVG)
    document.querySelectorAll("#mundo [data-o]").forEach((el) => gsap.set(el, { svgOrigin: el.getAttribute("data-o") }));
    function breathe(p, t0, t1) {
      const n = Math.max(1, Math.floor((t1 - t0) / 1.6));
      tl.fromTo(p + "-body", {scaleY: 1}, {scaleY: 1.035, duration: 0.8, ease: "sine.inOut", yoyo: true, repeat: n * 2 - 1}, t0);
      tl.fromTo(p + "-head", {y: 0}, {y: 5, duration: 0.8, ease: "sine.inOut", yoyo: true, repeat: n * 2 - 1}, t0 + 0.1);
    }
    function blinkAll(p, times) {
      for (const t of times) {
        tl.to([p + "-eyesH", p + "-eyesS"], {scaleY: 0.1, duration: 0.07, ease: "power1.in"}, t);
        tl.to([p + "-eyesH", p + "-eyesS"], {scaleY: 1, duration: 0.09, ease: "power1.out"}, t + 0.08);
      }
    }
    function run(p, t0, t1) {
      const step = 0.16, n = Math.max(1, Math.round((t1 - t0) / step)), ir = t0 < 0.01;
      tl.fromTo(p + "-legL", {rotation: -32}, {rotation: 32, duration: step, ease: "sine.inOut", yoyo: true, repeat: n - 1, immediateRender: ir}, t0);
      tl.fromTo(p + "-legR", {rotation: 32}, {rotation: -32, duration: step, ease: "sine.inOut", yoyo: true, repeat: n - 1, immediateRender: ir}, t0);
      tl.fromTo(p + "-armL", {rotation: 38}, {rotation: -38, duration: step, ease: "sine.inOut", yoyo: true, repeat: n - 1, immediateRender: ir}, t0);
      tl.fromTo(p + "-armR", {rotation: -38}, {rotation: 30, duration: step, ease: "sine.inOut", yoyo: true, repeat: n - 1, immediateRender: ir}, t0);
      tl.fromTo(p + "-body", {rotation: 0}, {rotation: 6, duration: step * 2, ease: "sine.inOut", yoyo: true, repeat: Math.max(0, Math.floor(n / 2) - 1), immediateRender: ir}, t0);
      tl.to([p + "-legL", p + "-legR", p + "-armL", p + "-armR", p + "-body"], {rotation: 0, duration: 0.18, ease: "power2.out"}, t1);
    }
    function brake(p, t) {
      tl.fromTo(p + "-rig", {scaleY: 0.86, scaleX: 1.1}, {scaleY: 1, scaleX: 1, duration: 0.45, ease: "elastic.out(1,0.45)", immediateRender: false}, t);
      tl.fromTo(p, {rotation: -8}, {rotation: 0, duration: 0.4, ease: "back.out(3)", immediateRender: false}, t);
    }
    function scared(p, t) {
      tl.to(p + "-eyesH", {opacity: 0, duration: 0.08}, t);
      tl.to(p + "-eyesS", {opacity: 1, duration: 0.08}, t);
      tl.to(p + "-smile", {opacity: 0, duration: 0.08}, t);
      tl.to(p + "-oh", {opacity: 1, duration: 0.08}, t);
      tl.to(p + "-armL", {rotation: 150, duration: 0.25, ease: "back.out(2)"}, t);
      tl.to(p + "-foreL", {rotation: 30, duration: 0.25, ease: "back.out(2)"}, t + 0.04);
      tl.to(p + "-armR", {rotation: -140, duration: 0.25, ease: "back.out(2)"}, t + 0.06);
      tl.to(p + "-head", {rotation: -6, duration: 0.2}, t);
    }
    function happy(p, t) {
      tl.to(p + "-eyesS", {opacity: 0, duration: 0.1}, t);
      tl.to(p + "-eyesH", {opacity: 1, duration: 0.1}, t);
      tl.to(p + "-oh", {opacity: 0, duration: 0.1}, t);
      tl.to(p + "-smile", {opacity: 1, duration: 0.1}, t);
      tl.to([p + "-armL", p + "-foreL", p + "-armR", p + "-foreR", p + "-head"], {rotation: 0, duration: 0.35, ease: "power2.out"}, t);
    }
    function thumbsUp(p, t, hold) {
      tl.to(p + "-armL", {rotation: 25, duration: 0.18, ease: "power2.in"}, t - 0.18);
      tl.to(p + "-armL", {rotation: -20, duration: 0.3, ease: "back.out(2.5)"}, t);
      tl.to(p + "-foreL", {rotation: 150, duration: 0.3, ease: "back.out(2.5)"}, t + 0.03);
      tl.fromTo(p + "-thumb", {opacity: 0, scale: 0.4}, {opacity: 1, scale: 1, duration: 0.2, ease: "back.out(3)", immediateRender: false}, t + 0.1);
      tl.to([p + "-armL", p + "-foreL"], {rotation: 0, duration: 0.35, ease: "power2.inOut"}, t + hold);
      tl.to(p + "-thumb", {opacity: 0, duration: 0.15}, t + hold);
    }
    function point(p, t, hold) {
      tl.to(p + "-armL", {rotation: 95, duration: 0.28, ease: "back.out(2)"}, t);
      tl.to(p + "-foreL", {rotation: -10, duration: 0.28, ease: "back.out(2)"}, t + 0.04);
      tl.to(p + "-head", {rotation: -8, duration: 0.3}, t);
      tl.to([p + "-armL", p + "-foreL", p + "-head"], {rotation: 0, duration: 0.35, ease: "power2.inOut"}, t + hold);
    }
    function shake(sel, t, dur, amp) {
      const n = 6;
      for (let i = 0; i < n; i++) {
        const k = 1 - i / n;
        tl.to(sel, {x: (i % 2 ? -1 : 1) * amp * k, duration: dur / n, ease: "sine.inOut"}, t + (dur / n) * i);
      }
      tl.to(sel, {x: 0, duration: 0.06}, t + dur);
    }
    function travelBlur(t, dur) {
      tl.fromTo("#world", {filter: "blur(0px)"}, {filter: "blur(5px)", duration: dur * 0.45, ease: "power1.in"}, t);
      tl.to("#world", {filter: "blur(0px)", duration: dur * 0.5, ease: "power1.out"}, t + dur * 0.5);
    }
    function floatGems(total) {
      document.querySelectorAll(".float-gem").forEach((g, i) => {
        const per = 2.6 + (i % 4) * 0.5, n = Math.max(1, Math.floor(total / per));
        tl.fromTo(g, {y: 0, rotation: -8}, {y: -40 - (i % 3) * 14, rotation: 8, duration: per, ease: "sine.inOut", yoyo: true, repeat: n - 1}, (i % 5) * 0.2);
      });
    }
    function timer(t0) {
      // 02:14 -> 02:11 mientras pasa el tiempo
      const el = D("#hk-timer"), vals = ["02:13", "02:12", "02:11", "02:10"];
      tl.set(el, {textContent: "02:14"}, 0);
      vals.forEach((v, i) => tl.set(el, {textContent: v}, t0 + 0.5 * (i + 1)));
      tl.fromTo(el, {color: "#ffffff"}, {color: "#EF4444", duration: 0.3}, t0);
    }
    function typeText(sel, text, t0, t1) {
      tl.set(sel, {textContent: ""}, 0);
      const n = text.length;
      for (let i = 1; i <= n; i++) tl.set(sel, {textContent: text.slice(0, i)}, t0 + ((t1 - t0) * (i - 1)) / n);
    }
    function roll(id, size, from, to, t, dur) {
      for (let i = 0; i < to.length; i++) {
        tl.fromTo(id + "-" + i, {y: -size * +from[i]}, {y: -size * (+to[i] + (i < to.length - 1 ? 10 * 0 : 0)), duration: dur + i * 0.12, ease: "power3.out", immediateRender: t < 0.01}, t);
      }
    }
    function celebrate(p, t, baseY) {
      tl.to(p, {y: baseY - 90, duration: 0.22, ease: "power2.out"}, t);
      tl.to(p, {y: baseY, duration: 0.35, ease: "bounce.out"}, t + 0.22);
      tl.to(p + "-armL", {rotation: 160, duration: 0.2, ease: "back.out(2)"}, t);
      tl.to(p + "-armR", {rotation: -160, duration: 0.2, ease: "back.out(2)"}, t + 0.05);
      tl.to([p + "-armL", p + "-armR"], {rotation: 0, duration: 0.35, ease: "power2.inOut"}, t + 0.85);
    }
    function blinkCaret(sel, t0, t1) {
      const n = Math.max(1, Math.floor((t1 - t0) / 0.5));
      tl.fromTo(sel, {opacity: 1}, {opacity: 0, duration: 0.25, ease: "steps(1)", yoyo: true, repeat: n * 2 - 1, immediateRender: false}, t0);
      tl.set(sel, {opacity: 0}, t1);
    }
    function click(tMove, tClick, x, y) {
      tl.to("#cursor", {x: x, y: y, duration: Math.max(0.2, tClick - tMove - 0.05), ease: "power2.inOut"}, tMove);
      tl.to("#cursor", {scale: 0.82, duration: 0.07, ease: "power2.in"}, tClick - 0.05);
      tl.to("#cursor", {scale: 1, duration: 0.15, ease: "back.out(3)"}, tClick + 0.03);
      tl.fromTo("#cursor-ring", {scale: 0.3, opacity: 1}, {scale: 1.6, opacity: 0, duration: 0.4, ease: "power2.out", immediateRender: false}, tClick);
    }
"""


def mundo_composition():
    return f"""<template>
  <style>
{WORLD_CSS}
  </style>
  <div id="mundo" data-composition-id="mundo" data-width="{W}" data-height="{H}" data-layout-allow-overflow data-layout-allow-overlap>
{world_html()}
  </div>
  <script>
    const tl = gsap.timeline({{ paused: true }});
{WORLD_JS_HELPERS}
    {build_world_timeline()}
    window.__timelines["mundo"] = tl;
  </script>
</template>
"""


# ---------------------------------------------------------------- subtítulos

KEYWORDS = {
    "diamantes", "tres", "samuel", "uno", "elige", "videojuegos", "streaming", "roblox", "clashroyale",
    "clashofclans", "brawlstars", "freefire", "bloodstrike", "fcmobile", "netflix", "disney", "primevideo", "paramount",
    "spotify", "id", "carrito", "dos", "paga", "monto", "comprobante", "registrado", "recibe", "recarga",
    "suscripciones", "pin", "precios", "samuelstoreonline", "whatsapp", "compra", "amigo", "pago",
}
# Varias palabras habladas -> un solo bloque de subtítulo, con su nombre comercial
DISPLAY_MERGE = [
    (["samuelstore", "punto", "online"], "samuelstore.online"),
    (["clash", "royale"], "Clash Royale"), (["clash", "of", "clans"], "Clash of Clans"),
    (["brawl", "stars"], "Brawl Stars"), (["free", "fire"], "Free Fire"), (["blood", "strike"], "Blood Strike"),
    (["fc", "mobile"], "FC Mobile"), (["disney"], "Disney+"), (["prime"], "Prime Video"), (["paramount"], "Paramount+"),
]


def caption_words():
    ws = [dict(w) for w in WORDS]
    out, i = [], 0
    while i < len(ws):
        merged = False
        for seq, text in DISPLAY_MERGE:
            if [w["norm"] for w in ws[i:i + len(seq)]] == seq:
                last = ws[i + len(seq) - 1]
                punct = re.search(r"[.,:;?!]*$", last["text"]).group(0)
                out.append({"text": text + punct, "norm": norm(text), "start": ws[i]["start"], "end": last["end"],
                            "brk": last["text"].endswith((".", "?", "!", ","))})
                i += len(seq)
                merged = True
                break
        if merged:
            continue
        w = ws[i]
        out.append({"text": w["text"], "norm": w["norm"], "start": w["start"], "end": w["end"],
                    "brk": w["text"].endswith((".", "?", "!", ",", ":"))})
        i += 1
    return out


def caption_groups():
    ws = caption_words()
    groups, cur = [], []
    for k, w in enumerate(ws):
        cur.append(w)
        chars = sum(len(x["text"]) + 1 for x in cur)
        nxt = ws[k + 1] if k + 1 < len(ws) else None
        strong = w["text"].endswith((".", "?", "!"))
        pause = nxt and nxt["start"] - w["end"] >= 0.15 and len(cur) >= 2
        too_long = nxt and chars + len(nxt["text"]) > 26
        if strong or (w["brk"] and len(cur) >= 2) or len(cur) >= 4 or pause or too_long or nxt is None:
            groups.append(cur)
            cur = []
    # fusiona grupos de 1 palabra con el siguiente si caben
    merged = []
    for g in groups:
        if merged and len(merged[-1]) == 1 and len(merged[-1]) + len(g) <= 4 and \
                not merged[-1][-1]["text"].endswith((".", "?", "!")) and \
                sum(len(x["text"]) + 1 for x in merged[-1] + g) <= 26:
            merged[-1] = merged[-1] + g
        else:
            merged.append(g)
    return merged


def strip_punct(t):
    return t.strip(".,:;").replace("¿", "¿")


def subtitulos_composition():
    groups = caption_groups()
    html, js = [], []
    for gi, g in enumerate(groups):
        g_start = max(0.12, g[0]["start"] - 0.04)
        g_end = groups[gi + 1][0]["start"] - 0.04 if gi + 1 < len(groups) else DUR - 0.05
        key_done = False
        spans = []
        for wi, w in enumerate(g):
            is_key = (not key_done) and w["norm"] in KEYWORDS
            key_done = key_done or is_key
            cls = "cw key" if is_key else "cw"
            spans.append(f'<span id="c{gi}-{wi}" class="{cls}">{strip_punct(w["text"])}</span>')
            js.append(f'tl.fromTo("#c{gi}-{wi}", {{opacity: 0, y: 26, scale: 0.86}}, '
                      f'{{opacity: 1, y: 0, scale: 1, duration: 0.16, ease: "back.out(2)"}}, {max(g_start, w["start"] - 0.03):.3f});')
        html.append(
            f'<div id="cg{gi}" class="cg clip" data-start="{g_start:.3f}" data-duration="{g_end - g_start:.3f}" '
            f'data-track-index="0">{" ".join(spans)}</div>'
        )
        js.append(f'tl.set("#cg{gi}", {{opacity: 1}}, {g_start:.3f});')
        js.append(f'tl.to("#cg{gi}", {{opacity: 0, duration: 0.1, ease: "power2.in"}}, {g_end - 0.1:.3f});')
    css = f"""
#subtitulos {{ position:absolute; inset:0; pointer-events:none; }}
.cg {{ position:absolute; left:60px; right:60px; top:236px; height:170px; display:flex; flex-wrap:wrap; align-items:center;
  justify-content:center; gap:0 18px; font-family:Inter, sans-serif; font-weight:900; font-size:66px; line-height:1.15; color:#fff;
  text-align:center; overflow:visible; text-shadow:0 4px 0 rgba(0,0,0,.65), 0 0 24px rgba(0,0,0,.8); }}
.cw {{ display:inline-block; }}
.key {{ background:{BLUE_DK}; color:#fff; padding:2px 18px 6px; border-radius:16px; text-shadow:none;
  box-shadow:0 8px 24px rgba(0,163,255,.45); }}
"""
    return f"""<template>
  <style>{css}</style>
  <div id="subtitulos" data-composition-id="subtitulos" data-width="{W}" data-height="{H}">
    {chr(10).join('    ' + h for h in html)}
  </div>
  <script>
    const tl = gsap.timeline({{ paused: true }});
    {chr(10).join('    ' + j for j in js)}
    window.__timelines["subtitulos"] = tl;
  </script>
</template>
""", groups


# ---------------------------------------------------------------- index.html


def index_html():
    captions_host = "" if SIN_SUBS else f"""
      <div id="subtitulos" data-composition-id="subtitulos" data-composition-src="compositions/subtitulos.html"
        data-start="0" data-duration="{DUR}" data-track-index="2" data-track-kind="captions"
        data-width="{W}" data-height="{H}" style="z-index:3"></div>"""
    return f"""<!doctype html>
<html lang="es" data-resolution="portrait">
  <head>
    <meta charset="UTF-8" />
    <meta name="viewport" content="width={W}, height={H}" />
    <script src="https://cdn.jsdelivr.net/npm/gsap@3.15.0/dist/gsap.min.js"></script>
    <style>
      * {{ margin:0; padding:0; box-sizing:border-box; }}
      html, body {{ width:{W}px; height:{H}px; overflow:hidden; background:#05070c; }}
      #root {{ position:relative; width:100%; height:100%; background:#05070c; }}
    </style>
  </head>
  <body>
    <div id="root" data-composition-id="main" data-start="0" data-duration="{DUR}" data-width="{W}" data-height="{H}">
      <div id="mundo" data-composition-id="mundo" data-composition-src="compositions/mundo.html"
        data-start="0" data-duration="{DUR}" data-track-index="1" data-track-kind="graphics"
        data-width="{W}" data-height="{H}" style="z-index:1"></div>{captions_host}
      <audio id="voz" class="clip" src="voz.wav" data-start="0" data-duration="{DUR}" data-track-index="3" data-volume="1"></audio>
    </div>
    <script>
      window.__timelines["main"] = gsap.timeline({{ paused: true }});
    </script>
  </body>
</html>
"""


def sfx_cues():
    """Efectos sutiles en los momentos clave, en los mismos tiempos que la animación."""
    c = []

    def add(name, t, vol, dur=None):
        c.append({"sfx": name, "t": round(max(0.0, t), 3), "vol": vol, **({"dur": round(dur, 3)} if dur else {})})

    add("impact-bass-1", 0.0, 0.45)
    add("whoosh-short", 0.05, 0.3)
    add("error", P("diamantes") + 0.1, 0.22)
    add("whoosh", P("esto"), 0.35)
    for t in (P("tres") - 0.05, P("pasos"), P("pasos") + 0.22):
        add("pop", t, 0.3)
    add("impact-bass-2", P("samuel"), 0.45)
    add("sparkle", P("store"), 0.22)
    add("whoosh", P("paso", 1), 0.35)
    add("pop", P("uno"), 0.28)
    add("pop", P("elige"), 0.22)
    add("whoosh-short", P("entra", 1) - 0.15, 0.25)
    add("click", P("videojuegos"), 0.45)
    for _, _, _, word in GAMES:
        add("pop", P(*word), 0.24)
    add("click", P("escribe"), 0.45)
    add("typing", P("escribe") + 0.08, 0.3, P("jugador") + 0.3 - P("escribe"))
    add("ping", P("bien"), 0.22)
    add("click", P("agregalo") + 0.12, 0.45)
    add("chime", P("carrito"), 0.28)
    add("whoosh-short", min(P("carrito") + 0.3, P("paso", 2) - 0.42), 0.2)
    add("whoosh", P("paso", 2), 0.35)
    add("pop", P("dos"), 0.28)
    add("pop", P("paga"), 0.22)
    add("whoosh-short", P("deposita") - 0.15, 0.25)
    add("ping", P("monto"), 0.22)
    add("pop", P("exacto"), 0.3)
    add("whoosh-short", P("foto"), 0.22)
    add("click-soft", P("comprobante"), 0.35)
    add("chime", P("registrado"), 0.32)
    add("whoosh-short", min(P("registrado") + 0.25, P("paso", 3) - 0.42), 0.2)
    add("whoosh", P("paso", 3), 0.35)
    add("pop", P("tres", 2), 0.28)
    add("pop", P("recibe"), 0.22)
    add("notification", P("verificamos"), 0.28)
    add("sparkle", P("hacemos"), 0.22)
    add("notification", P("recarga"), 0.28)
    add("whoosh", P("también"), 0.3)
    add("whoosh-short", P("streaming", 1) - 0.1, 0.22)
    for _, _, _, word in STREAMS:
        add("pop", P(*word), 0.24)
    add("whoosh", P("si"), 0.3)
    add("pop", P("aparecen"), 0.22)
    for w in ("correo", "contrasena", "perfil", "pin"):
        add("pop", P(w), 0.2)
    add("click", P("pin") + 0.2, 0.45)
    add("whoosh-cinematic", P("quieres", 2), 0.3)
    add("whoosh", P("precios"), 0.35)
    add("click", P("entra", 2), 0.45)
    add("typing", P("samuelstore"), 0.28, P("online") + 0.3 - P("samuelstore"))
    add("impact-bass-1", P("online") + 0.12, 0.55)
    add("sparkle", P("online") + 0.2, 0.25)
    add("whoosh-short", P("escribenos") - 0.3, 0.25)
    add("typing", P("escribenos") + 0.05, 0.28, P("whatsapp") - P("escribenos"))
    add("notification", P("whatsapp"), 0.32)
    add("pop", P("whatsapp") + 0.25, 0.25)
    add("whoosh-cinematic", P("compra"), 0.3)
    add("impact-bass-2", P("samuel", 2), 0.5)
    add("sparkle", P("store", 2), 0.22)
    add("pop", P("store", 2) + 0.15, 0.22)
    add("pop", P("store", 2) + 0.35, 0.22)
    add("whoosh-short", P("envíaselo"), 0.25)
    add("chime", P("amigo") + 0.22, 0.3)
    add("sparkle", P("recargar"), 0.22)
    return c


def main():
    (ROOT / "compositions").mkdir(exist_ok=True)
    (ROOT / "compositions/mundo.html").write_text(mundo_composition(), encoding="utf-8")
    subs, groups = subtitulos_composition()
    (ROOT / "compositions/subtitulos.html").write_text(subs, encoding="utf-8")
    (ROOT / "index.html").write_text(index_html(), encoding="utf-8")
    (ROOT / "sonidos.json").write_text(json.dumps({"duracion": DUR, "efectos": sfx_cues()}, indent=1), encoding="utf-8")
    (ROOT / "palabras.json").write_text(json.dumps(WORDS, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"Duración: {DUR}s · {len(WORDS)} palabras · {len(groups)} grupos de subtítulos"
          f"{' · SIN subtítulos' if SIN_SUBS else ''}")
    for g in groups:
        print(f"  {g[0]['start']:6.2f}  " + " ".join(w["text"] for w in g))


if __name__ == "__main__":
    main()
