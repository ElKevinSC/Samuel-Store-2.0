#!/usr/bin/env python3
"""Generador del vídeo «Centro de Recargas El Chino» (vídeo para un amigo).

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
    return {"1": "uno", "2": "dos", "3": "tres", "4": "cuatro", "5": "cinco", "18": "dieciocho", "200": "doscientos"}.get(s, s)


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


def amigo(pid: str, hood="#6b7280", hood_dk="#4b5563", accent=RED) -> str:
    """Jugador humano 2D: sudadera gris con detalles rojos (cambia de color con la clase .hood)."""
    return f"""
<svg id="{pid}-rig" class="rig" viewBox="0 0 300 500" width="300" height="500" overflow="visible" style="transform-origin:150px 490px">
  <ellipse cx="150" cy="494" rx="90" ry="12" fill="rgba(148,163,184,.30)"/>
  <g id="{pid}-legL" data-o="124 340">
    <rect x="106" y="334" width="38" height="110" rx="16" fill="#334155"/>
    <path d="M84 488 Q82 452 112 446 L146 446 Q152 466 148 488 Z" fill="#f8fafc"/>
  </g>
  <g id="{pid}-legR" data-o="176 340">
    <rect x="156" y="334" width="38" height="110" rx="16" fill="#334155"/>
    <path d="M152 488 Q148 466 154 446 L188 446 Q218 452 216 488 Z" fill="#f8fafc"/>
  </g>
  <g id="{pid}-armL" data-o="94 236">
    <rect x="62" y="228" width="40" height="80" rx="19" class="hood" fill="{hood_dk}"/>
    <g id="{pid}-foreL" data-o="82 302">
      <rect x="64" y="294" width="36" height="62" rx="17" class="hood" fill="{hood_dk}"/>
      <circle cx="82" cy="366" r="21" fill="#c68a5b"/>
    </g>
  </g>
  <g id="{pid}-body" data-o="150 345">
    <rect class="hood" x="86" y="216" width="128" height="134" rx="40" fill="{hood}"/>
    <path d="M118 300 H182" stroke="{accent}" stroke-width="10" stroke-linecap="round"/>
  </g>
  <g id="{pid}-armR" data-o="206 236">
    <rect x="198" y="228" width="40" height="80" rx="19" class="hood" fill="{hood_dk}"/>
    <g id="{pid}-foreR" data-o="218 302">
      <rect x="200" y="294" width="36" height="62" rx="17" class="hood" fill="{hood_dk}"/>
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
# Un único lienzo: gancho (dragón + batería), escudo, nodos 1-5 con sus pantallas y el final con el número.
CYAN = "#22D3EE"
CYAN_DK = "#0E7490"
ORANGE = "#F97316"
ORANGE_DK = "#9A3412"
WA_GREEN = "#0E7A43"
WORLD_W, WORLD_H = 2600, 11000
DRAGON_FEET = (230, 1380)        # pies del dragón en el gancho (rig 400x420)
BATT = (520, 560, 420, 760)      # batería del gancho
LOGO = (1080, 440, 760, 760)     # escudo de El Chino
NODE_R = 170
NODES = {1: (540, 1980), 2: (2060, 1980), 3: (540, 4500), 4: (2060, 4500), 5: (1300, 7020)}
S = {1: (70, 2650, 940, 760), 2: (1590, 2650, 940, 760), 3: (70, 5170, 940, 1000), 4: (1590, 5170, 940, 900),
     5: (830, 7690, 940, 900)}
FIN_Y = 9200
FIN_CX = 1300
FIN_DRAGON = (1650, 9760)
CUST = {"c1": (1080, 8480), "c2": (1300, 8480), "c3": (1520, 8480)}  # clientes en la escena 5


def cam(cx, cy, s):
    return dict(x=round(540 - cx * s, 1), y=round(CY - cy * s, 1), scale=s)


def scen(k):
    x, y, w, h = S[k]
    return x + w / 2, y + h / 2


def actor_xy(feet, base_feet):
    return dict(x=feet[0] - base_feet[0], y=feet[1] - base_feet[1])


# ---------------------------------------------------------------- dragón SVG (mascota de El Chino)


def dragon(pid):
    return f"""
<svg id="{pid}-rig" class="rig drig" viewBox="0 0 400 420" width="400" height="420" overflow="visible" style="transform-origin:200px 410px">
  <defs>
    <linearGradient id="{pid}-g" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#fb923c"/><stop offset="1" stop-color="#f59e0b"/></linearGradient>
    <linearGradient id="{pid}-w" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#0e7490"/><stop offset="1" stop-color="#1e3a8a"/></linearGradient>
  </defs>
  <ellipse cx="200" cy="412" rx="110" ry="12" fill="rgba(34,211,238,.35)"/>
  <g id="{pid}-tail" data-o="140 330">
    <path d="M140 330 Q50 370 60 290 Q68 240 28 228" stroke="#f97316" stroke-width="30" fill="none" stroke-linecap="round"/>
    <path d="M28 228 L4 200 L48 214 Z" fill="{CYAN}"/>
  </g>
  <g id="{pid}-wingL" data-o="175 210">
    <path d="M175 210 Q70 80 30 150 Q85 160 70 215 Q118 205 125 255 Z" fill="url(#{pid}-w)" stroke="{CYAN}" stroke-width="6" stroke-linejoin="round"/>
    <path d="M160 205 L70 150 M150 225 L80 205" stroke="{CYAN}" stroke-width="4" opacity=".7"/>
  </g>
  <g id="{pid}-legL" data-o="170 370"><rect x="150" y="350" width="44" height="60" rx="18" fill="#ea580c"/></g>
  <g id="{pid}-legR" data-o="235 370"><rect x="212" y="350" width="44" height="60" rx="18" fill="#ea580c"/></g>
  <g id="{pid}-body" data-o="200 395">
    <ellipse cx="200" cy="290" rx="88" ry="102" fill="url(#{pid}-g)"/>
    <ellipse cx="212" cy="300" rx="52" ry="74" fill="#fde68a"/>
    <path d="M175 262 H248 M170 290 H254 M175 318 H248 M184 346 H240" stroke="#f59e0b" stroke-width="6" stroke-linecap="round"/>
  </g>
  <g id="{pid}-armL" data-o="150 255"><rect x="128" y="250" width="36" height="78" rx="17" fill="#ea580c"/></g>
  <g id="{pid}-wingR" data-o="245 205">
    <path d="M245 205 Q345 70 385 135 Q332 150 345 205 Q300 198 292 246 Z" fill="url(#{pid}-w)" stroke="{CYAN}" stroke-width="6" stroke-linejoin="round"/>
    <path d="M262 200 L348 140 M272 222 L338 200" stroke="{CYAN}" stroke-width="4" opacity=".7"/>
  </g>
  <g id="{pid}-armR" data-o="258 255">
    <rect x="245" y="250" width="36" height="78" rx="17" fill="#ea580c"/>
    <circle cx="278" cy="330" r="30" fill="#fbbf24" stroke="#b45309" stroke-width="6"/>
    <path d="M282 312 L268 334 H282 L274 350 L292 326 H278 Z" fill="#b45309"/>
  </g>
  <g id="{pid}-head" data-o="205 205">
    <path d="M160 112 L136 52 L186 98 Z" fill="{CYAN}"/>
    <path d="M206 100 L214 36 L238 104 Z" fill="{CYAN}"/>
    <ellipse cx="208" cy="152" rx="72" ry="60" fill="url(#{pid}-g)"/>
    <ellipse cx="268" cy="172" rx="50" ry="34" fill="#fb923c"/>
    <circle cx="292" cy="160" r="5" fill="#7c2d12"/><circle cx="304" cy="168" r="5" fill="#7c2d12"/>
    <g id="{pid}-eyesH" data-o="226 136">
      <ellipse cx="226" cy="136" rx="17" ry="19" fill="#fff"/><circle cx="232" cy="138" r="9" fill="#0e7490"/><circle cx="235" cy="134" r="3" fill="#fff"/>
    </g>
    <g id="{pid}-eyesS" opacity="0"></g>
    <path id="{pid}-smile" d="M236 192 Q262 206 296 190" stroke="#7c2d12" stroke-width="7" fill="none" stroke-linecap="round"/>
    <ellipse id="{pid}-oh" cx="300" cy="186" rx="16" ry="12" fill="#7c2d12" opacity="0"/>
    <path d="M150 140 L132 128 L150 162 Z M152 176 L134 176 L156 196 Z" fill="{CYAN}"/>
  </g>
</svg>"""


# ---------------------------------------------------------------- HTML del mundo


def roller(rid, ndig, size, color="inherit"):
    cols = "".join(
        f'<span class="rcol" id="{rid}-{i}">'
        + "".join(f'<span style="height:{size}px;line-height:{size}px">{d}</span>' for d in range(10))
        + "</span>"
        for i in range(ndig)
    )
    return f'<span class="roller" id="{rid}" data-layout-ignore style="height:{size}px;font-size:{int(size*0.9)}px;color:{color}">{cols}</span>'


def win(pid, k, inner, extra_cls=""):
    x, y, w, h = S[k]
    return f'<div id="{pid}" class="window {extra_cls}" style="left:{x}px;top:{y}px;width:{w}px;height:{h}px">{inner}</div>'


def hook_battery():
    x, y, w, h = BATT
    return f"""
<div id="bt" class="batt" style="left:{x}px;top:{y}px;width:{w}px;height:{h}px">
  <div class="batt-cap"></div>
  <div class="batt-in"><div id="bt-fill" class="batt-fill"></div>
    <div class="batt-bolt">{icon('zap', 170, '#fff', 2.2)}</div></div>
  <div class="batt-lab"><span>RECARGA</span><span class="batt-pct">{roller('bt-pct', 3, 80)}%</span></div>
</div>
<div id="fire" class="fire" style="left:{DRAGON_FEET[0] + 110}px;top:{DRAGON_FEET[1] - 260}px">
  <div class="flame"></div>{icon('zap', 120, '#fff', 2.6)}
</div>"""


def hub():
    lx, ly, lw, lh = LOGO
    return f"""
<div id="hub-ring" class="ring" style="left:{lx + lw / 2 - 700}px;top:{ly + lh / 2 - 700}px"></div>
<div id="hub-logo" class="logo-card" style="left:{lx}px;top:{ly}px;width:{lw}px;height:{lh}px"><img src="assets/logo-el-chino.jpg" alt="Centro de Recargas El Chino"/></div>"""


def nodes_html():
    return "".join(
        f'<div id="node{n}" class="node" style="left:{cx - NODE_R}px;top:{cy - NODE_R}px;width:{2 * NODE_R}px;height:{2 * NODE_R}px">'
        f'<div id="node{n}-fill" class="node-fill"></div><span class="node-num">{n}</span></div>'
        for n, (cx, cy) in NODES.items())


def head(ic, title, tid=""):
    return f'<div class="win-head"><div class="tile">{icon(ic, 58, "#fff", 2.4)}</div><span {tid} class="win-title">{title}</span></div>'


def s1():
    tags = "".join(f'<div id="s1-t{i}" class="ptag" style="transform:rotate({r}deg)">{icon(ic, 54, "#fff", 2.6)}<span>{t}</span></div>'
                   for i, (ic, t, r) in enumerate((("flame", "OFERTA", -4), ("percent", "DESCUENTO", 3), ("sparkles", "PROMO", -2))))
    return win("s1", 1, f"""
{head('badge-percent', 'Promociones especiales')}
<div class="ptags">{tags}</div>
<div id="s1-price" class="pcard2"><span class="pname">Tu recarga</span>
  <div class="pold"><span>Precio normal</span><i id="s1-strike" class="strike"></i></div>
  <div id="s1-new" class="pnew">{icon('tag', 54, '#fff', 2.6)}<span>Con descuento</span></div></div>""")


def s2():
    rows = "".join(f'<div id="s2-b{i}" class="benef">{icon(ic, 70, "#fff", 2.4)}<span>{t}</span></div>'
                   for i, (ic, t) in enumerate((("zap", "Rapidez"), ("headphones", "Atención"), ("shield-check", "Confianza"))))
    return win("s2", 2, f"""{head('heart-handshake', 'Beneficios')}<div class="benefs">{rows}</div>""")


CARDS = [("rb", "Roblox", "linear-gradient(135deg,#3f3f46,#111114)", ("roblox", 1)),
         ("ff", "Free Fire", "linear-gradient(135deg,#ea580c,#9d174d)", ("free", 1)),
         ("bs", "Brawl Stars", "linear-gradient(135deg,#7e22ce,#3b0a63)", ("brawl", 1)),
         ("nf", "Netflix", "linear-gradient(135deg,#dc2626,#5b0408)", ("netflix", 1)),
         ("sp", "Spotify", "linear-gradient(135deg,#15803d,#064e1f)", ("spotify", 1)),
         ("mas", "+ mucho más", f"linear-gradient(135deg,{CYAN_DK},#0b3b4a)", ("mucho", 1))]


def s3():
    cats = "".join(f'<div id="s3-k{i}" class="cat">{icon(ic, 52, "#fff", 2.4)}<span>{t}</span></div>'
                   for i, (ic, t) in enumerate((("gamepad-2", "Juegos"), ("monitor-play", "Plataformas"), ("tv", "Streaming"))))
    cards = "".join(f'<div id="s3-{k}" class="pcard"><span style="background:{bg}">{n}</span></div>' for k, n, bg, _ in CARDS)
    return win("s3", 3, f"""{head('layers', 'Todo en un solo lugar', 'id="s3-title"')}<div class="cats">{cats}</div><div class="grid2">{cards}</div>""")


def s4():
    return win("s4", 4, f"""
<div class="wa-head">{icon('message-circle', 64, '#fff', 2.4)}<div class="wa-ht"><span class="wa-name">El Chino · Recargas</span><span id="s4-status" class="wa-sub">en línea</span></div></div>
<div class="wa-body">
  <div id="s4-in" class="bub out"><span id="s4-in-t"></span></div>
  <div id="s4-rep" class="bub in"><span id="s4-rep-t"></span></div>
  <div id="s4-seen" class="seen">{icon('check-check', 46, '#0ea5e9', 2.6)}<span>Leído</span></div>
</div>""", "chat")


def s5():
    return win("s5", 5, f"""{head('heart-handshake', 'Clientes contentos')}<div class="stage5"></div>""", "dark5")


def final_stage():
    cx = FIN_CX
    return f"""
<div id="fin-logo" class="logo-card fin" style="left:{cx - 460}px;top:{FIN_Y}px;width:560px;height:560px"><img src="assets/logo-el-chino.jpg" alt="Centro de Recargas El Chino"/></div>
<div id="fin-num" class="fnum" style="left:{cx - 470}px;top:{FIN_Y + 600}px">{icon('message-circle', 84, '#fff', 2.4)}<span id="fin-num-t">+502 5574 1609</span></div>
<div id="fin-tag" class="ftag" style="left:{cx - 470}px;top:{FIN_Y + 790}px"><span>Tu recarga, en confianza</span></div>"""


def hi_segments():
    n = NODES
    bx, by, bw, bh = BATT
    seg = {
        "hook-n1": f"M{bx + bw / 2} {by + bh} C{bx + bw / 2} {by + bh + 200} {n[1][0]} {n[1][1] - 360} {n[1][0]} {n[1][1] - NODE_R}",
        "n1-s1": f"M{n[1][0]} {n[1][1] + NODE_R} L{n[1][0]} {S[1][1]}",
        "s1-n2": f"M{S[1][0] + S[1][2]} {S[1][1] + 120} L{n[2][0] - 300} {S[1][1] + 120} L{n[2][0] - 300} {n[2][1]} L{n[2][0] - NODE_R} {n[2][1]}",
        "n2-s2": f"M{n[2][0]} {n[2][1] + NODE_R} L{n[2][0]} {S[2][1]}",
        "s2-n3": f"M{n[2][0]} {S[2][1] + S[2][3]} L{n[2][0]} {n[3][1] - 400} L{n[3][0]} {n[3][1] - 400} L{n[3][0]} {n[3][1] - NODE_R}",
        "n3-s3": f"M{n[3][0]} {n[3][1] + NODE_R} L{n[3][0]} {S[3][1]}",
        "s3-n4": f"M{S[3][0] + S[3][2]} {S[3][1] + 120} L{n[4][0] - 300} {S[3][1] + 120} L{n[4][0] - 300} {n[4][1]} L{n[4][0] - NODE_R} {n[4][1]}",
        "n4-s4": f"M{n[4][0]} {n[4][1] + NODE_R} L{n[4][0]} {S[4][1]}",
        "s4-n5": f"M{n[4][0]} {S[4][1] + S[4][3]} L{n[4][0]} {n[5][1] - 400} L{n[5][0]} {n[5][1] - 400} L{n[5][0]} {n[5][1] - NODE_R}",
        "n5-s5": f"M{n[5][0]} {n[5][1] + NODE_R} L{n[5][0]} {S[5][1]}",
        "s5-fin": f"M{n[5][0]} {S[5][1] + S[5][3]} L{n[5][0]} {FIN_Y}",
    }
    return seg


def particles():
    pts = [(260, 420), (1050, 1700), (2300, 2300), (1250, 3300), (300, 3900), (2400, 4100), (1300, 4700),
           (200, 6300), (2350, 6400), (300, 8300), (2300, 8000), (250, 9800), (2350, 10200), (1200, 6300)]
    return "".join(
        f'<div id="gem{i}" class="float-gem" style="left:{x}px;top:{y}px">{icon("zap" if i % 2 else "gamepad-2", 90, ORANGE if i % 2 else CYAN, 1.6)}</div>'
        for i, (x, y) in enumerate(pts))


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
    draw = lambda seg, t, d: tl.fromto(f"#hi-{seg}", t, d, {"strokeDashoffset": 1}, {"strokeDashoffset": 0}, "power2.inOut")
    pop = lambda sel, t: tl.fromto(sel, t, 0.42, {"scale": 0, "opacity": 0}, {"scale": 1, "opacity": 1}, "back.out(2)")
    grow = lambda sel, t: tl.fromto(sel, t, 0.55, {"scaleY": 0, "scaleX": 0.3, "opacity": 0},
                                    {"scaleY": 1, "scaleX": 1, "opacity": 1}, "back.out(1.2)")
    slide = lambda sel, t: tl.fromto(sel, t, 0.4, {"x": -70, "opacity": 0}, {"x": 0, "opacity": 1}, "back.out(2)")

    # --- vida permanente: el dragón aletea, flota y parpadea; los clientes respiran
    a(f'dragonIdle("#d", {DUR});')
    a(f'blinkAll("#d", {json.dumps([1.4, 4.1, 6.8, 9.6, 12.3, 15.1, 17.9, 20.6, 23.4, 26.1, 28.9, 31.6, 34.4])});')
    for i, c in enumerate(CUST):
        a(f'breathe("#{c}", {0.3 * i:.1f}, {DUR});')
        a(f'blinkAll("#{c}", {json.dumps([round(2.0 + 2.7 * k + 0.6 * i, 2) for k in range(13)])});')
    a(f"floatGems({DUR});")

    # --- GANCHO: el dragón entra volando y escupe energía que carga la batería
    tl.set("#world", 0, **cam(560, 960, 1.06))
    tl.to("#world", 0.0, 0.8, "power3.out", **cam(560, 960, 1.0))
    tl.fromto("#d", 0.0, 0.7, {"x": -230, "y": -160, "rotation": 12}, {"x": 0, "y": 0, "rotation": 0}, "power3.out")
    t_rec = P("recargas")
    t_des = P("descuento")
    tl.fromto("#d-oh", t_rec - 0.05, 0.1, {"opacity": 0}, {"opacity": 1}, "none")
    tl.to("#d-oh", t_des + 0.4, 0.1, "none", opacity=0)
    tl.fromto("#fire", t_rec, 0.25, {"scale": 0, "opacity": 0, "x": 0}, {"scale": 1, "opacity": 1, "x": 60}, "power2.out")
    tl.to("#fire", t_rec + 0.25, t_des - t_rec + 0.1, "power1.inOut", x=170)
    tl.to("#fire", t_des + 0.35, 0.2, "power1.in", opacity=0, scale=0.3)
    tl.fromto("#bt-fill", t_rec + 0.2, t_des - t_rec + 0.25, {"scaleY": 0.12, "backgroundColor": "#ef4444"},
              {"scaleY": 1, "backgroundColor": "#22c55e"}, "power2.inOut")
    a('roll("#bt-pct", 80, "012", "012", 0, 0.01);')
    a(f'roll("#bt-pct", 80, "012", "100", {t_rec + 0.2:.3f}, {t_des - t_rec + 0.25:.3f}, "power2.inOut");')
    tl.fromto("#bt", t_des + 0.4, 0.5, {"scale": 1.08}, {"scale": 1}, "elastic.out(1,0.45)")

    # «Esto es Centro de Recargas El Chino»
    t_esto = P("esto")
    tl.to("#world", t_esto, 0.8, "power2.inOut", **cam(935, 900, 0.53))
    tl.fromto("#hub-logo", P("centro", 1) - 0.1, 0.4, {"scale": 2.2, "opacity": 0, "rotation": -8}, {"scale": 1, "opacity": 1, "rotation": 0}, "power4.in")
    tl.fromto("#hub-ring", P("centro", 1) + 0.3, 0.8, {"scale": 0.4, "opacity": 0.9}, {"scale": 1.6, "opacity": 0, "immediateRender": False}, "power2.out")
    a(f'shake("#hub-logo", {P("centro", 1) + 0.3:.3f}, 0.35, 16);')
    a(f'dragonCheer("#d", {P("chino", 1):.3f});')

    def node(k, t, prev_seg, t_next):
        cx, cy = NODES[k]
        d = min(0.75, t_next - 0.15 - (t - 0.1) - 0.02)
        if d >= 0.3:
            tl.to("#world", t - 0.1, d, "power2.inOut", **cam(cx, cy + 120, 0.9))
            a(f'travelBlur({t - 0.1:.3f}, {d:.3f});')
        draw(prev_seg, t - 0.15, 0.7)
        tl.fromto(f"#node{k}", t - 0.05, 0.5, {"scale": 0, "rotation": -40}, {"scale": 1, "rotation": 0}, "back.out(2.2)")
        tl.fromto(f"#node{k}-fill", t + 0.15, 0.35, {"scale": 0}, {"scale": 1}, "power2.out")

    def station(k, t, pid):
        cx, cy = scen(k)
        draw(f"n{k}-s{k}", t - 0.3, 0.3)
        grow(f"#{pid}", t - 0.15)
        tl.to("#world", t - 0.15, 0.7, "power2.inOut", **cam(cx, cy, 0.9))
        a(f'travelBlur({t - 0.15:.3f}, 0.7);')

    # el dragón espera en el escenario final (fuera de cuadro durante los pasos)
    tl.set("#d", P("uno") + 0.8, **actor_xy(FIN_DRAGON, DRAGON_FEET), scale=0.8)

    # --- 1 · Promociones especiales
    node(1, P("uno"), "hook-n1", P("promociones"))
    station(1, P("promociones"), "s1")
    for i, w in enumerate((("promociones", 1), ("especiales", 1), ("ofertas", 1))):
        tl.fromto(f"#s1-t{i}", P(*w) + 0.1, 0.4, {"y": -160, "opacity": 0}, {"y": 0, "opacity": 1}, "back.out(2)")
    slide("#s1-price", P("ofertas"))
    tl.fromto("#s1-strike", P("descuentos"), 0.3, {"scaleX": 0}, {"scaleX": 1}, "power2.out")
    tl.fromto("#s1-new", P("recargas", 2), 0.45, {"scale": 0, "opacity": 0, "rotation": -10}, {"scale": 1, "opacity": 1, "rotation": -2}, "back.out(2.4)")

    # --- 2 · Rapidez, atención y confianza
    node(2, P("dos"), "s1-n2", P("rapidez"))
    station(2, P("rapidez"), "s2")
    for i, w in enumerate(("rapidez", "atencion", "confianza")):
        tl.fromto(f"#s2-b{i}", P(w, 1), 0.45, {"x": -80, "opacity": 0, "backgroundColor": "#1e293b"},
                  {"x": 0, "opacity": 1, "backgroundColor": [CYAN_DK, ORANGE_DK, "#15803d"][i]}, "back.out(2)")

    # --- 3 · Variedad
    node(3, P("tres"), "s2-n3", P("juegos"))
    station(3, P("juegos"), "s3")
    for i, w in enumerate(("juegos", "plataformas", "streaming")):
        pop(f"#s3-k{i}", P(w))
    tl.fromto("#s3-title", P("solo"), 0.4, {"color": "#0b0e14"}, {"color": CYAN_DK}, "power1.out")
    for k, _, _, w in CARDS:
        pop(f"#s3-{k}", P(*w))

    # --- 4 · Atención por WhatsApp
    node(4, P("cuatro"), "s3-n4", P("atendemos"))
    station(4, P("atendemos"), "s4")
    tl.fromto("#s4-in", P("atendemos") + 0.2, 0.3, {"scale": 0.6, "opacity": 0}, {"scale": 1, "opacity": 1}, "back.out(2)")
    a(f'typeText("#s4-in-t", "¿Me ayudas con mi recarga?", {P("atendemos") + 0.25:.3f}, {P("whatsapp", 1) + 0.3:.3f});')
    tl.set("#s4-status", P("whatsapp", 1) + 0.35, textContent="escribiendo…")
    tl.fromto("#s4-rep", P("resolvemos"), 0.3, {"scale": 0.6, "opacity": 0}, {"scale": 1, "opacity": 1}, "back.out(2)")
    a(f'typeText("#s4-rep-t", "¡Claro! Ahorita te la hago", {P("resolvemos") + 0.05:.3f}, {P("dudas") + 0.35:.3f});')
    tl.set("#s4-status", P("dudas") + 0.4, textContent="en línea")
    tl.fromto("#s4-seen", P("dudas") + 0.3, 0.3, {"opacity": 0}, {"opacity": 1}, "power1.out")

    # --- 5 · Clientes que vuelven porque quedan contentos
    node(5, P("cinco"), "s4-n5", P("clientes"))
    station(5, P("clientes"), "s5")
    tl.set("#c1", 0, x=-700)
    tl.set("#c2", 0, x=-700)
    tl.set("#c3", 0, x=800)
    tl.to("#c1", P("clientes"), 0.8, "power2.out", x=0)
    tl.to("#c2", P("clientes") + 0.15, 0.8, "power2.out", x=0)
    a(f'run("#c1", {P("clientes"):.3f}, {P("clientes") + 0.75:.3f});')
    a(f'run("#c2", {P("clientes") + 0.15:.3f}, {P("clientes") + 0.9:.3f});')
    tl.to("#c3", P("vuelven"), 0.7, "power2.out", x=0)
    a(f'run("#c3", {P("vuelven"):.3f}, {P("vuelven") + 0.65:.3f});')
    for i, c in enumerate(CUST):
        tl.to(f"#{c}-screen", P("contentos") + 0.08 * i, 0.2, "power1.out", attr={"fill": "#22c55e"})
        a(f'celebrate("#{c}", {P("contentos") + 0.1 * i:.3f}, 0);')

    # --- FINAL: se aleja por todo el camino y entra al escenario final con el número
    t_es = P("escribele") - 0.2
    t_wa = P("whatsapp", 2)
    tl.to("#world", t_es, min(0.7, t_wa - 0.15 - t_es), "power2.inOut", **cam(1300, 5200, 0.1))
    draw("s5-fin", t_es, 0.6)
    tl.to("#world", t_wa - 0.1, 0.65, "power3.inOut", **cam(FIN_CX, FIN_Y + 455, 0.95))
    a(f'travelBlur({t_wa - 0.1:.3f}, 0.65);')
    tl.fromto("#fin-logo", t_wa + 0.2, 0.45, {"scale": 1.6, "opacity": 0}, {"scale": 1, "opacity": 1}, "power4.in")
    tl.fromto("#fin-num", P("cincuenta"), 0.4, {"y": 60, "opacity": 0}, {"y": 0, "opacity": 1}, "back.out(2)")
    num = "+502 5574 1609"
    tl.to("#fin-num", E("nueve"), 0.1, "power2.out", scale=1.06)
    tl.to("#fin-num", E("nueve") + 0.1, 0.45, "elastic.out(1,0.5)", scale=1)
    a(f'typeText("#fin-num-t", "{num}", {P("cincuenta") + 0.05:.3f}, {E("nueve"):.3f});')
    tl.fromto("#fin-tag", P("tu", 1), 0.45, {"scale": 0.6, "opacity": 0}, {"scale": 1, "opacity": 1}, "back.out(2.2)")
    a(f'dragonCheer("#d", {P("confianza", 2):.3f});')

    return "\n    ".join(tl.lines)


def world_html():
    return f"""
<div id="grid" class="grid"></div>
<div id="world" class="world" style="width:{WORLD_W}px;height:{WORLD_H}px">
  {particles()}
  <svg class="paths" width="{WORLD_W}" height="{WORLD_H}" viewBox="0 0 {WORLD_W} {WORLD_H}">
    {"".join(f'<path id="hi-{k}" d="{d}" pathLength="1" stroke="{CYAN}" stroke-width="22" fill="none" stroke-linecap="butt" stroke-dasharray="1 1" stroke-dashoffset="1"/>' for k, d in hi_segments().items())}
  </svg>
  {hook_battery()}
  {hub()}
  {nodes_html()}
  {s1()}
  {s2()}
  {s3()}
  {s4()}
  {s5()}
  {final_stage()}
  {"".join(f'<div id="{c}" class="actor" style="left:{fx - 150}px;top:{fy - 500}px">{amigo(c, *col)}</div>' for c, (fx, fy), col in zip(CUST, CUST.values(), (("#0e7490", "#155e75", CYAN), ("#ea580c", "#c2410c", "#fdba74"), ("#7c3aed", "#6d28d9", "#c4b5fd"))))}
  <div id="d" class="dactor" style="left:{DRAGON_FEET[0] - 200}px;top:{DRAGON_FEET[1] - 420}px">{dragon('d')}</div>
  {cursor_html()}
</div>
<div class="glow"></div>
<div class="topfade" data-layout-ignore></div>
"""


WORLD_CSS = f"""
#mundo {{ position:absolute; inset:0; overflow:hidden; background:#040814; font-family:Inter, sans-serif; }}
#mundo * {{ box-sizing:border-box; }}
.grid {{ position:absolute; left:-1600px; top:-1600px; width:5000px; height:6000px;
  background-image:linear-gradient(rgba(34,211,238,.05) 2px, transparent 2px),
                   linear-gradient(90deg, rgba(34,211,238,.05) 2px, transparent 2px);
  background-size:90px 90px; }}
.glow {{ position:absolute; left:-200px; right:-200px; bottom:-520px; height:1100px; pointer-events:none;
  background:radial-gradient(ellipse at 30% 50%, rgba(34,211,238,.38), transparent 60%),
             radial-gradient(ellipse at 75% 60%, rgba(249,115,22,.30), transparent 60%); }}
.topfade {{ position:absolute; left:0; right:0; top:0; height:470px; pointer-events:none;
  background:linear-gradient(180deg, #040814 0%, rgba(4,8,20,.92) 62%, rgba(4,8,20,0) 100%); }}
.world {{ position:absolute; left:0; top:0; transform-origin:0 0; }}
.paths {{ position:absolute; left:0; top:0; overflow:visible; }}
.float-gem {{ position:absolute; opacity:.16; }}
.actor {{ position:absolute; width:300px; height:500px; transform-origin:150px 500px; }}
.dactor {{ position:absolute; width:400px; height:420px; transform-origin:200px 420px; }}
.rig {{ overflow:visible; filter:drop-shadow(0 0 22px rgba(34,211,238,.45)); }}
.drig {{ filter:drop-shadow(0 0 26px rgba(249,115,22,.55)); }}
.batt {{ position:absolute; border-radius:60px; border:18px solid #e2e8f0; background:#0b1220; padding:22px;
  box-shadow:0 0 60px rgba(34,211,238,.35); }}
.batt-cap {{ position:absolute; left:50%; top:-60px; width:140px; height:44px; margin-left:-70px; border-radius:16px 16px 0 0; background:#e2e8f0; }}
.batt-in {{ position:relative; width:100%; height:520px; border-radius:36px; overflow:hidden; background:#111827; }}
.batt-fill {{ position:absolute; left:0; right:0; bottom:0; height:100%; transform-origin:50% 100%; background:#ef4444; }}
.batt-bolt {{ position:absolute; inset:0; display:flex; align-items:center; justify-content:center; }}
.batt-lab {{ margin-top:22px; display:flex; flex-direction:column; align-items:center; gap:6px; font-weight:900; font-size:56px; color:#fff; }}
.batt-pct {{ display:flex; align-items:center; font-size:70px; color:{CYAN}; }}
.fire {{ position:absolute; width:180px; height:180px; display:flex; align-items:center; justify-content:center; opacity:0; z-index:6; }}
.flame {{ position:absolute; inset:0; border-radius:50%;
  background:radial-gradient(circle, #fde68a 0%, #f97316 45%, rgba(34,211,238,.55) 70%, transparent 72%); }}
.logo-card {{ position:absolute; border-radius:60px; overflow:hidden; opacity:0; border:8px solid rgba(34,211,238,.7);
  box-shadow:0 0 80px rgba(34,211,238,.45), 0 0 140px rgba(249,115,22,.30); }}
.logo-card img {{ width:100%; height:100%; object-fit:cover; display:block; }}
.ring {{ position:absolute; width:1400px; height:1400px; border-radius:50%; border:46px solid {ORANGE}; opacity:0; }}
.node {{ position:absolute; border-radius:50%; background:#0f1624; border:18px solid #1e3a5f;
  display:flex; align-items:center; justify-content:center; overflow:hidden; }}
.node-fill {{ position:absolute; inset:0; border-radius:50%; background:linear-gradient(135deg,{CYAN_DK},{ORANGE_DK}); }}
.node-num {{ position:relative; font-weight:900; font-size:210px; color:#fff; line-height:1; }}
.window {{ position:absolute; border-radius:44px; background:#ffffff; padding:34px 40px; transform-origin:50% 0;
  box-shadow:0 40px 120px rgba(0,0,0,.55), 0 0 0 6px rgba(34,211,238,.35); opacity:0; }}
.win-head {{ display:flex; align-items:center; gap:18px; height:96px; }}
.win-title {{ font-weight:900; font-size:54px; color:#0b0e14; white-space:nowrap; }}
.tile {{ width:96px; height:96px; border-radius:28px; background:linear-gradient(135deg,{CYAN_DK},{ORANGE_DK}); display:flex; align-items:center;
  justify-content:center; flex:none; }}
.ptags {{ margin-top:26px; display:flex; flex-wrap:wrap; gap:16px; }}
.ptag {{ display:flex; align-items:center; gap:12px; padding:16px 26px; border-radius:22px; background:{ORANGE_DK}; color:#fff; font-weight:900;
  font-size:50px; opacity:0; }}
.pcard2 {{ margin-top:28px; border-radius:30px; background:#0b1220; padding:26px 30px; display:flex; flex-direction:column; gap:16px; opacity:0; }}
.pname {{ font-weight:900; font-size:54px; color:#fff; }}
.pold {{ position:relative; align-self:flex-start; font-weight:800; font-size:52px; color:#94a3b8; }}
.strike {{ position:absolute; left:-8px; right:-8px; top:50%; height:10px; margin-top:-5px; background:#ef4444; border-radius:5px; transform-origin:0 50%; }}
.pnew {{ align-self:flex-start; display:flex; align-items:center; gap:14px; padding:16px 28px; border-radius:22px; background:#15803d; color:#fff;
  font-weight:900; font-size:54px; opacity:0; }}
.benefs {{ margin-top:26px; display:flex; flex-direction:column; gap:20px; }}
.benef {{ height:150px; border-radius:34px; display:flex; align-items:center; gap:26px; padding:0 34px; color:#fff; font-weight:900; font-size:64px; opacity:0; }}
.cats {{ margin-top:22px; display:grid; grid-template-columns:1fr 1.3fr 1fr; gap:12px; }}
.cat {{ height:140px; border-radius:26px; background:linear-gradient(135deg,{CYAN_DK},#0b3b4a); color:#fff; display:flex; flex-direction:column;
  align-items:center; justify-content:center; gap:4px; font-weight:900; font-size:46px; opacity:0; white-space:nowrap; }}
.grid2 {{ margin-top:24px; display:grid; grid-template-columns:1fr 1fr; gap:18px; }}
.pcard {{ height:150px; border-radius:28px; overflow:hidden; opacity:0; box-shadow:0 10px 24px rgba(0,0,0,.18); }}
.pcard span {{ width:100%; height:100%; display:flex; align-items:center; padding:0 26px; color:#fff; font-weight:900; font-size:52px; white-space:nowrap; }}
.chat {{ padding:0; overflow:hidden; background:#e9efe9; }}
.wa-head {{ height:150px; background:{WA_GREEN}; display:flex; align-items:center; gap:22px; padding:0 34px; }}
.wa-ht {{ display:flex; flex-direction:column; color:#fff; }}
.wa-name {{ font-weight:900; font-size:54px; line-height:1.05; }}
.wa-sub {{ font-weight:700; font-size:46px; opacity:.92; }}
.wa-body {{ padding:36px 34px; display:flex; flex-direction:column; gap:28px; }}
.bub {{ max-width:760px; padding:24px 30px; border-radius:30px; font-weight:800; font-size:54px; color:#0b0e14; opacity:0; min-height:116px;
  box-shadow:0 6px 14px rgba(0,0,0,.08); }}
.out {{ align-self:flex-end; background:#d4f8c8; border-bottom-right-radius:8px; }}
.in {{ align-self:flex-start; background:#fff; border-bottom-left-radius:8px; }}
.seen {{ align-self:flex-start; display:flex; align-items:center; gap:10px; font-weight:800; font-size:46px; color:#0369a1; opacity:0; }}
.dark5 {{ background:linear-gradient(180deg,#0b1220,#111a33); box-shadow:0 40px 120px rgba(0,0,0,.55), 0 0 0 6px rgba(249,115,22,.45); }}
.dark5 .win-title {{ color:#fff; }}
.fnum {{ position:absolute; width:940px; height:170px; border-radius:85px; background:{WA_GREEN}; display:flex; align-items:center; justify-content:center;
  gap:22px; font-weight:900; font-size:92px; color:#fff; opacity:0; box-shadow:0 0 60px rgba(34,197,94,.45); }}
.ftag {{ position:absolute; width:940px; height:120px; border-radius:60px; background:linear-gradient(135deg,{CYAN_DK},{ORANGE_DK});
  display:flex; align-items:center; justify-content:center; font-weight:900; font-size:62px; color:#fff; opacity:0; }}
.roller {{ display:inline-flex; overflow:hidden; font-weight:900; font-variant-numeric:tabular-nums; line-height:1; }}
.rcol {{ display:flex; flex-direction:column; text-align:center; }}
.cursor {{ position:absolute; width:96px; height:96px; z-index:50; opacity:0; }}
.cursor-svg {{ position:absolute; left:0; top:0; fill:#fff; filter:drop-shadow(0 6px 10px rgba(0,0,0,.45)); }}
.cursor-ring {{ position:absolute; left:-40px; top:-40px; width:100px; height:100px; border-radius:50%; border:8px solid {CYAN}; opacity:0; }}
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
    function dragonIdle(p, total) {
      const per = 0.42, n = Math.max(1, Math.floor(total / per));
      tl.fromTo(p + "-wingL", {rotation: -14}, {rotation: 10, duration: per / 2, ease: "sine.inOut", yoyo: true, repeat: n * 2 - 1}, 0);
      tl.fromTo(p + "-wingR", {rotation: 14}, {rotation: -10, duration: per / 2, ease: "sine.inOut", yoyo: true, repeat: n * 2 - 1}, 0);
      const m = Math.max(1, Math.floor(total / 1.6));
      tl.fromTo(p + "-tail", {rotation: -6}, {rotation: 8, duration: 0.8, ease: "sine.inOut", yoyo: true, repeat: m * 2 - 1}, 0);
      tl.fromTo(p + "-rig", {y: 0}, {y: -18, duration: 0.8, ease: "sine.inOut", yoyo: true, repeat: m * 2 - 1}, 0);
      tl.fromTo(p + "-body", {scaleY: 1}, {scaleY: 1.03, duration: 0.8, ease: "sine.inOut", yoyo: true, repeat: m * 2 - 1}, 0.2);
    }
    function dragonCheer(p, t) {
      tl.to(p + "-armL", {rotation: 150, duration: 0.25, ease: "back.out(2)"}, t);
      tl.to(p + "-armR", {rotation: -60, duration: 0.25, ease: "back.out(2)"}, t + 0.05);
      tl.to(p + "-head", {rotation: -10, duration: 0.25, ease: "back.out(2)"}, t);
      tl.to([p + "-armL", p + "-armR", p + "-head"], {rotation: 0, duration: 0.4, ease: "power2.inOut"}, t + 0.9);
    }
    function typeText(sel, text, t0, t1) {
      tl.set(sel, {textContent: ""}, 0);
      const n = text.length;
      for (let i = 1; i <= n; i++) tl.set(sel, {textContent: text.slice(0, i)}, t0 + ((t1 - t0) * (i - 1)) / n);
    }
    function roll(id, size, from, to, t, dur, ease) {
      for (let i = 0; i < to.length; i++) {
        tl.fromTo(id + "-" + i, {y: -size * +from[i]}, {y: -size * (+to[i] + (i < to.length - 1 ? 10 * 0 : 0)), duration: ease ? dur : dur + i * 0.12, ease: ease || "power3.out", immediateRender: t < 0.01}, t);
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
    "descuento", "elchino", "uno", "dos", "tres", "cuatro", "cinco", "promociones", "ofertas", "descuentos", "rapidez",
    "atencion", "confianza", "juegos", "plataformas", "streaming", "roblox", "freefire", "brawlstars", "netflix",
    "spotify", "whatsapp", "dudas", "clientes", "contentos", "55741609", "recarga", "solo",
}
GOLD_KEYS = {"elchino", "55741609", "descuento", "descuentos", "ofertas"}
# Varias palabras habladas -> un solo bloque de subtítulo
DISPLAY_MERGE = [
    (["cincuenta", "y", "cinco", "setenta", "y", "cuatro", "dieciseis", "cero", "nueve"], "5574 1609"),
    (["free", "fire"], "Free Fire"), (["brawl", "stars"], "Brawl Stars"),
    (["el", "chino"], "El Chino"), (["mucho", "mas"], "mucho más"),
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
            cls = ("cw key" + (" kgold" if w["norm"] in GOLD_KEYS else "")) if is_key else "cw"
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
.key {{ background:#0E7490; color:#fff; padding:2px 18px 6px; border-radius:16px; text-shadow:none;
  box-shadow:0 8px 24px rgba(0,163,255,.45); }}
.key.kgold {{ background:#c2410c; color:#fff; box-shadow:0 8px 24px rgba(249,115,22,.5); }}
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

    add("whoosh-cinematic", 0.0, 0.3)
    add("impact-bass-1", 0.05, 0.35)
    add("riser", P("recargas"), 0.2, P("descuento") - P("recargas") + 0.4)
    add("sparkle", P("descuento") + 0.4, 0.28)
    add("whoosh", P("esto"), 0.33)
    add("impact-bass-2", P("centro", 1) + 0.3, 0.45)
    for w in ("uno", "dos", "tres", "cuatro", "cinco"):
        add("whoosh", P(w) - 0.1, 0.3)
        add("pop", P(w), 0.26)
    for w in (("promociones", 1), ("especiales", 1), ("ofertas", 1)):
        add("pop", P(*w) + 0.1, 0.24)
    add("glitch-1", P("descuentos"), 0.12)
    add("chime", P("recargas", 2), 0.28)
    for w in ("rapidez", "atencion", "confianza"):
        add("pop", P(w, 1), 0.26)
    for w in ("juegos", "plataformas", "streaming"):
        add("pop", P(w), 0.22)
    for _, _, _, w in CARDS:
        add("pop", P(*w), 0.22)
    add("typing", P("atendemos") + 0.25, 0.22, P("whatsapp", 1) + 0.05 - P("atendemos"))
    add("notification", P("resolvemos"), 0.25)
    add("typing", P("resolvemos") + 0.05, 0.2, P("dudas") + 0.3 - P("resolvemos"))
    add("whoosh-short", P("clientes"), 0.22)
    add("whoosh-short", P("vuelven"), 0.22)
    add("chime", P("contentos"), 0.3)
    add("sparkle", P("contentos") + 0.1, 0.22)
    add("whoosh-cinematic", P("escribele") - 0.2, 0.3)
    add("whoosh", P("whatsapp", 2) - 0.1, 0.3)
    add("impact-bass-2", P("whatsapp", 2) + 0.6, 0.4)
    add("typing", P("cincuenta") + 0.05, 0.22, E("nueve") - P("cincuenta"))
    add("notification", P("cincuenta"), 0.22)
    add("sparkle", P("tu", 1), 0.26)
    add("chime", P("confianza", 2), 0.28)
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
