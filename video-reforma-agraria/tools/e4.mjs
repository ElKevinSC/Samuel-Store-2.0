// Bloque 4: el golpe (Operación PBSuccess), la renuncia y la anulación del decreto.
import { RED, GREEN, BLUE, INK, GOLD, roller, svgIcon, badge, typed, estacion, gtPath, hnPath, geo } from "./comun.mjs";

export function e4({ P, W }) {
  // =====================================================================
  // N · OPERACIÓN PBSUCCESS  (col 0, fila 7)
  // =====================================================================
  const N = estacion(W, 0, 7);
  const tCua = P("cuatro"), tGol = P("golpe"), tCia = P("cia", 2), tOrg = P("organiza"), tOpe = P("operacion");
  N.go(tCua - 0.55, { d: 0.7 });
  N.html(`<div class="abs" style="left:60px;top:455px">${badge("n-b", "4", "EL GOLPE", RED)}</div>`);
  N.js(`pop("#n-b-n", ${tCua}, { ease: "back.out(2.5)" }); blurIn("#n-b-t", ${tGol}, { y: 0 }); shake("#n-b", ${tGol + 0.05}, 12);`);
  N.html(`<div class="abs" style="left:110px;top:620px;width:860px"><div id="n-fold" style="background:#d6b67a;border-radius:18px 18px 26px 26px;padding:30px 36px 40px;position:relative;box-shadow:0 30px 80px rgba(0,0,0,.5)">
     <div style="position:absolute;left:0;top:-46px;width:300px;height:60px;background:#d6b67a;border-radius:18px 18px 0 0"></div>
     <div style="display:flex;justify-content:space-between;align-items:center">
       <span id="n-cia" style="border:8px solid ${RED};color:${RED};border-radius:14px;padding:4px 18px;font-weight:900;font-size:56px;transform:rotate(-6deg);display:inline-block">CIA · SECRETO</span>${svgIcon("folder-lock", 80, "#7c5b33")}</div>
     <div id="n-doc" style="background:#fff;border-radius:16px;margin-top:26px;padding:26px 30px">
       <div class="t46" style="color:#64748b">OPERACIÓN</div>
       <div class="big" style="font-size:96px;color:${INK}">${typed("PBSUCCESS")}</div>
       <div style="height:18px;border-radius:9px;background:#e2e8f0;margin-top:16px"></div><div style="height:18px;width:75%;border-radius:9px;background:#e2e8f0;margin-top:12px"></div></div></div></div>`);
  N.js(`pop("#n-fold", ${tCia - 0.3}, { from: 0.6 }); tl.fromTo("#n-cia", { scale: 2.2, opacity: 0 }, { scale: 1, opacity: 1, duration: 0.28, ease: "power4.in" }, ${tCia});
    tl.fromTo("#n-doc", { y: 120, opacity: 0 }, { y: 0, opacity: 1, duration: 0.45, ease: "back.out(1.6)" }, ${tOrg}); type("#n-doc .big", ${tOpe + 0.3}, 0.8);`);

  // =====================================================================
  // O · HONDURAS → FRONTERA  (col 1, fila 7)
  // =====================================================================
  const O = estacion(W, 1, 7);
  const tEnt = P("entrena"), tCien = P("cientos"), tHon = P("honduras"), tCas = P("castillo"), t18 = P("18"), tJun2 = P("junio", 2), t54 = P("1954"), tCruz = P("cruzan"), tFro = P("frontera");
  O.go(tEnt - 0.55, { d: 0.65 });
  const k = 104, x0 = 40, y0 = 480;
  const gp = gtPath(x0, y0, k), hp = hnPath(x0, y0, k);
  const [bx, by] = geo(-87.9, 14.55, x0, y0, k); // zona de entrenamiento (Honduras, junto a la frontera)
  const [gx, gy] = geo(-89.9, 15.0, x0, y0, k);
  O.svg(`<path id="o-gt" d="${gp}" fill="#1f5134" stroke="#86efac" stroke-width="5" stroke-linejoin="round"/>
    <path id="o-hn" d="${hp}" fill="#1e293b" stroke="#94a3b8" stroke-width="5" stroke-linejoin="round"/>
    ${[0, 1, 2].map((i) => `<path class="o-arr" pathLength="1" stroke-dasharray="1 1.2" stroke-dashoffset="1.1" d="M${bx + 10},${by - 40 + i * 40} C${bx - 60},${by - 90 + i * 40} ${gx + 60},${gy - 60 + i * 50} ${gx},${gy - 40 + i * 50}" fill="none" stroke="${RED}" stroke-width="14" stroke-linecap="round"/>`).join("")}`);
  O.js(`fadeIn("#o-gt, #o-hn", ${tEnt - 0.3}, 0.4); draw(".o-arr", ${tCruz}, 0.6, "power2.out"); tl.to("#o-gt", { stroke: "${RED}", attr: { "stroke-width": 10 }, duration: 0.3 }, ${tFro});`);
  O.html(`<div class="abs" style="left:${geo(-90.9, 16.6, x0, y0, k)[0] - 40}px;top:${geo(-90.9, 16.6, x0, y0, k)[1] - 30}px"><span id="o-lg" class="pill" style="background:#fff;color:${INK};font-size:46px;padding:8px 20px">GUATEMALA</span></div>
    <div class="abs" style="left:${geo(-86.4, 15.5, x0, y0, k)[0] - 20}px;top:${geo(-86.4, 15.5, x0, y0, k)[1]}px"><span id="o-lh" class="pill" style="background:#fff;color:${INK};font-size:46px;padding:8px 20px">HONDURAS</span></div>`);
  O.js(`pop("#o-lg", ${tEnt}); pop("#o-lh", ${tHon});`);
  const dots = Array.from({ length: 24 }, (_, i) => `<div class="abs" style="left:${bx - 70 + (i % 6) * 26}px;top:${by - 40 + ((i / 6) | 0) * 26}px"><div class="o-dot" style="width:20px;height:20px;border-radius:50%;background:${GOLD}"></div></div>`).join("");
  O.html(dots);
  O.js(`pop(".o-dot", ${tCien}, { stagger: { each: 0.02, from: "random" }, d: 0.25 }); tl.to(".o-dot", { x: ${gx - bx + 40}, y: ${gy - by}, duration: 0.9, ease: "power2.inOut", stagger: 0.015 }, ${tCruz + 0.1});`);
  O.html(`<div class="abs" style="left:0;top:1060px;width:1080px;text-align:center"><span id="o-date" class="pill" style="background:${RED};color:#fff;font-size:58px">${roller("o-d", "18")} JUN 1954</span></div>`);
  O.js(`pop("#o-date", ${t18 - 0.1}); roll("o-d", "00", "18", ${t18}, 0.4);`);
  O.html(`<div class="abs" style="left:70px;top:1330px"><span id="o-name" class="pill" style="background:#a8915a;color:${INK};font-size:50px">CARLOS CASTILLO ARMAS</span></div>`);
  O.js(`pop("#o-name", ${tCas});`);
  O.char("o-ca", "castillo", { scale: 0.62, facing: -1, path: [{ x: 1200, y: 1300 }, { t: tCas - 0.8, d: 0.8, x: 900, y: 1300, face: -1 }],
    pose: [{ t: tCas, d: 0.3, p: { armF: 90 }, ease: "back.out(2)" }, { t: tCruz, d: 0.3, p: { armF: 150 } }, { t: tFro + 0.6, d: 0.3, p: { armF: 20 } }] });

  // =====================================================================
  // Q · LA RADIO FALSA  (col 1, fila 8)
  // =====================================================================
  const Q = estacion(W, 1, 8);
  const tRad = P("radio"), tFal = P("falsa"), tAnu = P("anuncia"), tEje = P("ejercito"), tEno = P("enorme"), tExi = P("existe");
  Q.go(tRad - 0.5, { d: 0.6 });
  Q.svg([0, 1, 2].map((i) => `<circle class="q-wave" cx="540" cy="620" r="150" fill="none" stroke="${GOLD}" stroke-width="8" opacity="0"/>`).join(""));
  Q.html(`<div class="abs" style="left:390px;top:470px"><div id="q-radio" style="width:300px;height:300px;border-radius:40px;background:#fff;display:flex;align-items:center;justify-content:center">${svgIcon("radio", 210, "#7c2d12")}</div></div>`);
  Q.js(`pop("#q-radio", ${tRad}, { from: 0.5 }); tl.fromTo(".q-wave", { attr: { r: 150 }, opacity: 0.8 }, { attr: { r: 480 }, opacity: 0, duration: 1.1, ease: "power1.out", immediateRender: false, stagger: { each: 0.37, repeat: 4 } }, ${tRad + 0.2});`);
  Q.html(`<div class="abs" style="left:0;top:800px;width:1080px;text-align:center"><span id="q-fal" class="pill" style="background:${RED};color:#fff;font-size:52px">«LA VOZ DE LA LIBERACIÓN»</span></div>`);
  Q.js(`pop("#q-fal", ${tFal});`);
  Q.html(`<div class="abs" style="left:90px;top:920px;width:900px"><div style="display:grid;grid-template-columns:repeat(12,62px);gap:14px;justify-content:center">${Array.from({ length: 48 }, () => `<div class="q-s">${svgIcon("person", 62, "#a3b18a")}</div>`).join("")}</div></div>`);
  Q.js(`pop(".q-s", ${tEje}, { stagger: { each: 0.015, from: "center" }, d: 0.3 }); tl.to(".q-s", { scale: 1.15, duration: 0.2, yoyo: true, repeat: 1, stagger: 0.005 }, ${tEno});
    tl.to(".q-s", { opacity: 0.12, duration: 0.25, stagger: { each: 0.01, from: "random" } }, ${tExi - 0.2});`);
  Q.html(`<div class="abs" style="left:0;top:1340px;width:1080px;text-align:center"><span id="q-no" style="display:inline-block;border:10px solid ${RED};color:${RED};border-radius:18px;padding:6px 26px;font-weight:900;font-size:66px;background:rgba(7,9,13,.8)">NO EXISTE</span></div>`);
  Q.js(`tl.fromTo("#q-no", { scale: 2.2, opacity: 0, rotation: -14 }, { scale: 1, opacity: 1, rotation: -5, duration: 0.3, ease: "power4.in" }, ${tExi});`);

  // =====================================================================
  // R · AVIONES Y EJÉRCITO  (col 0, fila 8)
  // =====================================================================
  const R = estacion(W, 0, 8);
  const tAvi = P("aviones"), tBom = P("bombas"), tCap = P("capital"), tEje2 = P("ejercito", 2), tNie = P("niega"), tDef = P("defender");
  R.go(tAvi - 0.55, { d: 0.6 });
  R.html(`<div class="abs" style="left:0;top:820px;width:1080px;text-align:center"><span id="r-cap" class="pill" style="background:#fff;color:${INK};font-size:52px">${svgIcon("map-pin", 52, RED)}CIUDAD DE GUATEMALA</span></div>`);
  R.js(`pop("#r-cap", ${tAvi - 0.2});`);
  R.html([0, 1].map((i) => `<div class="abs" style="left:0;top:0"><div id="r-pl${i}" style="opacity:0">${svgIcon("airplane-tilt", 150 - i * 30, "#e2e8f0")}</div></div>`).join(""));
  R.js(`${[0, 1].map((i) => `tl.set("#r-pl${i}", { x: -260, y: ${480 + i * 130}, rotation: 0, opacity: 1 }, 0); tl.fromTo("#r-pl${i}", { x: -260 }, { x: 1300, duration: 1.7, ease: "none" }, ${tAvi - 0.2 + i * 0.35});`).join(" ")}`);
  R.html([300, 520, 760].map((x, i) => `<div class="abs" style="left:${x}px;top:560px"><div class="r-bomb" style="opacity:0">${svgIcon("bomb", 54, "#1e293b", "background:#e2e8f0;border-radius:50%")}</div></div>`).join(""));
  R.js(`tl.fromTo(".r-bomb", { y: 0, opacity: 1 }, { y: 250, opacity: 1, duration: 0.45, ease: "power2.in", stagger: 0.18, immediateRender: false }, ${tBom}); tl.to(".r-bomb", { opacity: 0, duration: 0.05, stagger: 0.18 }, ${tBom + 0.45});`);
  R.svg([300, 520, 760].map((x, i) => `<circle class="r-boom" cx="${x + 27}" cy="${870}" r="20" fill="${RED}" opacity="0"/>`).join(""));
  R.js(`tl.fromTo(".r-boom", { attr: { r: 20 }, opacity: 0.9 }, { attr: { r: 130 }, opacity: 0, duration: 0.6, ease: "power2.out", stagger: 0.18 }, ${tBom + 0.45}); shake("#r-cap", ${tCap}, 14);`);
  R.html(`<div class="abs" style="left:0;top:1060px;width:1080px;text-align:center"><span id="r-ej" class="pill" style="background:#556b2f;color:#fff;font-size:52px">EL EJÉRCITO NO DEFIENDE</span></div>`);
  R.js(`pop("#r-ej", ${tNie});`);
  for (let i = 0; i < 5; i++) R.char(`r-s${i}`, "soldado", { scale: 0.55, facing: 1, path: [{ x: 150 + i * 195, y: 1490 }],
    faceKeys: [{ t: tNie + 0.12 * i, f: -1 }],
    pose: [{ t: tEje2, d: 0.3, p: { armF: 10 } }, { t: tDef + 0.1 * i, d: 0.3, p: { armF: 40, armB: 40, mood: "sad" } }] });
  R.js(`tl.fromTo("${[0, 1, 2, 3, 4].map((i) => `#ch-r-s${i}`).join(", ")}", { opacity: 0 }, { opacity: 1, duration: 0.3, stagger: 0.06 }, ${tEje2 - 0.3});`);

  // =====================================================================
  // S · RENUNCIA Y EXILIO  (col 0, fila 9)
  // =====================================================================
  const S = estacion(W, 0, 9);
  const t27 = P("27"), tArb4 = P("arbenz", 4), tRen = P("renuncia"), tExil = P("exilio");
  S.go(t27 - 0.55, { d: 0.6 });
  S.html(`<div class="abs" style="left:0;top:460px;width:1080px;text-align:center"><div id="s-date" class="big" style="display:inline-flex;gap:22px;align-items:baseline;color:#fff;font-size:86px">${roller("s-d", "27")} JUNIO <span style="color:${RED}">1954</span></div></div>`);
  S.js(`blurIn("#s-date", ${t27 - 0.2}, { y: -60 }); roll("s-d", "00", "27", ${t27}, 0.45);`);
  S.html(`<div class="abs" style="left:60px;top:590px;width:960px"><div id="s-news" style="border-radius:34px;overflow:hidden;box-shadow:0 30px 80px rgba(0,0,0,.5)">
      <div style="background:${RED};color:#fff;padding:18px 30px;display:flex;align-items:center;gap:18px"><span id="s-siren">${svgIcon("siren", 60, "#fff")}</span><span class="big" style="font-size:58px">ÚLTIMA HORA</span></div>
      <div style="background:#111827;color:#fff;padding:26px 34px 30px"><div id="s-hl" class="big" style="font-size:78px;line-height:1.08">${typed("Árbenz renuncia")}</div></div></div></div>`);
  S.js(`pop("#s-news", ${t27 + 0.3}, { from: 0.75 }); tl.fromTo("#s-siren", { rotation: -18 }, { rotation: 18, duration: 0.25, ease: "sine.inOut", yoyo: true, repeat: 9 }, ${t27 + 0.4}); type("#s-hl", ${tArb4}, ${(tRen + 0.45 - tArb4).toFixed(2)}); shake("#s-news", ${tRen + 0.3}, 14);`);
  S.svg(`<g id="s-chair" style="transform-origin:840px 1495px"><rect x="770" y="1250" width="150" height="190" rx="22" fill="#7c2d12"/><rect x="760" y="1380" width="200" height="40" rx="14" fill="#b91c1c"/>
     <rect x="775" y="1420" width="18" height="75" fill="#57210b"/><rect x="930" y="1420" width="18" height="75" fill="#57210b"/><circle cx="845" cy="1310" r="22" fill="${GOLD}"/></g>`);
  S.js(`fadeIn("#s-chair", ${t27}, 0.3); tl.to("#s-chair", { rotation: 82, duration: 0.6, ease: "bounce.out" }, ${tRen + 0.1});`);
  S.html(`<div class="abs" style="left:60px;top:1060px"><span id="s-ex" class="pill" style="background:#fff;color:${INK};font-size:54px">${svgIcon("airplane-takeoff", 56, INK)}AL EXILIO</span></div>`);
  S.js(`pop("#s-ex", ${tExil});`);
  S.char("s-a", "arbenz", { scale: 0.8, facing: 1, prop: "maleta", path: [{ x: 560, y: 1495 }, { t: tExil - 0.3, d: 1.6, x: -220, y: 1495, face: -1 }],
    pose: [{ t: tRen, d: 0.3, p: { mood: "sad", tilt: 10 } }, { t: tExil - 0.5, d: 0.3, p: { prop: 1, armF: 5 } }] });

  // =====================================================================
  // T · ANULAN EL DECRETO  (col 1, fila 9)
  // =====================================================================
  const T = estacion(W, 1, 9);
  const tCas2 = P("castillo", 2), tAnul = P("anula"), tDec2 = P("decreto", 2);
  T.go(tCas2 - 0.5, { d: 0.6 });
  T.html(`<div class="abs" style="left:250px;top:470px;width:720px"><div id="t-doc" class="card" style="height:600px;padding:44px 50px;position:relative;overflow:hidden">
      <div style="display:flex;align-items:baseline;gap:20px"><span class="big" style="font-size:72px">DECRETO</span><span class="big" style="font-size:72px;color:${BLUE}" id="t-900">900</span></div>
      <div class="t46" style="color:#64748b;margin-top:8px">Ley de Reforma Agraria</div>
      ${[560, 610, 520, 590].map((w, i) => `<div style="height:22px;width:${w}px;border-radius:11px;background:#e2e8f0;margin-top:${i ? 18 : 30}px"></div>`).join("")}
      <div id="t-stamp" style="position:absolute;left:40px;right:40px;top:250px;text-align:center;border:14px solid ${RED};color:${RED};border-radius:24px;font-weight:900;font-size:110px;background:rgba(255,255,255,.85)">ANULADO</div></div></div>`);
  T.js(`pop("#t-doc", ${tCas2}, { from: 0.7 }); tl.fromTo("#t-stamp", { scale: 2.6, opacity: 0, rotation: -30 }, { scale: 1, opacity: 1, rotation: -12, duration: 0.3, ease: "power4.in" }, ${tAnul}); shake("#t-doc", ${tAnul + 0.3}, 16);
    to("#t-900", { color: "#94a3b8", duration: 0.3 }, ${tDec2});`);
  T.char("t-ca", "castillo", { scale: 0.75, facing: 1, path: [{ x: -150, y: 1490 }, { t: tCas2 - 0.4, d: 0.8, x: 150, y: 1490, face: 1 }],
    pose: [{ t: tAnul - 0.2, d: 0.25, p: { armF: 110 }, ease: "back.out(2)" }, { t: tAnul + 0.8, d: 0.3, p: { armF: 15, mood: "smile" } }] });
  T.html(`<div class="abs" style="left:300px;top:1130px"><span id="t-name" class="pill" style="background:#a8915a;color:${INK};font-size:50px">CASTILLO ARMAS</span></div>`);
  T.js(`pop("#t-name", ${tCas2 + 0.2});`);
}
