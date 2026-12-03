// Teste do player: abre cada retro sem internet e dentro de um iframe isolado (como nas prévias), passa por todas as cenas
// e falha se houver erro de JavaScript, pedido à internet, fonte que não carregou ou cena que não abriu.
import { chromium } from "playwright";
import { readFileSync } from "node:fs";
const files = process.argv.slice(2);
const b = await chromium.launch();
let falhas = 0;
for (const f of files) {
  const ctx = await b.newContext({ viewport: { width: 390, height: 844 }, hasTouch: true });
  const externos = [];
  await ctx.route(u => !u.href.startsWith("file:") && !u.href.startsWith("about:") && !u.href.startsWith("data:"), r => { externos.push(r.request().url()); r.abort(); });
  const p = await ctx.newPage(); const errs = [];
  p.on("pageerror", e => errs.push(e.message));
  // dentro de um iframe sandbox com srcdoc: history e localStorage bloqueados
  await p.setContent(`<iframe id="f" sandbox="allow-scripts" style="width:390px;height:844px;border:0"></iframe>`);
  await p.$eval("#f", (el, h) => { el.srcdoc = h; }, readFileSync(f, "utf8"));
  await p.waitForTimeout(1500);
  const fr = p.frames()[1];
  const r = await fr.evaluate(async () => {
    const n = RETRO.count, vistos = [];
    for (let i = 0; i < n; i++) { RETRO.go(i); await new Promise(res => setTimeout(res, 60)); vistos.push(RETRO.index === i && !!document.querySelector(".scene.active")); }
    await document.fonts.ready;
    const fam = getComputedStyle(document.documentElement).getPropertyValue("--fd").split(",")[0].replace(/"/g, "").trim();
    return { n, ok: vistos.every(Boolean), fonte: document.fonts.check(`700 20px "${fam}"`), fam };
  });
  const problemas = [];
  if (!r.ok) problemas.push("alguma cena não abriu");
  if (!r.fonte) problemas.push(`fonte ${r.fam} não carregou`);
  if (externos.length) problemas.push(`${externos.length} pedidos à internet (${externos[0]})`);
  if (errs.length) problemas.push(`erros: ${errs.slice(0, 2).join(" | ")}`);
  console.log(`${problemas.length ? "FALHA" : "ok   "} ${f.split("/").pop().padEnd(28)} ${r.n} cenas${problemas.length ? " · " + problemas.join(" · ") : ""}`);
  falhas += problemas.length ? 1 : 0;
  await ctx.close();
}
await b.close();
process.exit(falhas ? 1 : 0);
