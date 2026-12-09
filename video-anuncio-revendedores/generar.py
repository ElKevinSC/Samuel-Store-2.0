#!/usr/bin/env python3
"""Generador del anuncio para revendedores: recargas de juegos + cuentas de streaming (≈ 1 minuto).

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
# Un único lienzo: gancho (móvil lleno de comprobantes -> «Mi saldo»), logo, nodos 1-5 con sus pantallas y final.
GOLD = "#F5B301"
GOLD_DK = "#1f1300"
WORLD_W, WORLD_H = 2600, 13400
HOOK_PHONE = (420, 560, 600, 860)
PLAYER_FEET = (205, 1420)
LOGO = (1150, 420, 860, 616)
MASC_FEET = (2280, 1420)
NODE_R = 170
NODES = {1: (540, 1980), 2: (2060, 1980), 3: (540, 4500), 4: (2060, 4500), 5: (540, 7020), 6: (2060, 7020), 7: (1300, 9540)}
S = {1: (70, 2650, 940, 900), 2: (1590, 2650, 940, 1000), 3: (70, 5170, 940, 1120), 4: (1590, 5170, 940, 960),
     5: (70, 7690, 940, 760), 6: (1590, 7690, 940, 1120), 7: (830, 10210, 940, 820)}
NODE_TXT = {k: str(k) for k in range(1, 8)}
FIN_Y = 11450
FIN_CX = 1300
FIN_PLAYER = (900, 12890)
FIN_MASC = (1700, 12890)


def cam(cx, cy, s):
    return dict(x=round(540 - cx * s, 1), y=round(CY - cy * s, 1), scale=s)


def scen(k):
    x, y, w, h = S[k]
    return x + w / 2, y + h / 2


def actor_xy(feet, base_feet):
    return dict(x=feet[0] - base_feet[0], y=feet[1] - base_feet[1])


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


def head(ic, title, tid="", gold=False):
    return (f'<div class="win-head"><div class="tile{" gold" if gold else ""}">{icon(ic, 58, GOLD_DK if gold else "#fff", 2.4)}</div>'
            f'<span {tid} class="win-title">{title}</span></div>')


def hook_phone():
    x, y, w_, h = HOOK_PHONE
    msgs = ["¿Me pasas diamantes?", "¿Tienes Netflix?", "¿Me vendes Roblox?"]
    mh = "".join(f'<div id="hk-m{i}" class="hbub">{t}</div>' for i, t in enumerate(msgs))
    return f"""
<div id="hk-phone" class="device" style="left:{x}px;top:{y}px;width:{w_}px;height:{h}px">
  <div class="screen">
    <div class="phead">{icon('message-circle', 52, '#86efac', 2.4)}<span>Mensajes</span><b class="pbadge">{roller('hk-cnt', 2, 60)}</b></div>
    <div class="hbubs">{mh}</div>
  </div>
</div>"""


def hub():
    lx, ly, lw, lh = LOGO
    return f"""
<div id="hub-ring" class="ring gold" style="left:{lx + lw / 2 - 700}px;top:{ly + lh / 2 - 700}px"></div>
<img id="hub-logo" class="logo-img" src="assets/logo-transparente.png" alt="Samuel Store" style="left:{lx}px;top:{ly}px;width:{lw}px;height:{lh}px"/>
<div id="hub-badge" class="rbadge" style="left:{lx + 60}px;top:{ly + lh + 20}px;width:{lw - 120}px;height:120px">{icon('crown', 64, GOLD_DK, 2.6)}<span>REVENDEDOR</span></div>"""


def nodes_html():
    return "".join(
        f'<div id="node{n}" class="node" style="left:{cx - NODE_R}px;top:{cy - NODE_R}px;width:{2 * NODE_R}px;height:{2 * NODE_R}px">'
        f'<div id="node{n}-fill" class="node-fill"></div><span class="node-num">{NODE_TXT[n]}</span></div>'
        for n, (cx, cy) in NODES.items())


CAT = [("ff", "Free Fire", "linear-gradient(135deg,#ea580c,#9d174d)"), ("rb", "Roblox", "linear-gradient(135deg,#3f3f46,#111114)"),
       ("bs", "Brawl Stars", "linear-gradient(135deg,#7e22ce,#3b0a63)"), ("cr", "Clash Royale", "linear-gradient(135deg,#1d4ed8,#0c2a6b)")]


STREAMS = [("nf", "Netflix", "linear-gradient(135deg,#dc2626,#5b0408)", ("netflix", 2, 0)),
           ("dp", "Disney+", "linear-gradient(135deg,#1e3a8a,#0b1640)", ("disney", 2, 0)),
           ("pv", "Prime Video", "linear-gradient(135deg,#0369a1,#0b2f4f)", ("muchas", 1, 0)),
           ("hb", "HBO Max", "linear-gradient(135deg,#6d28d9,#2e1065)", ("muchas", 1, 0.15)),
           ("sp", "Spotify", "linear-gradient(135deg,#15803d,#064e1f)", ("muchas", 1, 0.3)),
           ("yt", "YouTube", "linear-gradient(135deg,#b91c1c,#450a0a)", ("muchas", 1, 0.45))]


GAMES = [("ff", "Free Fire", "linear-gradient(135deg,#ea580c,#9d174d)"), ("rb", "Roblox", "linear-gradient(135deg,#3f3f46,#111114)"),
         ("bs", "Brawl Stars", "linear-gradient(135deg,#7e22ce,#3b0a63)"), ("cr", "Clash Royale", "linear-gradient(135deg,#1d4ed8,#0c2a6b)")]
STREAMS = [("nf", "Netflix", "linear-gradient(135deg,#dc2626,#5b0408)", ("netflix", 2, 0)),
           ("dp", "Disney+", "linear-gradient(135deg,#1e3a8a,#0b1640)", ("disney", 1, 0)),
           ("pv", "Prime Video", "linear-gradient(135deg,#0369a1,#0b2f4f)", ("muchas", 1, 0)),
           ("hb", "HBO Max", "linear-gradient(135deg,#6d28d9,#2e1065)", ("muchas", 1, 0.15)),
           ("sp", "Spotify", "linear-gradient(135deg,#15803d,#064e1f)", ("muchas", 1, 0.3)),
           ("yt", "YouTube", "linear-gradient(135deg,#b91c1c,#450a0a)", ("muchas", 1, 0.45))]


def cards(prefix, items, extra_cls=""):
    return "".join(
        f'<div id="{prefix}-{it[0]}" class="ccard {extra_cls}" style="background:{it[2]}"><span class="cname">{it[1]}</span>'
        f'<div id="{prefix}-{it[0]}-tag" class="ctag"><span id="{prefix}-{it[0]}-tag-t">Normal</span></div></div>' for it in items)


def s1():
    return win("s1", 1, f"""
{head('gamepad-2', 'Recargas de juegos')}
<div class="cgrid">{cards('s1', GAMES)}</div>
<div id="s1-chip" class="schip">{icon('zap', 50, '#14532d', 2.6)}<span>Tú vendes · nosotros recargamos</span></div>""")


def s2():
    return win("s2", 2, f"""
{head('tv', 'Streaming')}
<div class="cgrid">{cards('s2', STREAMS, 'sc')}</div>
<div id="s2-chip" class="schip">{icon('smartphone', 50, '#14532d', 2.6)}<span>1 perfil = 1 dispositivo</span></div>""")


def s3():
    fields = [("mail", "Correo"), ("lock", "Contraseña"), ("user", "Perfil"), ("key-round", "PIN")]
    fh = "".join(f'<div class="field on">{icon(ic, 50, "#0071CE", 2.4)}<span>{t}</span></div>' for ic, t in fields)
    return win("s3", 3, f"""
{head('wallet', 'Mi saldo', gold=True)}
<div id="s3-wallet" class="actbox gold">{icon('wallet', 60, GOLD_DK, 2.4)}<span>Saldo disponible</span><b>Q{roller('s3-n', 3, 80, GOLD_DK)}</b></div>
<div id="s3-pay" class="bigbtn gold"><span class="bb-in">{icon('wallet', 60, GOLD_DK, 2.6)}<span>Pagar con saldo</span></span></div>
<div id="s3-chip" class="schip">{icon('circle-check', 50, '#14532d', 2.6)}<span>Sin comprobante · al instante</span></div>
<div id="s3-card" class="subcard"><div class="sc-top">{icon('tv', 50, '#0b0e14', 2.4)}<span>Mis suscripciones</span></div>
  <div class="fields">{fh}</div></div>""")


def s4():
    fields = [("mail", "Correo", "correo"), ("lock", "Contraseña", "contrasena"), ("user", "Perfil", "perfil"), ("key-round", "PIN", "pin")]
    fh = "".join(f'<div id="s4-f-{k}" class="field">{icon(ic, 50, "#0071CE", 2.4)}<span>{t}</span><b class="mask">••••</b></div>'
                 for ic, t, k in fields)
    return win("s4", 4, f"""
{head('tv', 'Netflix · 1 perfil')}
<div class="fields big">{fh}</div>
<div class="btnrow"><div id="s4-copy" class="minibtn blue">{icon('copy', 50, '#fff', 2.6)}<span id="s4-copy-t">Copiar</span></div>
  <div id="s4-wa" class="minibtn green">{icon('send', 50, '#fff', 2.6)}<span>WhatsApp</span></div></div>
<div id="s4-toast" class="toast ok">{icon('circle-check', 60, '#fff', 2.4)}<span>Enviado a tu cliente</span></div>""")


def s5():
    return win("s5", 5, f"""
{head('user-pen', 'Mi cliente')}
<div class="cline"><span class="dot"></span><span>Netflix · 1 perfil</span></div>
<div class="fld"><span class="flab">Nombre</span><div id="s5-nom" class="fbox"><span id="s5-nom-t" class="ftxt"></span></div></div>
<div class="fld"><span class="flab">WhatsApp</span><div id="s5-wa" class="fbox"><span id="s5-wa-t" class="ftxt"></span></div></div>
<div id="s5-ok" class="schip">{icon('circle-check', 50, '#14532d', 2.6)}<span>Guardado</span></div>""")


def s6():
    return win("s6", 6, f"""
{head('briefcase', 'Mi negocio', 'id="s6-title"')}
<div id="s6-ped" class="brow">{icon('list-checks', 58, '#0071CE', 2.4)}<span>Mis pedidos</span></div>
<div id="s6-meta" class="meta">
  <div class="meta-h">{icon('target', 60, '#0b0e14', 2.4)}<span>Meta del mes</span><span class="meta-pct">{roller('s6-pct', 2, 72)}%</span></div>
  <div class="mbar"><div id="s6-bar" class="mbar-fill"></div></div>
</div>
<div id="s6-row" class="exprow"><div class="ex-l"><span class="ex-n">Netflix · Ana</span><span id="s6-ven" class="ex-v">Vence en 3 días</span></div>
  <div id="s6-btn" class="minibtn gold">{icon('wallet', 50, GOLD_DK, 2.6)}<span>Renovar</span></div></div>
<div id="s6-plus" class="plus30">+30 días</div>""")


def s7():
    return win("s7", 7, f"""
<div class="ch-head">{icon('message-circle', 64, '#fff', 2.4)}<div class="ch-ht"><span class="ch-name">Samuel Store</span><span id="s7-st" class="ch-sub">en línea</span></div></div>
<div class="ch-body">
  <div id="s7-out" class="bub out"><span id="s7-out-t"></span></div>
  <div id="s7-in" class="bub in"><span id="s7-in-t"></span></div>
</div>""", "chat")


def final_stage():
    cx = FIN_CX
    return f"""
<div id="fin-addr" class="faddr" style="left:{cx - 470}px;top:{FIN_Y}px">{icon('globe', 60, '#0071CE', 2.4)}<span id="fin-url" class="url"></span><span id="fin-caret" class="caret"></span></div>
<div id="fin-apply" class="fapply" style="left:{cx - 470}px;top:{FIN_Y + 170}px">{icon('crown', 60, GOLD_DK, 2.6)}<span>Solicitar ser revendedor</span></div>
<div class="freqs" style="left:{cx - 470}px;top:{FIN_Y + 350}px">
  <div id="fin-r18" class="req">{icon('id-card', 54, GOLD_DK, 2.4)}<span>18+</span></div>
  <div id="fin-r200" class="req">{icon('target', 54, GOLD_DK, 2.4)}<span>Q200 / mes</span></div></div>
<div id="fin-wa" class="fwa" style="left:{cx - 470}px;top:{FIN_Y + 560}px">{icon('message-circle', 60, '#fff', 2.4)}<span>WhatsApp +502 3782 0004</span></div>
<img id="fin-logo" class="logo-img" src="assets/logo-transparente.png" alt="Samuel Store" style="left:{cx - 300}px;top:{FIN_Y + 720}px;width:600px;height:430px"/>
<div id="fin-badge" class="rbadge" style="left:{cx - 300}px;top:{FIN_Y + 1170}px;width:600px;height:110px">{icon('crown', 60, GOLD_DK, 2.6)}<span>REVENDEDOR</span></div>
<div id="fin-legal" class="fnote wide" style="left:{cx - 600}px;top:{FIN_Y + 1500}px">{icon('info', 46, '#7dd3fc', 2.4)}<div><span>Tus ganancias dependen de tus ventas.</span><span>Juegos y plataformas son marcas de sus dueños.</span></div></div>"""


def hi_segments():
    px, py, pw, ph = HOOK_PHONE
    n = NODES
    seg = {"hook-n1": f"M{px + pw / 2} {py + ph} C{px + pw / 2} {py + ph + 200} {n[1][0]} {n[1][1] - 360} {n[1][0]} {n[1][1] - NODE_R}"}
    for k in range(1, 8):
        seg[f"n{k}-s{k}"] = f"M{n[k][0]} {n[k][1] + NODE_R} L{n[k][0]} {S[k][1]}"
        if k == 7:
            break
        nk = n[k + 1]
        if k % 2 == 1:   # izquierda -> derecha en la misma fila
            seg[f"s{k}-n{k + 1}"] = (f"M{S[k][0] + S[k][2]} {S[k][1] + 120} L{nk[0] - 300} {S[k][1] + 120} "
                                     f"L{nk[0] - 300} {nk[1]} L{nk[0] - NODE_R} {nk[1]}")
        else:            # derecha -> fila siguiente
            seg[f"s{k}-n{k + 1}"] = (f"M{n[k][0]} {S[k][1] + S[k][3]} L{n[k][0]} {nk[1] - 400} L{nk[0]} {nk[1] - 400} "
                                     f"L{nk[0]} {nk[1] - NODE_R}")
    seg["s7-fin"] = f"M{n[7][0]} {S[7][1] + S[7][3]} L{n[7][0]} {FIN_Y}"
    return seg


def particles():
    pts = [(260, 420), (1050, 1700), (2300, 2300), (1250, 3300), (300, 3900), (2400, 4100), (1300, 4700),
           (200, 6300), (2350, 6400), (300, 8300), (2300, 8000), (250, 9800), (2350, 10200), (1200, 6300)]
    return "".join(
        f'<div id="gem{i}" class="float-gem" style="left:{x}px;top:{y}px">{icon("coins" if i % 3 == 0 else "gem", 90, "#fbbf24" if i % 3 == 0 else "#38bdf8", 1.6)}</div>'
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

    a(f'breathe("#m", 0, {DUR});')
    a(f'breathe("#p", 0.4, {DUR});')
    a(f'blinkAll("#m", {json.dumps([round(1.1 + 2.7 * k, 2) for k in range(22)])});')
    a(f'blinkAll("#p", {json.dumps([round(2.2 + 2.7 * k, 2) for k in range(21)])});')
    a(f"floatGems({DUR});")

    def slam(text, t, hold=0.75):
        tl.set("#slam-t", t - 0.01, textContent=text, fontSize=f"{88 if len(text) <= 15 else 70}px")
        tl.fromto("#slam", t, 0.22, {"scale": 2.2, "opacity": 0, "rotation": -6}, {"scale": 1, "opacity": 1, "rotation": -3, "immediateRender": False}, "power4.in")
        tl.to("#slam", t + 0.22 + hold, 0.18, "power1.in", opacity=0, scale=0.9)

    def flip(prefix, k, t):
        tl.to(f"#{prefix}-{k}-tag", t, 0.15, "power2.in", scaleX=0)
        tl.set(f"#{prefix}-{k}-tag-t", t + 0.15, textContent="Revendedor")
        tl.to(f"#{prefix}-{k}-tag", t + 0.15, 0.2, "back.out(2)", scaleX=1, backgroundColor=GOLD, color=GOLD_DK)

    # --- GANCHO
    tl.set("#world", 0, **cam(560, 970, 1.05))
    tl.to("#world", 0.0, 0.7, "power3.out", **cam(560, 960, 1.0))
    for i, t in enumerate((0.0, P("recargas", 1), P("netflix", 1))):
        if i == 0:
            tl.fromto("#hk-m0", 0, 0.01, {"y": 0, "opacity": 1}, {"y": 0, "opacity": 1}, "none")
        else:
            tl.fromto(f"#hk-m{i}", t, 0.4, {"y": -120, "opacity": 0, "scale": 0.8}, {"y": 0, "opacity": 1, "scale": 1}, "back.out(1.8)")
    a(f'roll("#hk-cnt", 60, "00", "31", 0.1, {P("netflix", 1):.3f});')
    a(f'shake("#hk-phone", {P("netflix", 1):.3f}, 0.4, 10);')
    a(f'point("#p", {P("clientes"):.3f}, 1.0);')
    slam("¡VÉNDESELAS TÚ!", P("vendeselas"))
    a(f'celebrate("#p", {P("vendeselas"):.3f}, 0);')
    t_sam = P("samuel")
    tl.to("#world", t_sam - 0.3, 0.75, "power2.inOut", **cam(1250, 960, 0.42))
    tl.fromto("#hub-logo", t_sam - 0.1, 0.35, {"scale": 2.2, "opacity": 0, "y": -400}, {"scale": 1, "opacity": 1, "y": 0}, "power4.in")
    tl.fromto("#hub-ring", t_sam + 0.25, 0.75, {"scale": 0.4, "opacity": 0.9}, {"scale": 1.6, "opacity": 0, "immediateRender": False}, "power2.out")
    tl.fromto("#hub-badge", P("store") + 0.1, 0.4, {"scale": 2, "opacity": 0, "rotation": -12}, {"scale": 1, "opacity": 1, "rotation": -3}, "power4.in")
    a(f'thumbsUp("#m", {P("store"):.3f}, 0.8);')

    def node(k, t, prev_seg, t_next):
        cx, cy = NODES[k]
        d = min(0.75, t_next - 0.15 - (t - 0.1) - 0.02)
        if d >= 0.3:
            tl.to("#world", t - 0.1, d, "power2.inOut", **cam(cx, cy + 120, 0.9))
            a(f'travelBlur({t - 0.1:.3f}, {d:.3f});')
        draw(prev_seg, t - 0.15, 0.7)
        tl.fromto(f"#node{k}", t - 0.05, 0.5, {"scale": 0, "rotation": -40}, {"scale": 1, "rotation": 0}, "back.out(2.2)")
        tl.fromto(f"#node{k}-fill", t + 0.15, 0.35, {"scale": 0}, {"scale": 1}, "power2.out")

    def station(k, t, pid, dy=0):
        cx, cy = scen(k)
        draw(f"n{k}-s{k}", t - 0.3, 0.3)
        grow(f"#{pid}", t - 0.15)
        tl.to("#world", t - 0.15, 0.7, "power2.inOut", **cam(cx, cy + dy, 0.9))
        a(f'travelBlur({t - 0.15:.3f}, 0.7);')

    tl.set("#m", P("uno") + 0.8, **actor_xy(FIN_MASC, MASC_FEET), scale=0.72, opacity=0)
    tl.set("#p", P("uno") + 0.8, **actor_xy(FIN_PLAYER, PLAYER_FEET), scale=0.72, opacity=0)

    # --- 1 · Recargas de juegos a precio de revendedor
    node(1, P("uno"), "hook-n1", P("precios"))
    station(1, P("precios"), "s1")
    slam("PRECIO ESPECIAL", P("especiales"), 0.6)
    for i, (k, _, _) in enumerate(GAMES):
        flip("s1", k, P("recargas", 2) + 0.12 * i)
    pop("#s1-chip", P("vendes", 1))

    # --- 2 · Streaming
    node(2, P("dos"), "s1-n2", P("tambien"))
    station(2, P("tambien"), "s2")
    for k, _, _, (wd, wn, off) in STREAMS:
        t = P(wd, wn) + off
        pop(f"#s2-{k}", t - 0.05)
        flip("s2", k, t + 0.25)
    pop("#s2-chip", P("dispositivo") - 0.3)

    # --- 3 · Saldo: pagas sin comprobante y la cuenta llega al instante
    node(3, P("tres"), "s2-n3", P("recargas", 3))
    station(3, P("recargas", 3), "s3", dy=-140)
    pop("#s3-wallet", P("recargas", 3) + 0.1)
    a(f'roll("#s3-n", 80, "000", "150", {P("saldo", 1):.3f}, 0.6, "power2.out");')
    x3, y3, w3, h3 = S[3]
    pay = (x3 + w3 / 2, y3 + 34 + 96 + 24 + 150 + 40 + 75)
    tl.set("#cursor", P("pagas"), x=x3 + 820, y=y3 + 700, opacity=0)
    tl.to("#cursor", P("pagas") + 0.05, 0.2, "power1.out", opacity=1)
    a(f"click({P('pagas') + 0.1:.3f}, {P('comprobante') - 0.2:.3f}, {pay[0]}, {pay[1]});")
    tl.to("#s3-pay", P("comprobante") - 0.2, 0.08, "power2.out", scale=0.95)
    tl.to("#s3-pay", P("comprobante") - 0.12, 0.45, "elastic.out(1,0.45)", scale=1)
    pop("#s3-chip", P("comprobante"))
    tl.to("#cursor", P("si", 1), 0.2, "power1.in", opacity=0)
    tl.to("#world", P("si", 1), 0.6, "power2.inOut", **cam(*scen(3), 0.9))
    tl.fromto("#s3-card", P("entregan"), 0.5, {"y": -300, "rotation": -10, "opacity": 0, "scale": 0.6}, {"y": 0, "rotation": 0, "opacity": 1, "scale": 1}, "back.out(1.4)")
    slam("AL INSTANTE", P("instante", 1), 0.5)

    # --- 4 · Copiar o enviar los datos por WhatsApp
    node(4, P("cuatro"), "s3-n4", P("copias"))
    station(4, P("copias"), "s4")
    x4, y4, w4, h4 = S[4]
    for k, w in (("correo", ("correo", 1)), ("contrasena", ("contrasena", 1)), ("perfil", ("perfil", 2)), ("pin", ("pin", 1))):
        pop(f"#s4-f-{k}", P(*w))
    copy = (x4 + 40 + 205, y4 + 34 + 96 + 24 + 4 * 100 + 3 * 12 + 34 + 55)
    wa = (x4 + 40 + 430 + 20 + 205, copy[1])
    tl.set("#cursor", P("copias"), x=x4 + 820, y=y4 + 820, opacity=0)
    tl.to("#cursor", P("copias") + 0.1, 0.2, "power1.out", opacity=1)
    a(f"click({P('correo') + 0.1:.3f}, {P('pin') + 0.15:.3f}, {copy[0]}, {copy[1]});")
    tl.to("#s4-copy", P("pin") + 0.15, 0.25, "power1.out", backgroundColor="#15803d")
    tl.set("#s4-copy-t", P("pin") + 0.2, textContent="Copiado")
    a(f"click({P('pin') + 0.4:.3f}, {P('whatsapp', 1):.3f}, {wa[0]}, {wa[1]});")
    tl.fromto("#s4-toast", P("cliente", 1), 0.4, {"y": 40, "opacity": 0}, {"y": 0, "opacity": 1}, "back.out(2)")
    tl.to("#cursor", P("cliente", 1) + 0.2, 0.2, "power1.in", opacity=0)

    # --- 5 · Anotar el cliente de cada cuenta
    node(5, P("cinco"), "s4-n5", P("anota"))
    station(5, P("anota"), "s5")
    tl.to("#s5-nom", P("nombre"), 0.2, "power1.out", borderColor=BLUE_DK)
    a(f'typeText("#s5-nom-t", "Ana", {P("nombre") + 0.05:.3f}, {P("nombre") + 0.4:.3f});')
    tl.to("#s5-wa", P("whatsapp", 2), 0.2, "power1.out", borderColor=BLUE_DK)
    a(f'typeText("#s5-wa-t", "•••• ••••", {P("whatsapp", 2) + 0.05:.3f}, {E("whatsapp", 2) + 0.2:.3f});')
    pop("#s5-ok", E("whatsapp", 2) + 0.2)

    # --- 6 · Mi negocio: pedidos, meta, por vencer · renovar con saldo
    node(6, P("seis"), "s5-n6", P("mi"))
    station(6, P("mi"), "s6", dy=-60)
    tl.fromto("#s6-title", P("negocio"), 0.4, {"color": "#0b0e14", "scale": 1.12}, {"color": "#0071CE", "scale": 1}, "back.out(2)")
    tl.fromto("#s6-ped", P("pedidos"), 0.4, {"x": -60, "opacity": 0}, {"x": 0, "opacity": 1}, "back.out(2)")
    tl.fromto("#s6-meta", P("meta"), 0.4, {"x": -60, "opacity": 0}, {"x": 0, "opacity": 1}, "back.out(2)")
    tl.fromto("#s6-bar", P("meta") + 0.2, 0.8, {"scaleX": 0}, {"scaleX": 0.6}, "power2.out")
    a(f'roll("#s6-pct", 72, "00", "60", {P("meta") + 0.2:.3f}, 0.8, "power2.out");')
    pop("#s6-row", P("cuentas", 2))
    tl.fromto("#s6-ven", P("vencer"), 0.4, {"color": "#334155"}, {"color": "#b45309"}, "power1.out")
    tl.to("#world", P("renuevas") - 0.2, 0.6, "power2.inOut", **cam(*scen(6), 0.9))
    x6, y6, w6, h6 = S[6]
    rb = (x6 + w6 - 40 - 130, y6 + 34 + 96 + 18 + 110 + 18 + 192 + 24 + 80)
    tl.set("#cursor", P("renuevas"), x=x6 + 600, y=y6 + 1000, opacity=0)
    tl.to("#cursor", P("renuevas") + 0.05, 0.2, "power1.out", opacity=1)
    a(f"click({P('renuevas') + 0.1:.3f}, {P('saldo', 2):.3f}, {rb[0]}, {rb[1]});")
    tl.to("#s6-btn", P("saldo", 2), 0.25, "power1.out", backgroundColor="#22c55e")
    tl.fromto("#s6-plus", P("suman"), 0.5, {"scale": 2.2, "opacity": 0}, {"scale": 1, "opacity": 1}, "power4.in")
    tl.set("#s6-ven", P("suman") + 0.3, textContent="Renovada · +30 días")
    tl.to("#s6-ven", P("suman") + 0.3, 0.3, "power1.out", color="#15803d")
    slam("+30 DÍAS AL INSTANTE", P("instante", 2), 0.5)
    tl.to("#cursor", P("instante", 2) + 0.2, 0.2, "power1.in", opacity=0)

    # --- 7 · Atención directa por WhatsApp
    node(7, P("siete"), "s6-n7", P("te", 2))
    station(7, P("te", 2), "s7")
    tl.fromto("#s7-out", P("te", 2) + 0.15, 0.3, {"scale": 0.6, "opacity": 0}, {"scale": 1, "opacity": 1}, "back.out(2)")
    a(f'typeText("#s7-out-t", "Hola, ¿me ayudas con un pedido?", {P("te", 2) + 0.2:.3f}, {P("directo") + 0.1:.3f});')
    tl.set("#s7-st", P("directo") + 0.1, textContent="escribiendo…")
    tl.fromto("#s7-in", P("whatsapp", 3) - 0.1, 0.3, {"scale": 0.6, "opacity": 0}, {"scale": 1, "opacity": 1}, "back.out(2)")
    a(f'typeText("#s7-in-t", "¡Claro! Te ayudamos.", {P("whatsapp", 3):.3f}, {E("whatsapp", 3) + 0.2:.3f});')
    tl.set("#s7-st", E("whatsapp", 3) + 0.25, textContent="en línea")
    slam("DIRECTO", P("directo"), 0.5)

    # --- FINAL (dos encuadres): web y botón de solicitud -> WhatsApp, logo y aviso
    t_pe = P("para", 2)
    tl.to("#world", t_pe - 0.1, 0.7, "power3.inOut", **cam(FIN_CX, FIN_Y + 260, 0.85))
    a(f'travelBlur({t_pe - 0.1:.3f}, 0.7);')
    draw("s7-fin", t_pe - 0.2, 0.6)
    t_sa = P("samuelstore")
    tl.fromto("#fin-addr", P("inicia"), 0.4, {"scale": 0.7, "opacity": 0}, {"scale": 1, "opacity": 1}, "back.out(2)")
    a(f'blinkCaret("#fin-caret", {P("inicia") + 0.1:.3f}, {P("necesitas"):.3f});')
    a(f'typeText("#fin-url", "samuelstore", {t_sa:.3f}, {P("punto") + 0.1:.3f});')
    tl.set("#fin-url", P("online"), textContent="samuelstore.on")
    tl.set("#fin-url", P("online") + 0.1, textContent="samuelstore.onli")
    tl.set("#fin-url", P("online") + 0.2, textContent="samuelstore.online")
    xa = FIN_CX
    tl.fromto("#fin-apply", P("sesion"), 0.4, {"scale": 0.7, "opacity": 0}, {"scale": 1, "opacity": 1}, "back.out(2)")
    tl.set("#cursor", P("toca"), x=xa + 380, y=FIN_Y + 420, opacity=0)
    tl.to("#cursor", P("toca") + 0.05, 0.2, "power1.out", opacity=1)
    a(f"click({P('toca') + 0.1:.3f}, {P('solicitar'):.3f}, {xa}, {FIN_Y + 235});")
    tl.to("#fin-apply", P("solicitar"), 0.08, "power2.out", scale=0.95)
    tl.to("#fin-apply", P("solicitar") + 0.08, 0.45, "elastic.out(1,0.45)", scale=1)
    tl.to("#cursor", P("necesitas"), 0.2, "power1.in", opacity=0)
    pop("#fin-r18", P("dieciocho"))
    pop("#fin-r200", P("doscientos"))
    tl.to("#world", P("dudas") - 0.25, 0.7, "power2.inOut", **cam(FIN_CX, FIN_Y + 1120, 0.78))
    tl.fromto("#fin-wa", P("dudas"), 0.4, {"y": -60, "opacity": 0}, {"y": 0, "opacity": 1}, "back.out(2)")
    tl.fromto("#fin-wa", P("whatsapp", 4), 0.45, {"scale": 1.12}, {"scale": 1}, "elastic.out(1,0.5)")
    tl.fromto("#fin-logo", P("dudas") + 0.1, 0.5, {"scale": 1.6, "opacity": 0, "y": -150}, {"scale": 1, "opacity": 1, "y": 0}, "power4.in")
    tl.fromto("#fin-badge", P("dudas") + 0.5, 0.45, {"scale": 2, "opacity": 0, "rotation": -12}, {"scale": 1, "opacity": 1, "rotation": -3}, "power4.in")
    tl.fromto("#fin-legal", P("dudas") + 0.4, 0.4, {"opacity": 0}, {"opacity": 1}, "power1.out")
    tl.to(["#m", "#p"], P("dudas") + 0.2, 0.3, "power1.out", opacity=1)
    a(f'celebrate("#p", {P("escribenos"):.3f}, {actor_xy(FIN_PLAYER, PLAYER_FEET)["y"]});')
    a(f'thumbsUp("#m", {P("escribenos") + 0.1:.3f}, 1.0);')
    return "\n    ".join(tl.lines)


def world_html():
    x2, y2, w2, h2 = S[2]
    x4, y4, w4, h4 = S[4]
    return f"""
<div id="grid" class="grid"></div>
<div id="world" class="world" style="width:{WORLD_W}px;height:{WORLD_H}px">
  {particles()}
  <svg class="paths" width="{WORLD_W}" height="{WORLD_H}" viewBox="0 0 {WORLD_W} {WORLD_H}">
    {"".join(f'<path id="hi-{k}" d="{d}" pathLength="1" stroke="{BLUE}" stroke-width="22" fill="none" stroke-linecap="butt" stroke-dasharray="1 1" stroke-dashoffset="1"/>' for k, d in hi_segments().items())}
  </svg>
  {hook_phone()}
  {hub()}
  {nodes_html()}
  {s1()}
  {s2()}
  {s3()}
  <div id="s4-ring" class="ring gold" style="left:{x4 + w4 / 2 - 700}px;top:{y4 + h4 / 2 - 700}px"></div>
  {s4()}
  {s5()}
  {s6()}
  {s7()}
  {final_stage()}
  <div id="p" class="actor" style="left:{PLAYER_FEET[0] - 150}px;top:{PLAYER_FEET[1] - 500}px">{amigo('p', BLUE_DK, '#004f91', BLUE)}</div>
  <div id="m" class="actor" style="left:{MASC_FEET[0] - 150}px;top:{MASC_FEET[1] - 500}px">{mascota('m')}</div>
  {cursor_html()}
</div>
<div class="glow"></div>
<div id="slam" class="slam"><span id="slam-t"></span></div>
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
.device {{ position:absolute; border-radius:64px; background:#0b0e14; border:16px solid #1e293b;
  box-shadow:0 0 0 4px #334155, 0 30px 80px rgba(0,0,0,.6), 0 0 60px rgba(0,163,255,.25); overflow:hidden; }}
.screen {{ position:absolute; inset:0; padding:34px 24px; background:linear-gradient(180deg,#0f1a2b,#0b0e14); }}
.phead {{ display:flex; align-items:center; gap:14px; font-weight:900; font-size:48px; color:#fff; }}
.pbadge {{ margin-left:auto; background:#15803d; border-radius:36px; padding:4px 16px; display:flex; color:#fff; }}
.hbubs {{ margin-top:30px; display:flex; flex-direction:column; gap:22px; }}
.hbub {{ align-self:flex-start; max-width:500px; padding:20px 26px; border-radius:30px; border-bottom-left-radius:8px; background:#fff;
  font-weight:800; font-size:48px; line-height:1.15; color:#0b0e14; opacity:0; }}
.logo-img {{ position:absolute; opacity:0; }}
.rbadge {{ position:absolute; display:flex; align-items:center; justify-content:center; gap:18px; border-radius:999px;
  background:linear-gradient(135deg,#fcd34d,{GOLD}); color:{GOLD_DK}; font-weight:900; font-size:64px; letter-spacing:.06em; opacity:0;
  box-shadow:0 0 50px rgba(245,179,1,.55); }}
.ring {{ position:absolute; width:1400px; height:1400px; border-radius:50%; border:46px solid {BLUE}; opacity:0; }}
.ring.gold {{ border-color:{GOLD}; }}
.node {{ position:absolute; border-radius:50%; background:#0f1624; border:18px solid #2a3a55;
  display:flex; align-items:center; justify-content:center; overflow:hidden; opacity:1; }}
.node-fill {{ position:absolute; inset:0; border-radius:50%; background:{BLUE_DK}; }}
.node-num {{ position:relative; font-weight:900; font-size:210px; color:#fff; line-height:1; }}
.window {{ position:absolute; border-radius:44px; background:#ffffff; padding:34px 40px; transform-origin:50% 0;
  box-shadow:0 40px 120px rgba(0,0,0,.55), 0 0 0 6px rgba(0,163,255,.25); opacity:0; }}
.win-head {{ display:flex; align-items:center; gap:18px; height:96px; }}
.win-logo {{ height:70px; width:auto; filter:brightness(.9); }}
.win-title {{ font-weight:900; font-size:54px; color:#0b0e14; white-space:nowrap; }}
.tile {{ width:96px; height:96px; border-radius:28px; background:{BLUE_DK}; display:flex; align-items:center; justify-content:center; flex:none; }}
.tile.gold {{ background:{GOLD}; }}
.bigbtn {{ position:relative; margin-top:30px; height:120px; border-radius:34px; overflow:hidden; }}
.bigbtn.blue {{ background:{BLUE_DK}; }}
.bigbtn.gold {{ margin-top:40px; height:150px; background:linear-gradient(135deg,#fcd34d,{GOLD}); opacity:0; }}
.bb-in {{ position:absolute; inset:0; display:flex; align-items:center; justify-content:center; gap:18px; font-weight:900; font-size:54px; color:#fff; }}
.bigbtn.gold .bb-in {{ color:{GOLD_DK}; }}
.acc {{ margin-top:30px; height:160px; border-radius:32px; background:#eef2f7; display:flex; align-items:center; gap:22px; padding:0 30px;
  font-weight:900; font-size:54px; color:#0b0e14; opacity:0; }}
.avatar {{ width:110px; height:110px; border-radius:50%; background:{BLUE_DK}; display:flex; align-items:center; justify-content:center; }}
.flds {{ margin-top:18px; display:flex; flex-direction:column; gap:14px; }}
.fld {{ display:flex; flex-direction:column; gap:6px; }}
.flab {{ font-weight:800; font-size:46px; color:#334155; }}
.fbox {{ position:relative; height:96px; border-radius:24px; border:5px solid #cbd5e1; display:flex; align-items:center; padding:0 26px; }}
.ftxt {{ font-weight:900; font-size:52px; color:#0b0e14; white-space:nowrap; }}
.fok {{ position:absolute; right:20px; top:16px; opacity:0; }}
.reqs {{ margin-top:22px; display:flex; gap:20px; }}
.req {{ display:flex; align-items:center; gap:14px; height:110px; padding:0 30px; border-radius:999px;
  background:linear-gradient(135deg,#fcd34d,{GOLD}); color:{GOLD_DK}; font-weight:900; font-size:56px; opacity:0; }}
.toast {{ margin-top:22px; display:flex; align-items:center; gap:18px; padding:18px 26px; border-radius:28px; font-weight:900;
  font-size:48px; line-height:1.15; opacity:0; }}
.toast.ok {{ background:#15803d; color:#fff; }}
.toast.goldt {{ background:linear-gradient(135deg,#fcd34d,{GOLD}); color:{GOLD_DK}; }}
.banner {{ margin-top:20px; height:100px; border-radius:30px; background:linear-gradient(135deg,#fcd34d,{GOLD}); display:flex; align-items:center;
  justify-content:center; gap:16px; font-weight:900; font-size:54px; color:{GOLD_DK}; opacity:0; }}
.cgrid {{ margin-top:22px; display:grid; grid-template-columns:1fr 1fr; gap:18px; }}
.ccard {{ height:230px; border-radius:30px; padding:22px; display:flex; flex-direction:column; justify-content:space-between;
  color:#fff; font-weight:900; }}
.cname {{ font-size:54px; white-space:nowrap; }}
.ctag {{ align-self:stretch; height:72px; border-radius:20px; background:rgba(255,255,255,.92); color:#334155; display:flex; align-items:center;
  justify-content:center; font-size:46px; font-weight:900; white-space:nowrap; transform-origin:50% 50%; }}
.stamp {{ position:absolute; display:flex; align-items:center; gap:14px; padding:18px 30px; border-radius:24px; background:#15803d; color:#fff;
  font-weight:900; font-size:58px; opacity:0; z-index:5; box-shadow:0 18px 40px rgba(0,0,0,.35); }}
.brow {{ margin-top:18px; height:110px; border-radius:28px; background:#eef6ff; border:4px solid #bfdbfe; display:flex; align-items:center;
  gap:18px; padding:0 26px; font-weight:900; font-size:52px; color:#0b0e14; opacity:0; }}
.meta {{ margin-top:18px; border-radius:30px; background:#0b0e14; padding:26px 30px; opacity:0; }}
.meta-h {{ display:flex; align-items:center; gap:16px; font-weight:900; font-size:54px; color:#fff; }}
.meta-h svg {{ stroke:#fff; }}
.meta-pct {{ margin-left:auto; display:flex; align-items:center; font-weight:900; font-size:66px; color:{GOLD}; }}
.mbar {{ margin-top:22px; height:52px; border-radius:26px; background:#1f2937; overflow:hidden; }}
.mbar-fill {{ width:100%; height:100%; background:{GREEN}; transform-origin:0 50%; }}
.roller {{ display:inline-flex; overflow:hidden; font-weight:900; font-variant-numeric:tabular-nums; line-height:1; }}
.rcol {{ display:flex; flex-direction:column; text-align:center; }}
.faddr {{ position:absolute; width:940px; height:130px; border-radius:65px; background:#eef2f7; display:flex; align-items:center; gap:18px;
  padding:0 36px; opacity:0; box-shadow:0 20px 60px rgba(0,0,0,.45); }}
.url {{ font-weight:900; font-size:60px; color:#0b0e14; white-space:nowrap; }}
.caret {{ width:6px; height:64px; background:{BLUE}; margin-left:6px; opacity:0; }}
.fwa {{ position:absolute; width:940px; height:120px; border-radius:60px; background:#0e7a43; display:flex; align-items:center; justify-content:center;
  gap:18px; font-weight:900; font-size:56px; color:#fff; opacity:0; }}
.hrecs {{ position:absolute; inset:40px 30px; display:flex; flex-direction:column; gap:18px; }}
.hrec {{ height:150px; border-radius:26px; background:#fff; display:flex; align-items:center; gap:18px; padding:0 26px; font-weight:900;
  font-size:52px; color:#334155; opacity:0; box-shadow:0 14px 30px rgba(0,0,0,.35); }}
.hwallet {{ position:absolute; left:40px; right:40px; top:200px; height:440px; border-radius:40px; background:linear-gradient(135deg,#fcd34d,{GOLD});
  display:flex; flex-direction:column; align-items:center; justify-content:center; gap:10px; opacity:0; box-shadow:0 0 60px rgba(245,179,1,.55); }}
.hw-t {{ font-weight:900; font-size:78px; color:{GOLD_DK}; }}
.hw-s {{ font-weight:800; font-size:48px; color:#422006; }}
.fld {{ margin-top:18px; }}
.upl {{ margin-top:18px; height:110px; border-radius:26px; border:5px dashed #94a3b8; display:flex; align-items:center; justify-content:center; gap:16px;
  font-weight:900; font-size:52px; color:#334155; }}
.req {{ margin-top:18px; align-self:flex-start; width:max-content; }}
.saldo-box {{ margin-top:24px; height:330px; border-radius:34px; background:#fef3c7; border:6px solid {GOLD}; display:flex; flex-direction:column;
  align-items:center; justify-content:center; gap:10px; }}
.sb-lab {{ font-weight:900; font-size:54px; color:#713f12; }}
.sb-num {{ display:flex; align-items:center; gap:10px; font-weight:900; font-size:150px; color:#0b0e14; line-height:1; }}
.cline {{ margin-top:24px; height:90px; border-radius:24px; background:#eef2f7; display:flex; align-items:center; gap:16px; padding:0 26px;
  font-weight:900; font-size:54px; color:#0b0e14; }}
.dot {{ width:24px; height:24px; border-radius:50%; background:#e50914; flex:none; }}
.schip {{ margin-top:24px; height:100px; border-radius:28px; background:#dcfce7; border:4px solid #22c55e; display:flex; align-items:center;
  justify-content:center; gap:14px; font-weight:900; font-size:50px; color:#14532d; opacity:0; white-space:nowrap; }}
.subcard {{ margin-top:20px; border-radius:30px; border:5px solid #bfdbfe; background:#f8fbff; padding:22px 24px; opacity:0; }}
.sc-top {{ display:flex; align-items:center; gap:16px; height:70px; font-weight:900; font-size:54px; color:#0b0e14; }}
.fields {{ margin-top:12px; display:grid; grid-template-columns:1fr 1fr; gap:12px; }}
.field {{ height:84px; border-radius:22px; background:#eef6ff; border:4px solid #bfdbfe; display:flex; align-items:center; gap:12px; padding:0 18px;
  font-weight:900; font-size:48px; color:#0b0e14; opacity:0; }}
.cal {{ margin-top:24px; border-radius:34px; overflow:hidden; border:6px solid #e2e8f0; height:450px; }}
.calh {{ height:120px; background:#b45309; color:#fff; font-weight:900; font-size:58px; display:flex; align-items:center; justify-content:center; }}
.calb {{ height:318px; display:flex; align-items:center; justify-content:center; background:#fff; }}
#s3-pay, #s5-btn {{ opacity:1; }}
.calplus {{ font-weight:900; font-size:120px; color:#15803d; opacity:0; white-space:nowrap; }}
.flegal {{ position:absolute; width:940px; text-align:center; font-weight:800; font-size:58px; line-height:1.15; color:#cbd5e1; opacity:0; }}
.chat {{ padding:0; overflow:hidden; background:#e9efe9; }}
.ch-head {{ height:140px; background:#0e7a43; display:flex; align-items:center; gap:22px; padding:0 34px; }}
.ch-ht {{ display:flex; flex-direction:column; color:#fff; }}
.ch-name {{ font-weight:900; font-size:56px; line-height:1.05; }}
.ch-sub {{ font-weight:700; font-size:46px; opacity:.92; }}
.ch-body {{ padding:36px 34px; display:flex; flex-direction:column; gap:28px; }}
.bub {{ max-width:760px; padding:24px 30px; border-radius:30px; font-weight:800; font-size:52px; color:#0b0e14; opacity:0; min-height:110px;
  box-shadow:0 6px 14px rgba(0,0,0,.08); }}
.bub.out {{ align-self:flex-end; background:#d4f8c8; border-bottom-right-radius:8px; }}
.bub.in {{ align-self:flex-start; background:#fff; border-bottom-left-radius:8px; }}
.flow {{ margin-top:40px; display:flex; align-items:center; justify-content:space-between; }}
.flow-step {{ width:240px; height:260px; border-radius:34px; background:linear-gradient(135deg,#0071CE,#003f73); display:flex; flex-direction:column;
  align-items:center; justify-content:center; gap:14px; color:#fff; font-weight:900; font-size:46px; text-align:center; line-height:1.05; opacity:0; padding:0 10px; }}
.flow-arr {{ opacity:0; }}
.freqs {{ position:absolute; width:940px; display:flex; justify-content:center; gap:24px; }}
.freqs .req {{ margin-top:0; opacity:0; }}
.slam {{ position:absolute; left:0; right:0; top:1290px; display:flex; justify-content:center; pointer-events:none; opacity:0; z-index:20; }}
.slam span {{ padding:14px 40px; border-radius:26px; background:linear-gradient(135deg,#fcd34d,{GOLD}); color:{GOLD_DK}; font-weight:900;
  font-size:88px; letter-spacing:.01em; white-space:nowrap; box-shadow:0 20px 60px rgba(0,0,0,.6), 0 0 60px rgba(245,179,1,.55); }}
.fnote {{ position:absolute; width:1040px; display:flex; align-items:center; gap:18px; padding:18px 28px; border-radius:28px;
  background:rgba(15,23,42,.72); border:2px solid rgba(125,211,252,.35); box-shadow:0 0 30px rgba(0,163,255,.18); opacity:0; }}
.fnote div {{ display:flex; flex-direction:column; gap:2px; font-weight:700; font-size:46px; line-height:1.15; color:#cbd5e1; white-space:nowrap; }}
.ccard.sc {{ height:150px; }}
.ccard.sc .cname {{ font-size:48px; }}
.fields.big {{ grid-template-columns:1fr; gap:12px; margin-top:24px; }}
.fields.big .field {{ height:100px; font-size:52px; opacity:0; }}
.field .mask {{ margin-left:auto; color:#64748b; letter-spacing:.1em; }}
.field.on {{ opacity:1; }}
.btnrow {{ margin-top:34px; display:grid; grid-template-columns:1fr 1fr; gap:20px; }}
.minibtn {{ height:110px; border-radius:30px; display:flex; align-items:center; justify-content:center; gap:14px; font-weight:900; font-size:50px; color:#fff; }}
.minibtn.blue {{ background:#0071CE; }} .minibtn.green {{ background:#0e7a43; }}
.minibtn.gold {{ background:linear-gradient(135deg,#fcd34d,{GOLD}); color:{GOLD_DK}; width:260px; flex:none; }}
.actbox {{ margin-top:24px; height:150px; border-radius:30px; background:#eef6ff; border:4px solid #bfdbfe; display:flex; align-items:center;
  gap:18px; padding:0 30px; font-weight:900; font-size:54px; color:#0b0e14; opacity:0; }}
.actbox b {{ margin-left:auto; display:flex; }}
.plus30 {{ margin-top:26px; text-align:center; font-weight:900; font-size:96px; color:#15803d; opacity:0; }}
.exprow {{ margin-top:24px; height:160px; border-radius:30px; background:#f8fafc; border:4px solid #e2e8f0; display:flex; align-items:center;
  gap:16px; padding:0 22px 0 30px; opacity:0; }}
.ex-l {{ flex:1; display:flex; flex-direction:column; gap:6px; }}
.ex-n {{ font-weight:900; font-size:52px; color:#0b0e14; white-space:nowrap; }}
.ex-v {{ font-weight:800; font-size:46px; color:#334155; white-space:nowrap; }}
.ex-v.ok {{ color:#15803d; }}
#s2-pay {{ opacity:1; margin-top:30px; }}
.fnote.wide {{ width:1200px; }}
.actbox.gold {{ background:#fef3c7; border-color:{GOLD}; }}
.fapply {{ position:absolute; width:940px; height:130px; border-radius:36px; background:linear-gradient(135deg,#fcd34d,{GOLD});
  display:flex; align-items:center; justify-content:center; gap:18px; font-weight:900; font-size:56px; color:{GOLD_DK}; opacity:0;
  box-shadow:0 0 50px rgba(245,179,1,.45); }}
#s3-pay {{ opacity:1; margin-top:30px; }}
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
    "recargas", "netflix", "vendeselas", "uno", "dos", "tres", "cuatro", "cinco", "seis", "siete", "especiales",
    "streaming", "dispositivo", "saldo", "comprobante", "instante", "correo", "contrasena", "perfil", "pin", "whatsapp",
    "anota", "negocio", "meta", "vencer", "suman", "samuelstoreonline", "solicitar", "18", "q200", "dudas", "roblox", "free",
}
GOLD_KEYS = {"vendeselas", "especiales", "instante", "suman", "18", "q200"}
# Varias palabras habladas -> un solo bloque de subtítulo
DISPLAY_MERGE = [
    (["samuelstore", "punto", "online"], "samuelstore.online"),
    (["free", "fire"], "Free Fire"), (["disney"], "Disney+"),
    (["dieciocho"], "18"), (["doscientos", "quetzales"], "Q200"),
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
.key {{ background:{BLUE_DK}; color:#fff; padding:2px 18px 6px; border-radius:16px; text-shadow:none;
  box-shadow:0 8px 24px rgba(0,163,255,.45); }}
.key.kgold {{ background:#F5B301; color:#1f1300; box-shadow:0 8px 24px rgba(245,179,1,.45); }}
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
    """Efectos: golpes en las palabras grandes, whoosh en los viajes, pops, clics, teclado y notificaciones."""
    c = []

    def add(name, t, vol, dur=None):
        c.append({"sfx": name, "t": round(max(0.0, t), 3), "vol": vol, **({"dur": round(dur, 3)} if dur else {})})

    add("impact-bass-1", 0.0, 0.35)
    add("notification", P("recargas", 1), 0.2)
    add("notification", P("netflix", 1), 0.2)
    for t in (P("vendeselas"), P("especiales"), P("instante", 1), P("instante", 2), P("directo")):
        add("impact-bass-2", t + 0.18, 0.3)
    add("whoosh", P("samuel") - 0.3, 0.3)
    add("impact-bass-1", P("samuel") + 0.25, 0.38)
    for w in ("uno", "dos", "tres", "cuatro", "cinco", "seis", "siete"):
        add("whoosh", P(w) - 0.1, 0.26)
    for i in range(4):
        add("whoosh-short", P("recargas", 2) + 0.12 * i, 0.12)
    for _, _, _, (wd, wn, off) in STREAMS:
        add("pop", P(wd, wn) + off, 0.18)
    add("pop", P("vendes", 1), 0.22)
    add("pop", P("dispositivo") - 0.3, 0.2)
    add("sparkle", P("saldo", 1), 0.22)
    add("click", P("comprobante") - 0.2, 0.45)
    add("whoosh-short", P("entregan"), 0.25)
    for w in (("correo", 1), ("contrasena", 1), ("perfil", 2), ("pin", 1)):
        add("pop", P(*w), 0.2)
    add("click", P("pin") + 0.15, 0.45)
    add("click", P("whatsapp", 1), 0.45)
    add("notification", P("cliente", 1), 0.22)
    add("typing", P("nombre") + 0.05, 0.2, 0.4)
    add("typing", P("whatsapp", 2) + 0.05, 0.2, 0.5)
    add("chime", E("whatsapp", 2) + 0.2, 0.22)
    add("pop", P("pedidos"), 0.22)
    add("pop", P("meta"), 0.22)
    add("click", P("saldo", 2), 0.45)
    add("chime", P("suman"), 0.28)
    add("typing", P("te", 2) + 0.2, 0.2, P("directo") - P("te", 2))
    add("notification", P("whatsapp", 3), 0.22)
    add("whoosh-cinematic", P("para", 2) - 0.1, 0.28)
    add("typing", P("samuelstore"), 0.2, E("online") - P("samuelstore"))
    add("click", P("solicitar"), 0.45)
    add("pop", P("dieciocho"), 0.28)
    add("pop", P("doscientos"), 0.28)
    add("whoosh", P("dudas") - 0.25, 0.26)
    add("sparkle", P("whatsapp", 4), 0.24)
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
