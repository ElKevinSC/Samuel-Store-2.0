// Gancho, contexto histórico (1944-1951), concentración de la tierra y «el pulpo».
import { RED, GREEN, BLUE, GRAY, INK, GOLD, roller, gtPath, svgIcon, typed, estacion, setLast, people } from "./comun.mjs";

export function e1({ P, W, icon }) {
  // =====================================================================
  // A · GANCHO  (col 0, fila 0)
  // =====================================================================
  const A = estacion(W, 0, 0);
  const tGua = P("guatemala"), tRep = P("repartio"), tTie = P("tierra"), tCamp = P("campesinos"), tDos = P("dos"), tAnos = P("anos");
  const tDerr = P("derribaron"), tPres = P("presidente"), tHist = P("historia"), tPaso = P("paso");
  A.cam({ t: 0, x: 540, y: 1060, z: 0.8 });
  A.cam({ t: 0, d: 0.9, x: 540, y: 985, z: 1.0, ease: "expo.out" });
  A.cam({ t: tDerr - 0.02, d: 0.12, x: 568, y: 975, z: 1.0, ease: "power2.out" });
  A.cam({ t: tDerr + 0.1, d: 0.5, x: 540, y: 985, z: 1.0, ease: "elastic.out(1,0.4)" });
  A.cam({ t: tHist - 0.2, d: 1.2, x: 540, y: 1000, z: 0.86, ease: "power2.inOut" });
  setLast(540, 1000);
  A.here(0);

  A.html(`<div class="abs" style="left:0;top:465px;width:1080px;text-align:center">
    <div id="h-year" style="display:inline-block;font-size:220px;color:#fff" class="big">${roller("h-yr", "1952")}</div></div>`);
  A.js(`tl.fromTo("#h-year", { opacity: 0.85, y: -140, scale: 1.5, filter: "blur(6px)" }, { opacity: 1, y: 0, scale: 1, filter: "blur(0px)", duration: 0.45, ease: "expo.out" }, 0);`);
  A.js(`roll("h-yr", "1952", "1954", ${tDos}, 0.55); to("#h-year", { color: "${RED}", duration: 0.3 }, ${tAnos});`);
  const mp = gtPath(150, 715, 188);
  A.svg(`<defs><clipPath id="h-mapclip"><path d="${mp}"/></clipPath></defs>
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
  A.js(`tl.fromTo("#h-map", { scale: 1.35, opacity: 1 }, { scale: 1, opacity: 1, duration: 0.55, ease: "back.out(1.6)" }, 0);`);
  A.js(`tl.fromTo("#h-green", { attr: { y: 1540 } }, { attr: { y: 700 }, duration: 0.7, ease: "power2.inOut" }, ${tGua});`);
  A.js(`tl.fromTo(".h-gl", { strokeDashoffset: 1.1 }, { strokeDashoffset: 0, stagger: 0.03, duration: 0.45, ease: "power2.out" }, ${tRep});`);
  A.js(`tl.to("#h-red", { opacity: 0.92, duration: 0.45, ease: "power2.out" }, ${tDerr + 0.1});`);
  const plants = [[300, 1060], [450, 1210], [620, 1020], [770, 1180], [560, 870], [470, 1370], [690, 1340]];
  A.html(plants.map(([x, y]) => `<div class="abs" style="left:${x - 34}px;top:${y - 68}px"><div class="h-plant">${svgIcon("plant", 68, "#bbf7d0")}</div></div>`).join(""));
  A.js(`pop(".h-plant", ${tCamp - 0.1}, { stagger: 0.07, origin: "50% 100%" });`);
  A.js(`tl.to(".h-plant", { scaleY: 0.45, rotation: (i) => (i % 2 ? 25 : -25), color: "#7c4a2a", duration: 0.4, ease: "power2.in", stagger: 0.04, transformOrigin: "50% 100%" }, ${tDerr + 0.2});`);
  A.html(`<div class="abs" style="left:0;top:765px;width:1080px;text-align:center"><span id="h-gt" class="pill" style="background:#fff;color:${INK};font-size:58px">${svgIcon("map-pin", 56, GREEN)}GUATEMALA</span></div>`);
  A.js(`pop("#h-gt", ${tGua}); to("#h-gt", { y: -36, scale: 0.9, duration: 0.4, ease: "power2.inOut" }, ${tDos});`);
  A.html(`<div class="abs" style="left:0;top:1180px;width:1080px;text-align:center"><span id="h-pres" class="pill" style="background:${RED};color:#fff;font-size:56px">${svgIcon("warning-circle", 56, "#fff")}PRESIDENTE DERROCADO</span></div>`);
  A.js(`pop("#h-pres", ${tPres}, { from: 1.6, ease: "expo.out", d: 0.35 }); tl.fromTo("#h-pres", { rotation: -6 }, { rotation: -3, duration: 0.35, ease: "expo.out" }, ${tPres});`);
  A.char("campe1", "campesino", { prop: "flag", scale: 0.86,
    path: [{ x: -160, y: 1495 }, { t: 0, d: 0.95, x: 210, y: 1495, gait: "run", ease: "power2.out" }],
    pose: [{ t: tRep, d: 0.25, p: { mood: "smile" } }, { t: tTie - 0.25, d: 0.3, p: { armF: 165, prop: 1 }, ease: "back.out(2)" },
      { t: tDerr + 0.12, d: 0.25, p: { mood: "shock", armF: 120, armB: 120, prop: 0, lean: -6 } },
      { t: tPres + 0.3, d: 0.4, p: { mood: "sad", armF: 6, armB: 6, lean: 4, tilt: 8 } }] });
  A.char("arbenz1", "arbenz", { scale: 0.86, facing: -1,
    path: [{ x: 1250, y: 1495 }, { t: 0.25, d: 1.1, x: 880, y: 1495, gait: "walk", ease: "power1.out", face: -1 }],
    pose: [{ t: tGua, d: 0.3, p: { mood: "smile" } }, { t: tRep, d: 0.3, p: { armF: 130 }, ease: "back.out(2)" },
      { t: tRep + 0.55, d: 0.3, p: { armF: 100 } }, { t: tRep + 0.85, d: 0.3, p: { armF: 130 } }, { t: tCamp + 0.3, d: 0.35, p: { armF: 10 } },
      { t: tDerr, d: 0.15, p: { mood: "shock", armF: 150, armB: 150 } }, { t: tDerr + 0.08, d: 0.55, p: { rot: 84 }, ease: "bounce.out" }] });
  // "Esta es la historia de cómo pasó": la etiqueta cambia en su sitio
  A.html(`<div class="abs" style="left:0;top:1330px;width:1080px;text-align:center"><span id="h-how" class="pill" style="background:#fff;color:${INK};font-size:60px">¿CÓMO PASÓ?</span></div>`);
  A.js(`pop("#h-how", ${tPaso - 0.1}, { from: 0.4 });`);

  // =====================================================================
  // B · 1944: DICTADURA, VAGANCIA, REVOLUCIÓN  (col 1, filas 0-1)
  // =====================================================================
  const B = estacion(W, 1, 0), B2 = estacion(W, 1, 1);
  const tEnt = P("entenderlo"), t44 = P("1944"), tDict = P("dictadura"), tUbi = P("ubico");
  const tLey = P("ley"), tVag = P("vagancia"), tObl = P("obligaba"), tGratis = P("gratis"), tFin = P("fincas");
  const t44b = P("1944", 2), tProt = P("protestas"), tRev = P("revolucion"), tAcab = P("acabaron"), tGob = P("gobierno");
  B.go(tEnt - 0.25);
  // Año que retrocede
  B.html(`<div class="abs" style="left:0;top:455px;width:1080px;text-align:center"><div id="b-year" class="big" style="display:inline-block;font-size:190px;color:#fff">${roller("b-yr", "1952")}</div></div>`);
  B.js(`blurIn("#b-year", ${tEnt}, { y: -80, d: 0.35 }); roll("b-yr", "1952", "1944", ${t44 - 0.05}, 0.7);`);
  // Palacio con balcón
  const cols = Array.from({ length: 6 }, (_, i) => `<rect x="${200 + i * 128}" y="820" width="40" height="420" fill="#d6c7a8"/>`).join("");
  B.svg(`<g id="b-pal" style="transform-origin:540px 1250px">
    <path d="M150,820 L540,700 L930,820 Z" fill="#c9b892"/>
    <rect x="150" y="820" width="780" height="430" fill="#e8dcc0"/>${cols}
    <rect x="380" y="940" width="320" height="22" rx="6" fill="#7c5b33"/>
    ${Array.from({ length: 9 }, (_, i) => `<rect x="${392 + i * 37}" y="962" width="10" height="70" fill="#7c5b33"/>`).join("")}
    <rect x="380" y="1030" width="320" height="18" rx="6" fill="#7c5b33"/>
    <rect x="470" y="1130" width="140" height="120" rx="10" fill="#5b4326"/>
  </g>`);
  B.js(`tl.fromTo("#b-pal", { scaleY: 0, opacity: 0 }, { scaleY: 1, opacity: 1, duration: 0.55, ease: "back.out(1.4)" }, ${tDict - 0.3});`);
  B.html(`<div class="abs" style="left:0;top:1290px;width:1080px;text-align:center"><span id="b-dict" class="pill" style="background:${RED};color:#fff;font-size:56px">DICTADURA · 1931–1944</span></div>`);
  B.js(`pop("#b-dict", ${tDict});`);
  B.char("ubico", "ubico", { scale: 0.62, facing: 1,
    path: [{ x: 540, y: 1032 }, { t: tAcab, d: 0.9, x: 1000, y: 1032, face: 1 }],
    pose: [{ t: tUbi, d: 0.3, p: { armF: 70 }, ease: "back.out(2)" }, { t: tUbi + 0.9, d: 0.3, p: { armF: 12 } },
      { t: tProt + 0.2, d: 0.25, p: { mood: "shock" } }, { t: tAcab, d: 0.3, p: { mood: "sad" } }] });
  B.js(`tl.fromTo("#ch-ubico", { opacity: 0 }, { opacity: 1, duration: 0.3 }, ${tUbi - 0.3}); tl.to("#ch-ubico", { opacity: 0, duration: 0.3 }, ${tAcab + 0.6});`);
  // Libreta de jornales (fila de abajo)
  B2.go(tLey - 0.3, { d: 0.6 });
  const days = Array.from({ length: 40 }, (_, i) => `<div class="b-day" style="width:62px;height:52px;border-radius:10px;background:#e2e8f0;display:flex;align-items:center;justify-content:center"><span class="b-x" style="color:${RED};font-size:40px;font-weight:900;opacity:0">✕</span></div>`).join("");
  B2.html(`<div class="abs" style="left:110px;top:470px;width:860px"><div id="b-lib" class="card" style="padding:28px 34px">
    <div style="display:flex;align-items:center;gap:16px">${svgIcon("clipboard-text", 60, "#7c5b33")}<span class="t52">Ley contra la vagancia</span></div>
    <div class="t46" style="color:#64748b;margin-top:6px">Días de trabajo obligatorio</div>
    <div style="display:grid;grid-template-columns:repeat(10,62px);gap:10px;margin-top:18px">${days}</div>
    <div style="margin-top:18px;display:flex;justify-content:flex-end"><span id="b-gratis" class="pill" style="background:${RED};color:#fff;font-size:52px">SIN PAGO</span></div>
  </div></div>`);
  B2.js(`pop("#b-lib", ${tLey}, { from: 0.7 }); tl.to(".b-x", { opacity: 1, duration: 0.05, stagger: 0.035 }, ${tObl}); pop("#b-gratis", ${tGratis}, { from: 1.5, ease: "expo.out", d: 0.3 });`);
  B2.html(`<div class="abs" style="left:820px;top:1260px"><span id="b-finca" class="pill" style="background:#fff;color:${INK};font-size:48px">${svgIcon("flag-pennant", 48, RED)}FINCA</span></div>`);
  B2.js(`pop("#b-finca", ${tFin});`);
  ["campesino", "campesina", "campesino"].forEach((lk, i) => B2.char(`b-c${i}`, lk, { scale: 0.62, facing: 1,
    path: [{ x: -120 - i * 150, y: 1490 }, { t: tVag + i * 0.15, d: 3.4, x: 760 - i * 170, y: 1490, ease: "none", face: 1 }],
    pose: [{ t: tVag, d: 0.3, p: { mood: "sad", tilt: 8, lean: 6 } }] }));
  // Revolución: volvemos al palacio; la multitud llega con pancartas
  B.go(t44b - 0.35, { d: 0.6, road: false });
  B.js(`roll("b-yr", "1944", "1944", ${t44b}, 0.1); to("#b-year", { color: "${GREEN}", duration: 0.35 }, ${tRev});`);
  B.js(`to("#b-dict", { backgroundColor: "#475569", scale: 0.85, duration: 0.3 }, ${tAcab}); tl.to("#b-dict", { opacity: 0.0, duration: 0.3 }, ${tGob + 0.1});`);
  B.html(`<div class="abs" style="left:0;top:1290px;width:1080px;text-align:center"><span id="b-rev" class="pill" style="background:${GREEN};color:${INK};font-size:56px">REVOLUCIÓN DE 1944</span></div>`);
  B.js(`pop("#b-rev", ${tGob + 0.15});`);
  const crowd = ["campesino", "campesina", "campesino", "campesina", "campesino"];
  crowd.forEach((lk, i) => B.char(`b-m${i}`, lk, { scale: 0.6, facing: 1, prop: "papel",
    path: [{ x: -150 - i * 120, y: 1495 }, { t: tProt - 0.3 + i * 0.08, d: 1.2, x: 150 + i * 175, y: 1495, face: 1, gait: "run" }],
    pose: [{ t: tProt + 0.6, d: 0.3, p: { armF: 160, prop: 1, mood: "neutral" }, ease: "back.out(2)" },
      { t: tRev, d: 0.25, p: { armB: 150 - i * 10 } }, { t: tAcab + 0.4, d: 0.3, p: { mood: "smile" } }] }));

  // =====================================================================
  // C · DEMOCRACIA Y ÁRBENZ  (col 0, fila 1)
  // =====================================================================
  const C = estacion(W, 0, 1);
  const tEmp = P("empezaron"), tDiez = P("10"), tDemo = P("democracia"), t51 = P("1951"), tJac = P("jacobo"), tArb = P("arbenz"), tPres2 = P("presidencia"), tPlan = P("plan");
  C.go(tEmp - 0.35);
  C.html(`<div class="abs" style="left:0;top:460px;width:1080px;text-align:center"><div id="c-demo" class="big" style="display:inline-flex;align-items:baseline;gap:22px;font-size:74px;color:#fff">${roller("c-10", "10")}<span>AÑOS DE DEMOCRACIA</span></div></div>`);
  C.js(`blurIn("#c-demo", ${tDiez - 0.15}, { y: -40 }); roll("c-10", "00", "10", ${tDiez}, 0.5); to("#c-demo", { color: "${GREEN}", duration: 0.3 }, ${tDemo});`);
  C.svg(`<g id="c-urna" style="transform-origin:540px 960px">
    <rect x="380" y="700" width="320" height="260" rx="22" fill="#e2e8f0"/><rect x="380" y="700" width="320" height="56" rx="22" fill="#cbd5e1"/>
    <rect x="470" y="718" width="140" height="16" rx="8" fill="#0f172a"/>
    <text x="540" y="880" text-anchor="middle" font-family="Inter" font-weight="900" font-size="56" fill="${INK}">VOTO</text></g>`);
  C.html(Array.from({ length: 5 }, (_, i) => `<div class="abs" style="left:${505 + (i % 2) * 10}px;top:560px"><div class="c-bal" style="width:70px;height:90px;background:#fff;border-radius:8px;border:4px solid #94a3b8;opacity:0"></div></div>`).join(""));
  C.js(`pop("#c-urna", ${tEmp + 0.1}, { from: 0.6 }); tl.fromTo(".c-bal", { y: -80, opacity: 0 }, { y: 160, opacity: 1, duration: 0.45, ease: "power2.in", stagger: 0.35 }, ${tDiez}); tl.to(".c-bal", { opacity: 0, duration: 0.05, stagger: 0.35 }, ${tDiez + 0.45});`);
  C.html(`<div class="abs" style="left:470px;top:1035px"><span id="c-51" class="pill" style="background:${BLUE};color:${INK};font-size:58px">${roller("c-yr", "1951")}</span></div>`);
  C.js(`pop("#c-51", ${t51 - 0.1}); roll("c-yr", "1944", "1951", ${t51}, 0.5);`);
  C.html(`<div class="abs" style="left:430px;top:1170px;width:560px"><div id="c-plan" class="card" style="padding:24px 30px">
    <div style="display:flex;align-items:center;gap:14px">${svgIcon("clipboard-text", 56, BLUE)}<span class="t52">EL PLAN</span></div>
    <div class="t52" style="margin-top:10px;color:#15803d">Repartir la tierra</div></div></div>`);
  C.js(`pop("#c-plan", ${tPlan}, { from: 0.5, origin: "0 100%" });`);
  C.char("arbenz2", "arbenz", { scale: 0.78, facing: 1,
    path: [{ x: -150, y: 1495 }, { t: tJac - 0.2, d: 1.1, x: 250, y: 1495, face: 1 }],
    pose: [{ t: tPres2, d: 0.3, p: { mood: "smile", armF: 140 }, ease: "back.out(2)" }, { t: tPres2 + 0.8, d: 0.3, p: { armF: 70 } }, { t: tPlan + 0.9, d: 0.3, p: { armF: 10 } }] });

  // =====================================================================
  // D · LA TIERRA: 2 % / 70 %  (col 0, fila 2)
  // =====================================================================
  const Dd = estacion(W, 0, 2);
  const tProb = P("problema"), tTie2 = P("tierra", 2), t2 = P("2%"), t70 = P("70%"), tCult = P("cultivable");
  Dd.go(tProb - 0.4);
  const ppl = Array.from({ length: 100 }, (_, i) => `<div class="ic d-p${i === 47 || i === 52 ? " d-rich" : ""}" style="width:30px;height:30px;color:#9aa6b8"><svg viewBox="0 0 256 256" fill="currentColor">${icon("user")}</svg></div>`).join("");
  Dd.html(`<div class="abs" style="left:60px;top:470px;width:960px"><div id="d-card" class="card" style="padding:24px 30px 28px">
      <div style="display:flex;align-items:baseline;gap:18px;justify-content:center;height:96px">
        <span class="big" style="font-size:96px;color:${RED}">${roller("d-2", "2")}&nbsp;%</span><span class="t52">de los dueños</span></div>
      <div style="display:grid;grid-template-columns:repeat(20,30px);gap:6px;justify-content:center;margin-top:14px">${ppl}</div></div></div>`);
  Dd.js(`pop("#d-card", ${t2 - 0.45}, { from: 0.6, d: 0.5, ease: "back.out(1.4)" }); tl.fromTo(".d-p", { opacity: 0, scale: 0 }, { opacity: 1, scale: 1, duration: 0.2, stagger: { each: 0.003, from: "random" }, ease: "back.out(2)" }, ${t2 - 0.35});`);
  Dd.js(`roll("d-2", "0", "2", ${t2}, 0.45); tl.to(".d-rich", { color: "${RED}", scale: 1.7, duration: 0.35, ease: "back.out(3)", stagger: 0.12 }, ${t2});`);
  Dd.html(`<div class="abs" style="left:0;top:820px;width:1080px;text-align:center"><div id="d-70" style="display:inline-flex;align-items:baseline;gap:16px;color:#fff">
      <span class="big" style="font-size:88px;color:${RED}">${roller("d-70n", "70")}&nbsp;%</span><span class="t52">de la tierra</span></div></div>`);
  Dd.js(`blurIn("#d-70", ${t70}, { y: 40, d: 0.35 }); roll("d-70n", "00", "70", ${t70}, 0.7);`);
  let s = 42; const rnd = () => ((s = (s * 16807) % 2147483647) / 2147483647);
  const order = Array.from({ length: 100 }, (_, i) => i);
  for (let i = 99; i > 0; i--) { const j = Math.floor(rnd() * (i + 1)); [order[i], order[j]] = [order[j], order[i]]; }
  const redSet = new Set(order.slice(0, 70));
  const cells = Array.from({ length: 100 }, (_, i) => `<div class="d-cell ${redSet.has(i) ? "d-r" : "d-g"}" style="width:46px;height:46px;border-radius:9px;background:${GRAY}"></div>`).join("");
  Dd.html(`<div class="abs" style="left:283px;top:935px"><div id="d-grid" style="display:grid;grid-template-columns:repeat(10,46px);gap:6px">${cells}</div></div>`);
  Dd.js(`tl.fromTo(".d-cell", { scale: 0, opacity: 0 }, { scale: 1, opacity: 1, duration: 0.25, ease: "back.out(2)", stagger: { each: 0.006, grid: [10, 10], from: "start" } }, ${tTie2 - 0.1});`);
  Dd.js(`tl.to(".d-r", { backgroundColor: "${RED}", duration: 0.2, stagger: { each: 0.009, from: "random" } }, ${t70 + 0.05}); tl.to(".d-g", { backgroundColor: "#3f8f5f", duration: 0.25, stagger: 0.01 }, ${tCult});`);
  Dd.char("d-r1", "rico", { scale: 0.6, facing: -1, path: [{ x: 1170, y: 1465 }, { t: t2 - 0.1, d: 0.6, x: 870, y: 1465, face: -1 }],
    pose: [{ t: t2 + 0.4, d: 0.3, p: { mood: "smile" } }, { t: t70 + 0.1, d: 0.3, p: { armF: 80 }, ease: "back.out(2)" }, { t: tCult + 0.2, d: 0.3, p: { armF: 10, armB: 25 } }] });
  Dd.char("d-r2", "rico2", { scale: 0.6, facing: -1, path: [{ x: 1260, y: 1465 }, { t: t2, d: 0.7, x: 965, y: 1465, face: -1 }],
    pose: [{ t: t2 + 0.5, d: 0.3, p: { mood: "smile" } }, { t: t70 + 0.3, d: 0.3, p: { armF: 150 }, ease: "back.out(2)" }, { t: tCult + 0.3, d: 0.3, p: { armF: 20 } }] });
  Dd.char("d-c", "campesino", { scale: 0.6, facing: 1, path: [{ x: -40, y: 1465 }, { t: tProb, d: 0.7, x: 170, y: 1465, face: 1 }],
    pose: [{ t: t70 + 0.4, d: 0.3, p: { mood: "shock" } }, { t: tCult, d: 0.4, p: { mood: "sad", tilt: 10, lean: 5 } }] });

  // =====================================================================
  // E · LA UNITED FRUIT, «EL PULPO»  (col 1, fila 2)
  // =====================================================================
  const Ee = estacion(W, 1, 2);
  const tMay = P("mayor"), tTerr = P("terrateniente"), tEstad = P("estadounidense"), tUni = P("united"), tDuena = P("duena"),
    tTierras = P("tierras"), tFerro = P("ferrocarril"), tPuerto = P("puerto"), tLlam = P("llamaban"), tPulpo = P("pulpo");
  Ee.go(tMay - 0.45);
  Ee.html(`<div class="abs" style="left:0;top:462px;width:1080px;text-align:center"><span id="e-top" class="pill" style="background:${GOLD};color:${INK};font-size:54px">${svgIcon("crown", 54, INK)}MAYOR TERRATENIENTE</span></div>`);
  Ee.js(`pop("#e-top", ${tTerr - 0.1});`);
  // cabeza del pulpo (aparece al final, detrás de la tarjeta)
  Ee.svg(`<g id="e-oct" style="transform-origin:540px 760px;opacity:0">
     <ellipse cx="540" cy="740" rx="330" ry="250" fill="#7c3aed"/>
     <circle cx="430" cy="640" r="40" fill="#fff"/><circle cx="650" cy="640" r="40" fill="#fff"/>
     <circle cx="440" cy="648" r="18" fill="#111"/><circle cx="660" cy="648" r="18" fill="#111"/></g>`);
  Ee.html(`<div class="abs" style="left:230px;top:600px;width:620px"><div id="e-card" class="card" style="padding:26px 30px;text-align:center">
     <div style="display:flex;align-items:center;justify-content:center;gap:16px">${svgIcon("buildings", 64, "#2563eb")}<span class="t46" id="e-us" style="color:#475569">EE. UU.</span></div>
     <div style="background:${GOLD};border-radius:16px;margin-top:14px;padding:10px 0;font-weight:900;font-size:52px">UNITED FRUIT CO.</div></div></div>`);
  Ee.js(`pop("#e-card", ${tEstad - 0.2}, { from: 0.6 }); pop("#e-us", ${tEstad}); tl.fromTo("#e-card > div:last-child", { scaleX: 0 }, { scaleX: 1, duration: 0.4, ease: "power3.out" }, ${tUni});`);
  const nodes = [[200, "plant", "Tierras", tTierras], [540, "train", "Tren", tFerro], [880, "anchor", "Puerto", tPuerto]];
  const tent = (x, w) => `M540,880 C${540 + (x - 540) * 0.2 + w},${1000} ${x - w},${1020} ${x},${1110}`;
  Ee.svg(nodes.map(([x], i) => `<path id="e-t${i}" class="e-tent" pathLength="1" stroke-dasharray="1 1.2" stroke-dashoffset="1.1" d="${tent(x, 0)}" fill="none" stroke="#a78bfa" stroke-width="22" stroke-linecap="round"/>`).join(""));
  nodes.forEach(([x, ic, label, t], i) => {
    Ee.html(`<div class="abs" style="left:${x - 105}px;top:1110px;width:210px;text-align:center"><div id="e-n${i}">
      <div style="width:170px;height:170px;margin:0 auto;border-radius:50%;background:#fff;display:flex;align-items:center;justify-content:center">${svgIcon(ic, 96, INK)}</div>
      <div class="t46" style="color:#fff;margin-top:10px">${label}</div></div></div>`);
    Ee.js(`draw("#e-t${i}", ${t - 0.35}, 0.4, "power2.out"); pop("#e-n${i}", ${t});`);
  });
  Ee.js(`tl.to("#e-oct", { opacity: 1, duration: 0.3 }, ${tPulpo - 0.2}); tl.fromTo("#e-oct", { scale: 0.3 }, { scale: 1, duration: 0.6, ease: "back.out(1.6)" }, ${tPulpo - 0.2});
    tl.to(".e-tent", { stroke: "#7c3aed", attr: { "stroke-width": 34 }, duration: 0.3 }, ${tPulpo});
    ${nodes.map(([x], i) => `tl.to("#e-t${i}", { attr: { d: "${tent(x, 120)}" }, duration: 0.5, yoyo: true, repeat: 3, ease: "sine.inOut" }, ${tPulpo});`).join(" ")}`);
  Ee.html(`<div class="abs" style="left:0;top:462px;width:1080px;text-align:center"><span id="e-pulpo" class="pill" style="background:#7c3aed;color:#fff;font-size:60px">«EL PULPO»</span></div>`);
  Ee.js(`tl.to("#e-top", { opacity: 0, scale: 0.7, duration: 0.2 }, ${tLlam}); pop("#e-pulpo", ${tPulpo}, { from: 1.6, ease: "expo.out", d: 0.35 });`);
}
