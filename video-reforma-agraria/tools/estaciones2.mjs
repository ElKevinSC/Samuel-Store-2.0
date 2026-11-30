// Bloques 1-3, clímax y final. Todo colgado de P("palabra", n).
import { LOOK, roller, RED } from "./estaciones.mjs";
const GREEN = "#22c55e", BLUE = "#00A3FF", INK = "#0b0f17";

const typed = (txt) => txt.split(" ").map((w) => `<span style="white-space:nowrap">${[...w].map((c) => `<span class="ch">${c}</span>`).join("")}</span>`).join(" ");
const svgIcon = (icon, name, size, color, extra = "") =>
  `<span class="ic" style="width:${size}px;height:${size}px;color:${color};${extra}"><svg viewBox="0 0 256 256" fill="currentColor">${icon(name)}</svg></span>`;
const road = (id, d) =>
  `<path id="${id}" pathLength="1" stroke-dasharray="1 1.2" stroke-dashoffset="1.1" d="${d}" fill="none" stroke="#3b2f25" stroke-width="64" stroke-linecap="round"/>
   <path id="${id}c" pathLength="1" stroke-dasharray="1 1.2" stroke-dashoffset="1.1" d="${d}" fill="none" stroke="#f5d9a8" stroke-opacity=".35" stroke-width="6" stroke-linecap="round"/>`;
const badge = (id, n, txt, color = BLUE) =>
  `<div id="${id}" style="display:inline-flex;align-items:center;gap:22px">
     <span id="${id}-n" style="display:inline-flex;width:104px;height:104px;border-radius:50%;background:${color};color:${color === RED ? "#fff" : INK};font-size:66px;font-weight:900;align-items:center;justify-content:center">${n}</span>
     <span id="${id}-t" class="big" style="font-size:66px;color:#fff;white-space:nowrap">${txt}</span></div>`;

export function resto({ P, PE, D, icon, W, tCtxEnd }) {
  const js = (s) => W.js.push(s);
  const cam = (o) => W.cam.push(o);
  const char = (id, look, o) => W.chars.push({ id, ...LOOK[look], ...o });
  const html = (s) => W.html.push(s);
  const back = (s) => W.svgBack.unshift(s); // caminos al fondo de todo

  // ================= BLOQUE 1 · LA LEY =================
  const tUno = P("1."), tLey = P("ley"), tJun = P("junio"), t52 = P("1952", 2), tArb = P("arbenz"), tFirma = P("firma");
  const tDec = P("decreto"), t900 = P("900"), tSolo = P("solo"), tExp = P("expropia"), tOci = P("ociosa"), tGra = P("grandes"), tFin = P("fincas");

  back(road("road2", "M1700,2470 C1700,2640 900,2600 700,2860"));
  const tv2 = tCtxEnd + 0.8;
  js(`draw("#road2, #road2c", ${tv2}, 0.75);`);
  cam({ t: tv2, d: 0.75, x: 620, y: 3260, z: 1.0, dip: 0.35 });

  html(`<div class="abs" style="left:140px;top:2730px">${badge("b1", "1", "LA LEY")}</div>`);
  js(`pop("#b1-n", ${tUno}, { ease: "back.out(2.5)" }); blurIn("#b1-t", ${tLey}, { y: 0 });`);
  html(`<div class="abs" style="left:700px;top:2742px;width:400px;text-align:right"><span id="b1-date" class="pill" style="background:#fff;color:${INK};font-size:52px">JUNIO ${roller("b1-yr", "1952")}</span></div>`);
  js(`pop("#b1-date", ${tJun}); roll("b1-yr", "1900", "1952", ${t52}, 0.5);`);

  // Documento
  const bars = [560, 610, 520, 590].map((w, i) => `<div class="b1-bar" style="height:22px;width:${w}px;border-radius:11px;background:#e2e8f0;margin-top:${i ? 18 : 30}px"></div>`).join("");
  html(`<div class="abs" style="left:330px;top:2880px;width:720px">
    <div id="b1-doc" class="card" style="height:640px;padding:44px 50px;position:relative;overflow:hidden">
      <div style="display:flex;align-items:baseline;gap:20px"><span class="big" style="font-size:72px">DECRETO</span><span class="big" style="font-size:72px;color:${BLUE}">${roller("b1-900", "900")}</span></div>
      <div class="t46" style="color:#64748b;margin-top:8px">Ley de Reforma Agraria</div>
      ${bars}
      <div style="position:absolute;left:50px;right:50px;bottom:84px;height:4px;background:#cbd5e1"></div>
      <div class="t46" style="position:absolute;left:50px;bottom:22px;color:#64748b">Firma</div>
      <svg style="position:absolute;left:60px;bottom:90px;overflow:visible" width="360" height="110"><path id="b1-sig" pathLength="1" stroke-dasharray="1 1.2" stroke-dashoffset="1.1"
        d="M10,80 C40,10 60,10 70,60 C80,100 100,20 130,40 C150,55 150,80 170,60 C200,30 210,90 240,50 C260,25 290,70 340,40" fill="none" stroke="#1d4ed8" stroke-width="7" stroke-linecap="round"/></svg>
      <div id="b1-stamp" style="position:absolute;right:40px;bottom:40px;width:210px;height:210px;border-radius:50%;border:12px solid ${RED};color:${RED};display:flex;align-items:center;justify-content:center;text-align:center;font-weight:900;font-size:46px;line-height:1">APRO-<br>BADO</div>
    </div></div>`);
  js(`pop("#b1-doc", ${tUno + 0.15}, { from: 0.7, d: 0.55, ease: "back.out(1.4)" });`);
  js(`tl.fromTo(".b1-bar", { scaleX: 0, transformOrigin: "0 50%" }, { scaleX: 1, duration: 0.35, stagger: 0.08, ease: "power3.out" }, ${tUno + 0.45});`);
  js(`roll("b1-900", "000", "900", ${t900}, 0.45);`);
  js(`draw("#b1-sig", ${tFirma}, 0.75, "power1.inOut");`);
  js(`tl.fromTo("#b1-stamp", { scale: 2.6, opacity: 0, rotation: -40 }, { scale: 1, opacity: 1, rotation: -14, duration: 0.3, ease: "power4.in" }, ${t900 + 0.25}); shake("#b1-doc", ${t900 + 0.55}, 10);`);
  // Pluma que firma
  html(`<div class="abs" style="left:0;top:0"><div id="b1-pen" style="width:90px;height:90px;opacity:0">${svgIcon(icon, "pen-nib", 90, "#1e293b")}</div></div>`);
  const sx = 330 + 60, sy = 2880 + 640 - 90 - 110; // origen de la firma en el mundo
  js(`tl.set("#b1-pen", { x: ${sx}, y: ${sy + 60 - 90}, opacity: 0 }, 0);
      tl.to("#b1-pen", { opacity: 1, duration: 0.15 }, ${tFirma - 0.2});
      tl.to("#b1-pen", { keyframes: [${[[70, 60], [130, 40], [170, 60], [240, 50], [340, 40]].map(([x, y]) => `{ x: ${sx + x}, y: ${sy + y - 90}, duration: 0.15 }`).join(",")}], ease: "none" }, ${tFirma});
      tl.to("#b1-pen", { opacity: 0, y: "-=60", duration: 0.25 }, ${tFirma + 0.85});`);
  char("arbenz2", "arbenz", { scale: 0.86, facing: 1,
    path: [{ x: -120, y: 3765 }, { t: tJun, d: 1.4, x: 190, y: 3765, face: 1 }],
    pose: [{ t: tJun + 1.5, d: 0.3, p: { mood: "smile" } }, { t: tArb, d: 0.3, p: { armF: 75 } }, { t: tFirma + 0.9, d: 0.3, p: { armF: 145 }, ease: "back.out(2)" }, { t: t900 + 0.7, d: 0.4, p: { armF: 10 } }] });

  // Finca
  back(road("road3", "M1050,3540 C1180,3600 1180,3260 1330,3230"));
  const tv3 = tSolo - 0.25;
  js(`draw("#road3, #road3c", ${tv3}, 0.55);`);
  cam({ t: tv3, d: 0.6, x: 1780, y: 3290, z: 1.0 });
  const FX = 1330, FY = 2900, FW = 900, FH = 660, CW = 310; // finca y parte cultivada
  const rows = Array.from({ length: 11 }, (_, i) => `<rect x="${FX + 20}" y="${FY + 30 + i * 58}" width="${CW - 40}" height="26" rx="13" fill="#2f9e5a"/>`).join("");
  const IX = FX + CW, IW = FW - CW;
  const dots = Array.from({ length: 60 }, (_, i) => `<circle cx="${IX + 30 + (i % 10) * 56 + ((i / 10) | 0) % 2 * 20}" cy="${FY + 40 + ((i / 10) | 0) * 110}" r="5" fill="#6b6a5f"/>`).join("");
  // parcelas del reparto (5 x 6) dentro de la tierra ociosa
  const PC = 5, PR = 6, pw = IW / PC, ph = FH / PR;
  const parcels = [];
  for (let r = 0; r < PR; r++) for (let c = 0; c < PC; c++) parcels.push(`<rect class="b2-parc" x="${IX + c * pw + 7}" y="${FY + r * ph + 7}" width="${pw - 14}" height="${ph - 14}" rx="12" fill="#4b4a43" opacity="0"/>`);
  const plines = [];
  for (let c = 1; c < PC; c++) plines.push(`<path class="b2-line" pathLength="1" stroke-dasharray="1 1.2" stroke-dashoffset="1.1" d="M${IX + c * pw},${FY} L${IX + c * pw},${FY + FH}" stroke="#e8d5b0" stroke-width="8"/>`);
  for (let r = 1; r < PR; r++) plines.push(`<path class="b2-line" pathLength="1" stroke-dasharray="1 1.2" stroke-dashoffset="1.1" d="M${IX},${FY + r * ph} L${FX + FW},${FY + r * ph}" stroke="#e8d5b0" stroke-width="8"/>`);
  W.svgBack.push(`<g id="b1-finca" style="transform-origin:${FX + FW / 2}px ${FY + FH / 2}px">
    <rect x="${FX}" y="${FY}" width="${FW}" height="${FH}" rx="26" fill="#1f5134"/>
    ${rows}
    <rect id="b1-idle" x="${IX}" y="${FY}" width="${IW}" height="${FH}" fill="#4b4a43"/>
    ${dots}
    ${parcels.join("")}
    ${plines.join("")}
    <rect id="b1-sel" pathLength="1" stroke-dasharray="0.02 0.015" x="${IX + 10}" y="${FY + 10}" width="${IW - 20}" height="${FH - 20}" rx="18" fill="${BLUE}" fill-opacity="0" stroke="${BLUE}" stroke-width="10" opacity="0"/>
    <rect id="b1-fence" x="${FX}" y="${FY}" width="${FW}" height="${FH}" rx="26" fill="none" stroke="#c08a52" stroke-width="12" stroke-dasharray="26 14"/>
  </g>`);
  js(`pop("#b1-finca", ${tSolo - 0.1}, { from: 0.85, d: 0.5, ease: "back.out(1.3)" });`);
  html(`<div class="abs" style="left:${FX + 22}px;top:${FY + 22}px"><span id="b1-fl" class="pill" style="background:#fff;color:${INK};font-size:46px;padding:10px 24px">GRAN FINCA</span></div>`);
  js(`pop("#b1-fl", ${tSolo + 0.1});`);
  html(`<div class="abs" style="left:${IX}px;top:${FY + FH / 2 - 50}px;width:${IW}px;text-align:center"><span id="b1-oc" class="pill" style="background:#e2e8f0;color:${INK};font-size:52px">TIERRA OCIOSA</span></div>`);
  // cursor
  html(`<div class="abs" style="left:0;top:0"><div id="b1-cur" style="opacity:0">${svgIcon(icon, "cursor", 96, "#fff", "filter:drop-shadow(0 6px 10px rgba(0,0,0,.6))")}</div></div>`);
  js(`tl.set("#b1-cur", { x: 2250, y: 3720, opacity: 0 }, 0);
      tl.to("#b1-cur", { opacity: 1, duration: 0.2 }, ${tExp - 0.1});
      tl.to("#b1-cur", { x: ${IX + IW / 2 + 40}, y: ${FY + FH / 2 + 70}, duration: 0.7, ease: "power3.inOut" }, ${tExp});
      tl.to("#b1-cur", { scale: 0.8, duration: 0.07, yoyo: true, repeat: 1, transformOrigin: "20% 10%" }, ${tOci - 0.08});
      tl.to("#b1-cur", { opacity: 0, duration: 0.25 }, ${tFin + 0.4});`);
  js(`tl.fromTo("#b1-sel", { opacity: 0, attr: { "fill-opacity": 0 } }, { opacity: 1, attr: { "fill-opacity": 0.16 }, duration: 0.2 }, ${tOci});
      tl.fromTo("#b1-sel", { strokeDashoffset: 0 }, { strokeDashoffset: -0.35, duration: ${(tPfin(P) - tOci).toFixed(2)}, ease: "none" }, ${tOci});
      tl.to("#b1-sel", { opacity: 0, duration: 0.3 }, ${P("reparto") + 0.4});`);
  js(`pop("#b1-oc", ${tOci}); tl.to("#b1-oc", { opacity: 0, scale: 0.6, duration: 0.25, ease: "power2.in" }, ${P("600,000") - 0.1});`);
  js(`tl.to("#b1-fence", { attr: { "stroke-width": 22 }, stroke: "#facc15", duration: 0.3, ease: "back.out(2)" }, ${tGra});
      tl.fromTo("#b1-finca", { scale: 1 }, { scale: 1.035, duration: 0.18, yoyo: true, repeat: 1, ease: "power2.out" }, ${tGra});
      tl.to("#b1-fl", { backgroundColor: "#facc15", scale: 1.12, duration: 0.25, ease: "back.out(2)" }, ${tFin});`);

  // personajes de la finca
  const tRep = P("reparto"), t600 = P("600,000"), t100 = P("100,000"), tFam = P("familias"), tCamp = P("campesinas"), tTres = P("3.");
  const tVuel = P("vuelve"), tAnt = P("antiguos"), tTie5 = P("tierra", 5);
  char("campe3", "campesino", { scale: 0.74, facing: 1,
    path: [{ x: 1180, y: 3780 }, { t: tSolo, d: 0.9, x: 1420, y: 3780, face: 1 }, { t: tRep - 0.2, d: 1.0, x: 1930, y: 3500, face: 1 }, { t: tVuel + 0.6, d: 1.2, x: 1500, y: 3780, face: -1 }],
    pose: [{ t: tOci, d: 0.3, p: { armF: 80 } }, { t: tFin + 0.3, d: 0.3, p: { armF: 8 } },
      { t: tCamp, d: 0.3, p: { mood: "smile", armF: 150, armB: 150 }, ease: "back.out(2)" }, { t: tCamp + 0.9, d: 0.3, p: { armF: 20, armB: 20 } },
      { t: tTie5, d: 0.3, p: { mood: "shock" } }, { t: tAnt, d: 0.4, p: { mood: "sad", tilt: 10, lean: 6 } }] });
  char("rico3", "rico", { scale: 0.74, facing: -1,
    path: [{ x: 2160, y: 3780 }, { t: tRep - 0.4, d: 0.9, x: 2500, y: 3780, face: 1 }, { t: tAnt - 0.5, d: 0.9, x: 2060, y: 3500, face: -1 }],
    pose: [{ t: tExp, d: 0.3, p: { mood: "sad", armF: 40, armB: 40 } }, { t: tRep - 0.5, d: 0.3, p: { armF: 8, armB: 8 } },
      { t: tAnt + 0.3, d: 0.3, p: { mood: "smile", armF: 120 }, ease: "back.out(2)" }, { t: tAnt + 1.1, d: 0.3, p: { armF: 10 } }] });
  char("rico4", "rico2", { scale: 0.74, facing: -1,
    path: [{ x: 2550, y: 3500 }, { t: tAnt - 0.35, d: 0.9, x: 2165, y: 3500, face: -1 }],
    pose: [{ t: tAnt + 0.3, d: 0.3, p: { mood: "smile" } }] });

  // Vista de conjunto del bloque 1
  cam({ t: tFin + 0.35, d: 0.55, x: 1200, y: 3280, z: 0.52 });

  // ================= BLOQUE 2 · EL REPARTO =================
  const tB2 = P("2."), tUnas = P("unas"), tHect = P("hectareas");
  html(`<div class="abs" style="left:${FX}px;top:2770px">${badge("b2", "2", "EL REPARTO", GREEN)}</div>`);
  cam({ t: tB2 - 0.15, d: 0.6, x: 1780, y: 3330, z: 1.0 });
  js(`pop("#b2-n", ${tB2}, { ease: "back.out(2.5)" }); blurIn("#b2-t", ${P("reparto")}, { y: 0 });`);
  js(`tl.fromTo(".b2-line", { strokeDashoffset: 1.1 }, { strokeDashoffset: 0, duration: 0.45, stagger: 0.05, ease: "power2.out" }, ${t600});`);
  js(`tl.to(".b2-parc", { opacity: 1, fill: "${GREEN}", duration: 0.2, stagger: { each: 0.035, from: "start" } }, ${t100});`);
  // casas
  const houses = [0, 3, 7, 9, 12, 16, 18, 21, 25, 28].map((k) => {
    const c = k % PC, r = (k / PC) | 0;
    return `<div class="abs" style="left:${IX + c * pw + pw / 2 - 30}px;top:${FY + r * ph + ph / 2 - 30}px"><div class="b2-house">${svgIcon(icon, "house", 60, "#fff7ed")}</div></div>`;
  }).join("");
  html(houses);
  js(`pop(".b2-house", ${tFam}, { stagger: 0.06, origin: "50% 100%" });`);
  js(`tl.to(".b2-house", { color: "#7c2d12", opacity: 0.6, duration: 0.3, stagger: 0.04 }, ${tVuel + 0.2});`);
  // tarjetas de cifras
  html(`<div class="abs" style="left:${FX}px;top:3610px;width:${FW}px;display:flex;gap:20px">
    <div id="b2-c1" class="card" style="flex:1;padding:22px 26px;text-align:center">
      <div class="big" style="font-size:76px;color:${GREEN}" id="b2-n1w">${roller("b2-n1", "600 000")}</div><div class="t46">hectáreas</div></div>
    <div id="b2-c2" class="card" style="flex:1;padding:22px 26px;text-align:center">
      <div class="big" style="font-size:76px;color:${GREEN}" id="b2-n2w">${roller("b2-n2", "100 000")}</div><div class="t46">familias</div></div>
  </div>`);
  js(`pop("#b2-c1", ${tUnas}, { from: 0.6 }); roll("b2-n1", "000000", "600000", ${t600}, 0.8);`);
  js(`pop("#b2-c2", ${t100 - 0.15}, { from: 0.6 }); roll("b2-n2", "000000", "100000", ${t100}, 0.8);`);
  js(`to("#b2-n1w, #b2-n2w", { color: "${RED}", duration: 0.4 }, ${tVuel});`);
  html(`<div class="abs" style="left:${FX - 10}px;top:3700px;width:${FW + 20}px"><div id="b2-strike" style="height:14px;border-radius:7px;background:${RED};transform:scaleX(0);transform-origin:0 50%"></div></div>`);
  js(`tl.fromTo("#b2-strike", { scaleX: 0 }, { scaleX: 1, duration: 0.45, ease: "power3.inOut" }, ${tAnt});`);

  // Vista de conjunto bloques 1 y 2
  cam({ t: tCamp + 0.55, d: 0.45, x: 1200, y: 3300, z: 0.5 });

  // ================= BLOQUE 3 · EL CHOQUE =================
  const tCho = P("choque"), tMas = P("mas"), tUni = P("united"), tComp = P("company"), tTen = P("tenia", 2), tParte = P("parte"), tSin = P("sin");
  const tGua2 = P("guatemala", 2), tOfr = P("ofrece"), tDol = P("dolares"), tEmp = P("empresa"), tPide = P("pide"), t16 = P("16"), tMill = P("millones");
  back(road("road4", "M1780,3860 C1780,4060 700,4040 620,4300"));
  js(`draw("#road4, #road4c", ${tTres - 0.35}, 0.75);`);
  cam({ t: tTres - 0.35, d: 0.75, x: 620, y: 4700, z: 1.0, dip: 0.2 });
  html(`<div class="abs" style="left:140px;top:4170px">${badge("b3", "3", "EL CHOQUE", RED)}</div>`);
  js(`pop("#b3-n", ${tTres}, { ease: "back.out(2.5)" }); blurIn("#b3-t", ${tCho}, { y: 0 }); shake("#b3", ${tCho + 0.05}, 12);`);
  // Edificio
  const win = [];
  for (let r = 0; r < 4; r++) for (let c = 0; c < 4; c++) win.push(`<rect class="b3-win" x="${215 + c * 95}" y="${4440 + r * 85}" width="60" height="52" rx="8" fill="#93c5fd"/>`);
  W.svgBack.push(`<g id="b3-bld" style="transform-origin:410px 4850px">
    <rect x="180" y="4400" width="460" height="450" rx="18" fill="#e5eaf1"/>
    ${win.join("")}
    <rect x="360" y="4760" width="100" height="90" rx="10" fill="#475569"/>
  </g>`);
  html(`<div class="abs" style="left:120px;top:4290px;width:580px"><div id="b3-sign" style="background:#facc15;color:${INK};border-radius:18px;padding:14px 0;text-align:center;font-weight:900;font-size:52px">UNITED FRUIT CO.</div></div>`);
  js(`tl.fromTo("#b3-bld", { scaleY: 0 }, { scaleY: 1, duration: 0.5, ease: "back.out(1.5)" }, ${tMas}); pop(".b3-win", ${tMas + 0.3}, { stagger: 0.02, d: 0.25 });`);
  js(`blurIn("#b3-sign", ${tUni}, { y: -80, d: 0.35 });`);
  char("ejec1", "ejecutivo", { scale: 0.9, facing: 1,
    path: [{ x: 410, y: 4862 }, { t: tUni + 0.1, d: 0.8, x: 850, y: 4862, face: -1 }],
    faceKeys: [{ t: tUni + 0.95, f: -1 }],
    pose: [{ t: tComp, d: 0.3, p: { armF: 60, armB: 60, mood: "neutral" } }, { t: tSin, d: 0.3, p: { mood: "smile" } },
      { t: tTen, d: 0.3, p: { armF: 95 } }, { t: tTen + 0.8, d: 0.3, p: { armF: 60 } }] });
  // Barra de su tierra
  html(`<div class="abs" style="left:140px;top:4905px;width:960px">
    <div id="b3-land" class="card" style="padding:22px 30px">
      <div style="display:flex;justify-content:space-between;align-items:center"><span class="t52">Su tierra</span>
        <span id="b3-sin" class="pill" style="background:#475569;color:#fff;font-size:46px;padding:8px 22px">SIN SEMBRAR</span></div>
      <div style="display:flex;height:70px;border-radius:20px;overflow:hidden;margin-top:16px;background:#e2e8f0">
        <div id="b3-g" style="width:15%;background:${GREEN};transform-origin:0 50%"></div>
        <div id="b3-x" style="flex:1;background:#64748b;transform-origin:0 50%"></div></div>
    </div></div>`);
  js(`pop("#b3-land", ${tTen - 0.1}, { from: 0.7 });
      tl.fromTo("#b3-g", { scaleX: 0 }, { scaleX: 1, duration: 0.4, ease: "power3.out" }, ${tTen + 0.1});
      tl.fromTo("#b3-x", { scaleX: 0 }, { scaleX: 1, duration: 0.9, ease: "power2.inOut" }, ${tParte});
      pop("#b3-sin", ${tSin}); shake("#b3-x", ${tSin + 0.1}, 6);`);

  // Chat y gráfica
  back(road("road5", "M700,4860 C1000,4960 1100,4560 1290,4520"));
  js(`draw("#road5, #road5c", ${tGua2 - 0.45}, 0.55);`);
  cam({ t: tGua2 - 0.45, d: 0.6, x: 1750, y: 4700, z: 1.0 });
  const m1 = "Ofrecemos $600 000", m2 = "Queremos $16 millones";
  html(`<div class="abs" style="left:1290px;top:4180px;width:920px">
    <div id="b3-chat" class="card" style="padding:0;overflow:hidden">
      <div style="background:#0f172a;color:#fff;padding:22px 30px;display:flex;align-items:center;gap:18px">
        ${svgIcon(icon, "chats", 56, BLUE)}<span class="t52">Negociación</span></div>
      <div style="padding:26px 30px 30px;display:flex;flex-direction:column;gap:22px;min-height:520px">
        <div id="b3-m1" style="align-self:flex-start;max-width:780px">
          <div class="t46" style="color:#15803d">Gobierno de Guatemala</div>
          <div style="background:#dcfce7;border-radius:30px 30px 30px 8px;padding:18px 28px;font-size:58px;font-weight:900;margin-top:6px">${typed(m1)}</div></div>
        <div id="b3-m2" style="align-self:flex-end;max-width:780px;text-align:right">
          <div class="t46" style="color:#b91c1c">United Fruit Co.</div>
          <div style="background:#fee2e2;border-radius:30px 30px 8px 30px;padding:18px 28px;font-size:58px;font-weight:900;margin-top:6px;color:#991b1b">${typed(m2)}</div></div>
      </div></div></div>`);
  js(`pop("#b3-chat", ${tGua2 - 0.2}, { from: 0.7 }); pop("#b3-m1", ${tGua2}, { from: 0.8, d: 0.3, origin: "0 100%" }); type("#b3-m1", ${tOfr}, ${(tDol - tOfr).toFixed(2)});`);
  js(`pop("#b3-m2", ${tEmp}, { from: 0.8, d: 0.3, origin: "100% 100%" }); type("#b3-m2", ${tPide}, ${(tMill + 0.1 - tPide).toFixed(2)});`);
  // Gráfica de barras
  html(`<div class="abs" style="left:1290px;top:4880px;width:920px">
    <div id="b3-bars" class="card" style="padding:24px 30px">
      <div style="display:flex;align-items:center;gap:20px"><span class="t46" style="width:170px">Oferta</span>
        <div style="flex:1;height:60px"><div id="b3-b1" style="width:3.75%;min-width:26px;height:60px;border-radius:12px;background:${GREEN};transform-origin:0 50%"></div></div>
        <span class="t46" style="width:150px;text-align:right;color:#15803d">0,6 M</span></div>
      <div style="display:flex;align-items:center;gap:20px;margin-top:18px"><span class="t46" style="width:170px">Exige</span>
        <div style="flex:1;height:60px"><div id="b3-b2" style="width:100%;height:60px;border-radius:12px;background:${RED};transform-origin:0 50%"></div></div>
        <span class="t46" style="width:150px;text-align:right;color:#b91c1c">16 M</span></div>
    </div></div>`);
  js(`pop("#b3-bars", ${tDol}, { from: 0.7 }); tl.fromTo("#b3-b1", { scaleX: 0 }, { scaleX: 1, duration: 0.4, ease: "back.out(2)" }, ${tDol + 0.15});
      tl.fromTo("#b3-b2", { scaleX: 0 }, { scaleX: 1, duration: 0.6, ease: "expo.out" }, ${t16}); shake("#b3-bars", ${t16 + 0.5}, 10);`);
  // Vista de conjunto bloque 3
  cam({ t: tMill + 0.55, d: 0.5, x: 1200, y: 4690, z: 0.5 });

  // ================= CLÍMAX =================
  const tJun2 = P("junio", 2), t54 = P("1954"), tCon = P("con"), tApo = P("apoyo"), tCia = P("cia"), tGol = P("golpe"), tDerr = P("derriba"), tArb2 = P("arbenz", 2);
  back(road("road6", "M1750,5200 C1750,5420 700,5400 620,5640"));
  js(`draw("#road6, #road6c", ${tJun2 - 0.5}, 0.7);`);
  cam({ t: tJun2 - 0.5, d: 0.7, x: 620, y: 6150, z: 1.0, dip: 0.25 });
  html(`<div class="abs" style="left:0;top:5625px;width:1240px;text-align:center"><div id="cl-date" class="big" style="display:inline-flex;gap:26px;align-items:baseline;color:#fff;font-size:92px">JUNIO <span style="color:${RED}">${roller("cl-yr", "1954")}</span></div></div>`);
  js(`blurIn("#cl-date", ${tJun2}, { y: -60 }); roll("cl-yr", "1952", "1954", ${t54}, 0.6);`);
  html(`<div class="abs" style="left:140px;top:5760px;width:960px">
    <div id="cl-news" style="border-radius:34px;overflow:hidden;box-shadow:0 30px 80px rgba(0,0,0,.5)">
      <div id="cl-head" style="background:${RED};color:#fff;padding:20px 30px;display:flex;align-items:center;gap:18px">
        <span id="cl-siren">${svgIcon(icon, "siren", 64, "#fff")}</span><span class="big" style="font-size:60px">ÚLTIMA HORA</span>
        <span id="cl-live" style="margin-left:auto;background:#fff;color:${RED};border-radius:12px;padding:6px 16px;font-weight:900;font-size:46px">EN VIVO</span></div>
      <div style="background:#111827;color:#fff;padding:30px 34px 34px">
        <div id="cl-dots" style="position:absolute;display:flex;gap:18px;margin-top:60px">${[0,1,2].map(()=>`<span class="cl-dot" style="width:30px;height:30px;border-radius:50%;background:#64748b;display:inline-block"></span>`).join("")}</div><div id="cl-hl" class="big" style="font-size:72px;line-height:1.08;min-height:156px">${typed("Golpe de Estado en Guatemala")}</div>
        <div style="margin-top:22px"><span id="cl-cia" class="pill" style="background:#fff;color:${RED};font-size:52px">${svgIcon(icon, "warning-circle", 52, RED)}CON APOYO DE LA CIA</span></div>
      </div></div></div>`);
  js(`pop("#cl-news", ${t54 + 0.3}, { from: 0.75, d: 0.5, ease: "back.out(1.4)" });
      tl.fromTo("#cl-siren", { rotation: -18 }, { rotation: 18, duration: 0.25, ease: "sine.inOut", yoyo: true, repeat: 15 }, ${tCon - 0.2});
      tl.fromTo("#cl-live", { opacity: 1 }, { opacity: 0.35, duration: 0.4, yoyo: true, repeat: 9, ease: "sine.inOut" }, ${tCon});
      pop("#cl-cia", ${tCia}, { from: 1.6, ease: "expo.out", d: 0.3 });
      type("#cl-hl", ${tGol - 0.05}, 0.55); tl.fromTo(".cl-dot", { y: 0 }, { y: -16, duration: 0.22, yoyo: true, repeat: 7, stagger: 0.1, ease: "sine.inOut" }, ${t54 + 0.5}); tl.to("#cl-dots", { opacity: 0, duration: 0.1 }, ${tGol - 0.1}); shake("#cl-news", ${tGol}, 18);`);
  // silla presidencial + Árbenz
  W.svgBack.push(`<g id="cl-chair" style="transform-origin:770px 6625px">
    <rect x="700" y="6380" width="150" height="190" rx="22" fill="#7c2d12"/>
    <rect x="690" y="6510" width="200" height="40" rx="14" fill="#b91c1c"/>
    <rect x="705" y="6550" width="18" height="75" fill="#57210b"/><rect x="860" y="6550" width="18" height="75" fill="#57210b"/>
    <circle cx="775" cy="6440" r="22" fill="#facc15"/></g>`);
  js(`fadeIn("#cl-chair", ${tJun2 + 0.2}, 0.4); tl.to("#cl-chair", { rotation: 82, duration: 0.6, ease: "bounce.out" }, ${tDerr + 0.05});`);
  char("arbenz3", "arbenz", { scale: 0.86, facing: 1,
    path: [{ x: 420, y: 6625 }],
    pose: [{ t: tCon, d: 0.3, p: { mood: "neutral", armF: 20 } }, { t: tCia + 0.1, d: 0.25, p: { mood: "shock", armF: 120, armB: 120 } },
      { t: tDerr, d: 0.6, p: { rot: -84 }, ease: "bounce.out" }] });
  cam({ t: tGol - 0.02, d: 0.1, x: 600, y: 6135, z: 1.03, ease: "power2.out" });
  cam({ t: tGol + 0.1, d: 0.6, x: 620, y: 6150, z: 1.0, ease: "elastic.out(1,0.4)" });

  // La tierra vuelve: regreso a la finca
  cam({ t: tTie5 - 0.45, d: 0.8, x: 1780, y: 3330, z: 1.0, dip: 0.5 });
  js(`tl.to(".b2-parc", { fill: "${RED}", duration: 0.18, stagger: { each: 0.03, from: "end" } }, ${tVuel});`);

  // ================= GUERRA (1960-1996) =================
  const tSeis = P("seis"), tDesp = P("despues", 2), tEmpi = P("empieza"), tGue = P("guerra"), t36 = P("36"), tAnos3 = P("anos", 3);
  back(road("road7", "M1100,6420 C1240,6420 1220,6200 1320,6080"));
  js(`draw("#road7, #road7c", ${tSeis - 0.4}, 0.6);`);
  cam({ t: tSeis - 0.4, d: 0.85, x: 1750, y: 6150, z: 1.0, dip: 0.45 });
  html(`<div class="abs" style="left:1210px;top:5660px;width:1080px;text-align:center"><span id="gw-t" class="pill" style="background:${RED};color:#fff;font-size:66px;padding:18px 40px">GUERRA CIVIL</span></div>`);
  js(`pop("#gw-t", ${tGue}, { from: 1.5, ease: "expo.out", d: 0.35 });`);
  html(`<div class="abs" style="left:1290px;top:5830px"><div id="gw-y1" class="big" style="font-size:76px;color:#fff">${roller("gw-a", "1954")}</div></div>
        <div class="abs" style="left:1985px;top:5830px"><div id="gw-y2" class="big" style="font-size:76px;color:${RED}">1996</div></div>`);
  js(`blurIn("#gw-y1", ${tSeis - 0.1}, { y: 30, d: 0.3 }); roll("gw-a", "1954", "1960", ${tSeis + 0.1}, 0.6); pop("#gw-y2", ${t36 - 0.1});`);
  const ticks = Array.from({ length: 10 }, (_, i) => `<rect x="${1320 + i * 95.5}" y="6040" width="6" height="40" rx="3" fill="#475569"/>`).join("");
  W.svgBack.push(`<g id="gw-line">${ticks}
    <path d="M1320,6060 L2180,6060" stroke="#273140" stroke-width="26" stroke-linecap="round"/>
    <path id="gw-red" pathLength="1" stroke-dasharray="1 1.2" stroke-dashoffset="1.1" d="M1320,6060 L2180,6060" stroke="${RED}" stroke-width="26" stroke-linecap="round"/>
    <circle cx="1320" cy="6060" r="24" fill="#fff"/><circle id="gw-end" cx="2180" cy="6060" r="24" fill="${RED}"/></g>`);
  js(`fadeIn("#gw-line", ${tSeis}, 0.3); tl.fromTo("#gw-red", { strokeDashoffset: 1.1 }, { strokeDashoffset: 0, duration: ${(t36 - tEmpi + 0.2).toFixed(2)}, ease: "none" }, ${tEmpi});
      pop("#gw-end", ${t36});`);
  html(`<div class="abs" style="left:1210px;top:6140px;width:1080px;text-align:center"><div id="gw-n" class="big" style="display:inline-flex;align-items:baseline;gap:24px;font-size:170px;color:#fff">${roller("gw-36", "36")}<span style="font-size:80px">años</span></div></div>`);
  js(`blurIn("#gw-n", ${t36 - 0.15}, { y: 40, d: 0.3 }); roll("gw-36", "00", "36", ${t36}, 0.6); tl.to("#gw-n", { color: "${RED}", duration: 0.3 }, ${tAnos3});`);
  char("campe4", "campesino", { scale: 0.7, facing: 1, path: [{ x: 1420, y: 6640 }],
    pose: [{ t: 0, d: 0.01, p: { mood: "sad", tilt: 8 } }, { t: tGue, d: 0.3, p: { mood: "shock" } }, { t: t36 + 0.4, d: 0.4, p: { mood: "sad", lean: 6 } }] });
  char("campe5", "campesino", { scale: 0.62, facing: -1, path: [{ x: 2080, y: 6640 }],
    pose: [{ t: 0, d: 0.01, p: { mood: "sad", tilt: 8 } }, { t: tAnos3, d: 0.3, p: { armF: 40, tilt: 14 } }] });

  // ================= FINAL · MÁNDASELO =================
  const tMand = P("mandaselo"), tAmi = P("amigo"), tDice = P("dice"), tHis = P("historia"), tAbu = P("aburrida");
  back(road("road8", "M1750,6700 C1750,6900 1150,6880 1150,6960"));
  js(`draw("#road8, #road8c", ${tAnos3 + 0.45}, 0.6);`);
  cam({ t: tAnos3 + 0.4, d: 0.75, x: 1180, y: 3500, z: 0.17 });
  cam({ t: tAmi + 0.1, d: 0.8, x: 1150, y: 7440, z: 1.0, ease: "power3.inOut" });
  html(`<div class="abs" style="left:790px;top:6930px;width:720px">
    <div id="ph" style="background:#0f172a;border-radius:80px;padding:26px;box-shadow:0 40px 100px rgba(0,0,0,.6);border:4px solid #334155">
      <div style="background:#f1f5f9;border-radius:58px;height:950px;overflow:hidden;display:flex;flex-direction:column">
        <div style="background:#fff;padding:26px 30px;display:flex;align-items:center;gap:18px;border-bottom:2px solid #e2e8f0">
          ${svgIcon(icon, "user-circle", 84, "#94a3b8")}<div><div class="t52" style="color:${INK}">Amigo</div><div class="t46" style="color:#22c55e;font-weight:700;font-size:46px">en línea</div></div></div>
        <div style="flex:1;padding:26px;display:flex;flex-direction:column;gap:22px;justify-content:flex-end">
          <div id="ph-m1" style="align-self:flex-start;background:#fff;border-radius:30px 30px 30px 8px;padding:18px 26px;font-size:52px;font-weight:800;color:${INK};max-width:560px">${typed("La historia es aburrida")}</div>
          <div id="ph-m2" style="align-self:flex-end;background:#0284c7;border-radius:30px 30px 8px 30px;padding:14px;max-width:480px;color:#fff">
            <div style="background:#0b1220;border-radius:22px;height:220px;display:flex;align-items:center;justify-content:center">${svgIcon(icon, "play-circle", 110, "#fff")}</div>
            <div style="display:flex;align-items:center;gap:12px;padding:12px 6px 2px;font-size:46px;font-weight:900">Reforma Agraria<span id="ph-ok" style="margin-left:auto">${svgIcon(icon, "checks", 52, "#7dd3fc")}</span></div></div>
        </div>
        <div style="background:#fff;padding:20px 24px;display:flex;align-items:center;gap:18px;border-top:2px solid #e2e8f0">
          <div id="ph-att" style="flex:1;height:84px;border-radius:42px;background:#f1f5f9;display:flex;align-items:center;padding:0 26px;gap:14px;font-size:46px;font-weight:700;color:#475569">${svgIcon(icon, "video", 52, "#0284c7")}<span id="ph-attx">reforma.mp4</span></div>
          <div id="ph-send" style="width:96px;height:96px;border-radius:50%;background:#0284c7;display:flex;align-items:center;justify-content:center">${svgIcon(icon, "paper-plane-right", 54, "#fff")}</div></div>
      </div></div></div>`);
  js(`pop("#ph", ${tAmi + 0.35}, { from: 0.6, d: 0.55, ease: "back.out(1.3)" });
      pop("#ph-m1", ${tDice - 0.05}, { from: 0.8, d: 0.25, origin: "0 100%" }); type("#ph-m1", ${tDice}, ${(tHis - tDice + 0.9).toFixed(2)});
      tl.fromTo("#ph-attx", { opacity: 0 }, { opacity: 1, duration: 0.2 }, ${tHis}); tl.fromTo("#ph-att", { opacity: 0.4 }, { opacity: 1, duration: 0.2 }, ${tHis});
      tl.fromTo("#ph-m2", { opacity: 0, y: 160, scale: 0.6, transformOrigin: "100% 100%" }, { opacity: 1, y: 0, scale: 1, duration: 0.4, ease: "back.out(1.6)" }, ${tAbu + 0.15});
      tl.to("#ph-attx", { opacity: 0, duration: 0.15 }, ${tAbu + 0.1});
      tl.fromTo("#ph-send", { scale: 1 }, { scale: 0.82, duration: 0.08, yoyo: true, repeat: 1 }, ${tAbu});
      tl.fromTo("#ph-ok", { opacity: 0, scale: 0.4 }, { opacity: 1, scale: 1, duration: 0.25, ease: "back.out(3)" }, ${tAbu + 0.75});`);
  html(`<div class="abs" style="left:0;top:0"><div id="ph-cur" style="opacity:0">${svgIcon(icon, "cursor", 96, "#fff", "filter:drop-shadow(0 6px 10px rgba(0,0,0,.6))")}</div></div>`);
  js(`tl.set("#ph-cur", { x: 1560, y: 7900, opacity: 0 }, 0);
      tl.to("#ph-cur", { opacity: 1, duration: 0.2 }, ${tHis - 0.2});
      tl.to("#ph-cur", { x: 1395, y: 7825, duration: 0.55, ease: "power3.inOut" }, ${tHis});
      tl.to("#ph-cur", { scale: 0.8, duration: 0.07, yoyo: true, repeat: 1, transformOrigin: "20% 10%" }, ${tAbu - 0.05});`);
}

// fin aproximado de la frase "...grandes fincas." para la selección que "marcha"
function tPfin(P) { return P("2.") + 0.2; }
