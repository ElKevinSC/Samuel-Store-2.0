// Utilidades compartidas por todas las escenas.
// Cada escena ("estación") vive en un recuadro de 1080 × 1920 del mundo, desplazado (dx, dy).
// Dentro de la estación se usan coordenadas locales: la zona útil va de y = 440 a y = 1500.
export const RED = "#ef4444", GREEN = "#22c55e", BLUE = "#00A3FF", GRAY = "#273140", INK = "#0b0f17", GOLD = "#facc15";

// Personajes (se distinguen por color y ropa)
export const LOOK = {
  campesino: { colors: { skin: "#b9784a", shirt: "#f4f1e8", sleeve: "#f4f1e8", pants: "#2f8f4e", shoes: "#5b3a22" }, hat: "sombrero", seed: 3 },
  campesina: { colors: { skin: "#a86f45", shirt: "#e05d8c", sleeve: "#e05d8c", pants: "#3b82f6", shoes: "#5b3a22" }, hair: "#1c1917", seed: 37 },
  rico: { colors: { skin: "#f0c8a0", shirt: "#c2262e", sleeve: "#c2262e", pants: "#8f1b22", shoes: "#111" }, hat: "bombin", extra: "suit", seed: 5 },
  rico2: { colors: { skin: "#e8b88e", shirt: "#d9363e", sleeve: "#d9363e", pants: "#9e1f26", shoes: "#111" }, hat: "bombin", extra: "suit", seed: 9 },
  arbenz: { colors: { skin: "#e0b08a", shirt: "#5d6675", sleeve: "#5d6675", pants: "#3f4652", shoes: "#111" }, hair: "#2a2320", extra: "sash", seed: 11 },
  ejecutivo: { colors: { skin: "#f3cfae", shirt: "#2563eb", sleeve: "#2563eb", pants: "#1e3a8a", shoes: "#111", tie: GOLD }, hair: "#c9a26b", extra: "tie", seed: 13 },
  ubico: { colors: { skin: "#e3b48c", shirt: "#3f4a2a", sleeve: "#3f4a2a", pants: "#2c3420", shoes: "#111", hat: "#3f4a2a" }, hat: "gorra", extra: "medals", seed: 17 },
  castillo: { colors: { skin: "#d9a57a", shirt: "#a8915a", sleeve: "#a8915a", pants: "#7d6b40", shoes: "#3a2a1a", hat: "#a8915a" }, hat: "gorra", seed: 19 },
  dulles: { colors: { skin: "#f2d0b4", shirt: "#6b7280", sleeve: "#6b7280", pants: "#4b5563", shoes: "#111", tie: "#1e3a8a" }, hair: "#d6d3d1", extra: "tie", seed: 23 },
  dulles2: { colors: { skin: "#efc9a9", shirt: "#57606e", sleeve: "#57606e", pants: "#3f4652", shoes: "#111", tie: "#7f1d1d" }, hair: "#e7e5e4", extra: "tie", seed: 29 },
  soldado: { colors: { skin: "#c58d60", shirt: "#556b2f", sleeve: "#556b2f", pants: "#3f5122", shoes: "#1a1a1a", hat: "#4d5b33" }, hat: "casco", seed: 31 },
};

// Rodillo de números. Las cifras se animan con roll(id, de, a, t).
export function roller(id, digits, cls = "", style = "") {
  const strip = Array.from({ length: 20 }, (_, i) => `<span>${i % 10}</span>`).join("");
  let out = `<span id="${id}" class="roll ${cls}" data-layout-ignore style="${style}">`;
  for (const ch of digits) out += /\d/.test(ch) ? `<span class="dg"><span class="strip">${strip}</span></span>` : `<span>${ch === " " ? "&thinsp;&nbsp;" : ch}</span>`;
  return out + "</span>";
}

// Siluetas estilizadas (lon, lat aproximadas)
const GT = [[-92.24,14.53],[-92.12,15.0],[-92.21,15.26],[-91.73,16.07],[-90.44,16.08],[-90.7,16.5],[-91.05,16.9],[-91.44,17.25],[-90.98,17.25],[-90.98,17.82],[-89.15,17.82],[-89.15,15.9],[-88.93,15.89],[-88.6,15.72],[-88.22,15.72],[-88.7,15.3],[-89.15,15.07],[-89.22,14.87],[-89.35,14.42],[-89.6,14.2],[-90.1,13.75],[-90.6,13.92],[-91.2,13.95],[-91.7,14.15]];
const HN = [[-89.35,14.42],[-89.22,14.87],[-89.15,15.07],[-88.7,15.3],[-88.22,15.72],[-87.6,15.9],[-86.9,15.75],[-86.0,15.95],[-85.0,15.98],[-84.3,15.8],[-83.5,15.25],[-83.15,15.0],[-84.0,14.75],[-84.7,14.65],[-85.1,14.3],[-85.75,13.85],[-86.4,13.75],[-86.75,13.25],[-87.3,12.98],[-87.5,13.4],[-87.8,13.85],[-88.5,13.95],[-89.0,14.2]];
export const shapePath = (pts, x0, y0, k, lon0 = 92.3, lat0 = 17.9) =>
  "M" + pts.map(([lo, la]) => `${(x0 + (lo + lon0) * k).toFixed(1)},${(y0 + (lat0 - la) * k).toFixed(1)}`).join(" L") + " Z";
export const gtPath = (x0, y0, k) => shapePath(GT, x0, y0, k);
export const hnPath = (x0, y0, k) => shapePath(HN, x0, y0, k);
export const geo = (lon, lat, x0, y0, k) => [x0 + (lon + 92.3) * k, y0 + (17.9 - lat) * k];

// Texto que se escribe letra a letra (las palabras no se parten al cambiar de línea).
export const typed = (txt) =>
  txt.split(" ").map((w) => `<span style="white-space:nowrap">${[...w].map((c) => `<span class="ch">${c}</span>`).join("")}</span>`).join(" ");

let ICON = null;
export const setIcon = (f) => (ICON = f);
export const svgIcon = (name, size, color, extra = "") =>
  `<span class="ic" style="width:${size}px;height:${size}px;color:${color};${extra}"><svg viewBox="0 0 256 256" fill="currentColor">${ICON(name)}</svg></span>`;

// Rótulo de bloque numerado.
export const badge = (id, n, txt, color = BLUE) =>
  `<div id="${id}" style="display:inline-flex;align-items:center;gap:22px">
     <span id="${id}-n" style="display:inline-flex;width:104px;height:104px;border-radius:50%;background:${color};color:${color === RED ? "#fff" : INK};font-size:66px;font-weight:900;align-items:center;justify-content:center">${n}</span>
     <span id="${id}-t" class="big" style="font-size:66px;color:#fff;white-space:nowrap">${txt}</span></div>`;

const COL = 1160, ROW = 1500; // separación entre estaciones
let LAST = null, ROADN = 0, SID = 0;
export const GOES = []; // [{t, d, id}] cuándo llega la cámara a cada estación

/** Estación en la columna c y fila r de la rejilla del mundo. */
export function estacion(W, c, r) {
  const dx = c * COL, dy = r * ROW, id = ++SID;
  const S = {
    dx, dy, id,
    here: (t) => GOES.push({ t, d: 0, id }),
    html: (s) => W.html.push(`<div class="abs" style="left:${dx}px;top:${dy}px">${s}</div>`),
    svg: (s) => W.stBack.push(`<svg class="layer" width="1" height="1" style="left:${dx}px;top:${dy}px">${s}</svg>`),
    cam: (o) => W.cam.push({ ...o, x: o.x + dx, y: o.y + dy }),
    char: (cid, look, o) =>
      W.chars.push({ id: cid, ...LOOK[look], ...o, st: id, path: o.path.map((p) => ({ ...p, x: p.x + dx, y: p.y + dy })) }),
    js: (s) => W.js.push(s),
    /** Viaje de cámara hasta esta estación (con su tramo de camino dibujándose a la vez). */
    go(t, o = {}) {
      const x = (o.x ?? 540) + dx, y = (o.y ?? 985) + dy, z = o.z ?? 1;
      const d = o.d ?? 0.8;
      if (LAST && o.road !== false) {
        const [x1, y1] = LAST, id = `road${++ROADN}`;
        const my = (y1 + y) / 2;
        const path = Math.abs(y - y1) < 50
          ? `M${x1},${y1 + 520} C${x1 + (x - x1) * 0.3},${y1 + 640} ${x - (x - x1) * 0.3},${y + 400} ${x},${y + 520}`
          : `M${x1},${y1} C${x1},${my} ${x},${my} ${x},${y}`;
        W.svgBack.unshift(road(id, path));
        W.js.push(`draw("#${id}, #${id}c", ${t}, ${d});`);
      }
      const dist = LAST ? Math.hypot(x - LAST[0], y - LAST[1]) : 0;
      GOES.push({ t, d, id });
      W.cam.push({ t, d, x, y, z, dip: o.dip ?? (dist > 2500 ? 0.6 : dist > 1300 ? 0.38 : 0.22), ease: o.ease });
      LAST = [x, y];
    },
  };
  return S;
}
export const road = (id, d) =>
  `<path id="${id}" pathLength="1" stroke-dasharray="1 1.2" stroke-dashoffset="1.1" d="${d}" fill="none" stroke="#3b2f25" stroke-width="64" stroke-linecap="round"/>
   <path id="${id}c" pathLength="1" stroke-dasharray="1 1.2" stroke-dashoffset="1.1" d="${d}" fill="none" stroke="#f5d9a8" stroke-opacity=".35" stroke-width="6" stroke-linecap="round"/>`;
export const setLast = (x, y) => (LAST = [x, y]);

// Personas en cuadrícula (iconos), útil para 2 %, 200 000, etc.
export const people = (n, cls, size, color, iconName = "user") =>
  Array.from({ length: n }, (_, i) => `<div class="ic ${cls}" data-i="${i}" style="width:${size}px;height:${size}px;color:${color}"><svg viewBox="0 0 256 256" fill="currentColor">${ICON(iconName)}</svg></div>`).join("");

/** Ventanas en las que la cámara está en cada estación: [llegada, llegada a la siguiente]. */
export function ventanas(extraDesde) {
  const g = [...GOES].sort((a, b) => a.t - b.t);
  const out = {};
  g.forEach((e, i) => {
    const next = g[i + 1];
    (out[e.id] ||= []).push([e.t - 0.05, next ? next.t + next.d + 0.05 : 1e9]);
  });
  for (const id in out) out[id].push([extraDesde, 1e9]);
  return out;
}
