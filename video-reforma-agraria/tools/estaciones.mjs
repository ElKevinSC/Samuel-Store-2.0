import { resto } from "./estaciones2.mjs";
// Escenas (estaciones) del mundo. Cada una añade markup, tweens, cámara y personajes,
// todo colgado de los tiempos de la voz con P("palabra", n).
export const RED = "#ef4444", GREEN = "#22c55e", BLUE = "#00A3FF", GRAY = "#273140";

// Personajes (colores y ropa distintos)
export const LOOK = {
  campesino: { colors: { skin: "#b9784a", shirt: "#f4f1e8", sleeve: "#f4f1e8", pants: "#2f8f4e", shoes: "#5b3a22" }, hat: "sombrero", seed: 3 },
  rico: { colors: { skin: "#f0c8a0", shirt: "#c2262e", sleeve: "#c2262e", pants: "#8f1b22", shoes: "#111" }, hat: "bombin", extra: "suit", seed: 5 },
  rico2: { colors: { skin: "#e8b88e", shirt: "#d9363e", sleeve: "#d9363e", pants: "#9e1f26", shoes: "#111" }, hat: "bombin", extra: "suit", seed: 9 },
  arbenz: { colors: { skin: "#e0b08a", shirt: "#5d6675", sleeve: "#5d6675", pants: "#3f4652", shoes: "#111" }, hair: "#2a2320", extra: "sash", seed: 11 },
  ejecutivo: { colors: { skin: "#f3cfae", shirt: "#2563eb", sleeve: "#2563eb", pants: "#1e3a8a", shoes: "#111", tie: "#facc15" }, hair: "#c9a26b", extra: "tie", seed: 13 },
};

// Rodillo de números: devuelve el HTML. Las cifras se animan con roll(id, de, a, t).
export function roller(id, digits, cls = "", style = "") {
  const strip = Array.from({ length: 20 }, (_, i) => `<span>${i % 10}</span>`).join("");
  let out = `<span id="${id}" class="roll ${cls}" data-layout-ignore style="${style}">`;
  for (const ch of digits) out += /\d/.test(ch) ? `<span class="dg"><span class="strip">${strip}</span></span>` : `<span>${ch === " " ? "&thinsp;&nbsp;" : ch}</span>`;
  return out + "</span>";
}

// Silueta estilizada de Guatemala (lon, lat aproximadas).
const GT = [[-92.24,14.53],[-92.12,15.0],[-92.21,15.26],[-91.73,16.07],[-90.44,16.08],[-90.7,16.5],[-91.05,16.9],[-91.44,17.25],[-90.98,17.25],[-90.98,17.82],[-89.15,17.82],[-89.15,15.9],[-88.93,15.89],[-88.6,15.72],[-88.22,15.72],[-88.7,15.3],[-89.15,15.07],[-89.22,14.87],[-89.35,14.42],[-89.6,14.2],[-90.1,13.75],[-90.6,13.92],[-91.2,13.95],[-91.7,14.15]];
function gtPath(x0, y0, k) {
  return "M" + GT.map(([lo, la]) => `${(x0 + (lo + 92.3) * k).toFixed(1)},${(y0 + (17.9 - la) * k).toFixed(1)}`).join(" L") + " Z";
}

export function estaciones({ P, PE, D, icon, W }) {
  const js = (s) => W.js.push(s);
  const cam = (o) => W.cam.push(o);
  const char = (id, look, o) => W.chars.push({ id, ...LOOK[look], ...o });

  // =====================================================================
  // GANCHO · "En 1952, Guatemala repartió la tierra. Dos años después, derribaron a su presidente."
  // =====================================================================
  const tGua = P("guatemala"), tRep = P("repartio"), tTie = P("tierra"), tDos = P("dos"), tAnos = P("anos");
  const tDerr = P("derribaron"), tPres = P("presidente");
  cam({ t: 0, x: 540, y: 1060, z: 0.8 });
  cam({ t: 0, d: 0.9, x: 540, y: 985, z: 1.0, ease: "expo.out" });
  cam({ t: tDerr - 0.02, d: 0.12, x: 568, y: 975, z: 1.0, ease: "power2.out" });
  cam({ t: tDerr + 0.1, d: 0.5, x: 540, y: 985, z: 1.0, ease: "elastic.out(1,0.4)" });

  // Año con rodillo
  W.html.push(`<div class="abs" style="left:0;top:465px;width:1080px;text-align:center">
    <div id="h-year" style="display:inline-block;font-size:220px;color:#fff" class="big">${roller("h-yr", "1952")}</div></div>`);
  js(`tl.fromTo("#h-year", { opacity: 0.85, y: -140, scale: 1.5, filter: "blur(6px)" }, { opacity: 1, y: 0, scale: 1, filter: "blur(0px)", duration: 0.45, ease: "expo.out" }, 0);`);
  js(`roll("h-yr", "1952", "1954", ${tDos}, 0.55); to("#h-year", { color: "${RED}", duration: 0.3 }, ${tAnos});`);

  // Mapa
  const mp = gtPath(150, 715, 188);
  W.svgBack.push(`<defs><clipPath id="h-mapclip"><path d="${mp}"/></clipPath></defs>
  <g id="h-map" style="transform-origin:540px 1110px">
    <path d="${mp}" fill="#141b25" stroke="#3b4a5c" stroke-width="7" stroke-linejoin="round"/>
    <g clip-path="url(#h-mapclip)">
      <rect id="h-green" x="100" y="700" width="880" height="840" fill="${GREEN}" opacity="0.9"/>
      <rect id="h-red" x="100" y="700" width="880" height="840" fill="${RED}" opacity="0"/>
      ${Array.from({ length: 9 }, (_, i) => `<path class="h-gl" pathLength="1" stroke-dasharray="1 1.2" d="M${150 + i * 90},700 L${150 + i * 90},1540" stroke="#0b3d1f" stroke-width="7" opacity=".55"/>`).join("")}
      ${Array.from({ length: 9 }, (_, i) => `<path class="h-gl" pathLength="1" stroke-dasharray="1 1.2" d="M100,${760 + i * 90} L980,${760 + i * 90}" stroke="#0b3d1f" stroke-width="7" opacity=".55"/>`).join("")}
    </g>
    <path d="${mp}" fill="none" stroke="#cfe3ff" stroke-opacity=".5" stroke-width="5" stroke-linejoin="round"/>
  </g>`);
  js(`tl.fromTo("#h-map", { scale: 1.35, opacity: 1 }, { scale: 1, opacity: 1, duration: 0.55, ease: "back.out(1.6)" }, 0);`);
  js(`tl.fromTo("#h-green", { attr: { y: 1540 } }, { attr: { y: 700 }, duration: 0.7, ease: "power2.inOut" }, ${tGua});`);
  js(`tl.fromTo(".h-gl", { strokeDashoffset: 1.1 }, { strokeDashoffset: 0, stagger: 0.03, duration: 0.45, ease: "power2.out" }, ${tRep});`);
  js(`tl.to("#h-red", { opacity: 0.92, duration: 0.45, ease: "power2.out" }, ${tDerr + 0.1});`);
  // Plantas
  const plants = [[300, 1060], [450, 1210], [620, 1020], [770, 1180], [560, 870], [470, 1370], [690, 1340]];
  W.html.push(plants.map(([x, y], i) => `<div class="abs" style="left:${x - 34}px;top:${y - 68}px;width:68px;height:68px"><div class="ic h-plant" style="width:68px;height:68px;color:#bbf7d0">${`<svg viewBox="0 0 256 256" fill="currentColor">${icon("plant")}</svg>`}</div></div>`).join(""));
  js(`pop(".h-plant", ${tRep + 0.15}, { stagger: 0.07, origin: "50% 100%" });`);
  js(`tl.to(".h-plant", { scaleY: 0.45, rotation: (i) => (i % 2 ? 25 : -25), color: "#7c4a2a", duration: 0.4, ease: "power2.in", stagger: 0.04, transformOrigin: "50% 100%" }, ${tDerr + 0.2});`);
  // Etiqueta GUATEMALA
  W.html.push(`<div class="abs" style="left:0;top:${765}px;width:1080px;text-align:center"><span id="h-gt" class="pill" style="background:#fff;color:#0b0f17;font-size:58px">${`<span class="ic" style="width:56px;height:56px;color:${GREEN}"><svg viewBox="0 0 256 256" fill="currentColor">${icon("map-pin")}</svg></span>`}GUATEMALA</span></div>`);
  js(`pop("#h-gt", ${tGua});`);
  js(`to("#h-gt", { y: -36, scale: 0.9, duration: 0.4, ease: "power2.inOut" }, ${tDos});`);
  // Cartel "presidente derrocado"
  W.html.push(`<div class="abs" style="left:0;top:${1180}px;width:1080px;text-align:center"><span id="h-pres" class="pill" style="background:${RED};color:#fff;font-size:56px">${`<span class="ic" style="width:56px;height:56px"><svg viewBox="0 0 256 256" fill="currentColor">${icon("warning-circle")}</svg></span>`}PRESIDENTE DERROCADO</span></div>`);
  js(`pop("#h-pres", ${tPres}, { from: 1.6, ease: "expo.out", d: 0.35 });`);
  js(`tl.fromTo("#h-pres", { rotation: -6 }, { rotation: -3, duration: 0.35, ease: "expo.out" }, ${tPres});`);

  // Personajes del gancho
  char("campe1", "campesino", {
    prop: "flag", scale: 0.86,
    path: [{ x: -160, y: 1495 }, { t: 0, d: 0.95, x: 210, y: 1495, gait: "run", ease: "power2.out" }],
    pose: [
      { t: 0, d: 0.01, p: { mood: "neutral" } },
      { t: tRep, d: 0.25, p: { mood: "smile" } },
      { t: tTie - 0.25, d: 0.3, p: { armF: 165, prop: 1 }, ease: "back.out(2)" },
      { t: tDerr + 0.12, d: 0.25, p: { mood: "shock", armF: 120, armB: 120, prop: 0, lean: -6 } },
      { t: tPres + 0.3, d: 0.4, p: { mood: "sad", armF: 6, armB: 6, lean: 4, tilt: 8 } },
    ],
  });
  char("arbenz1", "arbenz", {
    scale: 0.86, facing: -1,
    path: [{ x: 1250, y: 1495 }, { t: 0.25, d: 1.1, x: 880, y: 1495, gait: "walk", ease: "power1.out", face: -1 }],
    pose: [
      { t: tGua, d: 0.3, p: { mood: "smile" } },
      { t: tRep, d: 0.3, p: { armF: 130 }, ease: "back.out(2)" },
      { t: tRep + 0.55, d: 0.3, p: { armF: 100 } },
      { t: tRep + 0.85, d: 0.3, p: { armF: 130 } },
      { t: tTie + 0.4, d: 0.35, p: { armF: 10 } },
      { t: tDerr, d: 0.15, p: { mood: "shock", armF: 150, armB: 150 } },
      { t: tDerr + 0.08, d: 0.55, p: { rot: 84 }, ease: "bounce.out" },
    ],
  });

  // Camino: del gancho al contexto
  const road1 = "M540,1580 C540,1720 900,1660 1150,1700 S1300,1840 1330,1960";
  W.svgBack.unshift(`<path id="road1" pathLength="1" stroke-dasharray="1 1.2" stroke-dashoffset="1.1" d="${road1}" fill="none" stroke="#3b2f25" stroke-width="64" stroke-linecap="round"/>
  <path id="road1c" pathLength="1" stroke-dasharray="1 1.2" stroke-dashoffset="1.1" d="${road1}" fill="none" stroke="#f5d9a8" stroke-opacity=".35" stroke-width="6" stroke-linecap="round"/>`);

  // =====================================================================
  // CONTEXTO · "El 2 % de los dueños tenía el 70 % de la tierra."
  // =====================================================================
  const tEl = P("el"), t2 = P("2%"), tDue = P("duenos"), t70 = P("70%"), tTie2 = P("tierra", 2);
  const travel1 = tPres + 0.35;
  js(`draw("#road1, #road1c", ${travel1}, 0.85);`);
  cam({ t: travel1, d: 0.85, x: 1700, y: 1945, z: 1.0, dip: 0.3 });
  cam({ t: tTie2, d: 0.8, x: 1700, y: 1955, z: 1.03 });

  // Tarjeta de dueños: 100 personas, 2 en rojo
  const ppl = Array.from({ length: 100 }, (_, i) => {
    const big = i === 47 || i === 52;
    return `<div class="ic c-p${big ? " c-rich" : ""}" style="width:30px;height:30px;color:#9aa6b8">
      <svg viewBox="0 0 256 256" fill="currentColor">${icon("user")}</svg></div>`;
  }).join("");
  W.html.push(`<div class="abs" style="left:1220px;top:1440px;width:960px">
    <div id="c-card" class="card" style="padding:24px 30px 28px">
      <div style="display:flex;align-items:baseline;gap:18px;justify-content:center;height:96px">
        <span class="big" style="font-size:96px;color:${RED}">${roller("c-2", "2")}&nbsp;%</span>
        <span class="t52">de los dueños</span>
      </div>
      <div style="display:grid;grid-template-columns:repeat(20,30px);gap:6px;justify-content:center;margin-top:14px">${ppl}</div>
    </div></div>`);
  js(`pop("#c-card", ${tEl}, { from: 0.6, d: 0.5, ease: "back.out(1.4)" });`);
  js(`tl.fromTo(".c-p", { opacity: 0, scale: 0 }, { opacity: 1, scale: 1, duration: 0.2, stagger: { each: 0.004, from: "random" } , ease: "back.out(2)" }, ${tEl + 0.1});`);
  js(`roll("c-2", "0", "2", ${t2}, 0.45);`);
  js(`tl.to(".c-rich", { color: "${RED}", scale: 1.7, duration: 0.35, ease: "back.out(3)", stagger: 0.12 }, ${t2});`);

  // Etiqueta 70 % + cuadrícula de tierra
  W.html.push(`<div class="abs" style="left:1160px;top:1790px;width:1080px;text-align:center">
    <div id="c-70" style="display:inline-flex;align-items:baseline;gap:16px;color:#fff">
      <span class="big" style="font-size:88px;color:${RED}">${roller("c-70n", "70")}&nbsp;%</span><span class="t52">de la tierra</span></div></div>`);
  js(`blurIn("#c-70", ${t70}, { y: 40, d: 0.35 }); roll("c-70n", "00", "70", ${t70}, 0.7);`);
  const order = Array.from({ length: 100 }, (_, i) => i);
  let s = 42; const rnd = () => ((s = (s * 16807) % 2147483647) / 2147483647);
  for (let i = 99; i > 0; i--) { const j = Math.floor(rnd() * (i + 1)); [order[i], order[j]] = [order[j], order[i]]; }
  const redSet = new Set(order.slice(0, 70));
  const cells = Array.from({ length: 100 }, (_, i) => `<div class="c-cell ${redSet.has(i) ? "c-r" : "c-g"}" style="width:46px;height:46px;border-radius:9px;background:${GRAY}"></div>`).join("");
  W.html.push(`<div class="abs" style="left:1443px;top:1900px"><div id="c-grid" style="display:grid;grid-template-columns:repeat(10,46px);gap:6px">${cells}</div></div>`);
  js(`tl.fromTo(".c-cell", { scale: 0, opacity: 0 }, { scale: 1, opacity: 1, duration: 0.25, ease: "back.out(2)", stagger: { each: 0.006, grid: [10, 10], from: "start" } }, ${tEl + 0.15});`);
  js(`tl.to(".c-r", { backgroundColor: "${RED}", duration: 0.2, stagger: { each: 0.009, from: "random" } }, ${t70 + 0.05});`);
  js(`tl.to(".c-g", { backgroundColor: "#3f8f5f", duration: 0.25, stagger: 0.01 }, ${tTie2});`);

  char("rico1", "rico", { scale: 0.6, facing: -1,
    path: [{ x: 2330, y: 2425 }, { t: t2 - 0.1, d: 0.6, x: 2030, y: 2425, gait: "walk", face: -1 }],
    pose: [{ t: t2 + 0.4, d: 0.3, p: { mood: "smile" } }, { t: t70 + 0.1, d: 0.3, p: { armF: 80 }, ease: "back.out(2)" }, { t: tTie2 + 0.2, d: 0.3, p: { armF: 10, armB: 25 } }] });
  char("rico2", "rico2", { scale: 0.6, facing: -1,
    path: [{ x: 2420, y: 2425 }, { t: t2, d: 0.7, x: 2125, y: 2425, gait: "walk", face: -1 }],
    pose: [{ t: t2 + 0.5, d: 0.3, p: { mood: "smile" } }, { t: t70 + 0.3, d: 0.3, p: { armF: 150 }, ease: "back.out(2)" }, { t: tTie2 + 0.3, d: 0.3, p: { armF: 20 } }] });
  char("campe2", "campesino", { scale: 0.6, facing: 1,
    path: [{ x: 1120, y: 2425 }, { t: tEl, d: 0.7, x: 1330, y: 2425, gait: "walk", face: 1 }],
    pose: [{ t: t70 + 0.4, d: 0.3, p: { mood: "shock" } }, { t: tTie2, d: 0.4, p: { mood: "sad", tilt: 10, lean: 5 } }] });

  resto({ P, PE, D, icon, W, tCtxEnd: tTie2 });
}
