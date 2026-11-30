// Bloque 3: el choque con la United Fruit, Washington, los Dulles y la campaña.
import { RED, GREEN, BLUE, INK, GOLD, svgIcon, badge, typed, estacion } from "./comun.mjs";

export function e3({ P, W }) {
  // =====================================================================
  // J · EL CHOQUE  (col 0, fila 5)
  // =====================================================================
  const J = estacion(W, 0, 5);
  const tTres = P("tres"), tCho = P("choque"), tAfe = P("afectada"), tUni = P("united", 2), tMay = P("mayor", 2), tParte = P("parte"), tSin = P("sin"), tSem = P("sembrar");
  J.go(tTres - 0.5);
  J.html(`<div class="abs" style="left:60px;top:455px">${badge("j-b", "3", "EL CHOQUE", RED)}</div>`);
  J.js(`pop("#j-b-n", ${tTres}, { ease: "back.out(2.5)" }); blurIn("#j-b-t", ${tCho}, { y: 0 }); shake("#j-b", ${tCho + 0.05}, 12);`);
  const win = [];
  for (let r = 0; r < 4; r++) for (let c = 0; c < 4; c++) win.push(`<rect class="j-win" x="${135 + c * 95}" y="${725 + r * 85}" width="60" height="52" rx="8" fill="#93c5fd"/>`);
  J.svg(`<g id="j-bld" style="transform-origin:330px 1135px"><rect x="100" y="685" width="460" height="450" rx="18" fill="#e5eaf1"/>${win.join("")}<rect x="280" y="1045" width="100" height="90" rx="10" fill="#475569"/></g>`);
  J.html(`<div class="abs" style="left:40px;top:578px;width:580px"><div id="j-sign" style="background:${GOLD};color:${INK};border-radius:18px;padding:14px 0;text-align:center;font-weight:900;font-size:52px">UNITED FRUIT CO.</div></div>`);
  J.js(`tl.fromTo("#j-bld", { scaleY: 0 }, { scaleY: 1, duration: 0.5, ease: "back.out(1.5)" }, ${tAfe - 0.3}); pop(".j-win", ${tAfe}, { stagger: 0.02, d: 0.25 }); blurIn("#j-sign", ${tUni}, { y: -80, d: 0.35 });`);
  J.char("j-e", "ejecutivo", { scale: 0.9, facing: 1, path: [{ x: 330, y: 1147 }, { t: tUni + 0.1, d: 0.8, x: 790, y: 1147, face: -1 }],
    faceKeys: [{ t: tUni + 0.95, f: -1 }],
    pose: [{ t: tUni + 0.9, d: 0.3, p: { armF: 60, armB: 60 } }, { t: tMay, d: 0.3, p: { armF: 95 } }, { t: tSem, d: 0.3, p: { mood: "smile", armF: 60 } }] });
  J.html(`<div class="abs" style="left:60px;top:1195px;width:960px"><div id="j-land" class="card" style="padding:22px 30px">
      <div style="display:flex;justify-content:space-between;align-items:center"><span class="t52">Su tierra</span>
        <span id="j-sin" class="pill" style="background:#475569;color:#fff;font-size:46px;padding:8px 22px">SIN SEMBRAR</span></div>
      <div style="display:flex;height:70px;border-radius:20px;overflow:hidden;margin-top:16px;background:#e2e8f0">
        <div id="j-g" style="width:15%;background:${GREEN};transform-origin:0 50%"></div><div id="j-x" style="flex:1;background:#64748b;transform-origin:0 50%"></div></div></div></div>`);
  J.js(`pop("#j-land", ${tMay - 0.35}, { from: 0.7 }); tl.fromTo("#j-g", { scaleX: 0 }, { scaleX: 1, duration: 0.4, ease: "power3.out" }, ${tMay - 0.1});
    tl.fromTo("#j-x", { scaleX: 0 }, { scaleX: 1, duration: 0.9, ease: "power2.inOut" }, ${tParte}); pop("#j-sin", ${tSin}); shake("#j-x", ${tSin + 0.1}, 6);`);

  // =====================================================================
  // K · LA NEGOCIACIÓN  (col 1, fila 5)
  // =====================================================================
  const K = estacion(W, 1, 5);
  const tGua = P("guatemala", 4), tOfr = P("ofrece"), tDol = P("dolares"), tDecl = P("declarado"), tEmp = P("empresa", 3), tPide = P("pide"), t16 = P("16"), tMill = P("millones");
  K.go(tGua - 0.5, { d: 0.65 });
  const m1 = "Ofrecemos $600 000", m1b = "= lo que ustedes declararon", m2 = "Queremos $16 millones";
  K.html(`<div class="abs" style="left:80px;top:465px;width:920px"><div id="k-chat" class="card" style="padding:0;overflow:hidden">
      <div style="background:#0f172a;color:#fff;padding:22px 30px;display:flex;align-items:center;gap:18px">${svgIcon("chats", 56, BLUE)}<span class="t52">Negociación</span></div>
      <div style="padding:24px 30px 28px;display:flex;flex-direction:column;gap:20px;min-height:520px">
        <div id="k-m1" style="align-self:flex-start;max-width:800px">
          <div class="t46" style="color:#15803d">Gobierno de Guatemala</div>
          <div style="background:#dcfce7;border-radius:30px 30px 30px 8px;padding:18px 28px;margin-top:6px"><div style="font-size:58px;font-weight:900">${typed(m1)}</div>
          <div id="k-m1b" class="t46" style="color:#166534;margin-top:4px">${typed(m1b)}</div></div></div>
        <div id="k-m2" style="align-self:flex-end;max-width:780px;text-align:right">
          <div class="t46" style="color:#b91c1c">United Fruit Co.</div>
          <div style="background:#fee2e2;border-radius:30px 30px 8px 30px;padding:18px 28px;font-size:58px;font-weight:900;margin-top:6px;color:#991b1b">${typed(m2)}</div></div>
      </div></div></div>`);
  K.js(`pop("#k-chat", ${tGua - 0.2}, { from: 0.7 }); pop("#k-m1", ${tGua}, { from: 0.8, d: 0.3, origin: "0 100%" });
    type("#k-m1 > div:last-child > div:first-child", ${tOfr}, ${(tDol - tOfr).toFixed(2)}); type("#k-m1b", ${tDecl - 0.9}, 0.9);
    pop("#k-m2", ${tEmp}, { from: 0.8, d: 0.3, origin: "100% 100%" }); type("#k-m2", ${tPide}, ${(tMill + 0.1 - tPide).toFixed(2)});`);
  K.html(`<div class="abs" style="left:80px;top:1175px;width:920px"><div id="k-bars" class="card" style="padding:24px 30px">
      <div style="display:flex;align-items:center;gap:20px"><span class="t46" style="width:170px">Oferta</span>
        <div style="flex:1;height:60px"><div id="k-b1" style="width:3.75%;min-width:26px;height:60px;border-radius:12px;background:${GREEN};transform-origin:0 50%"></div></div>
        <span class="t46" style="width:150px;text-align:right;color:#15803d">0,6 M</span></div>
      <div style="display:flex;align-items:center;gap:20px;margin-top:18px"><span class="t46" style="width:170px">Pide</span>
        <div style="flex:1;height:60px"><div id="k-b2" style="width:100%;height:60px;border-radius:12px;background:${RED};transform-origin:0 50%"></div></div>
        <span class="t46" style="width:150px;text-align:right;color:#b91c1c">16 M</span></div></div></div>`);
  K.js(`pop("#k-bars", ${tEmp - 0.1}, { from: 0.7 }); tl.fromTo("#k-b1", { scaleX: 0 }, { scaleX: 1, duration: 0.4, ease: "back.out(2)" }, ${tEmp + 0.1});
    tl.fromTo("#k-b2", { scaleX: 0 }, { scaleX: 1, duration: 0.6, ease: "expo.out" }, ${t16}); shake("#k-bars", ${t16 + 0.5}, 10);`);

  // =====================================================================
  // L · WASHINGTON Y LOS DULLES  (col 1, fila 6)
  // =====================================================================
  const L = estacion(W, 1, 6);
  const tAyu = P("ayuda"), tWas = P("washington"), tSec = P("secretario"), tDir = P("director"), tCia = P("cia"), tHer = P("hermanos"), tDul = P(W.WORD_DULLES);
  const tBuf = P("bufete"), tAbo = P("abogados"), tTrab = P("trabajaba"), tUni3 = P("united", 3);
  L.go(tAyu - 0.6, { d: 0.65 });
  L.html(`<div class="abs" style="left:0;top:462px;width:1080px;text-align:center"><span id="l-pin" class="pill" style="background:#fff;color:${INK};font-size:58px">${svgIcon("map-pin", 58, RED)}WASHINGTON</span></div>`);
  L.html(`<div class="abs" style="left:0;top:0"><div id="l-plane" style="opacity:0">${svgIcon("paper-plane-right", 110, "#fff")}</div></div>`);
  L.js(`tl.set("#l-plane", { x: -200, y: 900, rotation: -20, opacity: 0 }, 0); tl.to("#l-plane", { opacity: 1, duration: 0.1 }, ${tAyu - 0.3});
    tl.to("#l-plane", { keyframes: [{ x: 300, y: 760, rotation: -25, duration: 0.45 }, { x: 640, y: 560, rotation: -35, duration: 0.4 }], ease: "power1.inOut" }, ${tAyu - 0.3});
    tl.to("#l-plane", { opacity: 0, scale: 0.4, duration: 0.15 }, ${tWas + 0.1}); pop("#l-pin", ${tWas}, { from: 1.5, ease: "expo.out", d: 0.35 });`);
  L.html(`<div class="abs" style="left:0;top:600px;width:1080px;text-align:center"><span id="l-her" class="pill" style="background:${GOLD};color:${INK};font-size:54px">HERMANOS · LOS DULLES</span></div>`);
  L.svg(`<path id="l-link" pathLength="1" stroke-dasharray="1 1.2" stroke-dashoffset="1.1" d="M300,790 C400,700 680,700 780,790" fill="none" stroke="${GOLD}" stroke-width="12" stroke-linecap="round"/>`);
  L.js(`draw("#l-link", ${tHer - 0.1}, 0.45); pop("#l-her", ${tHer}); tl.to("#l-pin", { opacity: 0, y: -30, duration: 0.25 }, ${tHer - 0.3});`);
  L.char("l-d1", "dulles", { scale: 0.78, facing: 1, path: [{ x: -120, y: 1160 }, { t: tSec - 0.6, d: 0.9, x: 300, y: 1160, face: 1 }],
    pose: [{ t: tSec + 0.2, d: 0.3, p: { armF: 60 } }, { t: tHer, d: 0.3, p: { armF: 10, mood: "smile" } }] });
  L.char("l-d2", "dulles2", { scale: 0.78, facing: -1, path: [{ x: 1200, y: 1160 }, { t: tDir - 0.6, d: 0.9, x: 780, y: 1160, face: -1 }],
    pose: [{ t: tCia, d: 0.3, p: { armF: 60 } }, { t: tHer, d: 0.3, p: { armF: 10, mood: "smile" } }] });
  L.html(`<div class="abs" style="left:60px;top:1180px;width:960px;display:flex;justify-content:space-between">
     <div id="l-l1" class="card" style="width:430px;padding:14px 20px;text-align:center"><div class="t46">Secretario</div><div class="t46">de Estado</div></div>
     <div id="l-l2" class="card" style="width:430px;padding:14px 20px;text-align:center;background:#fee2e2"><div class="t46">Director</div><div class="t46" style="color:#b91c1c">de la CIA</div></div></div>`);
  L.js(`pop("#l-l1", ${tSec}); pop("#l-l2", ${tCia});`);
  L.html(`<div class="abs" style="left:60px;top:1345px;width:960px"><div id="l-buf" class="card" style="padding:16px 24px;display:flex;align-items:center;justify-content:center;gap:16px">
     ${svgIcon("briefcase", 58, "#475569")}<span class="t52">Su bufete</span>${svgIcon("arrow-right", 50, "#475569")}<span id="l-uf" style="background:${GOLD};border-radius:14px;padding:6px 18px;font-weight:900;font-size:50px">UNITED FRUIT</span></div></div>`);
  L.js(`pop("#l-buf", ${tBuf}, { from: 0.6 }); pop("#l-uf", ${tUni3}, { from: 1.6, ease: "expo.out", d: 0.3 });`);

  // =====================================================================
  // M · LA CAMPAÑA: «COMUNISTA»  (col 0, fila 6)
  // =====================================================================
  const M = estacion(W, 0, 6);
  const tEst = P("estados"), tCamp = P("campana"), tArb = P("arbenz", 3), tCom = P("comunista");
  M.go(tEst - 0.55, { d: 0.65 });
  M.html(`<div class="abs" style="left:0;top:462px;width:1080px;text-align:center"><span id="m-top" class="pill" style="background:#fff;color:${INK};font-size:54px">${svgIcon("megaphone", 56, RED)}CAMPAÑA EN EE. UU.</span></div>`);
  M.js(`pop("#m-top", ${tEst});`);
  const papers = [["¿COMUNISMO?", 110, 660, -9], ["AMENAZA ROJA", 620, 690, 7], ["PELIGRO EN GUATEMALA", 70, 990, 6], ["¡ALERTA!", 690, 1020, -8]];
  papers.forEach(([h, x, y, r], i) => {
    M.html(`<div class="abs" data-layout-allow-overlap style="left:${x}px;top:${y}px"><div class="m-pap" data-layout-allow-overlap style="width:${i === 2 ? 420 : 380}px;background:#f5f5f4;border-radius:12px;padding:16px 18px;box-shadow:0 18px 40px rgba(0,0,0,.5);transform:rotate(${r}deg)">
      <div style="font-family:'EB Garamond',serif;font-weight:700;font-size:28px;color:#57534e;border-bottom:3px solid #57534e;padding-bottom:4px">THE DAILY NEWS</div>
      <div style="font-weight:900;font-size:46px;line-height:1.05;color:${INK};margin-top:8px">${h}</div>
      <div style="height:12px;border-radius:6px;background:#d6d3d1;margin-top:10px"></div><div style="height:12px;width:70%;border-radius:6px;background:#d6d3d1;margin-top:8px"></div></div></div>`);
  });
  M.js(`tl.fromTo(".m-pap", { y: -700, opacity: 0 }, { y: 0, opacity: 1, duration: 0.5, ease: "bounce.out", stagger: 0.22 }, ${tCamp - 0.1});`);
  M.char("m-a", "arbenz", { scale: 0.82, facing: 1, path: [{ x: 540, y: 1495 }],
    pose: [{ t: tCamp, d: 0.3, p: { mood: "neutral" } }, { t: tCom, d: 0.25, p: { mood: "shock", armF: 120, armB: 120 } }, { t: tCom + 1.0, d: 0.4, p: { mood: "sad", armF: 10, armB: 10, tilt: 8 } }] });
  M.js(`tl.fromTo("#ch-m-a", { opacity: 0 }, { opacity: 1, duration: 0.3 }, ${tEst - 0.2});`);
  M.html(`<div class="abs" style="left:0;top:1290px;width:1080px;text-align:center"><span id="m-stamp" style="display:inline-block;border:10px solid ${RED};color:${RED};border-radius:20px;padding:10px 26px;font-weight:900;font-size:72px;background:rgba(7,9,13,.75)">¿COMUNISTA?</span></div>`);
  M.js(`tl.fromTo("#m-stamp", { scale: 2.4, opacity: 0, rotation: -20 }, { scale: 1, opacity: 1, rotation: -8, duration: 0.3, ease: "power4.in" }, ${tCom}); shake("#m-stamp", ${tCom + 0.3}, 12);`);
}
