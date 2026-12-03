#!/usr/bin/env python3
"""Generador del tutorial «Cómo comprar en Samuel Store» con la web REAL (capturas de samuelstore.online).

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


# ---------------------------------------------------------------- pantallas reales (capturas de samuelstore.online)
# Las capturas y las posiciones de cada botón salen de capturar_web.cjs (assets/web/manifest.json).
MANIFEST = json.loads((ROOT / "assets/web/manifest.json").read_text(encoding="utf-8"))
PANEL = (60, 420, 960, 1080)      # marco tipo navegador (x, y, w, h) dentro de la zona útil
ADDR_H = 84                       # barra de direcciones
SW, SH = 944, 980                 # tamaño de la «pantalla» donde se ve la web
S0 = SW / 390                     # escala base: 390 px CSS de ancho -> SW px
SCREENS = ["01-portada", "02-registro", "03-juegos", "04-streaming", "05-freefire", "06-agregado", "07-carrito",
           "08-pago-vacio", "09-pago-id", "10-pago-datos", "11-pago-listo", "12-recibe"]


def sid(name):
    return name[:2]


def bx(name, key):
    return MANIFEST[name]["boxes"][key]


def cam_of(name, cx, cy, s):
    """Transformación de la capa de una pantalla para centrar (cx, cy) en px CSS a escala s (limitada a los bordes)."""
    h = MANIFEST[name]["height"]
    x = SW / 2 - cx * s
    y = SH / 2 - cy * s
    x = min(0, max(SW - 390 * s, x))
    y = min(0, max(SH - h * s, y))
    return dict(x=round(x, 1), y=round(y, 1), scale=round(s, 4))


def screens_html():
    out = []
    for name in SCREENS:
        m = MANIFEST[name]
        k = sid(name)
        over = []
        for key, b in m["boxes"].items():
            if not b:
                continue
            pad = 5
            over.append(f'<div id="hl-{k}-{key.replace(" ", "_")}" class="hl" style="left:{b["x"] - pad}px;top:{b["y"] - pad}px;'
                        f'width:{b["w"] + 2 * pad}px;height:{b["h"] + 2 * pad}px"></div>')
            cx, cy = b["x"] + b["w"] / 2, b["y"] + b["h"] / 2
            over.append(f'<div id="tp-{k}-{key.replace(" ", "_")}" class="tap" style="left:{cx}px;top:{cy}px">'
                        f'<i class="rip"></i><span class="finger">{icon("pointer", 30, "#0b0e14", 1.8)}</span></div>')
        out.append(
            f'<div id="scr-{k}" class="scr"><div id="lay-{k}" class="layer" style="width:390px;height:{m["height"]}px">'
            f'<img src="assets/web/{m["file"]}" alt="" style="width:390px;height:{m["height"]}px"/>{"".join(over)}</div></div>')
    return "".join(out)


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
    state = {"cur": None, "seen": set(), "last": None}

    def show(name, t, cx, cy, s=S0, first=False):
        """Desliza la pantalla nueva desde la derecha (la anterior sale por la izquierda)."""
        k = sid(name)
        state["last"] = cam_of(name, cx, cy, s)
        tl.set(f"#lay-{k}", max(0, t - 0.01), **state["last"])
        if first:
            tl.fromto(f"#scr-{k}", 0, 0.01, {"x": 0, "opacity": 1}, {"x": 0, "opacity": 1}, "none")
        else:
            again = k in state["seen"]
            tl.fromto(f"#scr-{k}", t, 0.45, {"x": SW, "opacity": 1}, {"x": 0, "opacity": 1, "immediateRender": not again}, "power3.inOut")
            prev = state["cur"]
            if prev:
                tl.to(f"#scr-{prev}", t, 0.45, "power3.inOut", x=-SW * 0.35, opacity=0)
        state["seen"].add(k)
        state["cur"] = k

    def morph(name, t):
        """Misma pantalla con datos nuevos: se transforma en su sitio (fundido)."""
        k = sid(name)
        prev = state["cur"]
        tl.set(f"#lay-{k}", max(0, t - 0.01), **state["last"])
        tl.fromto(f"#scr-{k}", t, 0.3, {"x": 0, "opacity": 0}, {"x": 0, "opacity": 1}, "power1.inOut")
        if prev:
            tl.to(f"#scr-{prev}", t + 0.3, 0.01, "none", opacity=0)
        state["cur"] = k

    def cam(name, t, cx, cy, s=S0, dur=0.6, ease="power2.inOut"):
        state["last"] = cam_of(name, cx, cy, s)
        tl.to(f"#lay-{sid(name)}", t, dur, ease, **state["last"])

    def focus(name, key, t, s=S0, dur=0.6, dy=0):
        b = bx(name, key)
        cam(name, t, b["x"] + b["w"] / 2, b["y"] + b["h"] / 2 + dy, s, dur)

    def hl(name, key, t, hold=1.0):
        sel = f"#hl-{sid(name)}-{key.replace(' ', '_')}"
        tl.fromto(sel, t, 0.25, {"opacity": 0, "scale": 1.15}, {"opacity": 1, "scale": 1}, "back.out(2)")
        tl.to(sel, t + hold, 0.25, "power1.in", opacity=0)

    def tap(name, key, t):
        sel = f"#tp-{sid(name)}-{key.replace(' ', '_')}"
        tl.fromto(sel, t - 0.35, 0.25, {"opacity": 0, "x": 30, "y": 40}, {"opacity": 1, "x": 0, "y": 0}, "power2.out")
        tl.fromto(f"{sel} .finger", t - 0.05, 0.12, {"scale": 1}, {"scale": 0.8}, "power2.in")
        tl.to(f"{sel} .finger", t + 0.07, 0.18, "back.out(3)", scale=1)
        tl.fromto(f"{sel} .rip", t, 0.5, {"scale": 0.2, "opacity": 0.9}, {"scale": 1.6, "opacity": 0, "immediateRender": False}, "power2.out")
        tl.to(sel, t + 0.6, 0.2, "power1.in", opacity=0)

    # --- 0 · Gancho: la web real entra con un golpe de zoom
    show("01-portada", 0, 195, 300, S0, first=True)
    tl.fromto("#panel", 0, 0.7, {"scale": 1.12, "y": 40}, {"scale": 1, "y": 0}, "power3.out")
    cam("01-portada", 0.0, 195, 330, S0, 1.2, "power2.out")
    hl("01-portada", "explorar", P("samuel"), 1.0)

    # --- 1 · Entra a samuelstore.online y crea tu cuenta o inicia sesión
    tl.fromto("#addr-url", P("samuelstore") , 0.5, {"backgroundColor": "rgba(0,163,255,0)"}, {"backgroundColor": "rgba(0,163,255,.25)"}, "power1.out")
    tl.to("#addr-url", P("crea"), 0.4, "power1.out", backgroundColor="rgba(0,163,255,0)")
    focus("01-portada", "registro", P("crea") - 0.3, S0 * 1.5, 0.6)
    hl("01-portada", "login", P("inicia"), 0.7)
    tap("01-portada", "registro", P("cuenta"))
    show("02-registro", P("cuenta") + 0.35, 195, 330, S0)

    # --- 2 · Catálogo: Videojuegos y Streaming
    show("03-juegos", P("catalogo") - 0.2, 195, 1460, S0)
    hl("03-juegos", "tabJuegos", P("videojuegos", 1), 0.8)
    hl("03-juegos", "tabStreaming", P("streaming", 2), 0.8)
    # --- 3 · Juegos: cada tarjeta se resalta al nombrarla y la cámara la sigue
    games = [("g_Free Fire", ("free", 1)), ("g_Roblox", ("roblox", 1)), ("g_Brawl Stars", ("brawl", 1)),
             ("g_Clash Royale", ("clash", 1)), ("g_Clash Of Clans", ("clash", 2)), ("g_FC Mobile", ("fc", 1)),
             ("g_Call Of Dutty", ("call", 1)), ("g_BloodStrike", ("blood", 1)), ("g_Tiktok", ("tiktok", 1))]
    cam("03-juegos", P("videojuegos", 2), 195, 1850, S0, 0.7)
    for key, w in games:
        gbx = bx("03-juegos", key)
        cam("03-juegos", max(P("videojuegos", 2) + 0.75, P(*w) - 0.3), 195, gbx["y"] + gbx["h"] / 2, S0, 0.35)
        hl("03-juegos", key, P(*w), 0.9)
    # --- 4 · Streaming
    show("04-streaming", P("streaming", 3) - 0.15, 195, 1700, S0)
    streams = [("s_Netflix", ("netflix", 1)), ("s_Disney", ("disney", 1)), ("s_Prime Video", ("prime", 1)),
               ("s_HBO MAX", ("hbo", 1)), ("s_Spotify", ("spotify", 1)), ("s_YOUTUBE", ("youtube", 1)),
               ("s_CRUNCHYROLL", ("crunchyroll", 1))]
    for key, w in streams:
        b = bx("04-streaming", key)
        cam("04-streaming", P(*w) - 0.25, 195, b["y"] + b["h"] / 2, S0, 0.4)
        hl("04-streaming", key, P(*w), 0.8)
    cam("04-streaming", P("muchos"), 195, 2100, S0 * 0.7, 0.6)

    # --- 5 · Elige Free Fire y toca el carrito del paquete
    show("03-juegos", P("elige"), 195, 1776, S0)
    # (la misma captura de juegos vuelve a entrar; se reutiliza con otro encuadre)
    tap("03-juegos", "g_Free Fire", P("free", 2) + 0.1)
    show("05-freefire", P("toca", 1) - 0.1, 195, 2140, S0 * 1.2)
    hl("05-freefire", "tarjeta", P("paquete"), 0.9)
    tap("05-freefire", "carrito", P("carrito", 1))
    tl.fromto("#price-tag", P("elige"), 0.4, {"y": 40, "opacity": 0}, {"y": 0, "opacity": 1}, "back.out(2)")
    tl.to("#price-tag", P("verificamos") - 0.2, 0.3, "power1.in", opacity=0)

    # --- 6 · Abre tu carrito y toca «Continuar al pago»
    show("06-agregado", P("abre") - 0.15, 195, 420, S0)
    tap("06-agregado", "flotante", P("carrito", 2))
    show("07-carrito", P("toca", 2) - 0.1, 195, 480, S0 * 1.2)
    tap("07-carrito", "continuar", P("continuar"))

    # --- 7 · Completar pedido: ID, depósito, referencia, fecha, comprobante, términos
    show("08-pago-vacio", P("escribe") - 0.15, 195, 1300, S0 * 1.15)
    hl("08-pago-vacio", "id", P("id"), 0.9)
    morph("09-pago-id", P("jugador"))
    focus("09-pago-id", "bancos", P("deposita") - 0.15, S0 * 1.15)
    hl("09-pago-id", "bancos", P("monto"), 1.4)
    morph("10-pago-datos", P("llena"))
    focus("10-pago-datos", "referencia", P("llena") + 0.32, S0 * 1.1, 0.5, dy=60)
    hl("10-pago-datos", "referencia", P("referencia"), 0.7)
    hl("10-pago-datos", "fecha", P("fecha"), 0.7)
    focus("10-pago-datos", "comprobante", P("sube") - 0.2, S0 * 1.1, 0.5)
    hl("10-pago-datos", "comprobante", P("comprobante", 1), 0.8)
    morph("11-pago-listo", P("acepta"))
    focus("11-pago-listo", "confirmar", P("acepta") + 0.32, S0 * 1.1, 0.5, dy=-40)
    hl("11-pago-listo", "terminos", P("terminos"), 0.8)
    tap("11-pago-listo", "confirmar", P("confirmar"))
    # --- 8 · O paga con tu saldo, sin comprobante
    focus("11-pago-listo", "saldo", P("si") - 0.2, S0 * 1.15, 0.6, dy=40)
    hl("11-pago-listo", "saldo", P("saldo", 2), 1.2)

    # --- 9 · Verificamos y recargamos · WhatsApp
    show("12-recibe", P("verificamos") - 0.15, 195, 560, S0)
    hl("12-recibe", "paso3", P("verificamos") + 0.1, 1.6)
    focus("12-recibe", "whatsapp", P("dudas") - 0.1, S0 * 1.25, 0.6, dy=230)
    tap("12-recibe", "whatsapp", P("whatsapp"))
    tl.fromto("#end-logo", P("escribenos"), 0.5, {"scale": 0.6, "opacity": 0}, {"scale": 1, "opacity": 1}, "back.out(2)")
    return "\n    ".join(tl.lines)


def world_html():
    x, y, w, h = PANEL
    return f"""
<div id="grid" class="grid"></div>
<div class="glow"></div>
<div id="panel" class="panel" style="left:{x}px;top:{y}px;width:{w}px;height:{h}px">
  <div class="addr"><div id="addr-url" class="addr-url">{icon('lock', 40, '#94a3b8', 2.4)}<span>samuelstore.online</span></div></div>
  <div id="screen" class="screen" style="width:{SW}px;height:{SH}px">{screens_html()}</div>
  <div id="price-tag" class="ptag">Precios ilustrativos</div>
</div>
<img id="end-logo" class="end-logo" src="assets/logo-transparente.png" alt="Samuel Store"/>
<div class="topfade" data-layout-ignore></div>
"""


WORLD_CSS = f"""
#mundo {{ position:absolute; inset:0; overflow:hidden; background:#05070c; font-family:Inter, sans-serif; }}
#mundo * {{ box-sizing:border-box; }}
.grid {{ position:absolute; inset:0;
  background-image:linear-gradient(rgba(255,255,255,.045) 2px, transparent 2px),
                   linear-gradient(90deg, rgba(255,255,255,.045) 2px, transparent 2px);
  background-size:90px 90px; }}
.glow {{ position:absolute; left:-200px; right:-200px; bottom:-520px; height:1100px; pointer-events:none;
  background:radial-gradient(ellipse at 50% 50%, rgba(0,163,255,.42), rgba(0,163,255,.10) 45%, transparent 70%); }}
.topfade {{ position:absolute; left:0; right:0; top:0; height:420px; pointer-events:none;
  background:linear-gradient(180deg, #05070c 0%, rgba(5,7,12,.9) 70%, rgba(5,7,12,0) 100%); }}
.panel {{ position:absolute; border-radius:44px; background:#0b1220; border:8px solid #1e293b; overflow:hidden;
  box-shadow:0 0 0 3px rgba(0,163,255,.35), 0 40px 120px rgba(0,0,0,.6), 0 0 80px rgba(0,163,255,.25); }}
.addr {{ height:{ADDR_H}px; display:flex; align-items:center; justify-content:center; padding:0 22px; background:#111a2b;
  border-bottom:2px solid #1e293b; }}
.addr-url {{ height:60px; border-radius:30px; padding:0 30px; display:flex; align-items:center; gap:14px; background:#0b1220;
  font-weight:800; font-size:46px; color:#e2e8f0; }}
.screen {{ position:relative; overflow:hidden; background:#090b10; }}
.scr {{ position:absolute; inset:0; opacity:0; }}
.layer {{ position:absolute; left:0; top:0; transform-origin:0 0; }}
.layer img {{ display:block; }}
.hl {{ position:absolute; border-radius:12px; border:3px solid #00A3FF; box-shadow:0 0 0 3px rgba(0,163,255,.25), 0 0 18px rgba(0,163,255,.8);
  opacity:0; pointer-events:none; }}
.tap {{ position:absolute; width:0; height:0; opacity:0; z-index:5; }}
.rip {{ position:absolute; left:-22px; top:-22px; width:44px; height:44px; border-radius:50%; border:4px solid #00A3FF;
  background:rgba(0,163,255,.25); display:block; opacity:0; }}
.finger {{ position:absolute; left:-6px; top:-2px; display:block; transform-origin:6px 2px;
  filter:drop-shadow(0 3px 4px rgba(0,0,0,.6)); }}
.finger svg {{ fill:#fff; }}
.ptag {{ position:absolute; right:26px; top:{ADDR_H + 18}px; padding:12px 26px; border-radius:999px; background:#facc15; color:#1f1300;
  font-weight:900; font-size:46px; opacity:0; box-shadow:0 10px 30px rgba(0,0,0,.4); }}
.end-logo {{ position:absolute; left:50%; top:560px; width:400px; height:287px; margin-left:-200px; opacity:0;
  filter:drop-shadow(0 0 30px rgba(0,0,0,.9)) drop-shadow(0 0 40px rgba(0,163,255,.5)); }}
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
    {build_world_timeline()}
    window.__timelines["mundo"] = tl;
  </script>
</template>
"""


# ---------------------------------------------------------------- subtítulos

KEYWORDS = {
    "streaming", "samuelstoreonline", "cuenta", "videojuegos", "freefire", "roblox", "brawlstars", "clashroyale",
    "clashofclans", "fcmobile", "callofdutymobile", "bloodstrike", "tiktok", "netflix", "disney", "primevideo",
    "hbomax", "spotify", "youtube", "crunchyroll", "carrito", "continuar", "id", "monto", "referencia", "fecha",
    "comprobante", "confirmar", "saldo", "recarga", "whatsapp", "juegos", "catalogo", "paso",
}
GOLD_KEYS = {"saldo"}
# Varias palabras habladas -> un solo bloque de subtítulo
DISPLAY_MERGE = [
    (["samuelstore", "punto", "online"], "samuelstore.online"),
    (["free", "fire"], "Free Fire"), (["brawl", "stars"], "Brawl Stars"), (["clash", "royale"], "Clash Royale"),
    (["clash", "of", "clans"], "Clash of Clans"), (["fc", "mobile"], "FC Mobile"),
    (["call", "of", "duty", "mobile"], "Call of Duty Mobile"), (["blood", "strike"], "Blood Strike"),
    (["prime", "video"], "Prime Video"), (["hbo", "max"], "HBO Max"), (["disney"], "Disney+"),
    (["continuar", "al", "pago"], "Continuar al pago"), (["confirmar", "pedido"], "Confirmar pedido"),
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
    """Efectos sutiles: cambio de pantalla (whoosh), toques (clic), resaltados (pop), escritura (teclado)."""
    c = []

    def add(name, t, vol, dur=None):
        c.append({"sfx": name, "t": round(max(0.0, t), 3), "vol": vol, **({"dur": round(dur, 3)} if dur else {})})

    add("impact-bass-1", 0.0, 0.3)
    for t in (P("cuenta") + 0.35, P("catalogo") - 0.2, P("streaming", 3) - 0.15, P("elige"), P("toca", 1) - 0.1,
              P("abre") - 0.15, P("toca", 2) - 0.1, P("escribe") - 0.15, P("verificamos") - 0.15):
        add("whoosh-short", t, 0.25)
    for t in (P("cuenta"), P("free", 2) + 0.1, P("carrito", 1), P("carrito", 2), P("continuar"), P("confirmar"), P("whatsapp")):
        add("click", t, 0.45)
    for w in (("free", 1), ("roblox", 1), ("brawl", 1), ("clash", 1), ("clash", 2), ("fc", 1), ("call", 1), ("blood", 1),
              ("tiktok", 1), ("netflix", 1), ("disney", 1), ("prime", 1), ("hbo", 1), ("spotify", 1), ("youtube", 1),
              ("crunchyroll", 1)):
        add("pop", P(*w), 0.14)
    add("typing", P("id"), 0.22, 0.6)
    add("typing", P("llena") + 0.1, 0.22, 0.8)
    add("pop", P("comprobante", 1), 0.2)
    add("pop", P("terminos"), 0.2)
    add("chime", P("saldo", 2), 0.25)
    add("sparkle", P("verificamos") + 0.1, 0.22)
    add("notification", P("dudas"), 0.22)
    add("sparkle", P("escribenos"), 0.22)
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
