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
WORLD_W, WORLD_H = 3900, 7300

HOOK = dict(phone=(560, 560, 440, 800), masc=(130, 860))  # mascota 300x500
NODES = {1: (540, 2250), 2: (1800, 2250), 3: (3060, 2250)}
NODE_R = 170
S1 = (70, 2900, 940, 1180)
S2 = (1330, 2900, 940, 1180)
S3 = (2590, 2900, 940, 1180)
LOGO_HUB = (1080, 330, 1440, 1032)  # x, y, w, h (logo 1132x811)
WEB = (1330, 4550, 940, 1180)
FINAL = (1330, 6050, 940, 900)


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


def store_window():
    x, y, w, h = S1
    cards = [
        ("ff", "Free Fire", "linear-gradient(135deg,#ff8a00,#e52e71)", "gamepad-2"),
        ("pubg", "PUBG", "linear-gradient(135deg,#d4a017,#7a5c00)", "gamepad-2"),
        ("nf", "Netflix", "linear-gradient(135deg,#e50914,#5b0408)", "tv"),
        ("sp", "Spotify", "linear-gradient(135deg,#1ed760,#0b6b2f)", "music"),
    ]
    card_html = "".join(
        f'<div id="s1-card-{cid}" class="pcard" style="background:{bg}">{icon(ic, 58, "#fff", 2.4)}<span>{name}</span></div>'
        for cid, name, bg, ic in cards
    )
    return f"""
<div id="s1-win" class="window" style="left:{x}px;top:{y}px;width:{w}px;height:{h}px">
  <div class="win-head">
    <img src="assets/logo-s.png" class="win-logo" alt="Samuel Store"/>
    <span class="win-title">Samuel Store</span>
    <div id="s1-cart" class="cart">{icon('shopping-cart', 62, '#fff', 2.4)}<span id="s1-badge" class="badge"><span id="s1-badge-n">0</span></span></div>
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
    }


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
    a(f"click({P('videojuegos') + 0.2:.3f}, {P('streaming', 1):.3f}, {tab2[0]}, {tab2[1]});")
    tl.fromto("#s1-tab2-fill", P("streaming", 1), 0.35, {"scaleX": 0}, {"scaleX": 1}, "power3.out")

    # «Free Fire, PUBG, Netflix, Spotify»: una tarjeta por palabra
    for cid, word in (("ff", ("free", 1)), ("pubg", ("pubg", 1)), ("nf", ("netflix", 1)), ("sp", ("spotify", 1))):
        tl.fromto(f"#s1-card-{cid}", P(*word), 0.45, {"scale": 0, "rotation": -8, "opacity": 0},
                  {"scale": 1, "rotation": 0, "opacity": 1}, "back.out(2)")

    return "\n    ".join(tl.lines)


def world_html():
    hx, hy = HOOK["masc"]
    lx, ly, lw, lh = LOGO_HUB
    return f"""
<div id="grid" class="grid"></div>
<div id="world" class="world" style="width:{WORLD_W}px;height:{WORLD_H}px">
  {particles()}
  <svg class="paths" width="{WORLD_W}" height="{WORLD_H}" viewBox="0 0 {WORLD_W} {WORLD_H}">
    <path id="path-base" d="{path_d()}" pathLength="1" stroke="rgba(148,163,184,.45)" stroke-width="22" fill="none" stroke-linecap="round" stroke-dasharray="1 1" stroke-dashoffset="1"/>
    {"".join(f'<path id="hi-{k}" d="{d}" pathLength="1" stroke="{BLUE}" stroke-width="24" fill="none" stroke-linecap="round" stroke-dasharray="1 1" stroke-dashoffset="1"/>' for k, d in hi_segments().items())}
  </svg>
  <div id="hub" class="hub" style="left:{lx}px;top:{ly}px;width:{lw}px;height:{lh}px">
    <div id="hub-ring" class="hub-ring"></div>
    <img id="hub-logo" src="assets/logo-transparente.png" alt="Samuel Store" style="width:{lw}px;height:{lh}px"/>
  </div>
  {nodes_html()}
  {phone_hook()}
  {store_window()}
  <div id="m" class="actor" style="left:{hx}px;top:{hy}px">{mascota('m')}</div>
  {cursor_html()}
</div>
<div class="glow"></div>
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
.node-label {{ position:absolute; font-weight:900; font-size:110px; color:#fff; letter-spacing:.02em; opacity:0;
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
.grid4 {{ display:grid; grid-template-columns:410px 410px; gap:36px 40px; margin-top:38px; }}
.pcard {{ height:236px; border-radius:34px; display:flex; flex-direction:column; align-items:flex-start; justify-content:space-between;
  padding:28px 30px; color:#fff; font-weight:900; font-size:56px; opacity:0; box-shadow:0 14px 30px rgba(0,0,0,.18); }}
.input {{ position:relative; margin-top:40px; height:110px; border-radius:28px; border:5px solid #cbd5e1; display:flex; align-items:center; padding:0 32px; }}
.ph {{ position:absolute; left:32px; font-weight:700; font-size:48px; color:#64748b; }}
.typed {{ font-weight:900; font-size:56px; color:#0b0e14; letter-spacing:.04em; }}
.caret {{ width:6px; height:62px; background:{BLUE}; margin-left:6px; opacity:0; }}
.btn {{ margin-top:30px; height:112px; border-radius:30px; background:{BLUE_DK}; display:flex; align-items:center; justify-content:center; gap:20px;
  font-weight:900; font-size:52px; color:#fff; }}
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
    "diamantes", "tres", "samuel", "uno", "elige", "videojuegos", "streaming", "free", "pubg", "netflix",
    "spotify", "id", "carrito", "dos", "paga", "monto", "comprobante", "registrado", "recibe", "recarga",
    "suscripciones", "pin", "precios", "samuelstoreonline", "whatsapp", "compra", "amigo", "pago",
}
DISPLAY_MERGE = [(["samuelstore", "punto", "online"], "samuelstore.online")]


def caption_words():
    ws = [dict(w) for w in WORDS]
    out, i = [], 0
    while i < len(ws):
        merged = False
        for seq, text in DISPLAY_MERGE:
            if [w["norm"] for w in ws[i:i + len(seq)]] == seq:
                last = ws[i + len(seq) - 1]
                out.append({"text": text, "norm": norm(text), "start": ws[i]["start"], "end": last["end"],
                            "brk": last["text"].endswith((".", "?", "!"))})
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


def main():
    (ROOT / "compositions").mkdir(exist_ok=True)
    (ROOT / "compositions/mundo.html").write_text(mundo_composition(), encoding="utf-8")
    subs, groups = subtitulos_composition()
    (ROOT / "compositions/subtitulos.html").write_text(subs, encoding="utf-8")
    (ROOT / "index.html").write_text(index_html(), encoding="utf-8")
    (ROOT / "palabras.json").write_text(json.dumps(WORDS, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"Duración: {DUR}s · {len(WORDS)} palabras · {len(groups)} grupos de subtítulos"
          f"{' · SIN subtítulos' if SIN_SUBS else ''}")
    for g in groups:
        print(f"  {g[0]['start']:6.2f}  " + " ".join(w["text"] for w in g))


if __name__ == "__main__":
    main()
