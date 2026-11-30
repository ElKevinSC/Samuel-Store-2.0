// Motor del mundo: cámara, personajes, fondo y "vida" continua.
// Todo es función del tiempo t (sin relojes ni azar sin semilla).
// Se inyecta dentro de compositions/mundo.html junto a `const DATA = {...}`.

const SVGNS = "http://www.w3.org/2000/svg";
const clamp = (v, a = 0, b = 1) => Math.max(a, Math.min(b, v));
const lerp = (a, b, p) => a + (b - a) * p;
const E = (name) => gsap.parseEase(name);
const easeIO = E("power2.inOut");

function mulberry32(a) {
  return function () {
    a |= 0; a = (a + 0x6d2b79f5) | 0;
    let t = Math.imul(a ^ (a >>> 15), 1 | a);
    t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t;
    return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
  };
}

// ---------- Cámara ----------
// DATA.cam: [{t, x, y, z, d, ease, dip}] — en t empieza a ir a (x,y,z) durante d segundos.
// dip > 0 = se aleja a mitad de viaje (z se reduce) para viajes largos.
let CAM_S0 = null;
function camBlend(s, c, t) {
  const p = clamp((t - c.t) / (c.d || 1e-6));
  const e = E(c.ease || "power2.inOut")(p);
  const dip = (c.dip || 0) * Math.sin(Math.PI * easeIO(p));
  return { x: lerp(s.x, c.x, e), y: lerp(s.y, c.y, e), z: lerp(s.z, c.z, e) * (1 - dip) };
}
function camUpTo(j, t) {
  const k = DATA.cam;
  for (let m = j; m >= 1; m--) if (k[m].t <= t) return camBlend(CAM_S0[m], k[m], t);
  return { x: k[0].x, y: k[0].y, z: k[0].z };
}
function camAt(t) {
  const k = DATA.cam;
  if (!CAM_S0) { CAM_S0 = []; for (let i = 1; i < k.length; i++) CAM_S0[i] = camUpTo(i - 1, k[i].t); }
  return camUpTo(k.length - 1, t);
}
const CX = 540, CY = 985; // centro de la zona útil en pantalla

// ---------- Personajes ----------
const CHARS = {};
function el(tag, attrs, parent) {
  const n = document.createElementNS(SVGNS, tag);
  for (const k in attrs) n.setAttribute(k, attrs[k]);
  if (parent) parent.appendChild(n);
  return n;
}
function buildChar(c) {
  const host = document.getElementById("chars");
  const g = el("g", { id: "ch-" + c.id }, host);
  const inner = el("g", {}, g);
  const col = c.colors;
  const legL = el("g", {}, inner), legR = el("g", {}, inner);
  for (const lg of [legL, legR]) {
    el("rect", { x: -12, y: 0, width: 24, height: 112, rx: 11, fill: col.pants }, lg);
    el("ellipse", { cx: 8, cy: 112, rx: 20, ry: 10, fill: col.shoes }, lg);
  }
  const torso = el("g", {}, inner);
  const armBack = el("g", {}, torso);
  el("rect", { x: -11, y: 0, width: 22, height: 100, rx: 11, fill: col.sleeve || col.shirt }, armBack);
  el("circle", { cx: 0, cy: 104, r: 13, fill: col.skin }, armBack);
  el("rect", { x: -44, y: -254, width: 88, height: 146, rx: 32, fill: col.shirt }, torso);
  if (c.extra === "sash") {
    el("path", { d: "M-34,-240 L-18,-248 L40,-126 L24,-118 Z", fill: "#4997D0" }, torso);
    el("path", { d: "M-24,-244 L-14,-248 L38,-130 L30,-126 Z", fill: "#ffffff", opacity: 0.9 }, torso);
  }
  if (c.extra === "tie") {
    el("path", { d: "M-8,-250 L8,-250 L5,-218 L10,-162 L0,-150 L-10,-162 L-5,-218 Z", fill: col.tie || "#111" }, torso);
  }
  if (c.extra === "medals") {
    el("rect", { x: -44, y: -254, width: 88, height: 14, rx: 6, fill: "#facc15", opacity: 0.85 }, torso);
    for (let i = 0; i < 3; i++) el("circle", { cx: -22 + i * 13, cy: -210, r: 6, fill: ["#facc15", "#ef4444", "#38bdf8"][i] }, torso);
    el("rect", { x: -44, y: -150, width: 88, height: 12, fill: "#1f1a10" }, torso);
  }
  if (c.extra === "suit") {
    el("path", { d: "M-16,-252 L0,-196 L16,-252 Z", fill: "#fff" }, torso);
    el("circle", { cx: 0, cy: -175, r: 5, fill: "#fff", opacity: 0.8 }, torso);
  }
  const head = el("g", {}, torso);
  const headIn = el("g", { transform: "translate(0,-116)" }, head);
  el("rect", { x: -11, y: -150, width: 22, height: 26, fill: col.skin }, headIn);
  el("circle", { cx: 0, cy: -190, r: 50, fill: col.skin }, headIn);
  if (c.hair) el("path", { d: "M-50,-196 Q-46,-246 0,-244 Q46,-246 50,-196 Q30,-222 -50,-196 Z", fill: c.hair }, headIn);
  const eyes = el("g", {}, headIn);
  const eyeL = el("ellipse", { cx: -17, cy: -192, rx: 6, ry: 8, fill: "#151515" }, eyes);
  const eyeR = el("ellipse", { cx: 17, cy: -192, rx: 6, ry: 8, fill: "#151515" }, eyes);
  el("circle", { cx: -28, cy: -172, r: 7, fill: "#ff8a7a", opacity: 0.35 }, headIn);
  el("circle", { cx: 28, cy: -172, r: 7, fill: "#ff8a7a", opacity: 0.35 }, headIn);
  const mouths = {
    neutral: el("path", { d: "M-12,-166 L12,-166", stroke: "#4a2a1a", "stroke-width": 5, "stroke-linecap": "round", fill: "none" }, headIn),
    smile: el("path", { d: "M-16,-170 Q0,-152 16,-170", stroke: "#4a2a1a", "stroke-width": 5, "stroke-linecap": "round", fill: "none" }, headIn),
    sad: el("path", { d: "M-15,-160 Q0,-174 15,-160", stroke: "#4a2a1a", "stroke-width": 5, "stroke-linecap": "round", fill: "none" }, headIn),
    open: el("ellipse", { cx: 0, cy: -164, rx: 9, ry: 12, fill: "#4a2a1a" }, headIn),
  };
  if (c.hat === "sombrero") {
    el("ellipse", { cx: 0, cy: -226, rx: 84, ry: 16, fill: "#e8c47a" }, headIn);
    el("path", { d: "M-40,-226 Q-38,-280 0,-282 Q38,-280 40,-226 Z", fill: "#f2d28e" }, headIn);
    el("rect", { x: -40, y: -240, width: 80, height: 10, fill: "#a0522d" }, headIn);
  }
  if (c.hat === "gorra") {
    el("path", { d: "M-46,-222 Q-48,-262 0,-266 Q48,-262 46,-222 Z", fill: col.hat || col.shirt }, headIn);
    el("rect", { x: -48, y: -228, width: 96, height: 12, rx: 5, fill: "#1a1a1a" }, headIn);
    el("ellipse", { cx: 18, cy: -218, rx: 40, ry: 8, fill: "#1a1a1a" }, headIn);
    el("circle", { cx: 0, cy: -246, r: 7, fill: "#facc15" }, headIn);
  }
  if (c.hat === "casco") {
    el("path", { d: "M-56,-212 Q-54,-268 0,-270 Q54,-268 56,-212 Z", fill: col.hat || "#4d5b33" }, headIn);
    el("rect", { x: -60, y: -216, width: 120, height: 10, rx: 5, fill: "#3b4727" }, headIn);
  }
  if (c.hat === "bombin") {
    el("ellipse", { cx: 0, cy: -228, rx: 66, ry: 12, fill: "#151515" }, headIn);
    el("path", { d: "M-42,-228 Q-42,-290 0,-290 Q42,-290 42,-228 Z", fill: "#202020" }, headIn);
    el("rect", { x: -42, y: -240, width: 84, height: 9, fill: col.shirt }, headIn);
  }
  const armFront = el("g", {}, torso);
  el("rect", { x: -11, y: 0, width: 22, height: 100, rx: 11, fill: col.sleeve || col.shirt }, armFront);
  el("circle", { cx: 0, cy: 104, r: 13, fill: col.skin }, armFront);
  const prop = el("g", { opacity: 0 }, armFront);
  if (c.prop === "maleta") {
    el("rect", { x: -34, y: 104, width: 68, height: 52, rx: 8, fill: "#8b5a2b" }, prop);
    el("rect", { x: -12, y: 96, width: 24, height: 10, rx: 4, fill: "none", stroke: "#5b3a1a", "stroke-width": 4 }, prop);
  }
  if (c.prop === "papel") {
    el("rect", { x: -26, y: 96, width: 60, height: 76, rx: 6, fill: "#fff" }, prop);
    el("rect", { x: -18, y: 110, width: 40, height: 6, rx: 3, fill: "#94a3b8" }, prop);
    el("rect", { x: -18, y: 124, width: 34, height: 6, rx: 3, fill: "#94a3b8" }, prop);
  }
  if (c.prop === "flag") {
    el("rect", { x: -4, y: 80, width: 8, height: 200, rx: 3, fill: "#8a5a32" }, prop);
    el("path", { d: "M4,280 L90,254 L4,228 Z", fill: "#facc15" }, prop);
  }
  CHARS[c.id] = { c, g, inner, legL, legR, torso, armBack, armFront, head, eyeL, eyeR, mouths, prop, seed: mulberry32(c.seed || 1) };
}

// Valores por defecto de pose.
const BASE = { armF: 8, armB: 8, lean: 0, rot: 0, tilt: 0, prop: 0, squash: 0 };
function poseAt(c, t) {
  const s = { ...BASE, mood: "neutral", moodT: -9 };
  for (const k of c.pose || []) {
    if (t < k.t) break;
    const p = E(k.ease || "power2.out")(clamp((t - k.t) / (k.d || 0.3)));
    for (const key in k.p) {
      if (key === "mood") { if (s.mood !== k.p.mood) { s.prevMood = s.mood; s.mood = k.p.mood; s.moodT = k.t; } }
      else s[key] = lerp(s[key], k.p[key], p);
    }
  }
  return s;
}
// Posición: [{t, x, y, d, ease, gait}] → se mueve a (x,y) empezando en t durante d.
function posAt(c, t) {
  const k = c.path;
  let x = k[0].x, y = k[0].y, moving = 0, gait = "walk", facing = c.facing || 1;
  for (let i = 1; i < k.length; i++) {
    const s = k[i];
    if (t < s.t) break;
    const p = clamp((t - s.t) / s.d);
    const nx = lerp(x, s.x, E(s.ease || "power1.inOut")(p));
    const ny = lerp(y, s.y, E(s.ease || "power1.inOut")(p));
    if (p < 1) { moving = 1; gait = s.gait || "walk"; if (s.x !== x) facing = s.x > x ? 1 : -1; }
    else if (s.face) facing = s.face;
    x = nx; y = ny;
    if (p < 1) break;
  }
  if (c.faceKeys) for (const f of c.faceKeys) if (t >= f.t) facing = f.f;
  return { x, y, moving, gait, facing };
}
function drawChar(id, t) {
  const C = CHARS[id];
  if (!C) return;
  const c = C.c;
  if (c.vis && !c.vis.some(([a, b]) => t >= a && t < b)) { C.g.setAttribute("visibility", "hidden"); return; }
  C.g.setAttribute("visibility", "visible");
  const pos = posAt(c, t);
  const pose = poseAt(c, t);
  const sc = c.scale || 1;
  // pasos: fase por distancia recorrida (aprox. con el tiempo)
  const run = pos.gait === "run";
  const freq = run ? 11 : 7;
  const sw = pos.moving ? Math.sin(t * freq) : 0;
  const ampL = run ? 38 : 24;
  const bob = pos.moving ? -Math.abs(Math.sin(t * freq)) * (run ? 14 : 7) : 0;
  const breath = Math.sin(t * 2.2 + (c.seed || 1)) * 2.2;
  C.g.setAttribute("transform", `translate(${pos.x},${pos.y}) scale(${pos.facing * sc},${sc})`);
  const lean = pose.lean + (run && pos.moving ? 10 : 0);
  // squash al cambiar de ánimo
  const sq = Math.max(0, 1 - (t - pose.moodT) / 0.25);
  const sqY = 1 - 0.06 * Math.sin(Math.PI * clamp(1 - sq)) * (sq > 0 ? 1 : 0) + pose.squash;
  C.inner.setAttribute("transform", `rotate(${pose.rot}) translate(0,${bob}) scale(1,${sqY})`);
  C.legL.setAttribute("transform", `translate(-18,-118) rotate(${sw * ampL})`);
  C.legR.setAttribute("transform", `translate(18,-118) rotate(${-sw * ampL})`);
  C.torso.setAttribute("transform", `translate(0,${breath * 0.5}) rotate(${lean} 0 -118)`);
  const armSwing = pos.moving ? sw * (run ? 45 : 26) : Math.sin(t * 2.2 + (c.seed || 1)) * 2;
  C.armFront.setAttribute("transform", `translate(30,-236) rotate(${-pose.armF + armSwing})`);
  C.armBack.setAttribute("transform", `translate(-30,-236) rotate(${pose.armB - armSwing})`);
  C.head.setAttribute("transform", `translate(0,${breath}) rotate(${pose.tilt} 0 -256)`);
  // parpadeo: cada 2,6–4 s según semilla
  const r = mulberry32((c.seed || 1) * 97);
  let tb = 0.8 + r() * 1.5, blink = 1;
  while (tb < t + 0.2) { if (t >= tb && t < tb + 0.13) blink = 0.12; tb += 2.6 + r() * 1.4; }
  if (pose.mood === "shock") blink = 1.35;
  C.eyeL.setAttribute("ry", 8 * blink); C.eyeR.setAttribute("ry", 8 * blink);
  const m = pose.mood === "shock" ? "open" : pose.mood;
  for (const k in C.mouths) C.mouths[k].setAttribute("opacity", k === m ? 1 : 0);
  C.prop.setAttribute("opacity", pose.prop);
}

// ---------- Fondo ----------
const PARTS = [];
function buildBg() {
  const host = document.getElementById("motes");
  const r = mulberry32(7);
  for (let i = 0; i < 36; i++) {
    const d = document.createElement("div");
    d.className = "mote";
    const s = 4 + r() * 8;
    d.style.width = d.style.height = s + "px";
    host.appendChild(d);
    PARTS.push({ d, x: r() * 1300 - 100, y: r() * 2200 - 100, sp: 0.15 + r() * 0.5, ph: r() * 6.28, a: 0.15 + r() * 0.35 });
  }
}

function render(t) {
  const cam = camAt(t);
  const prev = camAt(Math.max(0, t - 1 / 30));
  const speed = Math.hypot(cam.x - prev.x, cam.y - prev.y) * 30 * cam.z + Math.abs(cam.z - prev.z) * 30 * 900;
  const blur = clamp((speed - 900) / 2600, 0, 1) * 7;
  const W = document.getElementById("world");
  W.style.transform = `translate(${CX - cam.x * cam.z}px, ${CY - cam.y * cam.z}px) scale(${cam.z})`;
  W.style.filter = blur > 0.2 ? `blur(${blur.toFixed(2)}px)` : "none";
  const bg = document.getElementById("grid");
  const gx = -cam.x * cam.z * 0.35, gy = -cam.y * cam.z * 0.35;
  bg.style.backgroundPosition = `${gx}px ${gy}px`;
  bg.style.backgroundSize = `${90 * (0.6 + 0.4 * cam.z)}px ${90 * (0.6 + 0.4 * cam.z)}px`;
  for (const p of PARTS) {
    const x = ((p.x - cam.x * 0.55 * p.sp + Math.sin(t * 0.5 + p.ph) * 18) % 1300 + 1300) % 1300 - 110;
    const y = ((p.y - cam.y * 0.55 * p.sp - t * 14 * p.sp) % 2200 + 2200) % 2200 - 140;
    p.d.style.transform = `translate(${x}px, ${y}px)`;
    p.d.style.opacity = p.a;
  }
  document.getElementById("vig").style.opacity = clamp((cam.z - 0.3) / 0.5, 0.25, 1);
  for (const id in CHARS) drawChar(id, t);
  if (window.__renderExtra) window.__renderExtra(t, cam);
}
