#!/usr/bin/env node
// Auditoria visual minuciosa: abre cada retro em vários tamanhos de tela, espera cada cena terminar de animar
// e aponta texto fora da tela, encostado na borda, cortado (largura ou altura), escondido sob os controles
// ou sobreposto a outro texto. Sai com código 1 se encontrar problema.
//
//   node scripts/auditar.mjs dist/*.html
//   node scripts/auditar.mjs dist/minha.html --telas 390x844,1366x650
import { chromium } from "playwright";
import { resolve } from "node:path";
import { pathToFileURL } from "node:url";

const args = process.argv.slice(2);
const opt = k => { const i = args.indexOf(`--${k}`); return i >= 0 ? args[i + 1] : null; };
const files = args.filter(f => f.endsWith(".html") && !f.endsWith("index.html"));
const TELAS = (opt("telas") || "360x640,390x844,820x1180,1366x650,1440x900").split(",").map(t => t.split("x").map(Number));
const browser = await chromium.launch({ args: ["--use-gl=angle", "--use-angle=gl-egl", "--ignore-gpu-blocklist"] });

async function audit(file, [w, h]) {
  const page = await browser.newPage({ viewport: { width: w, height: h } });
  const errors = []; page.on("pageerror", e => errors.push(e.message));
  await page.goto(pathToFileURL(resolve(file)).href + "#1");
  await page.evaluate(() => document.fonts.ready); await page.waitForTimeout(500);
  const n = await page.evaluate(() => RETRO.count), issues = [];
  for (let i = 0; i < n; i++) {
    await page.evaluate(k => RETRO.restart(k), i);
    // espera as animações finitas terminarem (máx. 7 s)
    await page.waitForTimeout(900);
    for (let t = 0; t < 20; t++) {
      const busy = await page.evaluate(() => document.getAnimations().filter(a => a.playState === "running" && a.effect?.getTiming().iterations !== Infinity).length);
      if (!busy) break; await page.waitForTimeout(300);
    }
    if (await page.evaluate(() => !!document.querySelector(".scene.active .opts button"))) {
      await page.evaluate(() => document.querySelector(".scene.active .opts button").click()); await page.waitForTimeout(900);
    }
    await page.waitForTimeout(300);
    const found = await page.evaluate(() => {
      const out = [], stage = document.querySelector(".stage").getBoundingClientRect(), sc = document.querySelector(".scene.active");
      const scr = sc.getBoundingClientRect(), pad = parseFloat(getComputedStyle(sc).paddingRight) * .5;
      const skip = el => el.closest(".dg, .confetti, .flip .back, .deck .tc:not(.front), .cd-item:not(.on), .tm-item:not(.on), .gen, .tl-head ~ .tally");
      const vis = el => { for (let e = el; e && e !== document.body; e = e.parentElement) { const cs = getComputedStyle(e); if (+cs.opacity < .05 || cs.visibility === "hidden" || cs.display === "none") return false; } return true; };
      const leaves = [...sc.querySelectorAll("*")].filter(el => [...el.childNodes].some(c => c.nodeType === 3 && c.textContent.trim()) && vis(el) && !skip(el));
      const chrome = [...document.querySelectorAll(".ctrl, .prog, .badge, .home")].filter(vis).map(e => [String(e.getAttribute("class") || "").split(" ")[0], e.getBoundingClientRect()]);
      const name = el => `"${el.textContent.trim().slice(0, 32)}"`;
      const rects = [];
      for (const el of leaves) {
        const r = el.getBoundingClientRect(), cs = getComputedStyle(el);
        if (r.width < 2 || r.height < 2) continue;
        if (r.left < stage.left - 1 || r.right > stage.right + 1 || r.top < stage.top - 1 || r.bottom > stage.bottom + 1) out.push(`fora da tela: ${name(el)}`);
        else if (r.right > scr.right - pad + 1 || r.left < scr.left + pad - 1) out.push(`encostado na borda: ${name(el)}`);
        if (el.scrollWidth > el.clientWidth + 2 && (cs.overflow !== "visible" || cs.textOverflow === "ellipsis")) out.push(`cortado na largura: ${name(el)}`);
        if (el.scrollHeight > el.clientHeight + 3 && (cs.overflow !== "visible" || cs.webkitLineClamp !== "none")) out.push(`cortado na altura: ${name(el)}`);
        for (let p = el.parentElement; p && p !== sc; p = p.parentElement) {
          const pc = getComputedStyle(p);
          if (pc.overflow !== "visible" || pc.clipPath !== "none") {
            const pr = p.getBoundingClientRect();
            if (r.right > pr.right + 3 || r.left < pr.left - 3 || r.bottom > pr.bottom + 3 || r.top < pr.top - 3) { out.push(`cortado pelo contêiner .${String(p.getAttribute("class") || p.tagName).split(" ")[0]}: ${name(el)}`); break; }
          }
        }
        for (const [k, cr] of chrome) {
          const ix = Math.min(r.right, cr.right) - Math.max(r.left, cr.left), iy = Math.min(r.bottom, cr.bottom) - Math.max(r.top, cr.top);
          if (ix > 2 && iy > 2) out.push(`sob ${k}: ${name(el)}`);
        }
        rects.push([el, r]);
      }
      for (let a = 0; a < rects.length; a++) for (let b = a + 1; b < rects.length; b++) {
        const [ea, ra] = rects[a], [eb, rb] = rects[b];
        if (ea.contains(eb) || eb.contains(ea)) continue;
        // cartas empilhadas no baralho se cobrem de propósito: só compara textos da mesma carta
        const ca = ea.closest(".tc"), cb = eb.closest(".tc"); if (ca && cb && ca !== cb) continue;
        // carta girando no meio da animação do baralho: a caixa delimitadora cresce e acusa sobreposição falsa
        if (ca && ca === cb) { let rot = false; for (let q = ca; q && q !== sc; q = q.parentElement) { const qs = getComputedStyle(q), m = new DOMMatrix(qs.transform); if (Math.abs(m.b) > .01 || Math.abs(m.c) > .01 || (qs.rotate && !/^(none|0deg)$/.test(qs.rotate)) || qs.translate !== "none" && qs.translate !== "0px") { rot = true; break; } } if (rot) continue; }
        const ix = Math.min(ra.right, rb.right) - Math.max(ra.left, rb.left), iy = Math.min(ra.bottom, rb.bottom) - Math.max(ra.top, rb.top);
        // só conta quando as linhas de texto se cobrem de fato (a caixa de letras grandes tem folga acima das maiúsculas)
        if (ix > 3 && iy > .45 * Math.min(ra.height, rb.height)) out.push(`sobreposto: ${name(ea)} × ${name(eb)}`);
      }
      return [...new Set(out)];
    });
    const type = await page.evaluate(k => RETRO.types[k], i);
    found.forEach(x => issues.push(`cena ${i + 1} (${type}): ${x}`));
  }
  await page.close();
  return { issues, errors };
}

const jobs = files.flatMap(f => TELAS.map(t => [f, t]));
const results = [];
for (let k = 0; k < jobs.length; k += 8) results.push(...await Promise.all(jobs.slice(k, k + 8).map(async ([f, t]) => ({ f, t, ...(await audit(f, t)) }))));
let total = 0;
for (const f of files) {
  const rs = results.filter(r => r.f === f);
  const all = rs.flatMap(r => r.issues.map(x => `  [${r.t.join("x")}] ${x}`));
  const errs = [...new Set(rs.flatMap(r => r.errors))];
  total += all.length + errs.length;
  console.log(`${f}: ${all.length ? all.length + " problemas" : "ok"}${errs.length ? " · erros JS: " + errs.join("; ") : ""}`);
  all.forEach(x => console.log(x));
}
await browser.close();
process.exit(total ? 1 : 0);
