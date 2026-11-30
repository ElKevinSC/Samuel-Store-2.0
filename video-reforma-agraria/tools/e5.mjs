// Consecuencias: la tierra vuelve, la guerra, las víctimas, el perdón y el final.
import { RED, GREEN, BLUE, INK, GOLD, roller, svgIcon, typed, estacion } from "./comun.mjs";

export function e5({ P, W }) {
  // =====================================================================
  // G (otra vez) · LA TIERRA VUELVE  (la finca del reparto)
  // =====================================================================
  const { G } = W.FINCA;
  const tVuel = P("vuelve"), tAnt = P("antiguos"), tMil = P("miles"), tExp = P("expulsados");
  G.go(tVuel - 0.75, { road: false, d: 1.0, dip: 0.7 });
  G.js(`tl.to(".g-parc", { fill: "${RED}", duration: 0.18, stagger: { each: 0.03, from: "end" } }, ${tVuel});
    tl.to(".g-house", { color: "#7c2d12", opacity: 0.6, duration: 0.3, stagger: 0.04 }, ${tVuel + 0.2});
    to("#g-n1w, #g-n2w", { color: "${RED}", duration: 0.4 }, ${tVuel}); tl.fromTo("#g-strike", { scaleX: 0 }, { scaleX: 1, duration: 0.45, ease: "power3.inOut" }, ${tAnt});`);
  G.html(`<div class="abs" style="left:0;top:466px;width:1080px;text-align:right;padding-right:60px"><span id="g-exp" class="pill" style="background:${RED};color:#fff;font-size:52px">MILES EXPULSADOS</span></div>`);
  G.js(`tl.to("#g-b2", { opacity: 0, duration: 0.25 }, ${tMil - 0.3}); pop("#g-exp", ${tMil}, { from: 1.5, ease: "expo.out", d: 0.35 });`);
  G.char("g-r3", "rico", { scale: 0.74, facing: -1, path: [{ x: 1300, y: 1200 }, { t: tAnt - 0.5, d: 0.9, x: 870, y: 1200, face: -1 }],
    pose: [{ t: tAnt + 0.3, d: 0.3, p: { mood: "smile", armF: 120 }, ease: "back.out(2)" }, { t: tAnt + 1.1, d: 0.3, p: { armF: 10 } }] });
  G.char("g-r4", "rico2", { scale: 0.74, facing: -1, path: [{ x: 1400, y: 1050 }, { t: tAnt - 0.35, d: 0.9, x: 960, y: 1050, face: -1 }],
    pose: [{ t: tAnt + 0.3, d: 0.3, p: { mood: "smile" } }] });
  // El campesino del reparto se va de su parcela
  W.chars.find((c) => c.id === "g-c").path.push({ t: tExp - 0.3, d: 1.4, x: -200 + G.dx, y: 1200 + G.dy, face: -1 });
  W.chars.find((c) => c.id === "g-c").pose.push({ t: tVuel + 0.2, d: 0.3, p: { mood: "shock" } }, { t: tMil, d: 0.4, p: { mood: "sad", tilt: 10, lean: 6 } });

  // =====================================================================
  // U · LA GUERRA CIVIL  (col 2, fila 3)
  // =====================================================================
  const U = estacion(W, 2, 3);
  const tSeis = P("seis"), tEmp = P("empieza", 2), tGue = P("guerra"), t36 = P("36"), tAnos = P("anos", 4);
  U.go(tSeis - 0.6, { d: 0.8 });
  U.html(`<div class="abs" style="left:0;top:470px;width:1080px;text-align:center"><span id="u-t" class="pill" style="background:${RED};color:#fff;font-size:66px;padding:18px 40px">GUERRA CIVIL</span></div>`);
  U.js(`pop("#u-t", ${tGue}, { from: 1.5, ease: "expo.out", d: 0.35 });`);
  U.html(`<div class="abs" style="left:80px;top:640px"><div id="u-y1" class="big" style="font-size:76px;color:#fff">${roller("u-a", "1954")}</div></div>
          <div class="abs" style="left:775px;top:640px"><div id="u-y2" class="big" style="font-size:76px;color:${RED}">1996</div></div>`);
  U.js(`blurIn("#u-y1", ${tSeis - 0.1}, { y: 30, d: 0.3 }); roll("u-a", "1954", "1960", ${tSeis + 0.1}, 0.6); pop("#u-y2", ${t36 - 0.1});`);
  const ticks = Array.from({ length: 10 }, (_, i) => `<rect x="${110 + i * 95.5}" y="850" width="6" height="40" rx="3" fill="#475569"/>`).join("");
  U.svg(`<g id="u-line">${ticks}<path d="M110,870 L970,870" stroke="#273140" stroke-width="26" stroke-linecap="round"/>
    <path id="u-red" pathLength="1" stroke-dasharray="1 1.2" stroke-dashoffset="1.1" d="M110,870 L970,870" stroke="${RED}" stroke-width="26" stroke-linecap="round"/>
    <circle cx="110" cy="870" r="24" fill="#fff"/><circle id="u-end" cx="970" cy="870" r="24" fill="${RED}"/></g>`);
  U.js(`fadeIn("#u-line", ${tSeis}, 0.3); tl.fromTo("#u-red", { strokeDashoffset: 1.1 }, { strokeDashoffset: 0, duration: ${(t36 - tEmp + 0.2).toFixed(2)}, ease: "none" }, ${tEmp}); pop("#u-end", ${t36});`);
  U.html(`<div class="abs" style="left:0;top:950px;width:1080px;text-align:center"><div id="u-n" class="big" style="display:inline-flex;align-items:baseline;gap:24px;font-size:170px;color:#fff">${roller("u-36", "36")}<span style="font-size:80px">años</span></div></div>`);
  U.js(`blurIn("#u-n", ${t36 - 0.15}, { y: 40, d: 0.3 }); roll("u-36", "00", "36", ${t36}, 0.6); tl.to("#u-n", { color: "${RED}", duration: 0.3 }, ${tAnos});`);
  U.char("u-c1", "campesino", { scale: 0.62, facing: 1, path: [{ x: 200, y: 1490 }],
    pose: [{ t: 0, d: 0.01, p: { mood: "sad", tilt: 8 } }, { t: tGue, d: 0.3, p: { mood: "shock" } }, { t: t36 + 0.4, d: 0.4, p: { mood: "sad", lean: 6 } }] });
  U.char("u-c2", "campesina", { scale: 0.6, facing: 1, path: [{ x: 360, y: 1490 }],
    pose: [{ t: 0, d: 0.01, p: { mood: "sad", tilt: 8 } }, { t: tGue + 0.1, d: 0.3, p: { mood: "shock" } }, { t: t36 + 0.5, d: 0.4, p: { mood: "sad" } }] });
  for (let i = 0; i < 3; i++) U.char(`u-s${i}`, "soldado", { scale: 0.58, facing: -1, path: [{ x: 1250 + i * 120, y: 1490 }, { t: tGue - 0.1 + i * 0.12, d: 1.0, x: 700 + i * 140, y: 1490, face: -1 }], pose: [] });

  // =====================================================================
  // V · LAS VÍCTIMAS  (col 2, fila 4)
  // =====================================================================
  const V = estacion(W, 2, 4);
  const tDeja = P("deja"), t200 = P("200"), tMue = P("muertas"), tDesa = P("desaparecidas");
  V.go(tDeja - 0.55, { d: 0.65 });
  V.html(`<div class="abs" style="left:0;top:465px;width:1080px;text-align:center"><div id="v-n" class="big" style="display:inline-flex;align-items:baseline;gap:20px;font-size:120px;color:#fff">${roller("v-200", "200 000")}</div>
    <div id="v-l" class="t52" style="color:#cbd5e1;margin-top:4px">personas muertas o desaparecidas</div></div>`);
  V.js(`blurIn("#v-n", ${tDeja}, { y: -40 }); roll("v-200", "000000", "200000", ${t200}, 0.9); blurIn("#v-l", ${tMue - 0.1}, { y: 20 });`);
  V.html(`<div class="abs" style="left:80px;top:760px;width:920px"><div style="display:grid;grid-template-columns:repeat(20,40px);gap:6px;justify-content:center">${Array.from({ length: 200 }, (_, i) => `<div class="v-p${i % 7 === 3 ? " v-d" : ""}">${svgIcon("person", 40, "#e2e8f0")}</div>`).join("")}</div></div>`);
  V.js(`pop(".v-p", ${t200 - 0.2}, { stagger: { each: 0.004, from: "start" }, d: 0.25 }); tl.to(".v-p", { color: "#475569", opacity: 0.55, duration: 0.3, stagger: { each: 0.006, from: "random" } }, ${tMue}); tl.to(".v-d", { opacity: 0.12, duration: 0.3, stagger: 0.01 }, ${tDesa});`);
  V.html(`<div class="abs" style="left:0;top:1340px;width:1080px;text-align:center"><span id="v-k" class="pill" style="background:#1e293b;color:#cbd5e1;font-size:46px">${svgIcon("person", 46, "#e2e8f0")}= 1 000 personas</span></div>`);
  V.js(`pop("#v-k", ${t200 + 0.4});`);

  // =====================================================================
  // X · EL PERDÓN (2011)  (col 2, fila 5)
  // =====================================================================
  const X = estacion(W, 2, 5);
  const t2011 = P("2011"), tEst = P("estado", 2), tPid = P("pidio"), tPer = P("perdon"), tFam = P("familia");
  X.go(t2011 - 0.55, { d: 0.65 });
  X.html(`<div class="abs" style="left:0;top:460px;width:1080px;text-align:center"><div id="x-y" class="big" style="display:inline-block;font-size:140px;color:#fff">${roller("x-yr", "2011")}</div></div>`);
  X.js(`blurIn("#x-y", ${t2011 - 0.15}, { y: -40 }); roll("x-yr", "1996", "2011", ${t2011}, 0.6);`);
  X.html(`<div class="abs" style="left:140px;top:660px;width:800px"><div id="x-doc" class="card" style="padding:32px 40px;text-align:center">
     <div class="t46" style="color:#64748b">Estado de Guatemala</div>
     <div class="big" style="font-size:104px;color:#1d4ed8;margin-top:6px">${typed("PERDÓN")}</div>
     <div class="t46" style="margin-top:8px">a la familia Árbenz</div></div></div>`);
  X.js(`pop("#x-doc", ${tEst}, { from: 0.6 }); type("#x-doc .big", ${tPer - 0.05}, 0.5);`);
  const fam = [["arbenz", 300, 0.6], ["campesina", 470, 0.58], ["campesino", 640, 0.52]];
  fam.forEach(([lk, x, sc], i) => X.char(`x-f${i}`, lk === "arbenz" ? "dulles2" : lk, { scale: sc, facing: 1, path: [{ x, y: 1490 }], pose: [{ t: tFam + i * 0.1, d: 0.3, p: { mood: "smile", armF: 30 } }] }));
  X.js(`tl.fromTo("${fam.map((_, i) => `#ch-x-f${i}`).join(", ")}", { opacity: 0, y: 40 }, { opacity: 1, y: 0, duration: 0.4, stagger: 0.12, ease: "back.out(1.6)" }, ${tFam - 0.2});`);
  X.html(`<div class="abs" style="left:780px;top:1180px"><div id="x-hand" style="width:170px;height:170px;border-radius:50%;background:#fff;display:flex;align-items:center;justify-content:center">${svgIcon("handshake", 110, "#1d4ed8")}</div></div>`);
  X.js(`pop("#x-hand", ${tPid});`);

  // =====================================================================
  // FINAL · MÁNDASELO  (col 2, fila 6)
  // =====================================================================
  const Y = estacion(W, 2, 6);
  const tMand = P("mandaselo"), tAmi = P("amigo"), tDice = P("dice"), tHis = P("historia", 2), tAbu = P("aburrida");
  // Vista de todo el mundo recorrido
  W.cam.push({ t: tMand - 0.3, d: 0.9, x: 1700, y: 7650, z: 0.068 });
  Y.go(tAmi + 0.15, { d: 0.85, road: false, dip: 0, ease: "power3.inOut", y: 1000 });
  Y.html(`<div class="abs" style="left:180px;top:470px;width:720px">
    <div id="ph" style="background:#0f172a;border-radius:80px;padding:26px;box-shadow:0 40px 100px rgba(0,0,0,.6);border:4px solid #334155">
      <div style="background:#f1f5f9;border-radius:58px;height:950px;overflow:hidden;display:flex;flex-direction:column">
        <div style="background:#fff;padding:26px 30px;display:flex;align-items:center;gap:18px;border-bottom:2px solid #e2e8f0">
          ${svgIcon("user-circle", 84, "#94a3b8")}<div><div class="t52" style="color:${INK}">Amigo</div><div style="color:#22c55e;font-weight:700;font-size:46px">en línea</div></div></div>
        <div style="flex:1;padding:26px;display:flex;flex-direction:column;gap:22px;justify-content:flex-end">
          <div id="ph-m1" style="align-self:flex-start;background:#fff;border-radius:30px 30px 30px 8px;padding:18px 26px;font-size:52px;font-weight:800;color:${INK};max-width:560px">${typed("La historia es aburrida")}</div>
          <div id="ph-m2" style="align-self:flex-end;background:#0284c7;border-radius:30px 30px 8px 30px;padding:14px;max-width:480px;color:#fff">
            <div style="background:#0b1220;border-radius:22px;height:220px;display:flex;align-items:center;justify-content:center">${svgIcon("play-circle", 110, "#fff")}</div>
            <div style="display:flex;align-items:center;gap:12px;padding:12px 6px 2px;font-size:46px;font-weight:900">Reforma Agraria<span id="ph-ok" style="margin-left:auto">${svgIcon("checks", 52, "#7dd3fc")}</span></div></div></div>
        <div style="background:#fff;padding:20px 24px;display:flex;align-items:center;gap:18px;border-top:2px solid #e2e8f0">
          <div id="ph-att" style="flex:1;height:84px;border-radius:42px;background:#f1f5f9;display:flex;align-items:center;padding:0 26px;gap:14px;font-size:46px;font-weight:700;color:#475569">${svgIcon("video", 52, "#0284c7")}<span id="ph-attx">reforma.mp4</span></div>
          <div id="ph-send" style="width:96px;height:96px;border-radius:50%;background:#0284c7;display:flex;align-items:center;justify-content:center">${svgIcon("paper-plane-right", 54, "#fff")}</div></div>
      </div></div></div>`);
  Y.js(`pop("#ph", ${tAmi + 0.45}, { from: 0.6, d: 0.55, ease: "back.out(1.3)" });
    pop("#ph-m1", ${tDice - 0.05}, { from: 0.8, d: 0.25, origin: "0 100%" }); type("#ph-m1", ${tDice}, ${(tHis - tDice + 0.9).toFixed(2)});
    tl.fromTo("#ph-attx", { opacity: 0 }, { opacity: 1, duration: 0.2 }, ${tHis}); tl.fromTo("#ph-att", { opacity: 0.4 }, { opacity: 1, duration: 0.2 }, ${tHis});
    tl.fromTo("#ph-m2", { opacity: 0, y: 160, scale: 0.6, transformOrigin: "100% 100%" }, { opacity: 1, y: 0, scale: 1, duration: 0.4, ease: "back.out(1.6)" }, ${tAbu + 0.15});
    tl.to("#ph-attx", { opacity: 0, duration: 0.15 }, ${tAbu + 0.1}); tl.fromTo("#ph-send", { scale: 1 }, { scale: 0.82, duration: 0.08, yoyo: true, repeat: 1 }, ${tAbu});
    tl.fromTo("#ph-ok", { opacity: 0, scale: 0.4 }, { opacity: 1, scale: 1, duration: 0.25, ease: "back.out(3)" }, ${tAbu + 0.75});`);
  Y.html(`<div class="abs" style="left:0;top:0"><div id="ph-cur" style="opacity:0">${svgIcon("cursor", 96, "#fff", "filter:drop-shadow(0 6px 10px rgba(0,0,0,.6))")}</div></div>`);
  Y.js(`tl.set("#ph-cur", { x: 1000, y: 1500, opacity: 0 }, 0); tl.to("#ph-cur", { opacity: 1, duration: 0.2 }, ${tHis - 0.2});
    tl.to("#ph-cur", { x: 785, y: 1365, duration: 0.55, ease: "power3.inOut" }, ${tHis}); tl.to("#ph-cur", { scale: 0.8, duration: 0.07, yoyo: true, repeat: 1, transformOrigin: "20% 10%" }, ${tAbu - 0.05});`);
}
