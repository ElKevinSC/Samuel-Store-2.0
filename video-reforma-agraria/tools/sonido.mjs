// Lista de efectos de sonido. Casi todo sale solo de la animación:
//  - whoosh en cada viaje largo de cámara,
//  - pop cuando aparece algo (llamadas pop()),
//  - teclado cuando se escribe letra a letra (type()),
//  - golpe grave en los sellos y en los momentos clave.
// `t` es el momento en que se VE la acción; mezclar.py coloca el pico del efecto 1 fotograma después.
export function sonido({ P, cam, js }) {
  const c = [];
  const add = (t, f, v = 0.5, rate = 1) => c.push({ t: +t.toFixed(3), f, v, rate });

  // Whoosh en los viajes de cámara (rotando el tono para que no suene siempre igual)
  const rates = [1, 0.88, 1.12, 0.95];
  let prev = cam[0], k = 0;
  for (const key of cam.slice(1)) {
    const dist = Math.hypot(key.x - prev.x, key.y - prev.y), dz = Math.abs(key.z - prev.z);
    if ((dist > 500 || dz > 0.25) && key.d >= 0.4 && key.t > 0.5) add(key.t + key.d * 0.5, "whoosh", 0.4, rates[k++ % rates.length]);
    prev = key;
  }
  // Pops y teclado a partir del código de la animación
  const code = js.join("\n");
  const pops = [...code.matchAll(/pop\("[^"]+", ([\d.]+)/g)].map((m) => +m[1]).sort((a, b) => a - b);
  let last = -9, j = 0;
  for (const t of pops) if (t - last >= 0.3) { add(t, "pop", 0.32, [1, 1.12, 0.9, 1.05][j++ % 4]); last = t; }
  for (const m of code.matchAll(/type\("[^"]+", ([\d.]+), ([\d.]+)\)/g)) add(+m[1], "typing", 0.2, +m[2] > 1.2 ? 0.85 : 1.1);
  for (const m of code.matchAll(/ease: "power4\.in" \}, ([\d.]+)\)/g)) add(+m[1] + 0.28, "impact-bass-1", 0.32, 1.3); // sellos
  // Clics del cursor
  add(P("ociosa") - 0.08, "click", 0.55);
  add(P("aburrida"), "click", 0.6);
  // Arranque y momentos clave
  add(0.05, "impact-bass-2", 0.35);
  add(P("derribaron") + 0.15, "impact-bass-2", 0.4);
  add(P("golpe"), "riser", 0.2);
  add(P("golpe"), "impact-bass-1", 0.7);
  add(P("bombas") + 0.5, "impact-bass-2", 0.35, 1.2);
  add(P("renuncia") + 0.1, "impact-bass-2", 0.4, 1.1);
  add(P("anula"), "impact-bass-1", 0.6);
  return c.sort((a, b) => a.t - b.t);
}
