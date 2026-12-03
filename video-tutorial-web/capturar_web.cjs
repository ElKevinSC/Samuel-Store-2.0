// Captura la web REAL de Samuel Store (samuelstore.online) en un móvil virtual (iPhone 13).
// Guarda capturas de cada paso en assets/web/ y las posiciones de cada botón en assets/web/manifest.json.
//
// - Cambia los precios reales por precios ILUSTRATIVOS (solo en la captura, la web no se toca).
// - Difumina números de cuenta y titular en «Datos para depositar».
// - Oculta el sello «Powered by Netlify» y el aviso de almacenamiento.
// - NUNCA pulsa «Confirmar pedido»: no se crea ningún pedido.
//
// Uso:  node capturar_web.js <archivo-cuenta-demo.json>
//   (el JSON tiene {"email": "...", "password": "..."} de una cuenta de cliente de prueba)
const { chromium, devices } = require('playwright');
const fs = require('fs');
const path = require('path');

const OUT = path.join(__dirname, 'assets', 'web');
const ACC = JSON.parse(fs.readFileSync(process.argv[2], 'utf8'));
const URL = 'https://samuelstore.online/';
// precio real (entero) -> precio ilustrativo
const PRICES = { 30: 25, 90: 75, 25: 20, 388: 350, 156: 140, 78: 70, 39: 35, 24: 22, 8: 10 };
const manifest = {};

async function prep(p) {
  await p.evaluate((PRICES) => {
    [...document.querySelectorAll('button')].find(b => b.innerText.trim() === 'Entendido')?.click();
    const st = document.getElementById('ss-video-css') || document.head.appendChild(Object.assign(document.createElement('style'), { id: 'ss-video-css' }));
    st.textContent = '*{caret-color:transparent!important} ::-webkit-scrollbar{display:none} #nl-badge-frame{display:none!important}';
    document.activeElement && document.activeElement.blur && document.activeElement.blur();
    for (const el of document.querySelectorAll('body *')) {
      if (/^Powered by\s*Netlify$/i.test((el.innerText || '').trim())) {
        let n = el; for (let i = 0; i < 8 && n.parentElement; i++) { n = n.parentElement; if (getComputedStyle(n).position === 'fixed') break; }
        n.style.display = 'none';
      }
    }
    for (const a of document.querySelectorAll('a,div')) {
      if (getComputedStyle(a).position === 'fixed' && /netlify/i.test(a.innerHTML) && !/whatsapp/i.test(a.innerHTML)) a.style.display = 'none';
    }
    const w = document.createTreeWalker(document.body, NodeFilter.SHOW_TEXT);
    const nodes = []; while (w.nextNode()) nodes.push(w.currentNode);
    for (const t of nodes) {
      t.nodeValue = t.nodeValue.replace(/Q\s?(\d+)\.(\d\d)/g, (m, a, b) => (PRICES[+a] !== undefined && b === '00') ? `Q ${PRICES[+a]}.00` : m);
    }
    for (const i of document.querySelectorAll('input[type=number][readonly]')) {
      if (PRICES[+i.value] !== undefined) { const s = Object.getOwnPropertyDescriptor(HTMLInputElement.prototype, 'value').set; s.call(i, String(PRICES[+i.value])); }
    }
    for (const el of document.querySelectorAll('[role=dialog] p')) {
      if (/^(Cuenta|Titular):/.test(el.innerText.trim())) el.querySelectorAll('strong').forEach(s => { s.style.filter = 'blur(9px)'; });
    }
  }, PRICES);
}

async function box(p, loc, full) {
  const b = await loc.boundingBox({ timeout: 4000 }).catch(() => null);
  if (!b) return null;
  const sy = full ? await p.evaluate(() => window.scrollY) : 0;
  return { x: Math.round(b.x), y: Math.round(b.y + sy), w: Math.round(b.width), h: Math.round(b.height) };
}

async function shot(p, name, full, boxes) {
  await prep(p);
  // En capturas de página completa, los botones flotantes (WhatsApp, carrito) saldrían a mitad de la lista: se ocultan.
  await p.evaluate((full) => {
    for (const el of document.querySelectorAll('body *')) {
      if (getComputedStyle(el).position === 'fixed' && !el.closest('[role=dialog]') && el.getAttribute('role') !== 'dialog') {
        if (full) { el.dataset.ssHidden = '1'; el.style.visibility = 'hidden'; }
      }
      if (!full && el.dataset.ssHidden) { el.style.visibility = ''; delete el.dataset.ssHidden; }
    }
  }, !!full);
  await p.waitForTimeout(400);
  await prep(p);
  const vp = p.viewportSize();
  const file = `${name}.png`;
  await p.screenshot({ path: path.join(OUT, file), fullPage: !!full });
  const dims = await p.evaluate(() => ({ w: document.documentElement.clientWidth, h: document.documentElement.scrollHeight }));
  manifest[name] = { file, full: !!full, width: vp.width, height: full ? dims.h : vp.height, boxes: {} };
  for (const [k, loc] of Object.entries(boxes || {})) manifest[name].boxes[k] = await box(p, loc, full);
  console.log('captura', name);
}

(async () => {
  fs.mkdirSync(OUT, { recursive: true });
  const b = await chromium.launch();
  const dev = devices['iPhone 13'];

  // ---- 1-2: sin sesión (portada y registro)
  let ctx = await b.newContext({ ...dev });
  let p = await ctx.newPage();
  await p.goto(URL, { waitUntil: 'networkidle', timeout: 60000 });
  await shot(p, '01-portada', false, {
    login: p.getByRole('button', { name: 'Iniciar sesión' }).first(),
    registro: p.getByRole('button', { name: 'Registrarse' }).first(),
    explorar: p.getByText('Explorar catálogo').first(),
  });
  await p.getByRole('button', { name: 'Registrarse' }).first().click(); await p.waitForTimeout(900);
  await shot(p, '02-registro', false, { dialogo: p.locator('[role=dialog]').first() });
  await ctx.close();

  // ---- con sesión de la cuenta de prueba
  ctx = await b.newContext({ ...dev });
  p = await ctx.newPage();
  await p.goto(URL, { waitUntil: 'networkidle', timeout: 60000 });
  await prep(p);
  await p.getByRole('button', { name: 'Iniciar sesión' }).first().click(); await p.waitForTimeout(700);
  const ins = p.locator('[role=dialog] input');
  await ins.nth(0).fill(ACC.email); await ins.nth(1).fill(ACC.password);
  await p.getByRole('button', { name: 'Entrar' }).click(); await p.waitForTimeout(3500);

  // 3-4: catálogo de videojuegos
  const games = ['Free Fire', 'Roblox', 'Brawl Stars', 'Clash Royale', 'Clash Of Clans', 'FC Mobile', 'Call Of Dutty', 'BloodStrike', 'Tiktok'];
  const gb = { tabJuegos: p.getByRole('button', { name: 'Videojuegos' }).first(), tabStreaming: p.getByRole('button', { name: 'Streaming' }).first() };
  for (const g of games) gb['g_' + g] = p.getByRole('button', { name: new RegExp(g) }).first();
  await shot(p, '03-juegos', true, gb);

  // 5: streaming
  await p.getByRole('button', { name: 'Streaming' }).first().click(); await p.waitForTimeout(1200);
  const streams = ['Netflix', 'Disney', 'Prime Video', 'HBO MAX', 'Spotify', 'YOUTUBE', 'CRUNCHYROLL'];
  const sb = { tabStreaming: p.getByRole('button', { name: 'Streaming' }).first() };
  for (const s of streams) sb['s_' + s] = p.getByRole('button', { name: new RegExp(s, 'i') }).first();
  await shot(p, '04-streaming', true, sb);

  // 6: paquetes de Free Fire (precios ilustrativos)
  await p.getByRole('button', { name: 'Videojuegos' }).first().click(); await p.waitForTimeout(1000);
  await p.getByRole('button', { name: /Free Fire/ }).first().click(); await p.waitForTimeout(1500);
  const card = p.locator('text=Free Fire – 110 diamantes').first();
  const cardBox = card.locator('xpath=ancestor::*[.//button][1]');
  const cartBtn = cardBox.locator('button').first();
  await shot(p, '05-freefire', true, { tarjeta: cardBox, carrito: cartBtn });

  // 7: agregado al carrito (toast + carrito flotante)
  await cartBtn.scrollIntoViewIfNeeded();
  await cartBtn.click(); await p.waitForTimeout(1200);
  const floating = p.locator('button:has(svg)').filter({ hasText: /^1$/ }).first();
  await shot(p, '06-agregado', false, { carritoBtn: cartBtn, flotante: floating });

  // 8: panel del carrito con «Continuar al pago»
  const cont = p.getByRole('button', { name: 'Continuar al pago' });
  await cont.scrollIntoViewIfNeeded(); await p.waitForTimeout(500);
  await p.evaluate(() => window.scrollBy(0, -260)); await p.waitForTimeout(400);
  await shot(p, '07-carrito', false, { continuar: cont, panel: p.locator('text=Mi carrito').first() });

  // 9-12: «Completar pedido» (ventana alta para verla entera)
  await cont.click(); await p.waitForTimeout(1800);
  await p.setViewportSize({ width: 390, height: 3000 });
  await p.evaluate(() => { const d = document.querySelector('[role=dialog]'); if (d) { d.style.maxHeight = 'none'; d.style.overflow = 'visible'; } });
  await p.waitForTimeout(600);
  const dlg = p.locator('[role=dialog]').first();
  const cb = () => ({
    dialogo: dlg,
    saldo: dlg.locator('button', { hasText: 'Con mi saldo' }).first(),
    deposito: dlg.locator('button', { hasText: 'Depósito' }).first(),
    id: dlg.locator('input').nth(0),
    bancos: p.locator('text=Datos para depositar').first().locator('xpath=..'),
    referencia: dlg.locator('input').nth(1),
    fecha: dlg.locator('input[type=date]').first(),
    comprobante: p.locator('text=/Seleccionar comprobante|comprobante\\.jpg/').first(),
    terminos: dlg.locator('input[type=checkbox]').first(),
    confirmar: p.getByRole('button', { name: 'Confirmar pedido' }),
  });
  await dlg.locator('button', { hasText: 'Depósito' }).first().click().catch(() => {}); await p.waitForTimeout(400);
  await shot(p, '08-pago-vacio', false, cb());
  await dlg.locator('input').nth(0).fill('12345678');
  await shot(p, '09-pago-id', false, cb());
  await dlg.locator('input').nth(1).fill('123456');
  await dlg.locator('input[type=date]').first().fill('2026-12-03');
  const img = path.join(OUT, 'comprobante.jpg');
  if (!fs.existsSync(img)) fs.writeFileSync(img, Buffer.from('/9j/4AAQSkZJRgABAQAAAQABAAD/2wBDAP//////////////////////////////////////////////////////////////////////////////////////wAALCAABAAEBAREA/8QAFAABAAAAAAAAAAAAAAAAAAAACf/EABQQAQAAAAAAAAAAAAAAAAAAAAD/2gAIAQEAAD8AKp//2Q==', 'base64'));
  await dlg.locator('input[type=file]').first().setInputFiles(img);
  await shot(p, '10-pago-datos', false, cb());
  await dlg.locator('input[type=checkbox]').first().evaluate(el => el.click());
  await shot(p, '11-pago-listo', false, cb());
  fs.unlinkSync(img);

  // 13: «Cómo comprar · Paso 3 · Recibe» y botón de WhatsApp
  await p.keyboard.press('Escape'); await p.waitForTimeout(800);
  await p.setViewportSize({ width: 390, height: 844 });
  const paso3 = p.locator('text=Paso 3').first().locator('xpath=..');
  await paso3.scrollIntoViewIfNeeded(); await p.evaluate(() => window.scrollBy(0, -200)); await p.waitForTimeout(500);
  const wa = p.locator('a[href*="wa.me"]').last();
  await shot(p, '12-recibe', false, { paso3, whatsapp: wa });

  fs.writeFileSync(path.join(OUT, 'manifest.json'), JSON.stringify(manifest, null, 1));
  await b.close();
})();
