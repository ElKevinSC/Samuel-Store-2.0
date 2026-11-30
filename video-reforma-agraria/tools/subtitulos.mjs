// Subtítulos palabra a palabra, arriba (por debajo de los 220 px de zona segura).
// Grupos de 2 a 4 palabras; la palabra clave lleva un recuadro de color.
const norm = (s) => s.toLowerCase().normalize("NFD").replace(/[̀-ͯ]/g, "").replace(/[^a-z0-9%]/g, "");

// Cómo se escribe en pantalla cada palabra de la transcripción
const DISPLAY = { "Uno,": "Uno:", "Dos,": "Dos:", "Tres,": "Tres:", "Cuatro,": "Cuatro:", "Yel": "Y el", "Ypide": "Y pide", "Dalles,": "Dulles,", "PV": "PBSuccess.", "SACSES.": "", "600.000": "600 000", "100.000": "100 000", "10": "diez", "fruit": "Fruit", "company": "Company", "la": "la", "Arbenz.": "Árbenz.",  "1.": "Uno:", "2.": "Dos:", "3.": "Tres:", "600,000": "600 000", "100,000": "100 000", "Arbenz": "Árbenz", "Arbenz.": "Árbenz.", "decreto": "Decreto", "ley,": "ley.", "1952,": "1952,", "afectada,": "afectada:" };
// Palabras clave → color del recuadro
const KEY = {
  "1952": "#00A3FF", "1944": "#00A3FF", "1951": "#00A3FF", ubico: "#dc2626", dictadura: "#dc2626", vagancia: "#dc2626", gratis: "#dc2626", revolucion: "#16a34a", democracia: "#16a34a", plan: "#00A3FF", pulpo: "#7c3aed", ferrocarril: "#2563eb", puerto: "#2563eb", bonos: "#ca8a04", impuestos: "#ca8a04", creditos: "#16a34a", suya: "#16a34a", washington: "#2563eb", dalles: "#ca8a04", hermanos: "#ca8a04", bufete: "#ca8a04", comunista: "#dc2626", operacion: "#dc2626", honduras: "#2563eb", frontera: "#dc2626", falsa: "#dc2626", existe: "#dc2626", bombas: "#dc2626", renuncia: "#dc2626", exilio: "#dc2626", anula: "#dc2626", expulsados: "#dc2626", "200": "#dc2626", desaparecidas: "#dc2626", "2011": "#00A3FF", perdon: "#16a34a", "18": "#dc2626", "27": "#dc2626", "17": "#00A3FF", cultivada: "#16a34a", guatemala: "#16a34a", repartio: "#16a34a", derribaron: "#dc2626", presidente: "#dc2626",
  "2%": "#dc2626", "70%": "#dc2626", ley: "#00A3FF", "900": "#00A3FF", ociosa: "#64748b", reparto: "#16a34a",
  "600000": "#16a34a", "100000": "#16a34a", choque: "#dc2626", united: "#2563eb", fruit: "#2563eb", company: "#2563eb",
  sembrar: "#64748b", dolares: "#16a34a", "16": "#dc2626", millones: "#dc2626", "1954": "#dc2626", cia: "#dc2626", golpe: "#dc2626",
  antiguos: "#dc2626", guerra: "#dc2626", "36": "#dc2626", amigo: "#16a34a", aburrida: "#00A3FF",
};

export function subtitulos({ WORDS, D }) {
  const words = WORDS.filter((w) => (DISPLAY[w.text] ?? w.text) !== "").map((w) => ({ ...w, disp: DISPLAY[w.text] ?? w.text, k: norm(w.text) }));
  // agrupar
  const groups = [];
  let cur = [];
  for (let i = 0; i < words.length; i++) {
    const w = words[i];
    cur.push(w);
    const next = words[i + 1];
    const endSentence = /[.,:;!?]$/.test(w.text) && !/^\d+\.$/.test(w.text) ? true : /^\d\.$/.test(w.text) ? false : false;
    const pause = next ? next.start - w.end >= 0.15 : true;
    const len = cur.reduce((a, x) => a + x.disp.length, 0);
    if (!next || (endSentence && cur.length >= 1) || (pause && cur.length >= 2) || cur.length >= 3 || len >= 20) {
      groups.push(cur);
      cur = [];
    }
  }
  if (cur.length) groups.push(cur);
  // unir grupos de una sola palabra corta con el siguiente si cabe
  for (let i = 0; i < groups.length - 1; i++) {
    const g = groups[i];
    if (g.length === 1 && groups[i + 1].length <= 2 && g[0].disp.length <= 6) {
      groups[i] = g.concat(groups[i + 1]);
      groups.splice(i + 1, 1);
    }
  }

  let html = "", js = "";
  groups.forEach((g, gi) => {
    const start = Math.max(0.1, g[0].start - 0.05);
    const nextStart = groups[gi + 1] ? groups[gi + 1][0].start - 0.05 : D;
    const end = Math.min(nextStart, g[g.length - 1].end + 0.6);
    html += `<div class="sg" id="sg${gi}">` + g.map((w, wi) => {
      const col = KEY[w.k];
      return `<span class="sw${col ? " key" : ""}" id="sg${gi}w${wi}">${col ? `<i class="bx" style="background:${col}"></i>` : ""}<b>${w.disp}</b></span>`;
    }).join(" ") + `</div>`;
    js += `tl.fromTo("#sg${gi}", { opacity: 0, scale: 0.92, y: 14 }, { opacity: 1, scale: 1, y: 0, duration: 0.14, ease: "power3.out" }, ${start.toFixed(3)});\n`;
    g.forEach((w, wi) => {
      const ws = Math.max(start, w.start).toFixed(3);
      js += `tl.fromTo("#sg${gi}w${wi} b", { opacity: 0.4 }, { opacity: 1, duration: 0.08 }, ${ws});\n`;
      if (KEY[w.k]) js += `tl.fromTo("#sg${gi}w${wi} .bx", { scaleX: 0 }, { scaleX: 1, duration: 0.16, ease: "power3.out" }, ${ws});\n`;
    });
    js += `tl.to("#sg${gi}", { opacity: 0, duration: 0.1, ease: "power2.in" }, ${(end - 0.1).toFixed(3)});\n`;
    js += `tl.set("#sg${gi}", { opacity: 0, visibility: "hidden" }, ${end.toFixed(3)});\n`;
  });

  return `<template>
<style>
  #root { position: absolute; inset: 0; pointer-events: none; }
  .sg { position: absolute; left: 70px; right: 70px; top: 250px; text-align: center; opacity: 0;
        font-family: Inter, sans-serif; font-weight: 900; font-size: 70px; line-height: 1.22; color: #fff; letter-spacing: -0.01em; }
  .sw { position: relative; display: inline-block; padding: 0 10px; }
  .sw b { position: relative; font-weight: 900; text-shadow: 0 4px 0 rgba(0,0,0,.55), 0 0 22px rgba(0,0,0,.6); }
  .sw.key b { text-shadow: none; }
  .bx { position: absolute; left: -2px; right: -2px; top: 4px; bottom: 2px; border-radius: 16px; transform-origin: 0 50%; }
</style>
<div id="root" data-composition-id="subtitulos" data-width="1080" data-height="1920" data-duration="${D}">
${html}
</div>
<script src="assets/lib/gsap.min.js"></script>
<script>
(function(){
const tl = gsap.timeline({ paused: true });
${js}
window.__timelines["subtitulos"] = tl;
})();
</script>
</template>
`;
}
