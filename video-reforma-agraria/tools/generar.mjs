#!/usr/bin/env node
// Generador del vídeo "La Reforma Agraria" (HyperFrames).
// Lee transcript.json (tiempos de cada palabra) y voz.wav, y escribe:
//   index.html, compositions/mundo.html, compositions/subtitulos.html
// Uso: node tools/generar.mjs [--sin-subtitulos]
import fs from "node:fs";
import path from "node:path";
import { execFileSync } from "node:child_process";
import { fileURLToPath } from "node:url";
import { estaciones } from "./estaciones.mjs";

const HERE = path.dirname(fileURLToPath(import.meta.url));
const ROOT = path.resolve(HERE, "..");
const SIN_SUBS = process.argv.includes("--sin-subtitulos");

// ---------- Tiempos de la voz ----------
const WORDS = JSON.parse(fs.readFileSync(path.join(ROOT, "transcript.json"), "utf8"));
const norm = (s) =>
  s.toLowerCase().normalize("NFD").replace(/[̀-ͯ]/g, "").replace(/[^a-z0-9%]/g, "");
const NW = WORDS.map((w) => norm(w.text));
/** Momento en que EMPIEZA la n-ésima vez que se dice `palabra` (n desde 1). */
export function P(palabra, n = 1) {
  const k = norm(palabra);
  let c = 0;
  for (let i = 0; i < NW.length; i++) if (NW[i] === k && ++c === n) return +WORDS[i].start.toFixed(3);
  throw new Error(`P("${palabra}", ${n}) no está en la transcripción`);
}
/** Momento en que TERMINA esa palabra. */
export function PE(palabra, n = 1) {
  const k = norm(palabra);
  let c = 0;
  for (let i = 0; i < NW.length; i++) if (NW[i] === k && ++c === n) return +WORDS[i].end.toFixed(3);
  throw new Error(`PE("${palabra}", ${n}) no está en la transcripción`);
}
const DUR = +execFileSync("ffprobe", ["-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", path.join(ROOT, "voz.wav")])
  .toString().trim();
const D = Math.round(DUR * 30) / 30; // múltiplo de fotograma

// ---------- Iconos Phosphor ----------
const ICON_DIR = path.join(HERE, "node_modules/@phosphor-icons/core/assets/fill");
export function icon(name) {
  const svg = fs.readFileSync(path.join(ICON_DIR, `${name}-fill.svg`), "utf8");
  return svg.replace(/^<svg[^>]*>/, "").replace(/<\/svg>\s*$/, "");
}

// ---------- Construir estaciones ----------
const W = { html: [], svgBack: [], stBack: [], svgFront: [], js: [], cam: [], chars: [], extra: [] };
estaciones({ P, PE, D, icon, W });

// ---------- mundo.html ----------
const runtime = fs.readFileSync(path.join(HERE, "runtime.js"), "utf8");
const DATA = { D, cam: [W.cam[0], ...W.cam.slice(1).sort((a, b) => a.t - b.t)] };
const mundo = `<template>
<style>
  #root { position: absolute; inset: 0; overflow: hidden; background: #07090d; font-family: Inter, sans-serif; }
  #bgwrap { position: absolute; inset: 0; }
  #grid { position: absolute; inset: 0;
    background-image: linear-gradient(rgba(140,170,210,.07) 2px, transparent 2px), linear-gradient(90deg, rgba(140,170,210,.07) 2px, transparent 2px); }
  #glow { position: absolute; left: -20%; right: -20%; bottom: -380px; height: 1100px;
    background: radial-gradient(ellipse at 50% 70%, rgba(0,163,255,.30), rgba(34,197,94,.10) 45%, transparent 70%); }
  #motes { position: absolute; inset: 0; }
  .mote { position: absolute; left: 0; top: 0; border-radius: 50%; background: #9fd8ff; }
  #world { position: absolute; left: 0; top: 0; width: 1px; height: 1px; transform-origin: 0 0; will-change: transform; }
  #world svg.layer { position: absolute; left: 0; top: 0; overflow: visible; }
  .abs { position: absolute; }
  .card { background: #fff; color: #0b0f17; border-radius: 34px; box-shadow: 0 30px 80px rgba(0,0,0,.45); }
  .t46 { font-size: 46px; font-weight: 700; } .t52 { font-size: 52px; font-weight: 800; }
  .t60 { font-size: 60px; font-weight: 900; } .big { font-weight: 900; letter-spacing: -0.03em; }
  .roll { display: inline-flex; line-height: 1; font-variant-numeric: tabular-nums; }
  .roll .dg { display: inline-block; height: 1em; overflow: hidden; }
  .roll .strip { display: flex; flex-direction: column; }
  .roll .strip span { display: block; height: 1em; }
  .pill { white-space: nowrap; display: inline-flex; align-items: center; gap: 14px; padding: 16px 30px; border-radius: 999px; font-weight: 900; }
  .ic { display: inline-block; }
  .ic svg { width: 100%; height: 100%; display: block; }
${W.extra.filter((x) => x.css).map((x) => x.css).join("\n")}
</style>
<div id="root" data-composition-id="mundo" data-width="1080" data-height="1920" data-duration="${D}">
  <div id="bgwrap"><div id="grid"></div><div id="glow"></div><div id="motes"></div></div>
  <div id="world">
    <svg class="layer" width="1" height="1" id="svgback">${W.svgBack.join("\n")}</svg>
${W.stBack.join("\n")}
    <svg class="layer" width="1" height="1" id="svgchars"><g id="chars"></g></svg>
    <svg class="layer" width="1" height="1" id="svgfront">${W.svgFront.join("\n")}</svg>
${W.html.join("\n")}
  </div>
  <div id="vig" data-layout-ignore style="position:absolute;inset:0;pointer-events:none;background:linear-gradient(180deg,#07090d 0px,rgba(7,9,13,.92) 230px,rgba(7,9,13,0) 440px,rgba(7,9,13,0) 1520px,rgba(7,9,13,.9) 1760px)"></div>
</div>
<script src="assets/lib/gsap.min.js"></script>
<script>
(function(){
const DATA = ${JSON.stringify(DATA)};
${runtime}
const CHAR_DEFS = ${JSON.stringify(W.chars)};
const tl = gsap.timeline({ paused: true });
const $ = (s) => document.querySelector(s);
// ---- utilidades de animación (todas a tiempos absolutos) ----
function pop(sel, t, o = {}) { tl.fromTo(sel, { scale: o.from ?? 0.2, opacity: 0, transformOrigin: o.origin || "50% 50%" }, { scale: 1, opacity: 1, duration: o.d || 0.45, ease: o.ease || "back.out(1.8)", stagger: o.stagger || 0 }, t); }
function fadeIn(sel, t, d = 0.3) { tl.fromTo(sel, { opacity: 0 }, { opacity: 1, duration: d, ease: "power2.out" }, t); }
function blurIn(sel, t, o = {}) { tl.fromTo(sel, { opacity: 0, y: o.y ?? -160, filter: "blur(14px)" }, { opacity: 1, y: 0, filter: "blur(0px)", duration: o.d || 0.4, ease: "expo.out", stagger: o.stagger || 0 }, t); }
function draw(sel, t, d = 0.6, ease = "power2.inOut") { tl.fromTo(sel, { strokeDashoffset: 1.1 }, { strokeDashoffset: 0, duration: d, ease, stagger: 0 }, t); }
function to(sel, vars, t) { tl.to(sel, vars, t); }
function type(sel, t, d) { const n = document.querySelectorAll(sel + " .ch").length || 1; tl.fromTo(sel + " .ch", { opacity: 0 }, { opacity: 1, duration: 0.01, stagger: d / n, ease: "none" }, t); }
function shake(sel, t, amp = 14) { tl.fromTo(sel, { x: 0 }, { keyframes: [{ x: amp, duration: 0.05 }, { x: -amp * 0.8, duration: 0.05 }, { x: amp * 0.5, duration: 0.05 }, { x: 0, duration: 0.06 }] }, t); }
function roll(id, from, toVal, t, d = 0.6, spins = 0) {
  const strips = document.querySelectorAll("#" + id + " .strip");
  const f = String(from).padStart(strips.length, "0"), g = String(toVal).padStart(strips.length, "0");
  strips.forEach((s, i) => {
    const a = +f[i], b = +g[i];
    let target = b >= a ? b : b + 10;
    if (spins) target += 10 * Math.min(1, spins);
    tl.fromTo(s, { yPercent: -100 * a / 20 }, { yPercent: -100 * target / 20, duration: d + i * 0.06, ease: "power3.out" }, t);
  });
}
for (const c of CHAR_DEFS) buildChar(c);
buildBg();
${W.js.join("\n")}
// ---- vida continua: cámara, personajes, fondo ----
const life = { v: 0 };
tl.to(life, { v: 1, duration: DATA.D, ease: "none", onUpdate: () => render(tl.time()) }, 0);
render(0);
window.__timelines["mundo"] = tl;
})();
</script>
</template>
`;

// ---------- subtitulos.html ----------
import { subtitulos } from "./subtitulos.mjs";
const subs = subtitulos({ WORDS, D });

// ---------- index.html ----------
const index = `<!doctype html>
<html lang="es">
<head>
<meta charset="UTF-8" />
<meta name="viewport" content="width=1080, height=1920" />
<script src="assets/lib/gsap.min.js"></script>
<style>
  * { margin: 0; padding: 0; box-sizing: border-box; }
  html, body { width: 1080px; height: 1920px; overflow: hidden; background: #07090d; }
  #main { position: relative; width: 1080px; height: 1920px; font-family: Inter, sans-serif; }
</style>
</head>
<body>
<div id="main" data-composition-id="main" data-start="0" data-duration="${D}" data-width="1080" data-height="1920">
  <div id="mundo" data-composition-id="mundo" data-composition-src="compositions/mundo.html"
       data-start="0" data-duration="${D}" data-track-index="0" data-track-kind="graphics"
       data-width="1080" data-height="1920"></div>
${SIN_SUBS ? "" : `  <div id="subtitulos" data-composition-id="subtitulos" data-composition-src="compositions/subtitulos.html"
       data-start="0" data-duration="${D}" data-track-index="1" data-track-kind="captions"
       data-width="1080" data-height="1920"></div>`}
  <audio id="mezcla" class="clip" src="assets/audio/mezcla.wav" data-start="0" data-duration="${D}" data-track-index="2" data-volume="1"></audio>
</div>
<script>
  window.__timelines = window.__timelines || {};
  window.__timelines["main"] = gsap.timeline({ paused: true });
</script>
</body>
</html>
`;

// ---------- lista de efectos para la mezcla ----------
import { sonido } from "./sonido.mjs";
fs.writeFileSync(path.join(ROOT, "tools/sonido.json"), JSON.stringify({ D, cues: sonido({ P, cam: DATA.cam, js: W.js }) }, null, 1));
fs.mkdirSync(path.join(ROOT, "compositions"), { recursive: true });
fs.writeFileSync(path.join(ROOT, "compositions/mundo.html"), mundo);
fs.writeFileSync(path.join(ROOT, "compositions/subtitulos.html"), subs);
fs.writeFileSync(path.join(ROOT, "index.html"), index);
console.log(`OK · duración ${D}s · ${W.cam.length} claves de cámara · ${W.chars.length} personajes${SIN_SUBS ? " · SIN subtítulos" : ""}`);
