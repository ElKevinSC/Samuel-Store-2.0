// Bloque 1 (la ley) y bloque 2 (el reparto).
import { RED, GREEN, BLUE, INK, GOLD, roller, svgIcon, badge, estacion } from "./comun.mjs";

export function e2({ P, W }) {
  // =====================================================================
  // F · DECRETO 900  (col 1, fila 3)
  // =====================================================================
  const F = estacion(W, 1, 3);
  const tUno = P("uno"), tLey = P("ley", 2), t17 = P("17"), tJun = P("junio"), t52 = P("1952", 2), tArb = P("arbenz", 2), tFirma = P("firma"), tDec = P("decreto"), t900 = P("900");
  F.go(tUno - 0.45);
  F.html(`<div class="abs" style="left:60px;top:455px">${badge("f-b", "1", "LA LEY")}</div>`);
  F.js(`pop("#f-b-n", ${tUno}, { ease: "back.out(2.5)" }); blurIn("#f-b-t", ${tLey}, { y: 0 });`);
  F.html(`<div class="abs" style="left:560px;top:467px;width:460px;text-align:right"><span id="f-date" class="pill" style="background:#fff;color:${INK};font-size:52px">${roller("f-d", "17")} JUN ${roller("f-yr", "1952")}</span></div>`);
  F.js(`pop("#f-date", ${t17 - 0.1}); roll("f-d", "00", "17", ${t17}, 0.4); roll("f-yr", "1900", "1952", ${t52}, 0.5);`);
  const bars = [560, 610, 520, 590].map((w, i) => `<div class="f-bar" style="height:22px;width:${w}px;border-radius:11px;background:#e2e8f0;margin-top:${i ? 18 : 30}px"></div>`).join("");
  F.html(`<div class="abs" style="left:250px;top:605px;width:720px">
    <div id="f-doc" class="card" style="height:640px;padding:44px 50px;position:relative;overflow:hidden">
      <div style="display:flex;align-items:baseline;gap:20px"><span class="big" style="font-size:72px">DECRETO</span><span class="big" style="font-size:72px;color:${BLUE}">${roller("f-900", "900")}</span></div>
      <div class="t46" style="color:#64748b;margin-top:8px">Ley de Reforma Agraria</div>
      ${bars}
      <div style="position:absolute;left:50px;right:50px;bottom:84px;height:4px;background:#cbd5e1"></div>
      <div class="t46" style="position:absolute;left:50px;bottom:22px;color:#64748b">Firma</div>
      <svg style="position:absolute;left:60px;bottom:90px;overflow:visible" width="360" height="110"><path id="f-sig" pathLength="1" stroke-dasharray="1 1.2" stroke-dashoffset="1.1"
        d="M10,80 C40,10 60,10 70,60 C80,100 100,20 130,40 C150,55 150,80 170,60 C200,30 210,90 240,50 C260,25 290,70 340,40" fill="none" stroke="#1d4ed8" stroke-width="7" stroke-linecap="round"/></svg>
      <div id="f-stamp" style="position:absolute;right:40px;bottom:40px;width:210px;height:210px;border-radius:50%;border:12px solid ${GREEN};color:#15803d;display:flex;align-items:center;justify-content:center;text-align:center;font-weight:900;font-size:46px;line-height:1">APRO-<br>BADO</div>
    </div></div>`);
  F.js(`pop("#f-doc", ${tUno + 0.15}, { from: 0.7, d: 0.55, ease: "back.out(1.4)" }); tl.fromTo(".f-bar", { scaleX: 0, transformOrigin: "0 50%" }, { scaleX: 1, duration: 0.35, stagger: 0.08, ease: "power3.out" }, ${tUno + 0.45});`);
  F.js(`roll("f-900", "000", "900", ${t900}, 0.45); draw("#f-sig", ${tFirma}, 0.75, "power1.inOut");`);
  F.js(`tl.fromTo("#f-stamp", { scale: 2.6, opacity: 0, rotation: -40 }, { scale: 1, opacity: 1, rotation: -14, duration: 0.3, ease: "power4.in" }, ${t900 + 0.3}); shake("#f-doc", ${t900 + 0.6}, 10);`);
  F.html(`<div class="abs" style="left:0;top:0"><div id="f-pen" style="opacity:0">${svgIcon("pen-nib", 90, "#1e293b")}</div></div>`);
  const sx = 310, sy = 1045 - 90;
  F.js(`tl.set("#f-pen", { x: ${sx}, y: ${sy}, opacity: 0 }, 0); tl.to("#f-pen", { opacity: 1, duration: 0.15 }, ${tFirma - 0.2});
    tl.to("#f-pen", { keyframes: [${[[70, 60], [130, 40], [170, 60], [240, 50], [340, 40]].map(([x, y]) => `{ x: ${sx + x}, y: ${sy + y - 60}, duration: 0.15 }`).join(",")}], ease: "none" }, ${tFirma});
    tl.to("#f-pen", { opacity: 0, y: "-=60", duration: 0.25 }, ${tFirma + 0.85});`);
  F.char("f-arb", "arbenz", { scale: 0.8, facing: 1, path: [{ x: -130, y: 1490 }, { t: tJun - 0.2, d: 1.2, x: 120, y: 1490, face: 1 }],
    pose: [{ t: tArb, d: 0.3, p: { mood: "smile", armF: 75 } }, { t: tFirma + 0.9, d: 0.3, p: { armF: 145 }, ease: "back.out(2)" }, { t: t900 + 0.8, d: 0.4, p: { armF: 10 } }] });

  // =====================================================================
  // G · LA FINCA: TIERRA OCIOSA  (col 0, fila 3)
  // =====================================================================
  const G = estacion(W, 0, 3);
  const tSolo = P("solo"), tExp = P("expropia"), tOci = P("ociosa"), tGra = P("grandes"), tFin2 = P("fincas", 2), tCultv = P("cultivada"), tToca = P("toca");
  G.go(tSolo - 0.4);
  const FX = 90, FY = 600, FW = 900, FH = 660, CW = 310, IX = FX + CW, IW = FW - CW;
  const rows = Array.from({ length: 11 }, (_, i) => `<rect x="${FX + 20}" y="${FY + 30 + i * 58}" width="${CW - 40}" height="26" rx="13" fill="#2f9e5a"/>`).join("");
  const dots = Array.from({ length: 60 }, (_, i) => `<circle cx="${IX + 30 + (i % 10) * 56 + (((i / 10) | 0) % 2) * 20}" cy="${FY + 40 + ((i / 10) | 0) * 110}" r="5" fill="#6b6a5f"/>`).join("");
  const PC = 5, PR = 6, pw = IW / PC, ph = FH / PR;
  const parcels = [], plines = [];
  for (let r = 0; r < PR; r++) for (let c = 0; c < PC; c++) parcels.push(`<rect class="g-parc" x="${IX + c * pw + 7}" y="${FY + r * ph + 7}" width="${pw - 14}" height="${ph - 14}" rx="12" fill="#4b4a43" opacity="0"/>`);
  for (let c = 1; c < PC; c++) plines.push(`<path class="g-line" pathLength="1" stroke-dasharray="1 1.2" stroke-dashoffset="1.1" d="M${IX + c * pw},${FY} L${IX + c * pw},${FY + FH}" stroke="#e8d5b0" stroke-width="8"/>`);
  for (let r = 1; r < PR; r++) plines.push(`<path class="g-line" pathLength="1" stroke-dasharray="1 1.2" stroke-dashoffset="1.1" d="M${IX},${FY + r * ph} L${FX + FW},${FY + r * ph}" stroke="#e8d5b0" stroke-width="8"/>`);
  G.svg(`<g id="g-finca" style="transform-origin:${FX + FW / 2}px ${FY + FH / 2}px">
    <rect x="${FX}" y="${FY}" width="${FW}" height="${FH}" rx="26" fill="#1f5134"/>${rows}
    <rect x="${IX}" y="${FY}" width="${IW}" height="${FH}" fill="#4b4a43"/>${dots}${parcels.join("")}${plines.join("")}
    <rect id="g-sel" pathLength="1" stroke-dasharray="0.02 0.015" x="${IX + 10}" y="${FY + 10}" width="${IW - 20}" height="${FH - 20}" rx="18" fill="${BLUE}" fill-opacity="0" stroke="${BLUE}" stroke-width="10" opacity="0"/>
    <rect id="g-fence" x="${FX}" y="${FY}" width="${FW}" height="${FH}" rx="26" fill="none" stroke="#c08a52" stroke-width="12" stroke-dasharray="26 14"/></g>`);
  G.js(`pop("#g-finca", ${tSolo - 0.15}, { from: 0.85, d: 0.5, ease: "back.out(1.3)" });`);
  G.html(`<div class="abs" style="left:${FX + 22}px;top:${FY + 22}px"><span id="g-fl" class="pill" style="background:#fff;color:${INK};font-size:46px;padding:10px 24px">GRAN FINCA</span></div>`);
  G.js(`pop("#g-fl", ${tSolo + 0.1});`);
  G.html(`<div class="abs" style="left:${IX}px;top:${FY + FH / 2 - 50}px;width:${IW}px;text-align:center"><span id="g-oc" class="pill" style="background:#e2e8f0;color:${INK};font-size:52px">TIERRA OCIOSA</span></div>`);
  G.html(`<div class="abs" style="left:0;top:0"><div id="g-cur" style="opacity:0">${svgIcon("cursor", 96, "#fff", "filter:drop-shadow(0 6px 10px rgba(0,0,0,.6))")}</div></div>`);
  G.js(`tl.set("#g-cur", { x: 1000, y: 1420, opacity: 0 }, 0); tl.to("#g-cur", { opacity: 1, duration: 0.2 }, ${tExp - 0.1});
    tl.to("#g-cur", { x: ${IX + IW / 2 + 40}, y: ${FY + FH / 2 + 70}, duration: 0.7, ease: "power3.inOut" }, ${tExp});
    tl.to("#g-cur", { scale: 0.8, duration: 0.07, yoyo: true, repeat: 1, transformOrigin: "20% 10%" }, ${tOci - 0.08});
    tl.to("#g-cur", { x: ${FX + CW / 2 + 30}, y: ${FY + FH / 2 + 60}, duration: 0.5, ease: "power3.inOut" }, ${tCultv - 0.4});
    tl.to("#g-cur", { opacity: 0, duration: 0.25 }, ${tToca + 0.5});`);
  G.js(`tl.fromTo("#g-sel", { opacity: 0, attr: { "fill-opacity": 0 } }, { opacity: 1, attr: { "fill-opacity": 0.16 }, duration: 0.2 }, ${tOci});
    tl.fromTo("#g-sel", { strokeDashoffset: 0 }, { strokeDashoffset: -0.3, duration: 2.5, ease: "none" }, ${tOci}); tl.to("#g-sel", { opacity: 0, duration: 0.3 }, ${tCultv});`);
  G.js(`pop("#g-oc", ${tOci});`);
  G.js(`tl.to("#g-fence", { attr: { "stroke-width": 22 }, stroke: "${GOLD}", duration: 0.3, ease: "back.out(2)" }, ${tGra});
    tl.fromTo("#g-finca", { scale: 1 }, { scale: 1.035, duration: 0.18, yoyo: true, repeat: 1, ease: "power2.out" }, ${tGra}); tl.to("#g-fl", { backgroundColor: "${GOLD}", scale: 1.12, duration: 0.25, ease: "back.out(2)" }, ${tFin2});`);
  // candado sobre la parte cultivada
  G.html(`<div class="abs" style="left:${FX + CW / 2 - 75}px;top:${FY + FH / 2 - 75}px"><div id="g-lock" style="width:150px;height:150px;border-radius:50%;background:${GREEN};display:flex;align-items:center;justify-content:center;box-shadow:0 20px 50px rgba(0,0,0,.5)">${svgIcon("lock", 84, INK)}</div></div>`);
  G.js(`pop("#g-lock", ${tCultv}, { from: 1.8, ease: "expo.out", d: 0.35 }); shake("#g-lock", ${tToca}, 8);`);

  // =====================================================================
  // H · BONOS SEGÚN LO DECLARADO  (col 1, fila 4)
  // =====================================================================
  const H = estacion(W, 1, 4);
  const tDue = P("duenos", 2), tCob = P("cobran"), tBon = P("bonos"), tVal = P("valor"), tDecl = P("declararon"), tImp = P("impuestos");
  H.go(tDue - 0.45);
  H.html(`<div class="abs" style="left:90px;top:470px;width:900px"><div id="h-form" class="card" style="padding:28px 34px">
     <div style="display:flex;align-items:center;gap:16px">${svgIcon("file-text", 60, "#475569")}<span class="t52">Declaración de impuestos</span></div>
     <div class="t46" style="color:#64748b;margin-top:16px">Valor de mi finca</div>
     <div style="display:flex;align-items:center;gap:20px;margin-top:10px">
       <div style="flex:1;height:64px;border-radius:14px;background:#f1f5f9;position:relative;overflow:hidden"><div id="h-val" style="position:absolute;left:0;top:0;bottom:0;width:22%;background:#94a3b8;border-radius:14px"></div></div>
       <span id="h-low" class="pill" style="background:${RED};color:#fff;font-size:46px;padding:8px 22px">BAJO</span></div>
     <div class="t46" style="color:#94a3b8;margin-top:14px">Firmado: el dueño</div></div></div>`);
  H.js(`pop("#h-form", ${tVal - 0.6}, { from: 0.7 }); tl.fromTo("#h-val", { scaleX: 0, transformOrigin: "0 50%" }, { scaleX: 1, duration: 0.5, ease: "power3.out" }, ${tVal}); pop("#h-low", ${tDecl});`);
  H.svg(`<path id="h-arr" pathLength="1" stroke-dasharray="1 1.2" stroke-dashoffset="1.1" d="M540,905 L540,985" stroke="#fff" stroke-width="14" stroke-linecap="round"/><path id="h-arrh" d="M505,965 L540,1005 L575,965" fill="none" stroke="#fff" stroke-width="14" stroke-linecap="round" stroke-linejoin="round" opacity="0"/>`);
  H.js(`draw("#h-arr", ${tImp}, 0.3); tl.to("#h-arrh", { opacity: 1, duration: 0.1 }, ${tImp + 0.25});`);
  H.html(`<div class="abs" style="left:240px;top:1030px;width:600px"><div id="h-bono" style="background:#fef3c7;border:6px dashed #b45309;border-radius:26px;padding:24px 30px;text-align:center;color:#78350f">
     <div style="display:flex;align-items:center;justify-content:center;gap:14px">${svgIcon("certificate", 62, "#b45309")}<span class="big" style="font-size:60px">BONO</span></div>
     <div class="t46" style="margin-top:8px">pagado según lo declarado</div></div></div>`);
  H.js(`pop("#h-bono", ${tBon}, { from: 0.4, ease: "back.out(1.8)" }); tl.to("#h-bono", { scale: 1.06, duration: 0.18, yoyo: true, repeat: 1 }, ${tImp + 0.35});`);
  H.char("h-r", "rico", { scale: 0.62, facing: 1, prop: "papel", path: [{ x: -100, y: 1490 }, { t: tDue - 0.2, d: 0.8, x: 130, y: 1490, face: 1 }],
    pose: [{ t: tCob, d: 0.3, p: { armF: 60, prop: 1, mood: "shock" } }, { t: tDecl, d: 0.3, p: { mood: "sad", tilt: -8 } }] });
  H.char("h-r2", "rico2", { scale: 0.62, facing: -1, path: [{ x: 1180, y: 1490 }, { t: tDue, d: 0.8, x: 950, y: 1490, face: -1 }],
    pose: [{ t: tBon + 0.2, d: 0.3, p: { armF: 40, armB: 40, mood: "sad" } }] });

  // =====================================================================
  // G (otra vez) · EL REPARTO  (en la misma finca)
  // =====================================================================
  const tB2 = P("dos", 2), tRep = P("reparto"), tUnas = P("unas"), t600 = P("600,000"), t100 = P("100,000"), tFam = P("familias"), tCampa = P("campesinas");
  G.go(tB2 - 0.5, { road: false, d: 0.7 });
  G.html(`<div class="abs" style="left:90px;top:466px">${badge("g-b2", "2", "EL REPARTO", GREEN)}</div>`);
  G.js(`pop("#g-b2-n", ${tB2}, { ease: "back.out(2.5)" }); blurIn("#g-b2-t", ${tRep}, { y: 0 });
    tl.to("#g-fl, #g-oc, #g-lock", { opacity: 0, scale: 0.7, duration: 0.25 }, ${tB2 - 0.3});`);
  G.js(`tl.fromTo(".g-line", { strokeDashoffset: 1.1 }, { strokeDashoffset: 0, duration: 0.45, stagger: 0.05, ease: "power2.out" }, ${t600});
    tl.to(".g-parc", { opacity: 1, fill: "${GREEN}", duration: 0.2, stagger: { each: 0.035, from: "start" } }, ${t100});`);
  const houses = [0, 3, 7, 9, 12, 16, 18, 21, 25, 28].map((k) => {
    const c = k % PC, r = (k / PC) | 0;
    return `<div class="abs" style="left:${IX + c * pw + pw / 2 - 30}px;top:${FY + r * ph + ph / 2 - 30}px"><div class="g-house">${svgIcon("house", 60, "#fff7ed")}</div></div>`;
  }).join("");
  G.html(houses);
  G.js(`pop(".g-house", ${tFam}, { stagger: 0.06, origin: "50% 100%" });`);
  G.html(`<div class="abs" style="left:${FX}px;top:1295px;width:${FW}px;display:flex;gap:20px">
    <div id="g-c1" class="card" style="flex:1;padding:20px 26px;text-align:center"><div class="big" style="font-size:76px;color:${GREEN}" id="g-n1w">${roller("g-n1", "600 000")}</div><div class="t46">hectáreas</div></div>
    <div id="g-c2" class="card" style="flex:1;padding:20px 26px;text-align:center"><div class="big" style="font-size:76px;color:${GREEN}" id="g-n2w">${roller("g-n2", "100 000")}</div><div class="t46">familias</div></div></div>`);
  G.js(`pop("#g-c1", ${tUnas}, { from: 0.6 }); roll("g-n1", "000000", "600000", ${t600}, 0.8); pop("#g-c2", ${t100 - 0.15}, { from: 0.6 }); roll("g-n2", "000000", "100000", ${t100}, 0.8);`);
  G.html(`<div class="abs" style="left:${FX - 10}px;top:1385px;width:${FW + 20}px"><div id="g-strike" style="height:14px;border-radius:7px;background:${RED};transform:scaleX(0);transform-origin:0 50%"></div></div>`);
  G.char("g-c", "campesino", { scale: 0.74, facing: 1,
    path: [{ x: -120, y: 1490 }, { t: tSolo, d: 0.9, x: 150, y: 1490, face: 1 }, { t: tRep - 0.2, d: 1.0, x: 690, y: 1200, face: 1 }],
    pose: [{ t: tOci, d: 0.3, p: { armF: 80 } }, { t: tFin2 + 0.3, d: 0.3, p: { armF: 8 } },
      { t: tCampa, d: 0.3, p: { mood: "smile", armF: 150, armB: 150 }, ease: "back.out(2)" }, { t: tCampa + 0.9, d: 0.3, p: { armF: 20, armB: 20 } }] });
  G.char("g-r", "rico", { scale: 0.74, facing: -1, path: [{ x: 1180, y: 1490 }, { t: tSolo, d: 0.9, x: 930, y: 1490, face: -1 }, { t: tRep - 0.6, d: 0.9, x: 1250, y: 1490, face: 1 }],
    pose: [{ t: tExp, d: 0.3, p: { mood: "sad", armF: 40, armB: 40 } }, { t: tRep - 0.7, d: 0.3, p: { armF: 8, armB: 8 } }] });
  W.FINCA = { G, IX, IW, FX, FY, FW, FH, PC, pw, ph };

  // =====================================================================
  // I · CRÉDITOS Y TÍTULO  (col 0, fila 4)
  // =====================================================================
  const I = estacion(W, 0, 4);
  const tCred = P("creditos"), tSem = P("semillas"), tHer = P("herramientas"), tPrim = P("primera"), tTrab = P("trabajan"), tSuya = P("suya");
  I.go(tCred - 0.55);
  I.html(`<div class="abs" style="left:90px;top:465px;width:900px"><div id="i-cred" class="card" style="padding:24px 30px;display:flex;align-items:center;gap:20px">
     ${svgIcon("hand-coins", 76, "#b45309")}<span class="big" style="font-size:60px">CRÉDITO AGRARIO</span></div></div>`);
  I.js(`pop("#i-cred", ${tCred}, { from: 0.6 });`);
  I.html(Array.from({ length: 6 }, (_, i) => `<div class="abs" style="left:${180 + i * 130}px;top:560px"><div class="i-coin" style="width:70px;height:70px;border-radius:50%;background:${GOLD};border:6px solid #b45309;opacity:0"></div></div>`).join(""));
  I.js(`tl.fromTo(".i-coin", { y: 0, opacity: 0 }, { y: 360, opacity: 1, duration: 0.55, ease: "bounce.out", stagger: 0.08 }, ${tCred + 0.25}); tl.to(".i-coin", { opacity: 0, duration: 0.2, stagger: 0.05 }, ${tSem + 0.4});`);
  I.html(`<div class="abs" style="left:90px;top:690px;width:900px;display:flex;gap:30px">
     <div id="i-s" class="card" style="flex:1;padding:22px;text-align:center">${svgIcon("plant", 100, "#15803d")}<div class="t52" style="margin-top:6px">Semillas</div></div>
     <div id="i-h" class="card" style="flex:1;padding:22px;text-align:center">${svgIcon("hammer", 100, "#475569")}<div class="t52" style="margin-top:6px">Herramientas</div></div></div>`);
  I.js(`pop("#i-s", ${tSem}); pop("#i-h", ${tHer});`);
  I.html(`<div class="abs" style="left:250px;top:1010px;width:620px"><div id="i-tit" style="background:#fffbeb;border:6px solid #15803d;border-radius:26px;padding:22px 28px;position:relative">
     <div style="display:flex;align-items:center;gap:14px">${svgIcon("certificate", 60, "#15803d")}<span class="big" style="font-size:50px;color:#14532d">TÍTULO DE TIERRA</span></div>
     <div class="t46" style="color:#365314;margin-top:8px">Familia campesina</div>
     <div id="i-suya" style="position:absolute;right:-20px;top:-74px;background:${GREEN};color:${INK};border-radius:999px;padding:10px 26px;font-weight:900;font-size:52px">¡ES SUYA!</div></div></div>`);
  I.js(`pop("#i-tit", ${tPrim}, { from: 0.5 }); pop("#i-suya", ${tSuya}, { from: 1.8, ease: "expo.out", d: 0.35 });`);
  I.char("i-c", "campesino", { scale: 0.7, facing: 1, prop: "papel", path: [{ x: -120, y: 1490 }, { t: tPrim - 0.6, d: 0.9, x: 150, y: 1490, face: 1 }],
    pose: [{ t: tTrab, d: 0.3, p: { mood: "smile", armF: 120, prop: 1 }, ease: "back.out(2)" }, { t: tSuya + 0.2, d: 0.3, p: { armB: 150 } }] });
  I.char("i-c2", "campesina", { scale: 0.66, facing: -1, path: [{ x: 1200, y: 1490 }, { t: tPrim - 0.4, d: 0.9, x: 930, y: 1490, face: -1 }],
    pose: [{ t: tSuya, d: 0.3, p: { mood: "smile", armF: 150, armB: 150 }, ease: "back.out(2)" }] });
}
