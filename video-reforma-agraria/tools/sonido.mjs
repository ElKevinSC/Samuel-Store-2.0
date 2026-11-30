// Lista de efectos de sonido, colgada de las palabras de la voz.
// `t` es el momento en que se VE la acción; mezclar.py coloca el pico del efecto 1 fotograma después.
export function sonido({ P, cam }) {
  const c = [];
  const add = (t, f, v = 0.5, rate = 1) => c.push({ t: +t.toFixed(3), f, v, rate });

  // Whoosh en cada viaje largo de cámara (rotando el tono para que no suene igual)
  const rates = [1, 0.88, 1.12, 0.95];
  let prev = cam[0], k = 0;
  for (const key of cam.slice(1)) {
    const dist = Math.hypot(key.x - prev.x, key.y - prev.y), dz = Math.abs(key.z - prev.z);
    if ((dist > 500 || dz > 0.25) && key.d >= 0.4 && key.t > 0.5) add(key.t + key.d * 0.5, "whoosh", 0.42, rates[k++ % rates.length]);
    prev = key;
  }
  // Arranque
  add(0.05, "impact-bass-2", 0.35);
  // Gancho
  add(P("guatemala"), "pop", 0.45);
  add(P("repartio") + 0.2, "pop", 0.3, 1.15);
  add(P("tierra") - 0.1, "pop", 0.35, 0.9);
  add(P("derribaron") + 0.15, "impact-bass-2", 0.4);
  add(P("presidente"), "pop", 0.45, 0.85);
  // Contexto
  add(P("el") + 0.05, "pop", 0.35);
  add(P("2%"), "pop", 0.4, 1.2);
  add(P("70%") + 0.05, "pop", 0.4, 0.9);
  // Bloque 1
  add(P("1."), "pop", 0.45);
  add(P("junio"), "pop", 0.35, 1.1);
  add(P("firma"), "typing", 0.18, 0.8);
  add(P("900") + 0.55, "impact-bass-1", 0.3, 1.3);
  add(P("solo"), "pop", 0.35, 0.9);
  add(P("ociosa") - 0.08, "click", 0.55);
  add(P("ociosa"), "pop", 0.35, 1.1);
  add(P("grandes"), "pop", 0.3, 0.8);
  // Bloque 2
  add(P("2."), "pop", 0.45);
  add(P("unas"), "pop", 0.35, 1.1);
  add(P("100,000"), "pop", 0.35, 1.2);
  add(P("familias"), "pop", 0.3, 1.3);
  // Bloque 3
  add(P("3."), "pop", 0.45);
  add(P("choque") + 0.05, "impact-bass-1", 0.25, 1.4);
  add(P("mas"), "pop", 0.3, 0.85);
  add(P("united"), "pop", 0.4, 1.05);
  add(P("sin"), "pop", 0.35, 0.9);
  add(P("guatemala", 2), "pop", 0.35);
  add(P("ofrece"), "typing", 0.22);
  add(P("dolares"), "pop", 0.3, 1.15);
  add(P("pide"), "typing", 0.22, 1.05);
  add(P("16"), "pop", 0.4, 0.75);
  // Clímax
  add(P("1954") + 0.3, "pop", 0.4, 0.9);
  add(P("cia"), "pop", 0.45, 0.8);
  add(P("golpe"), "riser", 0.22, 1); // solo los 2,5 s finales, que suben hasta el golpe
  add(P("golpe"), "impact-bass-1", 0.75);
  add(P("golpe"), "typing", 0.2, 1.2);
  add(P("derriba") + 0.15, "impact-bass-2", 0.4, 1.1);
  // Guerra
  add(P("guerra"), "pop", 0.45, 0.8);
  add(P("36"), "pop", 0.4, 1.1);
  // Final
  add(P("amigo") + 0.4, "pop", 0.4);
  add(P("dice"), "typing", 0.22, 1.1);
  add(P("aburrida"), "click", 0.6);
  add(P("aburrida") + 0.2, "pop", 0.35, 1.2);
  return c.sort((a, b) => a.t - b.t);
}
