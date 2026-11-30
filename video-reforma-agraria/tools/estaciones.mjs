// Índice de escenas: el mundo se construye en orden de aparición.
import { setIcon, ventanas } from "./comun.mjs";
import { e1 } from "./e1.mjs";
import { e2 } from "./e2.mjs";
import { e3 } from "./e3.mjs";
import { e4 } from "./e4.mjs";
import { e5 } from "./e5.mjs";

export function estaciones(ctx) {
  setIcon(ctx.icon);
  ctx.W.WORD_DULLES = "dalles"; // así lo transcribe Whisper
  e1(ctx); e2(ctx); e3(ctx); e4(ctx); e5(ctx);
  // cada personaje solo se ve mientras la cámara está en su estación (y en la vista final de todo el mundo)
  const v = ventanas(ctx.P("mandaselo") - 0.3);
  for (const c of ctx.W.chars) if (c.st) c.vis = v[c.st];
}
