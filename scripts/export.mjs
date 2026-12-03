#!/usr/bin/env node
// Exporta uma retro (HTML gerado pelo build) para vídeo MP4 vertical e/ou imagens PNG.
//
//   node scripts/export.mjs dist/leitura.html                       -> dist/leitura.mp4 (1080x1920, 30 fps)
//   node scripts/export.mjs dist/leitura.html --stills dist/leitura  -> um PNG por cena, no estado final
//   node scripts/export.mjs dist/leitura.html --scenes 1-6 --fps 60 --audio trilha.mp3 --out teaser.mp4
//   node scripts/export.mjs dist/leitura.html --list 1,4,9,21 --out teaser.mp4     -> só as cenas escolhidas (teaser para redes)
//
// Como funciona: o relógio do navegador é congelado (tempo virtual do Chrome) e avançado quadro a quadro.
// Assim timers, GSAP, transições CSS e o fundo WebGL ficam sincronizados e nenhum quadro é perdido,
// por mais pesada que seja a cena. Usa a GPU quando disponível (EGL); senão, renderiza por software.
import { chromium } from "playwright";
import { spawn } from "node:child_process";
import { mkdirSync, writeFileSync } from "node:fs";
import { resolve, basename, join } from "node:path";
import { pathToFileURL } from "node:url";

const args = process.argv.slice(2);
const opt = (k, d) => { const i = args.indexOf(`--${k}`); return i >= 0 ? args[i + 1] : d; };
const flag = k => args.includes(`--${k}`);
const input = args.find(a => a.endsWith(".html"));
if (!input) { console.error("uso: node scripts/export.mjs retro.html [--out v.mp4] [--stills pasta] [--fps 30] [--size 1080x1920] [--scenes 1-5] [--audio a.mp3] [--no-video]"); process.exit(1); }
const html = resolve(input);
const fps = +opt("fps", 30);
const [W, H] = opt("size", "1080x1920").split("x").map(Number);
const out = resolve(opt("out", html.replace(/\.html$/, ".mp4")));
const stills = opt("stills");
const audio = opt("audio");
const video = !flag("no-video");

const GPU = ["--use-gl=angle", "--use-angle=gl-egl", "--ignore-gpu-blocklist", "--enable-gpu-rasterization"];
const SOFT = ["--use-angle=swiftshader", "--enable-unsafe-swiftshader"];

async function open(argsList) {
  const browser = await chromium.launch({ args: [...argsList, "--hide-scrollbars", "--autoplay-policy=no-user-gesture-required"] });
  const page = await browser.newPage({ viewport: { width: W, height: H }, deviceScaleFactor: 1 });
  return { browser, page };
}

let { browser, page } = await open(GPU);
const renderer = await page.evaluate(() => {
  const gl = document.createElement("canvas").getContext("webgl");
  const e = gl?.getExtension("WEBGL_debug_renderer_info");
  return gl ? gl.getParameter(e ? e.UNMASKED_RENDERER_WEBGL : gl.RENDERER) : "";
});
if (!renderer || /swiftshader|llvmpipe/i.test(renderer)) { await browser.close(); ({ browser, page } = await open(SOFT)); }
console.log(`render: ${renderer && !/swiftshader/i.test(renderer) ? "GPU" : "software (mais lento)"} · ${W}x${H} · ${fps} fps`);

const errors = [];
page.on("pageerror", e => errors.push(e.message));
await page.goto(pathToFileURL(html).href + "?export=1#1");
await page.evaluate(() => document.fonts.ready);
await page.waitForTimeout(800);
const plan = await page.evaluate(() => ({ durations: RETRO.durations, types: RETRO.types }));

let [from, to] = [1, plan.durations.length];
if (opt("scenes")) { const [a, b] = opt("scenes").split("-").map(Number); from = a; to = b || a; }
// cenas escolhidas (base 1); --list permite pular cenas, para teasers
const sel = opt("list") ? opt("list").split(",").map(Number).filter(n => n >= 1 && n <= plan.durations.length) : Array.from({ length: to - from + 1 }, (_, k) => from + k);
// --max-seconds: para caber no limite da rede (Reels 90 s), tira as cenas mais longas do meio, mantendo a primeira e a última
if (opt("max-seconds")) {
  const lim = +opt("max-seconds") * 1000, dur = i => plan.durations[i - 1];
  while (sel.length > 2 && sel.reduce((a, i) => a + dur(i), 0) > lim) {
    const meio = sel.slice(1, -1), maior = meio.reduce((m, i) => (dur(i) > dur(m) ? i : m), meio[0]);
    sel.splice(sel.indexOf(maior), 1);
  }
}

const cdp = await page.context().newCDPSession(page);
let stalls = 0;
const advance = ms => new Promise(res => {
  // proteção: se o Chrome não avisar que o tempo virtual avançou, segue em 5 s em vez de travar
  const guard = setTimeout(() => { stalls++; cdp.off?.("Emulation.virtualTimeBudgetExpired", done); res(); }, 5000);
  function done() { clearTimeout(guard); res(); }
  cdp.once("Emulation.virtualTimeBudgetExpired", done);
  cdp.send("Emulation.setVirtualTimePolicy", { policy: "advance", budget: ms }).catch(() => {});
});
const frame = async (type = "jpeg") => Buffer.from((await cdp.send("Page.captureScreenshot", type === "png" ? { format: "png" } : { format: "jpeg", quality: 92 })).data, "base64");

await cdp.send("Emulation.setVirtualTimePolicy", { policy: "pause" });

// imagens: o estado final de cada cena (avança em passos curtos, renderizando, para as animações completarem)
if (stills) {
  mkdirSync(resolve(stills), { recursive: true });
  for (const i of sel) {
    await page.evaluate(n => { RETRO.pause(true); RETRO.restart(n); }, i - 1);
    const settle = plan.types[i - 1] === "guess" ? 4200 : Math.min(plan.durations[i - 1] - 400, 30000);
    for (let t = 0; t < settle; t += 100) { await advance(100); await frame(); }
    writeFileSync(join(resolve(stills), `${String(i).padStart(2, "0")}-${plan.types[i - 1]}.png`), await frame("png"));
  }
  console.log(`imagens: ${sel.length} em ${resolve(stills)}`);
}

if (video) {
  const total = sel.reduce((a, i) => a + plan.durations[i - 1], 0);
  const frames = Math.round(total / 1000 * fps);
  const ff = ["-y", "-loglevel", "error", "-f", "image2pipe", "-framerate", String(fps), "-c:v", "mjpeg", "-i", "-"];
  if (audio) ff.push("-i", resolve(audio), "-shortest", "-c:a", "aac", "-b:a", "192k", "-af", `afade=t=out:st=${Math.max(0, total / 1000 - 2)}:d=2`);
  const part = out.replace(/\.mp4$/i, "") + ".parcial.mp4";  // só vira o arquivo final quando termina
  ff.push("-c:v", "libx264", "-preset", "medium", "-crf", "18", "-pix_fmt", "yuv420p", "-movflags", "+faststart", part);
  const enc = spawn("ffmpeg", ff, { stdio: ["pipe", "inherit", "inherit"] });
  const done = new Promise((res, rej) => enc.on("close", c => (c ? rej(new Error("ffmpeg saiu com " + c)) : res())));

  // o exportador comanda a troca de cenas pela linha do tempo; o relógio do player fica parado
  const starts = []; sel.reduce((acc, i) => (starts.push(acc), acc + plan.durations[i - 1]), 0);
  await page.evaluate(n => { RETRO.pause(true); RETRO.restart(n); }, sel[0] - 1);
  let next = 1;
  const t0 = Date.now(), step = 1000 / fps;
  for (let f = 0; f < frames; f++) {
    const now = f * step;
    while (next < starts.length && now >= starts[next]) { await page.evaluate(n => RETRO.go(n), sel[next] - 1); next++; }
    await advance(step);
    if (!enc.stdin.write(await frame())) await new Promise(r => enc.stdin.once("drain", r));
    if (f % (fps * 5) === 0) process.stdout.write(`\rvídeo: ${Math.round(100 * f / frames)}%  (${(f / fps).toFixed(0)}s de ${(total / 1000).toFixed(0)}s)   `);
  }
  enc.stdin.end();
  await done;
  (await import("node:fs")).renameSync(part, out);
  console.log(`\rvídeo: ${out}  ·  ${(total / 1000).toFixed(1)}s, ${frames} quadros, renderizado em ${((Date.now() - t0) / 1000).toFixed(0)}s`);
}

if (stalls) console.log(`aviso: ${stalls} passos de tempo sem resposta do Chrome (seguiu adiante)`);
if (errors.length) console.log("erros na página:", errors);
await browser.close();
