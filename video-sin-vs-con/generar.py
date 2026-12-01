#!/usr/bin/env python3
"""Generador del vídeo «Sin vs. Con Samuel Store» (duelos).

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
    return {"1": "uno", "2": "dos", "3": "tres", "5": "cinco"}.get(s, s)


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
# Un único lienzo: columna izquierda = SIN Samuel Store (rojo), derecha = CON Samuel Store (verde).
# Cámara: cam(cx, cy, s) pone el punto (cx, cy) del mundo en (540, 960).
WORLD_W, WORLD_H = 2400, 9200
SINX, CONX = 540, 1840          # centro de cada columna
PW, PH = 940, 1000              # tamaño de cada panel de duelo
ROW = {k: 1700 + (k - 1) * 1500 for k in (1, 2, 3, 4)}  # y superior de los paneles de cada duelo
HOOK_PHONE = (400, 560, 600, 860)
PLAYER_FEET = (205, 1420)       # jugador frustrado en el gancho
MASC_FEET = (1840, 1420)        # mascota en el lado CON del gancho
FIN_Y = 7720                    # escenario final
FIN_PLAYER = (880, 8860)
FIN_MASC = (1500, 8860)


def cam(cx, cy, s):
    return dict(x=round(540 - cx * s, 1), y=round(CY - cy * s, 1), scale=s)


def pcenter(col, k):
    return (SINX if col == "sin" else CONX, ROW[k] + PH / 2)


def actor_xy(feet, base_feet):
    """Desplazamiento GSAP (x, y) para llevar los pies de un actor de base_feet a feet."""
    return dict(x=feet[0] - base_feet[0], y=feet[1] - base_feet[1])


# ---------------------------------------------------------------- HTML del mundo


def roller(rid, ndig, size, color="inherit"):
    """Números que giran como un rodillo: una columna 0-9 por cifra."""
    cols = "".join(
        f'<span class="rcol" id="{rid}-{i}">'
        + "".join(f'<span style="height:{size}px;line-height:{size}px">{d}</span>' for d in range(10))
        + "</span>"
        for i in range(ndig)
    )
    return f'<span class="roller" id="{rid}" data-layout-ignore style="height:{size}px;font-size:{int(size*0.9)}px;color:{color}">{cols}</span>'


def panel(pid, col, k, inner):
    x = (SINX if col == "sin" else CONX) - PW / 2
    y = ROW[k]
    ic = icon("x", 50, "#fff", 3.2) if col == "sin" else icon("check", 50, "#fff", 3.2)
    label = "SIN Samuel Store" if col == "sin" else "CON Samuel Store"
    return f"""
<div id="{pid}" class="panel {col}" style="left:{x}px;top:{y}px;width:{PW}px;height:{PH}px">
  <div id="{pid}-chip" class="pchip {col}">{ic}<span id="{pid}-chip-t">{label}</span></div>
  <div class="pbody">{inner}</div>
</div>"""


def hook_phone():
    x, y, w, h = HOOK_PHONE
    notifs = [("triangle-alert", "¿Dónde recargo?"), ("circle-x", "Sin respuesta"),
              ("triangle-alert", "Link caído"), ("circle-x", "Error al pagar")]
    nh = "".join(f'<div id="hk-n{i}" class="hnotif">{icon(ic, 50, "#fff", 2.6)}<span>{t}</span></div>'
                 for i, (ic, t) in enumerate(notifs))
    return f"""
<div id="hk-phone" class="device" style="left:{x}px;top:{y}px;width:{w}px;height:{h}px">
  <div class="screen">
    <div class="phead">{icon('bell-ring', 52, '#fca5a5', 2.4)}<span>Notificaciones</span><b id="hk-badge" class="pbadge">{roller('hk-cnt', 2, 60)}</b></div>
    <div class="hnotifs">{nh}</div>
  </div>
</div>"""


def d1_sin():
    tabs = "".join(f'<div id="d1s-tab{i}" class="btab">{icon("search", 40, "#64748b", 2.6)}</div>' for i in range(12))
    res = "".join(f'<div id="d1s-r{i}" class="res">{icon("circle-x", 54, RED, 2.6)}<span>No disponible</span></div>'
                  for i in range(3))
    return f"""
<div class="tabstrip">{tabs}</div>
<div id="d1s-load" class="loadrow">{icon('refresh-cw', 54, '#64748b', 2.6, 'id="d1s-spin"')}<span>Buscando…</span></div>
<div class="results">{res}</div>"""


GAMES = [("rb", "Roblox", "linear-gradient(135deg,#3f3f46,#111114)", ("roblox", 1)),
         ("ff", "Free Fire", "linear-gradient(135deg,#ea580c,#9d174d)", ("free", 1)),
         ("bs", "Brawl Stars", "linear-gradient(135deg,#7e22ce,#3b0a63)", ("brawl", 1)),
         ("mas", "+ muchos más", "linear-gradient(135deg,#0071CE,#003f73)", ("muchos", 1))]
STREAMS = [("nf", "Netflix", "linear-gradient(135deg,#dc2626,#5b0408)", ("netflix", 2)),
           ("sp", "Spotify", "linear-gradient(135deg,#15803d,#064e1f)", ("spotify", 1)),
           ("dp", "Disney+", "linear-gradient(135deg,#1e3a8a,#0b1640)", ("disney", 1)),
           ("pv", "Prime Video", "linear-gradient(135deg,#0369a1,#0b2f4f)", ("prime", 1)),
           ("pp", "Paramount+", "linear-gradient(135deg,#1d4ed8,#0a1f5c)", ("paramount", 1))]


def cards(prefix, items, wide_last):
    return "".join(
        f'<div id="{prefix}-{cid}" class="pcard{" wide" if wide_last and i == len(items) - 1 else ""}" style="background:{bg}"><span>{n}</span></div>'
        for i, (cid, n, bg, _) in enumerate(items))


def d1_con():
    return f"""
<div class="win-head"><img src="assets/logo-s.png" class="win-logo" alt=""/><span class="win-title">Samuel Store</span></div>
<div id="d1c-tab" class="tabpill">{icon('gamepad-2', 52, '#fff', 2.4)}<span>Videojuegos</span></div>
<div class="grid2">{cards('d1c', GAMES, False)}</div>"""


def d2_sin():
    return f"""
<div class="gchat">
  <div class="ghead">{icon('users', 54, '#fff', 2.4)}<span>Grupo · Amigos</span></div>
  <div class="gbody">
    <div id="d2s-out" class="bub out"><span id="d2s-out-t"></span></div>
    <div id="d2s-avs" class="avs"><i>?</i><i>?</i><i>?</i></div>
    <div id="d2s-seen" class="seen">Visto por todos</div>
  </div>
</div>
<div id="d2s-big" class="bigchip red">{icon('circle-x', 58, '#fff', 2.6)}<span>Sin respuesta</span></div>"""


def d2_con():
    return f"""
<div class="win-head"><div class="tile">{icon('tv', 58, '#fff', 2.4)}</div><span class="win-title">Streaming</span></div>
<div class="grid2 st">{cards('d2c', STREAMS, True)}</div>"""


def d3_sin():
    return f"""
<div class="center-col">
  <div id="d3s-hg" class="hg">{icon('hourglass', 230, '#94a3b8', 1.8)}</div>
  <div class="q">¿En qué va mi pedido?</div>
  <div class="ind"><div id="d3s-ind" class="ind-bar"></div></div>
  <div id="d3s-big" class="bigchip gray">{icon('circle-help', 58, '#fff', 2.6)}<span>Sin noticias</span></div>
</div>"""


def d3_con():
    steps = [("Pedido recibido", "revisas"), ("Pago verificado", "mis"), ("Entregado", "pedidos")]
    sh = "".join(f'<div id="d3c-s{i}" class="step"><div id="d3c-c{i}" class="sdot">{icon("check", 50, "#fff", 3.2)}</div><span>{t}</span></div>'
                 for i, (t, _) in enumerate(steps))
    return f"""
<div class="win-head"><div class="tile">{icon('package', 58, '#fff', 2.4)}</div><span id="d3c-title" class="win-title">Mis pedidos</span></div>
<div class="ocard"><span class="oname">Recarga · Free Fire</span>{sh}</div>"""


def d4_sin():
    return f"""
<div class="cal">
  <div id="d4s-calh" class="calh">Vence hoy</div>
  <div class="calb"><span class="calnum">30</span><svg id="d4s-x" class="calx" viewBox="0 0 400 300"><path id="d4s-x1" d="M60 40 L340 260" pathLength="1" stroke-dasharray="1 1" stroke-dashoffset="1"/><path id="d4s-x2" d="M340 40 L60 260" pathLength="1" stroke-dasharray="1 1" stroke-dashoffset="1"/></svg></div>
</div>
<div id="d4s-big" class="bigchip red">{icon('calendar-x', 58, '#fff', 2.6)}<span>Cuenta vencida</span></div>"""


def d4_con():
    return f"""
<div class="win-head"><div class="tile">{icon('tv', 58, '#fff', 2.4)}</div><span id="d4c-title" class="win-title">Mis suscripciones</span></div>
<div class="subrow"><span class="dot"></span><span>Netflix · 1 perfil</span></div>
<div id="d4c-count" class="countbox">{icon('calendar-check', 70, '#15803d', 2.2)}<span>Vence en</span>{roller('d4c-n', 1, 120, '#15803d')}<span id="d4c-dias">días</span></div>
<div id="d4c-btn" class="renew"><div id="d4c-fill" class="renew-fill"></div><span class="renew-in">{icon('refresh-cw', 56, '#fff', 2.6)}<span>Renovar</span></span></div>"""


def final_stage():
    cx = 1190
    return f"""
<div id="fin-addr" class="faddr" style="left:{cx - 470}px;top:{FIN_Y}px">{icon('globe', 60, '#0071CE', 2.4)}<span id="fin-url" class="url"></span><span id="fin-caret" class="caret"></span></div>
<div id="fin-wa" class="fwa" style="left:{cx - 470}px;top:{FIN_Y + 170}px">{icon('message-circle', 60, '#fff', 2.4)}<span>WhatsApp +502 3782 0004</span></div>
<img id="fin-logo" class="fin-logo" src="assets/logo-transparente.png" alt="Samuel Store" style="left:{cx - 320}px;top:{FIN_Y + 330}px;width:640px;height:459px"/>
<div id="fin-save" class="fsave" style="left:{cx + 330}px;top:{FIN_Y + 330}px">
  <svg viewBox="0 0 24 24" width="110" height="110" fill="none" stroke="#fff" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round">
    <path id="fin-save-p" d="m19 21-7-4-7 4V5a2 2 0 0 1 2-2h10a2 2 0 0 1 2 2v16z" fill="rgba(255,255,255,0)"/></svg></div>"""


def zones():
    return f"""
<div id="zone-sin" class="zone zsin" style="left:20px;top:180px;width:1040px;height:{FIN_Y - 400}px"></div>
<div id="zone-con" class="zone zcon" style="left:1320px;top:180px;width:1040px;height:{FIN_Y - 400}px"></div>
<div id="t-sin" class="ztitle tsin" style="left:{SINX - 400}px;top:200px">SIN</div>
<div id="t-con" class="ztitle tcon" style="left:{CONX - 400}px;top:200px">CON</div>"""


def hi_segments():
    px, py, pw, ph = HOOK_PHONE
    seg = {"hook-con": f"M{px + pw} {py + ph / 2} L{CONX - 220} {py + ph / 2}",
           "h-d1": f"M{px + pw / 2} {py + ph} L{px + pw / 2} {ROW[1] - 120} L{SINX} {ROW[1] - 120} L{SINX} {ROW[1]}"}
    for k in (1, 2, 3, 4):
        cy = ROW[k] + PH / 2
        seg[f"d{k}"] = f"M{SINX + PW / 2} {cy} L{CONX - PW / 2} {cy}"
        nxt = ROW[k + 1] if k < 4 else FIN_Y
        tx = SINX if k < 4 else 1190
        mid = ROW[k] + PH + (nxt - ROW[k] - PH) / 2
        seg[f"d{k}-n"] = f"M{CONX} {ROW[k] + PH} L{CONX} {mid} L{tx} {mid} L{tx} {nxt}"
    return seg


def particles():
    pts = [(260, 420), (1180, 1500), (2200, 600), (900, 3100), (2000, 3300), (300, 4600), (1200, 5000),
           (2250, 6100), (150, 6900), (1100, 7400), (2100, 8200), (300, 8400)]
    return "".join(
        f'<div id="gem{i}" class="float-gem" style="left:{x}px;top:{y}px">{icon("gem", 90, "#38bdf8", 1.6)}</div>'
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
    pop = lambda sel, t: tl.fromto(sel, t, 0.42, {"scale": 0, "rotation": -8, "opacity": 0},
                                   {"scale": 1, "rotation": 0, "opacity": 1}, "back.out(2)")
    grow = lambda sel, t: tl.fromto(sel, t, 0.5, {"scale": 0.6, "opacity": 0}, {"scale": 1, "opacity": 1}, "back.out(1.5)")

    # --- vida permanente
    a(f'breathe("#m", 0, {DUR});')
    a(f'breathe("#p", 0, {DUR});')
    a(f'blinkAll("#m", {json.dumps([1.1, 3.6, 6.2, 8.9, 11.6, 14.3, 17.1, 19.8, 22.6, 25.3, 28.1, 30.8, 33.5, 36.2, 38.9])});')
    a(f'blinkAll("#p", {json.dumps([2.2, 4.9, 7.5, 10.2, 13.0, 15.7, 18.5, 21.2, 24.0, 26.7, 29.5, 32.2, 34.9, 37.6])});')
    a(f"floatGems({DUR});")

    # --- GANCHO: móvil lleno de avisos rojos y el jugador agobiado
    tl.set("#world", 0, **cam(560, 980, 1.08))
    tl.to("#world", 0.0, 0.8, "power3.out", **cam(540, 960, 1.0))
    a('scared("#p", 0.12);')
    a('shake("#p", 0.12, 0.5, 10);')
    times = [P("comprar") + 0.05, P("recargas"), P("tiene"), P("caos")]
    for i, t in enumerate(times):
        tl.fromto(f"#hk-n{i}", t, 0.4, {"y": -160, "opacity": 0, "scale": 0.8}, {"y": 0, "opacity": 1, "scale": 1}, "back.out(1.8)")
    a(f'roll("#hk-cnt", 60, "00", "99", {P("comprar"):.3f}, {P("caos") - P("comprar") + 0.2:.3f});')
    tl.fromto("#hk-phone", P("caos"), 0.45, {"borderColor": "#1e293b"}, {"borderColor": RED}, "power1.out")
    a(f'shake("#hk-phone", {P("caos"):.3f}, 0.5, 16);')

    # «Mira la diferencia»: se aleja y aparece el lado CON con la mascota
    t_mira = P("mira")
    tl.to("#world", t_mira, 0.8, "power2.inOut", **cam(1190, 1000, 0.42))
    tl.fromto("#zone-sin", t_mira, 0.5, {"opacity": 0}, {"opacity": 1}, "power1.out")
    tl.fromto("#t-sin", t_mira + 0.1, 0.45, {"scale": 0.4, "opacity": 0}, {"scale": 1, "opacity": 1}, "back.out(2)")
    tl.fromto("#zone-con", P("diferencia"), 0.5, {"opacity": 0}, {"opacity": 1}, "power1.out")
    tl.fromto("#t-con", P("diferencia"), 0.45, {"scale": 0.4, "opacity": 0}, {"scale": 1, "opacity": 1}, "back.out(2)")
    draw("hook-con", t_mira + 0.2, 0.6)
    tl.set("#m", 0, x=700)
    tl.to("#m", t_mira + 0.1, 0.8, "power2.out", x=0)
    a(f'run("#m", {t_mira + 0.1:.3f}, {t_mira + 0.85:.3f});')
    a(f'brake("#m", {t_mira + 0.9:.3f});')
    a(f'thumbsUp("#m", {E("diferencia") - 0.05:.3f}, 0.7);')

    # --- DUELOS
    def hop(k):
        """Al acabar un duelo: se aleja para verlo entero y baja al siguiente lado SIN."""
        t_next = P("sin", k)
        t0 = t_next - 0.6
        prev_cy = ROW[k - 1] + PH / 2
        tl.to("#world", t0, 0.35, "power2.inOut", **cam(1190, prev_cy, 0.42))
        tl.to("#world", t0 + 0.35, 0.5, "power2.inOut", **cam(SINX, ROW[k] + PH / 2, 0.95))
        a(f'travelBlur({t0 + 0.3:.3f}, 0.5);')
        draw(f"d{k - 1}-n", t0 + 0.2, 0.6)

    def cross(k, t):
        tl.to("#world", t - 0.2, 0.6, "power2.inOut", **cam(CONX, ROW[k] + PH / 2, 0.95))
        a(f'travelBlur({t - 0.2:.3f}, 0.6);')
        draw(f"d{k}", t - 0.2, 0.5)

    # Duelo 1 · juegos
    t_s1 = P("sin", 1)
    tl.to("#world", t_s1 - 0.15, 0.75, "power2.inOut", **cam(SINX, ROW[1] + PH / 2, 0.95))
    a(f'travelBlur({t_s1 - 0.15:.3f}, 0.75);')
    draw("h-d1", t_s1 - 0.15, 0.6)
    # los personajes esperan en el escenario final (fuera de cuadro durante los duelos)
    tl.set("#m", t_s1 + 0.5, **actor_xy(FIN_MASC, MASC_FEET), scale=0.72)
    tl.set("#p", t_s1 + 0.5, **actor_xy(FIN_PLAYER, PLAYER_FEET), scale=0.72)
    a(f'happy("#p", {t_s1 + 0.5:.3f});')
    grow("#d1s", t_s1)
    n = 12
    t_a, t_b = P("buscas"), P("sitios") + 0.2
    for i in range(n):
        tl.fromto(f"#d1s-tab{i}", t_a + (t_b - t_a) * i / n, 0.2, {"scale": 0, "opacity": 0}, {"scale": 1, "opacity": 1}, "back.out(2.5)")
    tl.fromto("#d1s-spin", t_a, t_b - t_a + 1.0, {"rotation": 0}, {"rotation": 720}, "none")
    for i in range(3):
        tl.fromto(f"#d1s-r{i}", P("mil") + 0.12 * i, 0.35, {"x": -60, "opacity": 0}, {"x": 0, "opacity": 1}, "back.out(2)")
    a(f'shake("#d1s", {P("sitios"):.3f}, 0.4, 12);')
    t_c1 = P("con", 1)
    cross(1, t_c1)
    grow("#d1c", t_c1)
    tl.fromto("#d1c-tab", P("están"), 0.35, {"scale": 0.7, "opacity": 0}, {"scale": 1, "opacity": 1}, "back.out(2)")
    tl.fromto("#d1c", P("una"), 0.5, {"boxShadow": "0 0 0 0 rgba(34,197,94,0)"}, {"boxShadow": "0 0 0 34px rgba(34,197,94,.35)"}, "power2.out")
    for cid, _, _, w in GAMES:
        pop(f"#d1c-{cid}", P(*w))

    # Duelo 2 · streaming
    hop(2)
    grow("#d2s", P("sin", 2))
    tl.fromto("#d2s-out", P("preguntas"), 0.3, {"scale": 0.6, "opacity": 0}, {"scale": 1, "opacity": 1}, "back.out(2)")
    a(f'typeText("#d2s-out-t", "¿Alguien vende Netflix?", {P("preguntas") + 0.05:.3f}, {E("netflix", 1) - 0.05:.3f});')
    tl.fromto("#d2s-avs", P("todos"), 0.35, {"y": 30, "opacity": 0}, {"y": 0, "opacity": 1}, "back.out(2)")
    tl.fromto("#d2s-seen", P("quien"), 0.3, {"opacity": 0}, {"opacity": 1}, "power1.out")
    tl.fromto("#d2s-big", E("netflix", 1) - 0.1, 0.4, {"scale": 0, "opacity": 0, "rotation": -10}, {"scale": 1, "opacity": 1, "rotation": -3}, "back.out(2.4)")
    t_c2 = P("con", 2)
    cross(2, t_c2)
    grow("#d2c", t_c2)
    for cid, _, _, w in STREAMS:
        pop(f"#d2c-{cid}", P(*w))

    # Duelo 3 · pedidos
    hop(3)
    grow("#d3s", P("sin", 3))
    tl.fromto("#d3s-hg", P("sin", 3), P("pedido") - P("sin", 3) + 1.2, {"rotation": 0}, {"rotation": 540}, "power1.inOut")
    tl.fromto("#d3s-ind", P("sabes"), 1.4, {"x": -400}, {"x": 900}, "power1.inOut")
    tl.fromto("#d3s-big", P("pedido"), 0.4, {"scale": 0, "opacity": 0, "backgroundColor": "#475569"},
              {"scale": 1, "opacity": 1, "backgroundColor": "#475569"}, "back.out(2.4)")
    tl.to("#d3s-big", P("pedido") + 0.4, 0.3, "power1.out", backgroundColor="#b91c1c")
    t_c3 = P("con", 3)
    cross(3, t_c3)
    grow("#d3c", t_c3)
    for i, w in enumerate((("revisas", 1), ("mis", 1), ("pedidos", 1))):
        t = P(*w)
        tl.fromto(f"#d3c-s{i}", t, 0.3, {"x": -50, "opacity": 0}, {"x": 0, "opacity": 1}, "back.out(2)")
        tl.fromto(f"#d3c-c{i}", t + 0.1, 0.35, {"backgroundColor": "#cbd5e1", "scale": 0.6}, {"backgroundColor": "#15803d", "scale": 1}, "back.out(2.5)")
    tl.fromto("#d3c-title", P("mis", 1), 0.4, {"color": "#0b0e14"}, {"color": "#0071CE"}, "power1.out")

    # Duelo 4 · renovación (clímax)
    hop(4)
    grow("#d4s", P("sin", 4))
    tl.fromto("#d4s-calh", P("vence"), 0.35, {"backgroundColor": "#475569"}, {"backgroundColor": "#b91c1c"}, "power1.out")
    tl.fromto("#d4s-x1", P("enteras") - 0.25, 0.22, {"strokeDashoffset": 1}, {"strokeDashoffset": 0}, "power2.in")
    tl.fromto("#d4s-x2", P("enteras") - 0.03, 0.22, {"strokeDashoffset": 1}, {"strokeDashoffset": 0}, "power2.in")
    tl.fromto("#d4s-big", P("enteras") + 0.15, 0.4, {"scale": 0, "opacity": 0, "rotation": -10}, {"scale": 1, "opacity": 1, "rotation": -3}, "back.out(2.4)")
    a(f'shake("#d4s", {P("enteras") + 0.15:.3f}, 0.4, 12);')
    t_c4 = P("con", 4)
    cross(4, t_c4)
    grow("#d4c", t_c4)
    x4, y4 = CONX - PW / 2, ROW[4]
    bx, by = CONX, y4 + 675
    tl.set("#cursor", t_c4, x=x4 + 860, y=y4 + 1000, opacity=0)
    tl.to("#cursor", t_c4 + 0.1, 0.2, "power1.out", opacity=1)
    t_ren = P("renuevas")
    a(f"click({t_c4 + 0.15:.3f}, {t_ren:.3f}, {bx - 20}, {by - 10});")
    tl.fromto("#d4c-fill", t_ren, 0.3, {"scaleX": 0}, {"scaleX": 1}, "power2.out")
    tl.to("#d4c", t_ren, 0.08, "power2.out", scale=1.05)
    tl.to("#d4c", t_ren + 0.08, 0.5, "elastic.out(1,0.45)", scale=1)
    tl.fromto("#d4c-ring", t_ren, 0.8, {"scale": 0.5, "opacity": 0.9}, {"scale": 1.5, "opacity": 0, "immediateRender": False}, "power2.out")
    tl.fromto("#d4c-title", P("mis", 2), 0.4, {"color": "#0b0e14"}, {"color": "#0071CE"}, "power1.out")
    tl.fromto("#d4c-count", P("cinco"), 0.35, {"scale": 0.7, "opacity": 0}, {"scale": 1, "opacity": 1}, "back.out(2)")
    a(f'roll("#d4c-n", 120, "0", "5", {P("cinco") - 0.3:.3f}, 0.3);')
    tl.add(f'tl.fromTo("#d4c-n-0", {{y: -600}}, {{y: -120, duration: {max(0.3, P("antes") - P("un")):.3f}, ease: "power2.inOut", immediateRender: false}}, {P("un"):.3f});')
    tl.to("#cursor", P("antes"), 0.2, "power1.in", opacity=0)
    tl.set("#d4c-dias", P("antes") + 0.05, textContent="día")

    # --- FINAL: se aleja al mundo entero, todo lo SIN se vuelve CON, y entra al escenario final
    t_en = P("entra") - 0.25
    tl.to("#world", t_en, min(0.6, P("samuelstore") - 0.1 - t_en), "power2.inOut", **cam(1190, 4600, 0.115))
    t_conv = t_en + 0.35
    tl.to("#zone-sin", t_conv, 0.5, "power1.out", backgroundColor="rgba(34,197,94,.07)", borderColor="rgba(34,197,94,.45)")
    tl.to(".panel.sin", t_conv, 0.5, "power1.out", borderColor=GREEN, backgroundColor="#f0fdf4")
    tl.to(".pchip.sin", t_conv, 0.5, "power1.out", backgroundColor="#15803d")
    for k in (1, 2, 3, 4):
        tl.set(f"#d{k}s-chip-t", t_conv + 0.2, textContent="CON Samuel Store")
    tl.set("#t-sin", t_conv + 0.2, textContent="CON")
    tl.to("#t-sin", t_conv, 0.5, "power1.out", color=GREEN)
    draw("d4-n", t_en, 0.6)
    t_sa = P("samuelstore")
    tl.to("#world", t_sa - 0.05, 0.6, "power3.inOut", **cam(1190, FIN_Y + 570, 0.86))
    a(f'travelBlur({t_sa - 0.05:.3f}, 0.6);')
    tl.fromto("#fin-addr", t_sa + 0.2, 0.4, {"scale": 0.7, "opacity": 0}, {"scale": 1, "opacity": 1}, "back.out(2)")
    a(f'blinkCaret("#fin-caret", {t_sa + 0.25:.3f}, {E("online") + 0.6:.3f});')
    a(f'typeText("#fin-url", "samuelstore", {t_sa + 0.3:.3f}, {P("punto") + 0.1:.3f});')
    tl.set("#fin-url", P("online"), textContent="samuelstore.on")
    tl.set("#fin-url", P("online") + 0.12, textContent="samuelstore.onli")
    tl.set("#fin-url", P("online") + 0.24, textContent="samuelstore.online")
    tl.fromto("#fin-logo", t_sa + 0.45, 0.5, {"scale": 1.6, "opacity": 0, "y": -150}, {"scale": 1, "opacity": 1, "y": 0}, "power4.in")
    tl.fromto("#fin-wa", P("dudas"), 0.4, {"y": -60, "opacity": 0}, {"y": 0, "opacity": 1}, "back.out(2)")
    tl.fromto("#fin-wa", P("whatsapp"), 0.45, {"scale": 1.12}, {"scale": 1}, "elastic.out(1,0.5)")
    a(f'point("#m", {P("escribenos"):.3f}, 0.8);')
    t_g = P("guarda")
    tl.fromto("#fin-save", t_g, 0.4, {"scale": 0, "opacity": 0, "rotation": -20}, {"scale": 1, "opacity": 1, "rotation": 0}, "back.out(2.4)")
    tl.to("#fin-save-p", t_g + 0.3, 0.4, "power2.out", attr={"fill": "rgba(255,255,255,1)"})
    a(f'thumbsUp("#m", {P("video"):.3f}, 1.0);')
    tl.to("#p .hood", P("proxima"), 0.5, "power1.inOut", attr={"fill": BLUE_DK})
    a(f'celebrate("#p", {P("recarga"):.3f}, {actor_xy(FIN_PLAYER, PLAYER_FEET)["y"]});')
    a(f'celebrate("#m", {P("recarga") + 0.12:.3f}, {actor_xy(FIN_MASC, MASC_FEET)["y"]});')

    return "\n    ".join(tl.lines)


def world_html():
    return f"""
<div id="grid" class="grid"></div>
<div id="world" class="world" style="width:{WORLD_W}px;height:{WORLD_H}px">
  {zones()}
  {particles()}
  <svg class="paths" width="{WORLD_W}" height="{WORLD_H}" viewBox="0 0 {WORLD_W} {WORLD_H}">
    {"".join(f'<path id="hi-{k}" d="{d}" pathLength="1" stroke="{BLUE}" stroke-width="22" fill="none" stroke-linecap="butt" stroke-dasharray="1 1" stroke-dashoffset="1"/>' for k, d in hi_segments().items())}
  </svg>
  {hook_phone()}
  {panel("d1s", "sin", 1, d1_sin())}
  {panel("d1c", "con", 1, d1_con())}
  {panel("d2s", "sin", 2, d2_sin())}
  {panel("d2c", "con", 2, d2_con())}
  {panel("d3s", "sin", 3, d3_sin())}
  {panel("d3c", "con", 3, d3_con())}
  {panel("d4s", "sin", 4, d4_sin())}
  <div id="d4c-ring" class="ring" style="left:{CONX - 700}px;top:{ROW[4] + PH / 2 - 700}px"></div>
  {panel("d4c", "con", 4, d4_con())}
  {final_stage()}
  <div id="p" class="actor" style="left:{PLAYER_FEET[0] - 150}px;top:{PLAYER_FEET[1] - 500}px">{amigo('p')}</div>
  <div id="m" class="actor" style="left:{MASC_FEET[0] - 150}px;top:{MASC_FEET[1] - 500}px">{mascota('m')}</div>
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
.rig {{ overflow:visible; filter:drop-shadow(0 0 22px rgba(0,163,255,.45)); }}
.zone {{ position:absolute; border-radius:70px; opacity:0; }}
.zsin {{ background:rgba(239,68,68,.06); border:6px solid rgba(239,68,68,.35); }}
.zcon {{ background:rgba(34,197,94,.06); border:6px solid rgba(34,197,94,.40); }}
.ztitle {{ position:absolute; width:800px; text-align:center; font-weight:900; font-size:230px; line-height:1; letter-spacing:.04em; opacity:0; }}
.tsin {{ color:{RED}; }} .tcon {{ color:{GREEN}; }}
.device {{ position:absolute; border-radius:64px; background:#0b0e14; border:16px solid #1e293b;
  box-shadow:0 0 0 4px #334155, 0 30px 80px rgba(0,0,0,.6), 0 0 60px rgba(239,68,68,.25); overflow:hidden; }}
.screen {{ position:absolute; inset:0; padding:34px 24px; background:linear-gradient(180deg,#1a0f14,#0b0e14); }}
.phead {{ display:flex; align-items:center; gap:14px; font-weight:900; font-size:48px; color:#fff; }}
.pbadge {{ margin-left:auto; background:{RED}; border-radius:36px; padding:4px 16px; display:flex; color:#fff; }}
.hnotifs {{ margin-top:30px; display:flex; flex-direction:column; gap:20px; }}
.hnotif {{ height:130px; border-radius:30px; background:#7f1d1d; border:4px solid {RED}; display:flex; align-items:center; gap:16px;
  padding:0 22px; font-weight:900; font-size:46px; color:#fff; opacity:0; white-space:nowrap; }}
.panel {{ position:absolute; border-radius:46px; padding:30px 36px; opacity:0;
  box-shadow:0 40px 120px rgba(0,0,0,.55); }}
.panel.sin {{ background:#fff5f5; border:10px solid {RED}; }}
.panel.con {{ background:#ffffff; border:10px solid {GREEN}; }}
.pchip {{ display:inline-flex; align-items:center; gap:12px; height:92px; padding:0 30px; border-radius:999px;
  font-weight:900; font-size:50px; color:#fff; }}
.pchip.sin {{ background:#b91c1c; }} .pchip.con {{ background:#15803d; }}
.pbody {{ margin-top:30px; }}
.win-head {{ display:flex; align-items:center; gap:18px; height:96px; }}
.win-logo {{ height:70px; width:auto; filter:brightness(.9); }}
.win-title {{ font-weight:900; font-size:56px; color:#0b0e14; }}
.tile {{ width:96px; height:96px; border-radius:28px; background:{BLUE_DK}; display:flex; align-items:center; justify-content:center; }}
.tabstrip {{ display:grid; grid-template-columns:repeat(6, 1fr); gap:12px; }}
.btab {{ height:76px; border-radius:18px 18px 8px 8px; background:#e2e8f0; display:flex; align-items:center; justify-content:center; opacity:0; }}
.loadrow {{ margin-top:30px; height:100px; display:flex; align-items:center; gap:18px; font-weight:900; font-size:52px; color:#475569; }}
.results {{ margin-top:20px; display:flex; flex-direction:column; gap:18px; }}
.res {{ height:120px; border-radius:28px; background:#fee2e2; display:flex; align-items:center; gap:18px; padding:0 28px;
  font-weight:900; font-size:52px; color:#7f1d1d; opacity:0; }}
.tabpill {{ margin-top:22px; height:104px; width:470px; border-radius:52px; background:{BLUE_DK}; display:flex; align-items:center;
  justify-content:center; gap:16px; font-weight:900; font-size:52px; color:#fff; opacity:0; }}
.grid2 {{ margin-top:30px; display:grid; grid-template-columns:1fr 1fr; gap:18px; }}
.grid2.st {{ margin-top:24px; }}
.pcard {{ height:150px; border-radius:28px; display:flex; align-items:center; padding:0 26px; color:#fff; font-weight:900;
  font-size:50px; white-space:nowrap; opacity:0; box-shadow:0 10px 24px rgba(0,0,0,.18); }}
.grid2.st .pcard {{ height:132px; }}
.pcard.wide {{ grid-column:span 2; }}
.gchat {{ border-radius:30px; overflow:hidden; background:#e9efe9; }}
.ghead {{ height:110px; background:#334155; display:flex; align-items:center; gap:18px; padding:0 30px; font-weight:900; font-size:52px; color:#fff; }}
.gbody {{ padding:30px; display:flex; flex-direction:column; gap:22px; min-height:330px; }}
.bub {{ max-width:760px; padding:22px 30px; border-radius:30px; font-weight:800; font-size:52px; color:#0b0e14; opacity:0; min-height:110px; }}
.out {{ align-self:flex-end; background:#d4f8c8; border-bottom-right-radius:8px; }}
.avs {{ display:flex; gap:14px; opacity:0; }}
.avs i {{ width:84px; height:84px; border-radius:50%; background:#64748b; color:#fff; font-style:normal; font-weight:900; font-size:52px;
  display:flex; align-items:center; justify-content:center; }}
.seen {{ align-self:flex-end; font-weight:800; font-size:46px; color:#64748b; opacity:0; }}
.bigchip {{ margin-top:30px; display:inline-flex; align-items:center; gap:16px; padding:22px 36px; border-radius:999px; font-weight:900;
  font-size:58px; color:#fff; opacity:0; }}
.bigchip.red {{ background:#b91c1c; }} .bigchip.gray {{ background:#475569; }}
.center-col {{ display:flex; flex-direction:column; align-items:center; gap:26px; }}
.hg {{ width:240px; height:240px; display:flex; align-items:center; justify-content:center; }}
.q {{ font-weight:900; font-size:60px; color:#0b0e14; text-align:center; }}
.ind {{ width:100%; height:34px; border-radius:17px; background:#e2e8f0; overflow:hidden; }}
.ind-bar {{ width:300px; height:100%; border-radius:17px; background:#94a3b8; }}
.ocard {{ margin-top:30px; border-radius:30px; border:5px solid #e2e8f0; padding:28px 30px; display:flex; flex-direction:column; gap:26px; }}
.oname {{ font-weight:900; font-size:54px; color:#0b0e14; }}
.step {{ display:flex; align-items:center; gap:22px; font-weight:900; font-size:54px; color:#0b0e14; opacity:0; }}
.sdot {{ width:96px; height:96px; border-radius:50%; background:#cbd5e1; display:flex; align-items:center; justify-content:center; }}
.cal {{ border-radius:34px; overflow:hidden; border:6px solid #e2e8f0; background:#fff; }}
.calh {{ height:120px; background:#475569; color:#fff; font-weight:900; font-size:60px; display:flex; align-items:center; justify-content:center; }}
.calb {{ position:relative; height:330px; display:flex; align-items:center; justify-content:center; }}
.calnum {{ font-weight:900; font-size:240px; color:#0b0e14; line-height:1; }}
.calx {{ position:absolute; left:50%; top:50%; width:400px; height:300px; margin:-150px 0 0 -200px; overflow:visible; }}
.calx path {{ stroke:{RED}; stroke-width:34; stroke-linecap:butt; fill:none; }}
.subrow {{ margin-top:18px; height:80px; display:flex; align-items:center; gap:16px; font-weight:800; font-size:52px; color:#0b0e14; }}
.dot {{ width:24px; height:24px; border-radius:50%; background:#e50914; }}
.countbox {{ margin-top:24px; height:200px; border-radius:30px; background:#dcfce7; display:flex; align-items:center; gap:20px; padding:0 30px;
  font-weight:900; font-size:56px; color:#14532d; opacity:0; }}
.roller {{ display:inline-flex; overflow:hidden; font-weight:900; font-variant-numeric:tabular-nums; line-height:1; }}
.rcol {{ display:flex; flex-direction:column; text-align:center; }}
.renew {{ position:relative; margin-top:30px; height:130px; border-radius:34px; background:#64748b; overflow:hidden; }}
.renew-fill {{ position:absolute; inset:0; background:#15803d; transform-origin:0 50%; }}
.renew-in {{ position:absolute; inset:0; display:flex; align-items:center; justify-content:center; gap:18px; font-weight:900; font-size:60px; color:#fff; }}
.ring {{ position:absolute; width:1400px; height:1400px; border-radius:50%; border:46px solid {GREEN}; opacity:0; }}
.faddr {{ position:absolute; width:940px; height:130px; border-radius:65px; background:#eef2f7; display:flex; align-items:center; gap:18px;
  padding:0 36px; opacity:0; box-shadow:0 20px 60px rgba(0,0,0,.45); }}
.url {{ font-weight:900; font-size:60px; color:#0b0e14; white-space:nowrap; }}
.caret {{ width:6px; height:64px; background:{BLUE}; margin-left:6px; opacity:0; }}
.fwa {{ position:absolute; width:940px; height:120px; border-radius:60px; background:#0e7a43; display:flex; align-items:center; justify-content:center;
  gap:18px; font-weight:900; font-size:56px; color:#fff; opacity:0; }}
.fin-logo {{ position:absolute; opacity:0; }}
.fsave {{ position:absolute; width:150px; height:150px; border-radius:50%; background:{BLUE_DK}; display:flex; align-items:center;
  justify-content:center; opacity:0; box-shadow:0 0 40px rgba(0,163,255,.6); }}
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
    "sin", "con", "caos", "diferencia", "juegos", "pantalla", "roblox", "freefire", "brawlstars", "netflix", "spotify",
    "disney", "primevideo", "paramount", "pedido", "pedidos", "vence", "renuevas", "cinco", "samuelstoreonline",
    "whatsapp", "guarda", "recarga", "sitios", "todos",
}
# Varias palabras habladas -> un solo bloque de subtítulo, con su nombre comercial
DISPLAY_MERGE = [
    (["samuelstore", "punto", "online"], "samuelstore.online"),
    (["free", "fire"], "Free Fire"), (["brawl", "stars"], "Brawl Stars"), (["prime", "video"], "Prime Video"),
    (["disney"], "Disney+"), (["paramount"], "Paramount+"),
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
            cls = ("cw key" + (" kred" if w["norm"] == "sin" else " kgreen" if w["norm"] == "con" else "")) if is_key else "cw"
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
.key.kred {{ background:#b91c1c; box-shadow:0 8px 24px rgba(239,68,68,.45); }}
.key.kgreen {{ background:#15803d; box-shadow:0 8px 24px rgba(34,197,94,.45); }}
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
    for t in (P("comprar") + 0.05, P("recargas"), P("tiene"), P("caos")):
        add("error", t, 0.14)
    add("glitch-1", P("caos"), 0.18)
    add("whoosh", P("mira"), 0.35)
    add("whoosh-short", P("mira") + 0.1, 0.25)
    add("pop", P("diferencia"), 0.3)
    add("sparkle", E("diferencia"), 0.2)
    for k in (1, 2, 3, 4):
        add("whoosh", P("sin", k) - (0.15 if k == 1 else 0.5), 0.33)
        add("error", P("sin", k) + 0.1, 0.12)
        add("whoosh-short", P("con", k) - 0.2, 0.3)
        add("chime", P("con", k) + 0.05, 0.22)
    add("typing", P("buscas"), 0.2, P("sitios") + 0.2 - P("buscas"))
    add("error", P("mil"), 0.16)
    for _, _, _, w in GAMES:
        add("pop", P(*w), 0.24)
    add("typing", P("preguntas") + 0.05, 0.25, E("netflix", 1) - P("preguntas") - 0.1)
    add("error", E("netflix", 1) - 0.1, 0.18)
    for _, _, _, w in STREAMS:
        add("pop", P(*w), 0.24)
    add("error", P("pedido") + 0.4, 0.16)
    for w in ("revisas", "mis", "pedidos"):
        add("pop", P(w), 0.24)
    add("glitch-2", P("enteras") - 0.25, 0.14)
    add("click", P("renuevas"), 0.5)
    add("impact-bass-1", P("renuevas"), 0.55)
    add("sparkle", P("renuevas") + 0.1, 0.25)
    add("ping", P("cinco"), 0.22)
    add("whoosh-cinematic", P("entra"), 0.3)
    add("sparkle", P("entra") + 0.4, 0.25)
    add("whoosh", P("samuelstore") - 0.05, 0.3)
    add("typing", P("samuelstore") + 0.3, 0.25, E("online") - P("samuelstore"))
    add("impact-bass-2", P("samuelstore") + 0.9, 0.4)
    add("notification", P("dudas"), 0.25)
    add("pop", P("whatsapp"), 0.25)
    add("pop", P("guarda"), 0.28)
    add("chime", P("guarda") + 0.3, 0.28)
    add("sparkle", P("recarga"), 0.25)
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
