(() => {
  "use strict";
  const story = window.RETRO_STORY || { scenes: [] };
  const LANG = /^en/i.test(story.locale || "") ? "en" : "pt";
  const locale = story.locale || (LANG === "en" ? "en-US" : "pt-BR");
  // textos da interface nos dois idiomas; o conteúdo das cenas vem do story.json, já escrito no idioma escolhido
  const TX = {
    pt: { tapStart: "toque para avançar →", guessKicker: "Chuta aí", hit: "Acertou! ", miss: "Quase. ", peakHour: "horário de pico", persona: "Sua persona", personaLabel: "Persona",
      carrier: "Retro Linhas Aéreas", boarding: "embarque", from: "de", to: "para", destination: "destino", oneWay: "só ida", ticket: "bilhete", affinity: "de afinidade",
      goal: "meta", loyalty: "cartão fidelidade", eachStamp: "cada carimbo =", orders: "pedidos", times: "vezes", eachIcon: "cada ícone =", records: "Recordes",
      tapCards: "toque nas cartas", no: "Nº", madeWith: "feito com retro", again: "ver de novo", sample: "dados de exemplo", why: "de onde veio esse número",
      receipt: "Recibo", gallery: "← galeria", prev: "Cena anterior", index: "Índice de cenas", autoplay: "Avançar sozinho", stopAuto: "Parar de avançar sozinho",
      next: "Próxima cena", cont: "continuar", close: "Fechar", sources: "Fontes", asOf: "dados públicos até", chapter: "Capítulo", swipe: "deslize para o lado" },
    en: { tapStart: "tap to continue →", guessKicker: "Take a guess", hit: "Nailed it! ", miss: "Close. ", peakHour: "peak hour", persona: "Your persona", personaLabel: "Persona",
      carrier: "Retro Airlines", boarding: "boarding", from: "from", to: "to", destination: "destination", oneWay: "one way", ticket: "ticket", affinity: "match",
      goal: "goal", loyalty: "loyalty card", eachStamp: "each stamp =", orders: "orders", times: "times", eachIcon: "each icon =", records: "Records",
      tapCards: "tap the cards", no: "No.", madeWith: "made with retro", again: "watch again", sample: "sample data", why: "where this number comes from",
      receipt: "Receipt", gallery: "← gallery", prev: "Previous scene", index: "Scene index", autoplay: "Auto-advance", stopAuto: "Stop auto-advance",
      next: "Next scene", cont: "continue", close: "Close", sources: "Sources", asOf: "public data as of", chapter: "Chapter", swipe: "swipe sideways" }
  };
  const tx = k => TX[LANG][k] ?? TX.pt[k];
  const nf = new Intl.NumberFormat(locale);
  const fmt = v => (typeof v === "number" ? nf.format(v) : String(v ?? ""));
  const esc = s => String(s ?? "").replace(/[&<>"']/g, c => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]));
  // *trecho* vira destaque em itálico serifado
  const rich = s => esc(s).replace(/\*(.+?)\*/g, "<em>$1</em>");
  const words = (s, start = 0) => String(s ?? "").split(/\s+/).filter(Boolean)
    .map((w, i) => `<span class="w"><span class="a" style="--i:${start + i}">${esc(w)}</span></span>`).join(" ");
  const kicker = t => (t ? `<p class="kicker a">${esc(t)}</p>` : "");
  const clamp = (v, a = 0, b = 1) => Math.max(a, Math.min(b, v));
  const year = (String(story.period || "").match(/\d{4}/g) || [new Date().getFullYear()]).pop();

  const hash = s => { let h = 2166136261; for (const c of String(s)) { h ^= c.codePointAt(0); h = Math.imul(h, 16777619); } return h >>> 0; };
  const rng = seed => () => { seed = (seed + 0x6D2B79F5) | 0; let t = Math.imul(seed ^ (seed >>> 15), 1 | seed); t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t; return ((t ^ (t >>> 14)) >>> 0) / 4294967296; };
  const still = matchMedia("(prefers-reduced-motion:reduce)").matches;
  const EXPORT = /[?&]export\b/.test(location.search);  // vídeo/imagens: sem botões, chute respondido sozinho

  // ---------- tipografia ----------
  const FONTS = {
    pop: ["Bricolage Grotesque", "Instrument Serif", "family=Bricolage+Grotesque:opsz,wght@12..96,400..800&family=Instrument+Serif:ital@0;1"],
    editorial: ["Fraunces", "Fraunces", "family=Fraunces:ital,opsz,wght@0,9..144,300..900;1,9..144,300..900"],
    tech: ["Space Grotesk", "Instrument Serif", "family=Space+Grotesk:wght@300..700&family=Instrument+Serif:ital@0;1"],
    wide: ["Unbounded", "Instrument Serif", "family=Unbounded:wght@300..900&family=Instrument+Serif:ital@0;1"]
  };
  const font = FONTS[story.theme?.font] || FONTS.pop;
  if (story.theme?.webfonts !== false && !window.RETRO_FONTS_INLINE) {   // o build já embute as fontes; o link é só reserva
    const l = document.createElement("link");
    l.rel = "stylesheet";
    l.href = `https://fonts.googleapis.com/css2?${font[2]}&family=JetBrains+Mono:wght@400;700&display=swap`;
    document.head.append(l);
  }
  const rs = document.documentElement.style;
  rs.setProperty("--fd", `"${font[0]}",ui-sans-serif,system-ui,-apple-system,"Segoe UI",Roboto,sans-serif`);
  rs.setProperty("--fs", `"${font[1]}",Georgia,"Times New Roman",serif`);
  rs.setProperty("--fm", `"JetBrains Mono",ui-monospace,"SF Mono",Menlo,Consolas,monospace`);

  function countUp(el, to, ms, delay) {
    const dec = (String(to).split(".")[1] || "").length;
    const f = new Intl.NumberFormat(locale, { minimumFractionDigits: dec, maximumFractionDigits: dec });
    let raf, t0;
    el.textContent = f.format(0);
    const tick = t => {
      t0 ??= t + delay;
      const k = clamp((t - t0) / ms);
      el.textContent = f.format(k === 1 ? to : to * (1 - Math.pow(2, -10 * k)));
      if (k < 1) raf = requestAnimationFrame(tick);
    };
    raf = requestAnimationFrame(tick);
    return () => cancelAnimationFrame(raf);
  }

  // ---------- carta colecionável ----------
  const RAR = { common: "●", holo: "★", rainbow: "✸", gold: "♛", galaxy: "✦" };
  // ---------- arte de capa generativa e ícones ----------
  const ICONS = window.RETRO_ICONS || {};
  const OBJECTS = window.RETRO_OBJECTS || {}, BRANDS = window.RETRO_BRANDS || {};
  const objImg = (name, cls = "obj-img") => (OBJECTS[name] ? `<img class="${cls}" src="${OBJECTS[name]}" alt="">` : "");
  const brandSVG = (name, cls = "ic") => (BRANDS[name] ? `<svg class="${cls} brand-ic" viewBox="0 0 24 24" aria-hidden="true"><path d="${BRANDS[name][2]}"/></svg>` : "");
  const iconSVG = (name, cls = "ic") => String(name || "").startsWith("brand:") ? brandSVG(name.slice(6), cls)
    : (ICONS[name] ? `<svg class="${cls}" viewBox="0 0 24 24" aria-hidden="true">${ICONS[name]}</svg>` : "");
  let uid = 0;
  const ART_ALL = ["orb", "arcs", "bauhaus", "waves", "poster", "halftone"], ART_ICON = ["orb", "arcs", "waves", "halftone"];
  function artHTML(c) {
    if (c.image) return `<img src="${esc(c.image)}" alt="">`;
    if (c.rive && window.RETRO_RIVE?.[c.rive.src]) return `<canvas class="rive-cv" data-rive="${esc(c.rive.src)}" data-sm="${esc(c.rive.stateMachine || "")}" data-ab="${esc(c.rive.artboard || "")}" data-anim="${esc(c.rive.animation || "")}"></canvas>`;
    const name = String(c.name ?? c.label ?? "?"), seed = hash(name), r = rng(seed);
    if (c.brand && BRANDS[c.brand]) {
      const [, hex] = BRANDS[c.brand], id = "b" + (uid++);
      return `<svg class="gen" viewBox="0 0 100 100" preserveAspectRatio="xMidYMid slice" aria-hidden="true">
        <defs><radialGradient id="${id}" cx="30%" cy="25%" r="90%"><stop offset="0" stop-color="#${hex}" stop-opacity=".95"/><stop offset=".55" stop-color="#${hex}"/><stop offset="1" stop-color="#000" stop-opacity=".85"/></radialGradient></defs>
        <rect width="100" height="100" fill="#${hex}"/><rect width="100" height="100" fill="url(#${id})"/>
        <circle cx="78" cy="18" r="34" fill="#fff" opacity=".08"/><g transform="translate(29 29) scale(1.75)" fill="#fff"><path d="${BRANDS[c.brand][2]}"/></g></svg>`;
    }
    if (c.object && OBJECTS[c.object]) {
      const h0 = c.hue ?? ((story.theme?.hue ?? 0) + (seed % 60) - 30 + 360) % 360, id = "o" + (uid++);
      return `<div class="obj-art" style="--oh:${h0}"><svg class="gen" viewBox="0 0 100 100" preserveAspectRatio="xMidYMid slice" aria-hidden="true">
        <defs><radialGradient id="${id}" cx="50%" cy="42%" r="70%"><stop offset="0" stop-color="hsl(${h0} 85% 62%)"/><stop offset=".55" stop-color="hsl(${h0 + 25} 70% 32%)"/><stop offset="1" stop-color="hsl(${h0 + 40} 60% 12%)"/></radialGradient></defs>
        <rect width="100" height="100" fill="url(#${id})"/>${[0, 1, 2, 3].map(k => `<circle cx="50" cy="46" r="${22 + k * 13}" fill="none" stroke="#fff" stroke-opacity="${.16 - k * .035}" stroke-width=".6"/>`).join("")}
        <ellipse cx="50" cy="84" rx="24" ry="4.5" fill="#000" opacity=".35"/></svg>${objImg(c.object)}</div>`;
    }
    const baseH = story.theme?.hue ?? 0;
    const h = c.hue ?? (baseH + (seed % 100) - 50 + 360) % 360;
    const icon = ICONS[c.icon] ? c.icon : ICONS[c.glyph] ? c.glyph : null;
    const pool = icon ? ART_ICON : ART_ALL;
    const style = pool.includes(c.art) ? c.art : ART_ALL.includes(c.art) ? c.art : pool[seed % pool.length];
    const id = "g" + (uid++);
    const col = (dh, s, l, a = 1) => `hsl(${((h + dh) % 360 + 360) % 360} ${s}% ${l}% / ${a})`;
    const pal = [col(0, 90, 58), col(38, 95, 62), col(-36, 80, 52), col(80, 70, 72), col(0, 60, 88)];
    const pick = () => pal[(r() * pal.length) | 0];
    let g = "";
    if (style === "orb") {
      const cx = 50 + (r() - .5) * 12, cy = 52 + (r() - .5) * 10, tilt = -25 + r() * 50;
      g = `<defs><radialGradient id="${id}o" cx="34%" cy="28%" r="78%"><stop offset="0" stop-color="${col(30, 100, 88)}"/><stop offset=".32" stop-color="${col(0, 92, 60)}"/><stop offset=".75" stop-color="${col(-35, 85, 30)}"/><stop offset="1" stop-color="${col(-50, 80, 14)}"/></radialGradient>
        <linearGradient id="${id}b" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="${col(-30, 55, 16)}"/><stop offset="1" stop-color="${col(50, 65, 7)}"/></linearGradient></defs>
        <rect width="100" height="100" fill="url(#${id}b)"/>
        <ellipse cx="${cx}" cy="${cy}" rx="47" ry="11" fill="none" stroke="${col(60, 90, 78, .45)}" stroke-width=".8" transform="rotate(${tilt} ${cx} ${cy})"/>
        <circle cx="${cx}" cy="${cy}" r="33" fill="url(#${id}o)"/>
        <path d="M${cx - 47} ${cy}a47 11 0 0 0 94 0" fill="none" stroke="${col(60, 90, 82, .8)}" stroke-width="1" transform="rotate(${tilt} ${cx} ${cy})"/>`;
    } else if (style === "arcs") {
      const cx = r() < .5 ? 0 : 100, cy = 100;
      g = `<rect width="100" height="100" fill="${col(10, 45, 12)}"/>` + [0, 1, 2, 3, 4, 5, 6, 7].map(k => `<circle cx="${cx}" cy="${cy}" r="${118 - k * 14}" fill="${k % 2 ? col(20, 40, 12) : pal[k / 2 % 4]}"/>`).join("");
    } else if (style === "waves") {
      g = `<rect width="100" height="100" fill="${col(-20, 60, 10)}"/>` + Array.from({ length: 8 }, (_, k) => {
        const y = 18 + k * 11, a = 6 + r() * 8, ph = r() * 30;
        return `<path d="M0 ${y} C ${25 + ph} ${y - a}, ${55 - ph} ${y + a}, 100 ${y} L100 100 L0 100Z" fill="${col(-30 + k * 12, 85, 22 + k * 7)}"/>`;
      }).join("");
    } else if (style === "bauhaus") {
      g = [[0, 0], [50, 0], [0, 50], [50, 50]].map(([x, y]) => {
        const bg = pick(); let fg = pick(); if (fg === bg) fg = col(0, 50, 10);
        const k = (r() * 5) | 0, rot = ((r() * 4) | 0) * 90;
        const shape = [
          `<circle cx="25" cy="25" r="19" fill="${fg}"/>`,
          `<path d="M0 50A25 25 0 0 1 50 50Z" fill="${fg}"/>`,
          `<path d="M0 0H50A50 50 0 0 1 0 50Z" fill="${fg}"/>`,
          `<path d="M0 50L25 0L50 50Z" fill="${fg}"/>`,
          `<path d="M0 8H50M0 20H50M0 32H50M0 44H50" stroke="${fg}" stroke-width="6"/>`][k];
        return `<g transform="translate(${x} ${y}) rotate(${rot} 25 25)"><rect width="50" height="50" fill="${bg}"/>${shape}</g>`;
      }).join("");
    } else if (style === "poster") {
      const L = [...name.replace(/[^\p{L}\p{N}]/gu, "")][0]?.toUpperCase() || "?";
      g = `<rect width="100" height="100" fill="${col(0, 80, 56)}"/><circle cx="${62 + r() * 20}" cy="${22 + r() * 18}" r="${20 + r() * 10}" fill="${col(45, 95, 70)}"/>
        <text x="-6" y="104" font-size="128" font-weight="800" fill="${col(-40, 70, 14)}" style="font-family:var(--fd);letter-spacing:-.05em">${esc(L)}</text>`;
    } else {
      const fx = 20 + r() * 60, fy = 20 + r() * 60;
      g = `<rect width="100" height="100" fill="${col(-20, 55, 9)}"/>` + Array.from({ length: 121 }, (_, i) => {
        const x = 5 + (i % 11) * 9, y = 5 + ((i / 11) | 0) * 9, d = Math.hypot(x - fx, y - fy);
        const rad = Math.max(.4, 4.2 - d / 18);
        return `<circle cx="${x}" cy="${y}" r="${rad.toFixed(2)}" fill="${d < 30 ? pal[1] : pal[0]}"/>`;
      }).join("");
    }
    const emblem = icon ? `<g class="em" transform="translate(28 28) scale(1.833)">${ICONS[icon]}</g>` : "";
    return `<svg class="gen" viewBox="0 0 100 100" preserveAspectRatio="xMidYMid slice" aria-hidden="true">${g}${emblem}</svg>`;
  }
  function cardHTML(c, i = 0, total = 1, style = "") {
    const rar = RAR[c.rarity] ? c.rarity : "holo";
    const n = c.number ?? i + 1;
    const foil = `<div class="foil"></div>`;
    return `<div class="tc r-${rar}" style="--ch:${c.hue ?? hash(c.name || "") % 360};${style}"><div class="tc-in">
      <div class="tc-top"><b style="font-size:${Math.min(4.8, (c.power ? 46 : 64) / Math.max(String(c.name).length, 1)).toFixed(2)}cqw">${esc(c.name)}</b>${c.power ? `<span><small>${esc(c.power.label || "")}</small>${esc(fmt(c.power.value))}</span>` : ""}</div>
      <div class="tc-art">${artHTML(c)}${rar === "holo" ? foil : ""}${c.badge ? `<i class="tc-badge">${esc(c.badge)}</i>` : ""}</div>
      ${c.type ? `<div class="tc-type">${esc(c.type)}</div>` : ""}
      ${(c.stats || []).length ? `<div class="tc-stats">${c.stats.map(s => `<div><span>${iconSVG(s.icon)}${esc(s.label)}</span><b>${esc(fmt(s.value))}</b></div>`).join("")}</div>` : ""}
      ${(c.traits || []).length ? `<div class="tc-traits">${c.traits.map(t => `<span>${esc(t)}</span>`).join("")}</div>` : ""}
      ${c.flavor ? `<p class="tc-flav">${rich(c.flavor)}</p>` : ""}
      <div class="tc-foot"><span>${esc(c.set || "RETRO " + year)}</span><span>${String(n).padStart(3, "0")}/${String(total).padStart(3, "0")} ${RAR[rar]}</span></div>
      ${rar !== "holo" && rar !== "common" ? foil : ""}<div class="glare"></div></div></div>`;
  }
  const backHTML = `<div class="tc-back"><div class="ring"><b>R</b></div><span>retro · ${year}</span></div>`;

  // alterna itens (.on / .past) em sequência; usado por contagem regressiva e máquina do tempo
  function cycler(el, sel, step, { delay = 500, tabs = [], onChange } = {}) {
    const items = [...el.querySelectorAll(sel)], n = items.length;
    let k = -1, timer, t0;
    const show = j => {
      k = j;
      items.forEach((it, i) => { it.classList.toggle("on", i === k); it.classList.toggle("past", i < k); });
      tabs.forEach((b, i) => b.classList.toggle("on", i === k));
      onChange?.(k);
    };
    const tick = () => (k < n - 1 ? show(k + 1) : clearInterval(timer));
    const restart = () => { clearInterval(timer); timer = setInterval(tick, step); };
    items.forEach(it => it.classList.remove("on", "past"));
    tabs.forEach(b => b.classList.remove("on"));
    t0 = setTimeout(() => { show(0); restart(); }, delay);
    return {
      next: () => { if (k < n - 1) { show(k + 1); restart(); } },
      show: j => { show(j); restart(); },
      stop: () => { clearTimeout(t0); clearInterval(timer); items.forEach(it => it.classList.remove("on", "past")); }
    };
  }
  const confetti = (n = 26) => {
    const r = rng(7);
    return `<div class="confetti">${Array.from({ length: n }, (_, i) => {
      const a = r() * Math.PI * 2, d = 30 + r() * 40;
      return `<i style="--x:${(Math.cos(a) * d).toFixed(1)}cqw;--y:${(Math.sin(a) * d).toFixed(1)}cqw;--r:${(r() * 720 - 360) | 0}deg;--d:${(r() * 180) | 0}ms;--c:${["var(--accent)", "var(--accent2)", "#fff", "hsl(calc(var(--h) + 120) 100% 70%)"][i % 4]}"></i>`;
    }).join("")}</div>`;
  };
  const rollHTML = s => [...s].map((ch, i) => /\d/.test(ch)
    ? `<span class="dg" style="--k:${i}"><span style="--d:${ch}">${"01234567890123456789".split("").map(x => `<i>${x}</i>`).join("")}</span></span>`
    : `<span class="sep">${esc(ch)}</span>`).join("");
  const sizeFor = (s, max, k) => Math.min(max, k / Math.max(String(s).length, 1)).toFixed(2);

  // ---------- componentes ----------
  const R = {
    cover: p => ({
      glow: .35,
      html: `<div>${kicker(p.kicker || story.period)}<h1>${words(p.title || story.title, 1)}</h1>
        ${p.subtitle ? `<p class="lead a" style="--i:7">${rich(p.subtitle)}</p>` : ""}</div>
        <p class="hint">${tx("tapStart")}</p>`
    }),

    bigNumber: p => {
      const final = fmt(p.value), size = Math.min(34, 138 / Math.max(final.length, 3));
      const roll = (p.anim ?? story.theme?.numbers ?? "roll") === "roll" && /\d/.test(final);
      return {
        html: `<div>${kicker(p.kicker)}
          <div class="num${roll ? " roll" : ""}" style="font-size:${size.toFixed(1)}cqw" data-num>${roll ? rollHTML(final) : esc(final)}</div>
          ${p.unit ? `<p class="unit a" style="--i:3">${rich(p.unit)}</p>` : ""}
          ${p.caption ? `<p class="lead a" style="--i:9">${rich(p.caption)}</p>` : ""}</div>
          ${p.compare ? `<div class="chip a" style="--i:14">${rich(p.compare)}</div>` : ""}`,
        mount: el => {
          if (!roll) return typeof p.value === "number" && countUp(el.querySelector("[data-num]"), p.value, 1900, 350);
          // parte do zero e rola até o valor; ao sair, o número fica parado no valor final
          const cols = el.querySelectorAll(".dg>span");
          cols.forEach(c => { c.style.transition = "none"; c.style.transform = "translateY(0)"; });
          void el.offsetWidth;
          cols.forEach(c => { c.style.transition = ""; c.style.transform = ""; });
        }
      };
    },

    topList: p => {
      const items = p.items.slice(0, 5), max = Math.max(...items.map(x => x.value));
      const thumbs = items.some(x => x.image) || p.thumbs;
      return {
        html: `<div class="c-top">${kicker(p.kicker)}<h2 class="a" style="--i:1">${rich(p.title)}</h2><ol>${items.map((it, i) => `
          <li class="a" style="--i:${i * 2 + 3};--p:${(it.value / max).toFixed(3)}"><span class="rk">${i + 1}</span>
            ${thumbs ? `<div class="th">${artHTML({ ...it, name: it.label })}</div>` : ""}<div class="row">
            <div class="lb"><b>${esc(it.label)}</b><span>${fmt(it.value)}${p.unit ? " " + esc(p.unit) : ""}</span></div>
            <div class="bar"><i></i></div>${it.note ? `<small>${rich(it.note)}</small>` : ""}</div></li>`).join("")}</ol></div>`
      };
    },

    guess: p => ({
      wait: true,
      html: `<div class="c-guess">${kicker(p.kicker || tx("guessKicker"))}<h2 class="a" style="--i:1">${rich(p.question)}</h2>
        <div class="opts">${p.options.map((o, i) => `<button data-tap data-o="${i}" class="a" style="--i:${i + 3}">${esc(o)}</button>`).join("")}</div>
        <p class="reveal" data-hit="${tx("hit")}" data-miss="${tx("miss")}">${rich(p.reveal)}</p></div>`,
      mount: (el, api) => {
        const root = el.querySelector(".c-guess"), btns = [...root.querySelectorAll("button")];
        root.classList.remove("done", "hit");
        btns.forEach(b => {
          b.className = "a";
          b.onclick = () => {
            if (root.classList.contains("done")) return;
            root.classList.add("done");
            btns[p.answer].classList.add("ok");
            if (+b.dataset.o === p.answer) { root.classList.add("hit"); api.celebrate?.("pop"); } else b.classList.add("no");
            api.pulse(.8);
            api.resume(5000);
          };
        });
        if (EXPORT) { const t = setTimeout(() => btns[p.answer].click(), 2600); return () => clearTimeout(t); }
      }
    }),

    clock: p => {
      const max = Math.max(...p.hours), min = Math.min(...p.hours), peak = p.hours.indexOf(max);
      const len = v => 6 + 46 * (v - min) / ((max - min) || 1);
      const bars = p.hours.map((v, h) => `<g transform="rotate(${h * 15})"><line class="${h === peak ? "pk" : ""}" style="--i:${h}" x1="0" y1="-50" x2="0" y2="${(-(50 + len(v))).toFixed(1)}"/></g>`).join("");
      const ticks = [0, 6, 12, 18].map(h => { const a = (h * 15 - 90) * Math.PI / 180; return `<text x="${(Math.cos(a) * 110).toFixed(1)}" y="${(Math.sin(a) * 110 + 2.5).toFixed(1)}">${h}h</text>`; }).join("");
      return {
        html: `<div>${kicker(p.kicker)}<h2 class="a" style="--i:1">${rich(p.title)}</h2>
          <div class="dial"><svg viewBox="-118 -118 236 236">${bars}${ticks}</svg>
            <div class="mid a" style="--i:14"><b>${peak}h</b><span>${esc(p.peakLabel || tx("peakHour"))}</span></div></div>
          ${p.caption ? `<p class="lead a" style="--i:18">${rich(p.caption)}</p>` : ""}</div>`
      };
    },

    heatmap: p => {
      // calendário: uma linha por mês, uma coluna por dia
      const max = Math.max(...p.days), hot = p.highlight?.index ?? p.days.indexOf(max);
      const start = new Date((p.start || story.start || year + "-01-01") + "T12:00:00");
      const mname = new Intl.DateTimeFormat(locale, { month: "short" });
      const rows = [];
      p.days.forEach((v, i) => {
        const d = new Date(start); d.setDate(d.getDate() + i);
        const key = d.getFullYear() * 12 + d.getMonth();
        if (!rows.length || rows.at(-1).key !== key) rows.push({ key, label: mname.format(d).replace(".", ""), cells: [] });
        rows.at(-1).cells[d.getDate() - 1] = `<i class="${i === hot ? "hot" : ""}" style="--c:${rows.length - 1 + (d.getDate() - 1) / 4};--v:${i === hot ? 1 : (0.1 + 0.9 * Math.sqrt(v / max)).toFixed(2)}"></i>`;
      });
      const grid = rows.map(r => `<span class="ml">${esc(r.label)}</span>${Array.from({ length: 31 }, (_, j) => r.cells[j] || "<b></b>").join("")}`).join("");
      return {
        html: `<div>${kicker(p.kicker)}<h2 class="a" style="--i:1">${rich(p.title)}</h2>
          <div class="heat">${grid}</div>
          ${p.highlight?.label ? `<div class="chip a" style="--i:22;display:inline-block">${rich(p.highlight.label)}</div>` : ""}
          ${p.caption ? `<p class="lead a" style="--i:26">${rich(p.caption)}</p>` : ""}</div>`
      };
    },

    // uma carta que vira revelando o conteúdo
    card: p => ({
      duration: 9500, glow: -.22,
      html: `<div class="c-card">${kicker(p.kicker)}${p.title ? `<h2 class="a sm" style="--i:1">${rich(p.title)}</h2>` : ""}
        <div class="flip"><div class="face back">${backHTML}</div><div class="face front">${cardHTML(p.card)}</div></div>
        ${p.caption ? `<p class="lead a center" style="--i:26">${rich(p.caption)}</p>` : ""}</div>`,
      mount: (el, api) => { const t = setTimeout(() => api.pulse(1), 1900); return () => clearTimeout(t); }
    }),

    persona: p => R.card({
      kicker: p.kicker || tx("persona"), title: p.title, caption: p.caption,
      card: { ...p, rarity: p.rarity || "rainbow", type: p.label || tx("personaLabel") + " · " + year, flavor: p.description, icon: p.icon || p.glyph }
    }),

    // baralho: cartas distribuídas e trocadas uma a uma
    deck: p => {
      const n = p.cards.length, step = p.interval || 2600;
      return {
        duration: 1800 + n * step + 1500, glow: -.22,
        html: `<div class="c-deck">${kicker(p.kicker)}<h2 class="a sm" style="--i:1">${rich(p.title)}</h2>
          <div class="deck" data-tap>${p.cards.map((c, i) => cardHTML(c, i, n, `--k:${i};--d:${i};--sgn:${i % 2 ? 1 : -1}`)).join("")}</div>
          <p class="deck-n a" style="--i:8"><b>1</b> / ${n} · ${tx("tapCards")}</p></div>`,
        mount: (el, api) => {
          const cards = [...el.querySelectorAll(".deck .tc")], counter = el.querySelector(".deck-n b");
          let front = 0, busy = false, timer, auto = true;
          const layout = () => cards.forEach((c, i) => { const d = (i - front + n) % n; c.style.setProperty("--d", d); c.classList.toggle("front", d === 0); });
          const next = () => {
            if (busy) return;
            busy = true;
            const f = cards[front];
            f.classList.add("out");
            api.pulse(.45);
            setTimeout(() => { f.classList.remove("out"); front = (front + 1) % n; layout(); counter.textContent = front + 1; busy = false; }, 430);
          };
          layout();
          const start = setTimeout(() => {
            timer = setInterval(() => { if (!auto || front === n - 1) return clearInterval(timer); next(); }, step);
          }, 1800);
          el.querySelector(".deck").onclick = () => { auto = false; next(); };
          return () => { clearTimeout(start); clearInterval(timer); cards.forEach(c => c.classList.remove("out")); front = 0; layout(); };
        }
      };
    },

    // contagem regressiva: itens listados do melhor para o pior, exibidos do pior para o melhor
    countdown: p => {
      const start = p.startRank ?? 2, step = p.interval || 2600;
      const items = p.items.map((it, j) => ({ ...it, rank: it.rank ?? start + j })).reverse();
      return {
        duration: 900 + items.length * step + 400, glow: -.12,
        html: `<div class="c-count">${kicker(p.kicker)}${p.title ? `<h2 class="a sm" style="--i:1">${rich(p.title)}</h2>` : ""}
          <div class="cd" data-tap>${items.map(it => `<div class="cd-item">
            <div class="cd-ghost">${it.rank}</div><div class="cd-n">${tx("no")} ${it.rank}</div>
            <div class="cd-art">${artHTML({ ...it, name: it.label })}</div>
            <b style="font-size:${sizeFor(it.label, 8, 96)}cqw">${esc(it.label)}</b>${it.sub ? `<small>${esc(it.sub)}</small>` : ""}
            ${it.note ? `<p>${rich(it.note)}</p>` : ""}</div>`).join("")}</div></div>`,
        mount: (el, api) => {
          const c = cycler(el, ".cd-item", step, { delay: 700, onChange: () => api.pulse(.4) });
          el.querySelector(".cd").onclick = c.next;
          return c.stop;
        }
      };
    },

    // o nº 1 revelado em grande estilo
    hero: p => ({
      duration: 9000, glow: .12,
      html: `<div class="c-hero">${kicker(p.kicker)}
        <div class="hero-art"><div class="rays"></div><div class="halo"></div><div class="art">${artHTML({ ...p, name: p.label })}</div>${confetti()}</div>
        <div class="hero-n">${esc(p.rankLabel || tx("no") + " 1")}</div>
        <h1 class="hero-t" style="font-size:${sizeFor(p.label, 13, 120)}cqw">${words(p.label, 12)}</h1>
        ${p.sub ? `<p class="hero-s a" style="--i:16">${esc(p.sub)}</p>` : ""}
        ${(p.stats || []).length ? `<div class="hero-stats">${p.stats.map((s, i) => `<div class="a" style="--i:${18 + i}"><small>${esc(s.label)}</small><b>${esc(fmt(s.value))}</b></div>`).join("")}</div>` : ""}
        ${p.caption ? `<p class="lead a center" style="--i:22">${rich(p.caption)}</p>` : ""}</div>`,
      mount: (el, api) => { const t = setTimeout(() => { api.pulse(1); api.celebrate?.("burst"); }, 1100); return () => clearTimeout(t); }
    }),

    // cartão de embarque para um lugar que resume o período
    place: p => ({
      duration: 10000,
      html: `<div class="c-place">${kicker(p.kicker)}${p.title ? `<h2 class="a sm" style="--i:1">${rich(p.title)}</h2>` : ""}
        <div class="ticket"><div class="tk-main">
          <div class="tk-head"><span>${esc(p.carrier || tx("carrier"))}</span><span>${tx("boarding")}</span></div>
          <div class="tk-route"><div><small>${tx("from")}</small><b>${esc(p.from || year)}</b></div><div class="plane"><span>✈</span></div><div><small>${tx("to")}</small><b>${esc(p.code || String(p.place).replace(/[^A-Za-zÀ-ú]/g, "").slice(0, 3).toUpperCase())}</b></div></div>
          <div class="tk-dest"><div class="tk-dest-t"><small>${tx("destination")}</small><b>${esc(p.place)}</b></div><div class="stamp">${esc(p.stamp || tx("oneWay"))}</div></div>
          ${(p.details || []).length ? `<div class="tk-grid">${p.details.slice(0, 3).map(d => `<div><small>${esc(d.label)}</small><b>${esc(fmt(d.value))}</b></div>`).join("")}</div>` : ""}

        </div><div class="tk-stub"><span>${esc(p.stub || tx("ticket"))}</span><div class="barcode"></div></div></div>
        ${p.description ? `<p class="lead a center" style="--i:24">${rich(p.description)}</p>` : ""}</div>`
    }),

    // duas pontas ligadas por afinidade: você e alguém, você e algo
    connection: p => { const id = "cl" + Math.random().toString(36).slice(2, 8); return {
      duration: 9500,
      html: `<div class="c-conn">${kicker(p.kicker)}${p.title ? `<h2 class="a sm" style="--i:1">${rich(p.title)}</h2>` : ""}
        <div class="conn">
          <svg class="conn-line" viewBox="0 0 100 71"><path id="${id}" d="M18 34 C 36 4, 64 64, 82 34" pathLength="1"/>
            <circle r="1.6"><animateMotion dur="2.4s" repeatCount="indefinite" begin="2s"><mpath href="#${id}"/></animateMotion></circle></svg>
          ${[["l", p.left], ["r", p.right]].map(([k, n]) => `<div class="node ${k}"><div class="ph">${artHTML(n)}</div><div class="nd-lb"><b>${esc(n.name)}</b>${n.sub ? `<small>${esc(n.sub)}</small>` : ""}</div></div>`).join("")}
        </div>
        ${p.match != null ? `<div class="match a" style="--i:12"><b data-num>${esc(fmt(p.match))}</b><span>%</span><small>${esc(p.matchLabel || tx("affinity"))}</small></div>` : ""}
        ${(p.shared || []).length ? `<div class="shared">${p.shared.map((s, i) => `<span class="a" style="--i:${15 + i}">${esc(s)}</span>`).join("")}</div>` : ""}
        ${p.caption ? `<p class="lead a center" style="--i:20">${rich(p.caption)}</p>` : ""}</div>`,
      mount: el => { const n = el.querySelector("[data-num]"); return n && countUp(n, p.match, 1500, 1300); }
    }; },

    // viagem pelos anos (ou meses, temporadas)
    timeMachine: p => {
      const step = p.interval || 2400, n = p.years.length;
      return {
        duration: 900 + n * step + 1200,
        html: `<div class="c-tm">${kicker(p.kicker)}${p.title ? `<h2 class="a sm" style="--i:1">${rich(p.title)}</h2>` : ""}
          <div class="tm-stage">${p.years.map(y => `<div class="tm-item">
            <div class="tm-year" style="font-size:${sizeFor(y.year, 30, 120)}cqw">${esc(y.year)}</div>
            <div class="tm-art">${artHTML({ ...y, name: y.label })}</div>
            <b>${esc(y.label)}</b>${y.sub ? `<small>${esc(y.sub)}</small>` : ""}${y.note ? `<p>${rich(y.note)}</p>` : ""}</div>`).join("")}</div>
          <div class="tm-tabs a" style="--i:3" data-tap>${p.years.map((y, i) => `<button data-k="${i}">${esc(y.tab ?? y.year)}</button>`).join("")}</div></div>`,
        mount: (el, api) => {
          const tabs = [...el.querySelectorAll(".tm-tabs button")];
          const c = cycler(el, ".tm-item", step, { delay: 700, tabs, onChange: () => api.pulse(.35) });
          tabs.forEach((b, i) => (b.onclick = () => c.show(i)));
          return c.stop;
        }
      };
    },

    // evolução ao longo do tempo: peso, seguidores, faturamento, economia
    trend: p => {
      const pts = p.points.map(v => (typeof v === "number" ? { value: v } : v));
      if (p.startLabel) pts[0].label ??= p.startLabel;
      if (p.endLabel) pts.at(-1).label ??= p.endLabel;
      const vals = pts.map(x => x.value).concat(p.goal ? [p.goal.value] : []);
      let lo = Math.min(...vals), hi = Math.max(...vals);
      const pad = (hi - lo) * .14 || 1; lo -= pad; hi += pad;
      const W = 300, H = 200, X = i => 8 + i * (W - 16) / Math.max(pts.length - 1, 1), Y = v => H - 10 - (v - lo) / (hi - lo) * (H - 28);
      const xy = pts.map((x, i) => [X(i), Y(x.value)]);
      let d = `M${xy[0][0].toFixed(1)},${xy[0][1].toFixed(1)}`;
      for (let i = 0; i < xy.length - 1; i++) {
        const a = xy[i - 1] || xy[i], b = xy[i], c = xy[i + 1], e = xy[i + 2] || c;
        d += ` C${(b[0] + (c[0] - a[0]) / 6).toFixed(1)},${(b[1] + (c[1] - a[1]) / 6).toFixed(1)} ${(c[0] - (e[0] - b[0]) / 6).toFixed(1)},${(c[1] - (e[1] - b[1]) / 6).toFixed(1)} ${c[0].toFixed(1)},${c[1].toFixed(1)}`;
      }
      const area = `${d} L${xy.at(-1)[0].toFixed(1)},${H} L${xy[0][0].toFixed(1)},${H} Z`;
      const first = pts[0], last = pts.at(-1), diff = last.value - first.value;
      const dec = Math.max(...vals.map(v => (String(v).split(".")[1] || "").length));
      const nfd = new Intl.NumberFormat(locale, { minimumFractionDigits: dec, maximumFractionDigits: dec });
      const unit = p.unit ? " " + p.unit : "";
      const delta = p.delta ?? `${diff > 0 ? "+" : diff < 0 ? "−" : ""}${nfd.format(Math.abs(diff))}${unit}`;
      const at = ([x, y]) => `left:${(x / W * 100).toFixed(2)}%;top:${(y / H * 100).toFixed(2)}%`;
      const side = ([, y]) => (y < H * .3 ? "dn" : "");
      const gid = "tg" + Math.random().toString(36).slice(2, 8);
      return {
        duration: 9500,
        html: `<div class="c-trend">${kicker(p.kicker)}${p.title ? `<h2 class="a sm" style="--i:1">${rich(p.title)}</h2>` : ""}
          <div class="tr-delta a" style="--i:2">${esc(delta)}</div>${p.deltaLabel ? `<p class="tr-dl a" style="--i:3">${rich(p.deltaLabel)}</p>` : ""}
          <div class="trend"><svg viewBox="0 0 ${W} ${H}" preserveAspectRatio="none">
            <defs><linearGradient id="${gid}" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="var(--accent2)" stop-opacity=".5"/><stop offset="1" stop-color="var(--accent)" stop-opacity="0"/></linearGradient></defs>
            ${p.goal ? `<line class="tr-goal" x1="0" x2="${W}" y1="${Y(p.goal.value).toFixed(1)}" y2="${Y(p.goal.value).toFixed(1)}"/>` : ""}
            <path class="tr-area" d="${area}" fill="url(#${gid})"/><path class="tr-line" d="${d}" pathLength="1"/></svg>
            ${p.goal ? `<span class="tr-goal-l" style="top:${(Y(p.goal.value) / H * 100).toFixed(2)}%">${esc(p.goal.label || tx("goal"))} · ${esc(nfd.format(p.goal.value))}${esc(unit)}</span>` : ""}
            <i class="tr-dot s" style="${at(xy[0])}"></i><i class="tr-dot e" style="${at(xy.at(-1))}"></i>
            <span class="tr-lb s ${side(xy[0])}" style="${at(xy[0])}"><b>${esc(nfd.format(first.value))}</b>${esc(first.label || "")}</span>
            <span class="tr-lb e ${side(xy.at(-1))}" style="${at(xy.at(-1))}"><b>${esc(nfd.format(last.value))}</b>${esc(last.label || "")}</span>
          </div>
          ${p.caption ? `<p class="lead a" style="--i:24">${rich(p.caption)}</p>` : ""}</div>`,
        mount: (el, api) => { const t = setTimeout(() => api.pulse(.7), 3000); return () => clearTimeout(t); }
      };
    },

    // cartão fidelidade: quantas vezes no mesmo lugar (restaurante, academia, oficina, cinema)
    stamps: p => {
      const n = p.count, slots = p.slots ?? Math.min(40, Math.max(10, Math.ceil(n / 5) * 5));
      const per = p.per ?? Math.max(1, Math.ceil(n / slots)), filled = Math.min(slots, Math.ceil(n / per));
      const cols = slots <= 10 ? 5 : slots <= 30 ? 6 : 8, step = Math.min(110, 2600 / filled);
      return {
        duration: 1600 + filled * step + 4800,
        html: `<div class="c-stamps">${kicker(p.kicker)}${p.title ? `<h2 class="a sm" style="--i:1">${rich(p.title)}</h2>` : ""}
          <div class="loyal" style="--st:${step}ms">
            <div class="ly-head"><div class="ly-logo${p.object && OBJECTS[p.object] ? " has-obj" : ""}${p.brand && BRANDS[p.brand] ? " has-brand" : ""}" style="${p.brand && BRANDS[p.brand] ? `background:#${BRANDS[p.brand][1]}` : ""}">${p.object && OBJECTS[p.object] ? objImg(p.object, "ly-obj") : p.brand ? brandSVG(p.brand, "ly-ic") : iconSVG(p.icon || "star", "ly-ic")}</div>
              <div><small>${esc(p.cardLabel || tx("loyalty"))}</small><b>${esc(p.place)}</b></div></div>
            <div class="ly-grid" style="--cols:${cols}">${Array.from({ length: slots }, (_, i) => `<i class="${i < filled ? "on" : ""}${i === filled - 1 ? " last" : ""}" style="--k:${i};--r:${(hash(p.place + i) % 36) - 18}deg">${i < filled ? iconSVG(p.icon || "star", "st") : ""}</i>`).join("")}</div>
            <div class="ly-foot"><span>${per > 1 ? `${tx("eachStamp")} ${per} ${esc(p.unit || tx("orders"))}` : esc(p.since || "")}</span><b><span data-num>${fmt(n)}</span> ${esc(p.unit || tx("orders"))}</b></div>
          </div>${p.caption ? `<p class="lead a center" style="--i:${Math.min(30, 10 + filled / 2) | 0}">${rich(p.caption)}</p>` : ""}</div>`,
        mount: el => countUp(el.querySelector("[data-num]"), n, filled * step + 300, 1000)
      };
    },

    // contagem visual: cada vez vira um ícone (o prato favorito 24 vezes, 3 trocas de óleo)
    tally: p => {
      const per = p.per ?? Math.max(1, Math.ceil(p.value / 60)), count = Math.ceil(p.value / per);
      const cols = count <= 6 ? 3 : count <= 16 ? 4 : count <= 36 ? 6 : count <= 70 ? 8 : 10, step = Math.min(90, 2400 / count);
      const numSize = sizeFor(fmt(p.value), 22, 110);
      return {
        duration: 1400 + count * step + 5000,
        html: `<div class="c-tally">${kicker(p.kicker)}${p.title ? `<h2 class="a sm" style="--i:1">${rich(p.title)}</h2>` : ""}
          <div class="tl-head a" style="--i:2"><b data-num style="font-size:${numSize}cqw">${fmt(p.value)}</b><span>${rich(p.unit || tx("times"))}</span></div>
          <div class="tally" style="--cols:${cols};--st:${step}ms">${Array.from({ length: count }, (_, i) => `<i style="--k:${i}">${p.object && OBJECTS[p.object] ? objImg(p.object, "tl-obj") : iconSVG(p.icon || "star", "tl-ic")}</i>`).join("")}</div>
          ${per > 1 ? `<p class="tl-per a" style="--i:4">${tx("eachIcon")} ${per}</p>` : ""}
          ${p.caption ? `<p class="lead a" style="--i:${Math.min(30, 8 + count / 3) | 0}">${rich(p.caption)}</p>` : ""}</div>`,
        mount: el => countUp(el.querySelector("[data-num]"), p.value, count * step + 300, 700)
      };
    },

    // painel de recordes do período
    records: p => ({
      duration: 4000 + p.items.length * 1300,
      html: `<div class="c-recs">${kicker(p.kicker || tx("records"))}${p.title ? `<h2 class="a sm" style="--i:1">${rich(p.title)}</h2>` : ""}
        <div class="recs">${p.items.map((r, i) => `<div class="rec" style="--k:${i}"><div class="rc-ic${r.object && OBJECTS[r.object] ? " has-obj" : ""}">${r.object && OBJECTS[r.object] ? objImg(r.object, "rc-obj") : r.brand ? brandSVG(r.brand, "rc-svg") : iconSVG(r.icon || "trophy", "rc-svg")}</div>
          <div class="rc-t"><small>${esc(r.label)}</small><b>${esc(fmt(r.value))}</b>${r.sub ? `<span>${rich(r.sub)}</span>` : ""}</div></div>`).join("")}</div>
        ${p.caption ? `<p class="lead a" style="--i:${p.items.length * 4 + 6}">${rich(p.caption)}</p>` : ""}</div>`
    }),

    // mapa de pontos: cidades, viagens, de onde são os clientes ou seguidores
    map: p => {
      const M = window.RETRO_MAP, pins = p.pins || [];
      const REG = { brasil: [-75, -34.5, -33, 6], "américa do sul": [-82, -56, -34, 13], americas: [-125, -56, -34, 60], europa: [-12, 35, 32, 62], mundo: [-170, -56, 190, 78] };
      let [x0, s0, x1, n0] = REG[String(p.region || "").toLowerCase()] || (() => {
        const lons = pins.map(q => q.lon), lats = pins.map(q => q.lat);
        const cx = (Math.min(...lons) + Math.max(...lons)) / 2, cy = (Math.min(...lats) + Math.max(...lats)) / 2;
        const span = Math.max(22, (Math.max(...lons) - Math.min(...lons)) * 1.35, (Math.max(...lats) - Math.min(...lats)) * 1.35);
        return [cx - span / 2, cy - span / 2, cx + span / 2, cy + span / 2];
      })();
      const W = x1 - x0, H = n0 - s0, X = lon => lon, Y = lat => -lat;
      const rr = M.step * .34; let land = "";
      for (let k = 0; k < M.dots.length; k += 2) {
        const lon = M.left + M.dots[k] * M.step + M.step / 2, lat = M.top - M.dots[k + 1] * M.step - M.step / 2;
        if (lon < x0 - 2 || lon > x1 + 2 || lat < s0 - 2 || lat > n0 + 2) continue;
        land += `M${(lon - rr).toFixed(2)} ${(-lat).toFixed(2)}a${rr} ${rr} 0 1 0 ${2 * rr} 0a${rr} ${rr} 0 1 0 ${-2 * rr} 0`;
      }
      const vmax = Math.max(1, ...pins.map(q => q.value || 0)), u = W / 100;
      const rad = q => u * (1.1 + (q.value ? 2.2 * Math.sqrt(q.value / vmax) : 1));
      const hub = p.route === "hub", routeOn = p.route === true || p.route === "path" || hub;
      const arcs = !routeOn ? "" : pins.slice(1).map((q, i) => {
        const a0 = hub ? pins[0] : pins[i], [ax, ay, bx, by] = [X(a0.lon), Y(a0.lat), X(q.lon), Y(q.lat)];
        const dx = bx - ax, dy = by - ay, dist = Math.hypot(dx, dy), mx = (ax + bx) / 2 - dy * .25, my = (ay + by) / 2 - Math.abs(dx) * .25 - dist * .08;
        return `<path d="M${ax.toFixed(2)} ${ay.toFixed(2)} Q${mx.toFixed(2)} ${my.toFixed(2)} ${bx.toFixed(2)} ${by.toFixed(2)}" pathLength="1" style="--k:${i};stroke-width:${(u * .45).toFixed(3)}"/>`;
      }).join("");
      // rótulos sem colisão: tenta acima, abaixo, direita, esquerda; senão só o nome; senão só o pino
      const MW = 84, MH = 84 * H / W, boxes = [], place = [];
      const pinsCq = pins.map(q => [(X(q.lon) - x0) / W * MW, (Y(q.lat) + n0) / H * MH]);
      pinsCq.forEach(([px, py]) => boxes.push([px - 1.6, py - 1.6, 3.2, 3.2]));
      const hit = (b) => b[0] < 0 || b[1] < 0 || b[0] + b[2] > MW || b[1] + b[3] > MH + 6 || boxes.some(o => b[0] < o[0] + o[2] && o[0] < b[0] + b[2] && b[1] < o[1] + o[3] && o[1] < b[1] + b[3]);
      const order = pins.map((q, i) => i).sort((a, b) => (hub && a === 0 ? -1 : hub && b === 0 ? 1 : (pins[b].value || 0) - (pins[a].value || 0)));
      order.forEach(i => { const q = pins[i];
        const [px, py] = pinsCq[i], name = String(q.label || q.city);
        for (const withNote of q.note ? [true, false] : [false]) {
          const w = Math.max(name.length * 2.05, withNote ? String(q.note).length * 1.4 : 0) + 1, h = withNote ? 7 : 4.2;
          const cand = [[px - w / 2, py - h - 2.4, 0], [px - w / 2, py + 2.4, 0], [px + 2.6, py - h / 2, 0], [px - 2.6 - w, py - h / 2, 0]];
          for (const d of [8, 14]) for (const [dx, dy] of [[1, 0], [-1, 0], [0, 1], [0, -1], [.7, .7], [-.7, .7], [.7, -.7], [-.7, -.7]])
            cand.push([px + dx * d - (dx < 0 ? w : dx > 0 ? 0 : w / 2), py + dy * d - (dy < 0 ? h : dy > 0 ? 0 : h / 2), 1]);
          const ok = cand.find(c => !hit([c[0], c[1], w, h]));
          if (ok) {
            boxes.push([ok[0], ok[1], w, h]);
            // linha-guia do pino até a borda mais próxima do rótulo
            const lx = Math.max(ok[0], Math.min(px, ok[0] + w)), ly = Math.max(ok[1], Math.min(py, ok[1] + h));
            place[i] = { x: ok[0], y: ok[1], w, note: withNote, lead: ok[2] ? { x: px, y: py, len: Math.hypot(lx - px, ly - py), ang: Math.atan2(ly - py, lx - px) * 180 / Math.PI } : null };
            return;
          }
        }
        place[i] = null;
      });
      return {
        duration: 3200 + pins.length * 700 + 3500, glow: -.15,
        html: `<div class="c-map">${kicker(p.kicker)}${p.title ? `<h2 class="a sm" style="--i:1">${rich(p.title)}</h2>` : ""}
          <div class="map" style="aspect-ratio:${(W / H).toFixed(4)}">
            <svg viewBox="${x0} ${-n0} ${W} ${H}" preserveAspectRatio="none"><path class="land" d="${land}"/><g class="routes">${arcs}</g>
              ${pins.map((q, i) => `<circle class="pin${i === 0 && hub ? " home" : ""}" cx="${X(q.lon)}" cy="${Y(q.lat)}" r="${rad(q).toFixed(3)}" style="--k:${i}"/>`).join("")}</svg>
            ${place.map((pl, i) => pl && pl.lead ? `<i class="pin-lead" style="left:${pl.lead.x.toFixed(2)}cqw;top:${pl.lead.y.toFixed(2)}cqw;width:${Math.max(0, pl.lead.len - 1.2).toFixed(2)}cqw;transform:rotate(${pl.lead.ang.toFixed(1)}deg) translateX(1.2cqw);--k:${i}"></i>` : "").join("")}
            ${pins.map((q, i) => place[i] ? `<div class="pin-lb" style="left:${place[i].x.toFixed(2)}cqw;top:${place[i].y.toFixed(2)}cqw;width:${place[i].w.toFixed(2)}cqw;--k:${i}"><b>${esc(q.label || q.city)}</b>${place[i].note ? `<span>${rich(q.note)}</span>` : ""}</div>` : "").join("")}
          </div>
          ${p.caption ? `<p class="lead a" style="--i:${8 + pins.length * 2}">${rich(p.caption)}</p>` : ""}</div>`
      };
    },

    // mascote: personagem animado (Rive ou objeto 3D animado) com balões de fala
    mascot: p => {
      const lines = p.say || [];
      return {
        duration: 2400 + lines.length * 2300 + 2000,
        html: `<div class="c-mascot">${kicker(p.kicker)}${p.title ? `<h2 class="a sm" style="--i:1">${rich(p.title)}</h2>` : ""}
          <div class="mc-art">${artHTML({ ...p, name: p.name || p.title || "mascote" })}</div>
          <div class="bubbles">${lines.map((l, i) => `<p class="bub${i % 2 ? " alt" : ""}" style="--k:${i}">${rich(l)}</p>`).join("")}</div>
          ${p.caption ? `<p class="lead a center" style="--i:${8 + lines.length * 4}">${rich(p.caption)}</p>` : ""}</div>`
      };
    },

    eras: p => ({
      html: `<div>${kicker(p.kicker)}<h2 class="a" style="--i:1">${rich(p.title)}</h2><ol class="eras">${p.eras.map((e, i) => `
        <li class="a" style="--i:${i * 5 + 4}"><span class="when">${esc(e.period)}</span><b>${esc(e.name)}</b>${e.detail ? `<p>${rich(e.detail)}</p>` : ""}</li>`).join("")}</ol></div>`
    }),

    versus: p => ({
      html: `<div>${kicker(p.kicker)}${p.title ? `<h2 class="a" style="--i:1">${rich(p.title)}</h2>` : ""}
        <div class="vs-head a" style="--i:2"><span>${esc(p.left)}</span><i>vs</i><span>${esc(p.right)}</span></div>
        <div class="vs">${p.metrics.map((m, i) => `<div class="vs-row a" style="--i:${i * 2 + 4};--p:${(100 * m.left / ((m.left + m.right) || 1)).toFixed(1)}%">
          <div class="top"><span>${esc(m.leftText ?? fmt(m.left))}</span><small>${esc(m.label)}</small><span>${esc(m.rightText ?? fmt(m.right))}</span></div>
          <div class="vs-bar"><i></i><u></u></div></div>`).join("")}</div></div>`
    }),

    // abertura de capítulo: organiza retros longas (temas amplos) em partes com número grande
    chapter: p => {
      const num = p.number ?? (story.scenes.filter(x => x.type === "chapter").indexOf(p) + 1);
      return {
        duration: p.duration || 5200, glow: .1,
        html: `<div class="c-chap">${kicker(p.kicker || tx("chapter"))}
          <div class="ch-num" aria-hidden="true">${String(num).padStart(2, "0")}</div>
          ${p.object || p.brand || p.icon ? `<div class="ch-art a" style="--i:3">${p.brand && BRANDS[p.brand] ? brandSVG(p.brand, "ch-b") : p.object && OBJECTS[p.object] ? objImg(p.object, "ch-o") : iconSVG(p.icon, "ch-b")}</div>` : ""}
          <h1 class="ch-t" style="font-size:${sizeFor(String(p.title).split(/\s+/).reduce((m, w) => (w.length > m.length ? w : m), ""), 15, 100)}cqw">${words(p.title, 4)}</h1>
          ${p.subtitle ? `<p class="lead a" style="--i:9">${rich(p.subtitle)}</p>` : ""}
          ${(p.items || []).length ? `<div class="ch-items">${p.items.map((t, i) => `<span class="a" style="--i:${11 + i}">${esc(t)}</span>`).join("")}</div>` : ""}</div>`
      };
    },

    // mural de manchetes: recortes de jornal que caem um a um (temas públicos, notícias do ano)
    headlines: p => {
      const items = p.items.slice(0, 7), step = p.interval || 900;
      return {
        duration: 2200 + items.length * step + 6000,
        html: `<div class="c-heads">${kicker(p.kicker)}${p.title ? `<h2 class="a sm" style="--i:1">${rich(p.title)}</h2>` : ""}
          <div class="hd-wall" style="--st:${step}ms">${items.map((h, i) => `<article class="hd${h.tone ? " t-" + esc(h.tone) : ""}" style="--k:${i};--r:${((i % 2 ? 1 : -1) * (0.6 + (i * 37 % 10) / 10)).toFixed(2)}deg;--x:${(i % 2 ? 1 : -1) * 2.2}cqw">
            <header>${h.brand ? brandSVG(h.brand, "hd-b") : h.icon ? iconSVG(h.icon, "hd-b") : ""}<span>${esc(h.outlet || "")}</span><time>${esc(h.date || "")}</time></header>
            <h3>${rich(h.text)}</h3></article>`).join("")}</div>
          ${p.caption ? `<p class="lead a" style="--i:${items.length * 2 + 8}">${rich(p.caption)}</p>` : ""}</div>`,
        mount: (el, api) => { const ts = items.map((_, i) => setTimeout(() => api.pulse(.25), 600 + i * step)); return () => ts.forEach(clearTimeout); }
      };
    },

    // citações: frases curtas de pessoas públicas, uma por vez, com autor e contexto
    quotes: p => {
      const step = p.interval || 4200;
      const av = q => q.brand && BRANDS[q.brand] ? `<span class="q-av has-brand" style="background:#${BRANDS[q.brand][1]}">${brandSVG(q.brand, "q-b")}</span>`
        : q.object && OBJECTS[q.object] ? `<span class="q-av has-obj">${objImg(q.object, "q-o")}</span>`
        : `<span class="q-av">${esc(String(q.author || "?").split(/\s+/).map(w => w[0]).slice(0, 2).join(""))}</span>`;
      return {
        duration: 900 + p.items.length * step + 600, glow: -.08,
        html: `<div class="c-quotes">${kicker(p.kicker)}${p.title ? `<h2 class="a sm" style="--i:1">${rich(p.title)}</h2>` : ""}
          <div class="qs" data-tap>${p.items.map(q => `<figure class="q"><div class="q-mark">“</div>
            <blockquote style="font-size:${Math.max(5.6, Math.min(9.5, 560 / Math.max(String(q.text).length, 1))).toFixed(2)}cqw">${rich(q.text)}</blockquote>
            <figcaption>${av(q)}<span><b>${esc(q.author)}</b>${q.role ? `<small>${esc(q.role)}</small>` : ""}</span></figcaption>
            ${q.context ? `<p class="q-ctx">${rich(q.context)}</p>` : ""}</figure>`).join("")}</div>
          <div class="q-dots a" style="--i:3">${p.items.map(() => "<i></i>").join("")}</div></div>`,
        mount: (el, api) => {
          const c = cycler(el, ".q", step, { delay: 600, tabs: [...el.querySelectorAll(".q-dots i")], onChange: () => api.pulse(.3) });
          el.querySelector(".qs").onclick = c.next;
          return c.stop;
        }
      };
    },

    // o ano em 12 meses: um mosaico que acende mês a mês, com o fato de cada um
    months: p => {
      const ms = p.months.slice(0, 12), step = p.interval || 1500;
      return {
        duration: 1200 + ms.length * step + 3500,
        html: `<div class="c-months">${kicker(p.kicker)}${p.title ? `<h2 class="a sm" style="--i:1">${rich(p.title)}</h2>` : ""}
          <div class="mo-grid" data-tap>${ms.map((m, i) => `<button class="mo" style="--k:${i}">
            <span class="mo-m">${esc(m.month)}</span>
            <span class="mo-art">${m.brand && BRANDS[m.brand] ? brandSVG(m.brand, "mo-b") : m.object && OBJECTS[m.object] ? objImg(m.object, "mo-o") : iconSVG(m.icon || "sparkles", "mo-b")}</span>
            <b>${esc(m.label)}</b></button>`).join("")}</div>
          <div class="mo-note">${ms.map(m => `<p>${rich(m.note || "")}</p>`).join("")}</div></div>`,
        mount: (el, api) => {
          const notes = [...el.querySelectorAll(".mo-note p")], tiles = [...el.querySelectorAll(".mo")];
          const c = cycler(el, ".mo", step, { delay: 900, onChange: k => { notes.forEach((n, i) => n.classList.toggle("on", i === k)); api.pulse(.2); } });
          tiles.forEach((t, i) => (t.onclick = () => c.show(i)));
          return () => { c.stop(); notes.forEach(n => n.classList.remove("on")); };
        }
      };
    },

    receipt: p => ({
      duration: 9000,
      html: `<div class="c-receipt">${kicker(p.kicker)}<div class="slot"><div class="paper">
        <h4>${esc(p.title)}</h4><div class="sub">${esc(p.subtitle || story.period || "")}</div><hr>
        ${p.lines.map(l => `<div class="l"><span>${esc(l.label)}</span><span>${esc(fmt(l.value))}</span></div>`).join("")}
        ${p.total ? `<hr><div class="l tot"><span>${esc(p.total.label)}</span><span>${esc(fmt(p.total.value))}</span></div>` : ""}
        <div class="barcode"></div>${p.footer ? `<div class="foot">${esc(p.footer)}</div>` : ""}</div></div></div>`
    }),

    quote: p => ({
      html: `<div>${kicker(p.kicker)}<div class="big-word" style="font-size:${sizeFor(String(p.text).split(/\s+/).reduce((m, w) => (w.length > m.length ? w : m), ""), 17, 92)}cqw">${(() => { let i = 0; return String(p.text).split(/\s+/).map(w => `<span class="bw">${[...w].map(c => `<span style="--i:${i++}">${esc(c)}</span>`).join("")}</span>`).join(" "); })()}</div>
        ${p.caption ? `<p class="lead a" style="--i:${p.text.length + 6}">${rich(p.caption)}</p>` : ""}</div>`
    }),

    summary: p => ({
      duration: 12000, glow: .2,
      html: `<div class="sum a">${kicker(p.kicker || story.period)}<h2>${rich(p.title || story.title)}</h2>
        <div class="grid">${p.stats.map((s, i) => `<div class="a" style="--i:${i + 3}"><small>${esc(s.label)}</small><b>${esc(fmt(s.value))}</b></div>`).join("")}</div>
        ${p.tagline ? `<p class="tag a" style="--i:${p.stats.length + 4}">${esc(p.tagline)}</p>` : ""}
        <footer><span>${tx("madeWith")}</span><button class="again" data-stop data-again>${tx("again")}</button></footer></div>`,
      mount: (el, api) => { const t = setTimeout(() => api.celebrate?.("sides"), 900); return () => clearTimeout(t); }
    })
  };

  // ---------- palco ----------
  const baseHue = story.theme?.hue ?? hash(story.title || "retro") % 360;
  const scenes = story.scenes.filter(s => R[s.type]);
  const root = document.getElementById("retro");
  root.innerHTML = `<div class="stage"><canvas class="bg"></canvas><div class="veil"></div><div class="grain"></div>
    <div class="prog">${scenes.map(() => "<i><b></b></i>").join("")}</div>
    ${story.mock ? `<div class="badge">${tx("sample")}</div>` : story.asOf ? `<div class="badge">${tx("asOf")} ${esc(story.asOf)}</div>` : ""}
    ${scenes.map((s, i) => `<section class="scene s-${s.type}" data-i="${i}"></section>`).join("")}
    <button class="why" data-stop hidden>${tx("why")}</button>
    <div class="sheet" data-stop><b>${tx("receipt")}</b><span></span></div></div>`;
  const stage = root.firstElementChild;
  if (EXPORT) stage.classList.add("export");
  if (/[?&]g=1\b/.test(location.search)) stage.insertAdjacentHTML("beforeend", `<a class="home" href="index.html" data-stop>${tx("gallery")}</a>`);
  // ---------- navegação: a pessoa conduz; avançar sozinho é opcional ----------
  let auto = EXPORT || story.theme?.autoplay === true;
  const TYPE_NAMES = {
    pt: { cover: "abertura", bigNumber: "número", topList: "ranking", guess: "chute", clock: "relógio", heatmap: "calendário", card: "carta", persona: "persona",
      deck: "cartas", countdown: "contagem", hero: "nº 1", place: "lugar", connection: "conexão", timeMachine: "tempo", trend: "evolução", stamps: "fidelidade",
      tally: "contagem", records: "recordes", map: "mapa", mascot: "mascote", eras: "fases", versus: "duelo", chapter: "capítulo", headlines: "manchetes", quotes: "citações", months: "meses", receipt: "recibo", quote: "frase", summary: "resumo" },
    en: { cover: "intro", bigNumber: "number", topList: "ranking", guess: "guess", clock: "clock", heatmap: "calendar", card: "card", persona: "persona",
      deck: "cards", countdown: "countdown", hero: "no. 1", place: "place", connection: "connection", timeMachine: "time", trend: "trend", stamps: "loyalty",
      tally: "tally", records: "records", map: "map", mascot: "mascot", eras: "eras", versus: "versus", chapter: "chapter", headlines: "headlines", quotes: "quotes", months: "months", receipt: "receipt", quote: "quote", summary: "summary" }
  };
  const TYPE_PT = TYPE_NAMES[LANG];
  const plain = t => String(t ?? "").replace(/\*/g, "");
  const labelOf = s => plain(s.title || s.question || s.label || s.place || s.text || s.kicker || story.title);
  const SVG = d => `<svg viewBox="0 0 24 24" aria-hidden="true"><path d="${d}"/></svg>`;
  const I = { info: `<svg viewBox="0 0 24 24" aria-hidden="true"><circle cx="12" cy="12" r="9"/><path d="M12 11v6M12 7.5h.01"/></svg>`, prev: SVG("M15 5l-7 7 7 7"), next: SVG("M9 5l7 7-7 7"), menu: SVG("M4 7h16M4 12h16M4 17h10"), play: SVG("M8 5l11 7-11 7z"), pause: SVG("M8 5v14M16 5v14"), x: SVG("M6 6l12 12M18 6L6 18") };
  if (!EXPORT) {
    stage.insertAdjacentHTML("beforeend", `
      <div class="ctrl" data-stop>
        <button class="c-prev" aria-label="${tx("prev")}">${I.prev}</button>
        <button class="c-menu" aria-label="${tx("index")}">${I.menu}<span class="nav-count">1 / ${scenes.length}</span></button>
        <button class="c-auto" aria-label="${tx("autoplay")}">${I.play}</button>
        <button class="c-why" aria-label="${tx("why")}" title="${tx("why")}" hidden>${I.info}</button>
        <button class="c-next" aria-label="${tx("next")}"><span class="c-go">${tx("cont")}</span>${I.next}</button>
      </div>
      <div class="menu" data-stop><div class="mn-head"><b>${esc(story.title || "Retro")}</b><button class="mn-x" aria-label="${tx("close")}">${I.x}</button></div>
        <ol>${scenes.map((s, i) => `<li${s.type === "chapter" ? ' class="mn-ch"' : ""}><button data-go="${i}"><span class="mn-n">${i + 1}</span><span class="mn-t">${esc(labelOf(s))}</span><small>${TYPE_PT[s.type] || s.type}</small></button></li>`).join("")}</ol></div>`);
    root.insertAdjacentHTML("beforeend", `<button class="side side-prev" aria-label="${tx("prev")}">${I.prev}</button><button class="side side-next" aria-label="${tx("next")}">${I.next}</button>`);
  }
  const els = [...stage.querySelectorAll(".scene")];
  const fills = [...stage.querySelectorAll(".prog b")];
  const why = stage.querySelector(".why"), sheet = stage.querySelector(".sheet");
  const built = scenes.map((s, i) => { const r = R[s.type](s, i); els[i].innerHTML = r.html; return r; });

  let idx = -1, elapsed = 0, dur = 7000, waiting = false, held = false, cleanup = null;
  let hue = baseHue, hueTo = baseHue, energy = 1, glow = 0, glowTo = 0;
  const sceneHue = i => scenes[i].hue ?? (baseHue + 32 * Math.sin(i * 1.9) + 360) % 360;
  const api = {
    resume: ms => { waiting = false; elapsed = 0; dur = ms; },
    pulse: e => { energy = Math.max(energy, e); }
  };

  // ---------- movimento: transições de cena, texto, confete (GSAP + canvas-confetti, com reserva em CSS) ----------
  const G = window.gsap;
  if (G) { [window.SplitText, window.ScrambleTextPlugin, window.DrawSVGPlugin, window.CustomEase].forEach(p => p && G.registerPlugin(p)); G.ticker.lagSmoothing(0); stage.classList.add("gs"); }
  const hsl2hex = (h, s, l) => { s /= 100; l /= 100; const k = n => (n + h / 30) % 12, a = s * Math.min(l, 1 - l), f = n => l - a * Math.max(-1, Math.min(k(n) - 3, 9 - k(n), 1)); return "#" + [f(0), f(8), f(4)].map(x => Math.round(x * 255).toString(16).padStart(2, "0")).join(""); };
  const palette = () => { const h = parseFloat(stage.style.getPropertyValue("--h")) || baseHue; return [hsl2hex(h, 100, 72), hsl2hex((h + 55) % 360, 100, 70), "#ffffff", hsl2hex((h + 120) % 360, 100, 72)]; };
  const fxCanvas = document.createElement("canvas");
  fxCanvas.className = "fx-canvas";
  stage.append(fxCanvas);
  const shoot = window.confetti?.create ? window.confetti.create(fxCanvas, { resize: true, useWorker: false }) : null;
  const celebrate = (kind = "burst") => {
    if (!shoot || still) return;
    const colors = palette();
    if (kind === "burst") {
      shoot({ particleCount: 90, spread: 75, startVelocity: 42, origin: { y: .42 }, colors, scalar: 1.05, ticks: 240, gravity: .9 });
      setTimeout(() => shoot({ particleCount: 40, spread: 120, startVelocity: 30, origin: { y: .42 }, colors, shapes: ["star"], scalar: 1.3, ticks: 260 }), 180);
    } else if (kind === "sides") {
      [0, 1].forEach(s => shoot({ particleCount: 55, angle: s ? 120 : 60, spread: 55, startVelocity: 55, origin: { x: s, y: .72 }, colors, ticks: 260 }));
    } else if (kind === "pop") {
      shoot({ particleCount: 36, spread: 60, startVelocity: 28, origin: { y: .6 }, colors, scalar: .9, ticks: 160 });
    }
  };
  api.celebrate = celebrate;

  let tapX = 50, tapY = 50;
  stage.addEventListener("pointerdown", e => { const r = stage.getBoundingClientRect(); tapX = (e.clientX - r.left) / r.width * 100; tapY = (e.clientY - r.top) / r.height * 100; }, true);

  const TRANSITIONS = {
    fade: (to, from) => [G.fromTo(to, { opacity: 0 }, { opacity: 1, duration: .55, ease: "power1.out" }), from && G.to(from, { opacity: 0, duration: .45 })],
    flow: (to, from, d) => [
      G.fromTo(to, { opacity: 0, y: 70 * d, scale: 1.05, filter: "blur(12px)" }, { opacity: 1, y: 0, scale: 1, filter: "blur(0px)", duration: 1, ease: "expo.out" }),
      from && G.to(from, { opacity: 0, y: -40 * d, scale: .94, filter: "blur(10px)", duration: .55, ease: "power2.in" })],
    zoom: (to, from) => [
      G.fromTo(to, { opacity: 0, scale: 1.4, filter: "blur(16px)" }, { opacity: 1, scale: 1, filter: "blur(0px)", duration: 1.05, ease: "expo.out" }),
      from && G.to(from, { opacity: 0, scale: .75, filter: "blur(8px)", duration: .6, ease: "power2.in" })],
    iris: (to, from) => [
      G.fromTo(to, { clipPath: `circle(0% at ${tapX}% ${tapY}%)` }, { clipPath: `circle(150% at ${tapX}% ${tapY}%)`, duration: 1.1, ease: "expo.inOut" }),
      from && G.to(from, { scale: .88, opacity: 0, filter: "blur(6px)", duration: .8, ease: "power2.in" })],
    wipe: (to, from, d) => [
      G.fromTo(to, { clipPath: d > 0 ? "polygon(85% 0%, 100% 0%, 100% 100%, 100% 100%)" : "polygon(0% 0%, 15% 0%, 0% 100%, 0% 100%)" },
        { clipPath: d > 0 ? "polygon(-30% 0%, 100% 0%, 100% 100%, 0% 100%)" : "polygon(0% 0%, 130% 0%, 100% 100%, 0% 100%)", duration: 1, ease: "expo.inOut" }),
      G.fromTo(to, { xPercent: 12 * d }, { xPercent: 0, duration: 1.1, ease: "expo.out" }),
      from && G.to(from, { xPercent: -20 * d, opacity: .4, duration: .95, ease: "expo.inOut" })],
    cube: (to, from, d) => [
      G.fromTo(to, { xPercent: 100 * d, rotationY: 90 * d, transformOrigin: d > 0 ? "0% 50%" : "100% 50%" }, { xPercent: 0, rotationY: 0, duration: .9, ease: "power3.inOut" }),
      from && G.to(from, { xPercent: -100 * d, rotationY: -90 * d, transformOrigin: d > 0 ? "100% 50%" : "0% 50%", duration: .9, ease: "power3.inOut" })],
    glitch: (to, from) => {
      const tl = G.timeline();
      tl.fromTo(to, { opacity: 0 }, { opacity: 1, duration: .05 })
        .to(to, { x: -14, skewX: 18, filter: "hue-rotate(90deg) contrast(1.8) saturate(2)", duration: .06 })
        .to(to, { x: 10, skewX: -8, clipPath: "inset(30% 0 40% 0)", duration: .06 })
        .to(to, { x: -4, skewX: 3, clipPath: "inset(0% 0 0% 0)", filter: "hue-rotate(-40deg) contrast(1.3)", duration: .06 })
        .to(to, { x: 0, skewX: 0, filter: "none", duration: .12 });
      return [tl, from && G.to(from, { opacity: 0, duration: .12 })];
    }
  };
  const TEXT = {
    split: t => G.from(t.chars, { yPercent: 115, rotate: 6, opacity: 0, duration: .9, ease: "expo.out", stagger: .022 }),
    blur: t => G.from(t.chars, { opacity: 0, filter: "blur(14px)", scale: 1.5, duration: 1, ease: "power3.out", stagger: { each: .025, from: "random" } }),
    wave: t => G.from(t.chars, { yPercent: 80, rotationX: -90, opacity: 0, transformOrigin: "50% 50% -20px", duration: .8, ease: "back.out(2.2)", stagger: .03 }),
    focus: t => G.from(t.words, { opacity: 0, letterSpacing: ".4em", filter: "blur(10px)", duration: 1.2, ease: "expo.out", stagger: .08 })
  };
  function animateText(el, s) {
    const mode = s.text ?? story.theme?.text ?? "split";
    if (!G || mode === "rise" || still) return;
    el.querySelectorAll(".kicker").forEach(k => {
      k.dataset.txt ??= k.textContent;
      G.to(k, { duration: 1.1, delay: .15, scrambleText: { text: k.dataset.txt, chars: "upperCase", speed: .5, revealDelay: .2 } });
    });
    if (mode === "scramble") {
      el.querySelectorAll("h2").forEach(h => { h.classList.add("fx"); h.dataset.txt ??= h.textContent; G.fromTo(h, { opacity: 1 }, { duration: 1.4, delay: .2, scrambleText: { text: h.dataset.txt, chars: "lowerCase", speed: .45 } }); });
      return;
    }
    if (!window.SplitText || !TEXT[mode]) return;
    el.querySelectorAll("h1, h2, .hero-t, .tm-item.on b").forEach(h => {
      if (h.closest(".tm-item:not(.on)")) return;
      h.classList.add("fx");
      const sp = SplitText.create(h, { type: "words,chars", mask: mode === "split" ? "words" : undefined });
      (el._splits ||= []).push(sp);
      const tw = TEXT[mode](sp);
      tw.delay(h.classList.contains("hero-t") ? 1.4 : .25);
    });
  }
  function resetText(el) {
    (el._splits || []).forEach(sp => sp.revert());
    el._splits = [];
    el.querySelectorAll(".fx").forEach(h => h.classList.remove("fx"));
  }
  function transition(to, from, d, s) {
    if (!G) return;
    const kind = s.transition ?? story.theme?.transition ?? "flow";
    const fn = TRANSITIONS[still ? "fade" : kind] || TRANSITIONS.flow;
    els.forEach(e => { if (e !== to && e !== from) { G.killTweensOf(e); G.set(e, { clearProps: "all" }); } });
    G.killTweensOf([to, from].filter(Boolean));
    G.set(to, { visibility: "visible", zIndex: 3, clearProps: "transform,filter,clipPath,opacity" });
    if (from) G.set(from, { visibility: "visible", opacity: 1, zIndex: 2 });
    const tws = fn(to, from, d).filter(Boolean);
    const longest = Math.max(...tws.map(t => t.duration() + t.delay()));
    G.delayedCall(longest, () => {
      if (from && !from.classList.contains("active")) { G.set(from, { clearProps: "all" }); resetText(from); }
      G.set(to, { clearProps: "zIndex,filter,clipPath" });
    });
  }

  // Rive: cada canvas é iniciado uma vez, quando sua cena aparece
  function initRive(el) {
    if (!window.rive || !window.RETRO_RIVE) return;
    el.querySelectorAll("canvas.rive-cv:not([data-on])").forEach(cv => {
      cv.dataset.on = "1";
      const r = cv.getBoundingClientRect(), dpr = Math.min(devicePixelRatio || 1, 2);
      cv.width = Math.max(64, r.width * dpr); cv.height = Math.max(64, r.height * dpr);
      const bin = atob(window.RETRO_RIVE[cv.dataset.rive]), buf = new Uint8Array(bin.length);
      for (let i = 0; i < bin.length; i++) buf[i] = bin.charCodeAt(i);
      const opts = { buffer: buf.buffer, canvas: cv, autoplay: true, layout: new rive.Layout({ fit: rive.Fit.Contain, alignment: rive.Alignment.Center }) };
      if (cv.dataset.ab) opts.artboard = cv.dataset.ab;
      if (cv.dataset.sm) opts.stateMachines = cv.dataset.sm; else if (cv.dataset.anim) opts.animations = cv.dataset.anim;
      opts.onLoad = () => {
        inst.resizeDrawingSurfaceToCanvas();
        if (!cv.dataset.sm && !cv.dataset.anim && inst.stateMachineNames?.length) inst.play(inst.stateMachineNames[0]);
      };
      const inst = new rive.Rive(opts);
    });
  }

  // ajuste ao espaço: textos grandes encolhem até caber na largura disponível (mede a fonte real)
  const FIT = ".num, .tl-head b, .tr-delta, .match b, .hero-t, .tm-item.on .tm-year, .big-word, h1, .unit, .cd-item.on b, .ly-head b";
  function fitText(scope) {
    scope.querySelectorAll(FIT).forEach(el => {
      if (!el.dataset.fs) el.dataset.fs = getComputedStyle(el).fontSize;
      el.style.fontSize = el.dataset.fs;
      const box = el.parentElement, avail = box.clientWidth - parseFloat(getComputedStyle(box).paddingLeft) - parseFloat(getComputedStyle(box).paddingRight);
      const need = el.scrollWidth;
      if (avail > 0 && need > avail) el.style.fontSize = (parseFloat(el.dataset.fs) * avail / need * .97).toFixed(2) + "px";
    });
  }
  // se o conteúdo da cena passar da altura útil (telas baixas, textos longos), a cena inteira se reduz até caber
  function fitScene(sc) {
    const kids = [...sc.children].filter(k => getComputedStyle(k).position !== "absolute");
    kids.forEach(k => (k.style.zoom = ""));
    const cs = getComputedStyle(sc), avail = sc.clientHeight - parseFloat(cs.paddingTop) - parseFloat(cs.paddingBottom);
    const need = kids.reduce((h, k) => h + k.getBoundingClientRect().height, 0) + Math.max(0, kids.length - 1) * 4;
    if (avail > 0 && need > avail) { const z = Math.max(.6, avail / need * .98); kids.forEach(k => (k.style.zoom = z.toFixed(3))); }
  }
  document.fonts?.ready.then(() => { if (els[idx]) { fitText(els[idx]); fitScene(els[idx]); } });
  addEventListener("resize", () => { els.forEach(e => e.querySelectorAll("[data-fs]").forEach(x => { delete x.dataset.fs; x.style.fontSize = ""; })); if (els[idx]) { fitText(els[idx]); fitScene(els[idx]); } });

  function go(n) {
    n = clamp(n, 0, scenes.length - 1);
    if (n === idx) return;
    if (typeof cleanup === "function") cleanup();
    const prev = els[idx], dir = n > idx ? 1 : -1;
    prev?.classList.remove("active");
    if (prev && !G) resetText(prev);
    idx = n; elapsed = 0;
    const s = scenes[n], b = built[n];
    dur = s.duration ?? b.duration ?? 7000;
    waiting = !!b.wait;
    hueTo = sceneHue(n);
    glowTo = s.glow ?? b.glow ?? 0;
    energy = 1;
    stage.style.setProperty("--h", hueTo);
    void els[n].offsetWidth; // reinicia as animações ao revisitar
    resetText(els[n]);
    initRive(els[n]);
    els[n].classList.add("active");
    fitText(els[n]);
    fitScene(els[n]);
    setTimeout(() => idx === n && fitScene(els[n]), 1400);   // reconfere depois que imagens e fontes assentam
    transition(els[n], prev, dir, s);
    animateText(els[n], s);
    cleanup = b.mount?.(els[n], api);
    fills.forEach((f, i) => (f.style.width = i < n || (!auto && i === n) ? "100%" : "0"));
    stage.classList.remove("can-next");
    stage.classList.toggle("at-end", n === scenes.length - 1);
    const cnt = stage.querySelector(".nav-count"); if (cnt) cnt.textContent = `${n + 1} / ${scenes.length}`;
    stage.querySelectorAll(".menu button[data-go]").forEach(b => b.classList.toggle("on", +b.dataset.go === n));
    sheet.classList.remove("open");
    why.hidden = true;   // o recibo agora abre pelo ícone ⓘ da barra de controles
    const src = (s.sources || []).filter(x => /^https?:\/\//.test(x.url || ""));
    const cw = stage.querySelector(".c-why"); if (cw) cw.hidden = !(s.receipt || src.length);
    // recibo + fontes clicáveis (modo pesquisa): cada número público leva ao lugar de onde veio
    sheet.lastElementChild.innerHTML = esc(s.receipt || "") + (src.length ? `<ul class="srcs"><li class="srcs-h">${tx("sources")}</li>${src.map(x =>
      `<li><a href="${esc(x.url)}" target="_blank" rel="noopener noreferrer">${esc(x.label || new URL(x.url).hostname.replace(/^www\./, ""))}</a>${x.date ? ` <i>${esc(x.date)}</i>` : ""}</li>`).join("")}</ul>` : "");
    // guarda a cena no endereço (#3) para recarregar no mesmo ponto; em prévias isoladas (iframe srcdoc, sandbox) o navegador proíbe, e tudo segue normal
    try { if (location.protocol !== "about:") history.replaceState(null, "", "#" + (n + 1)); } catch (_) {}
  }

  const cv = stage.querySelector(".bg");
  // ---------- fundos generativos (WebGL) ----------
  // Uniforms: R resolução, T tempo (s), H matiz (0–1), E energia da transição (1 → 0), M avanço (glow da cena)
  const GL_HEAD = `precision highp float;
uniform vec2 R;uniform float T,H,E,M;uniform sampler2D DT;
float h21(vec2 p){p=fract(p*vec2(123.34,456.21));p+=dot(p,p+45.32);return fract(p.x*p.y);}
float n2(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);
  return mix(mix(h21(i),h21(i+vec2(1.,0.)),f.x),mix(h21(i+vec2(0.,1.)),h21(i+vec2(1.,1.)),f.x),f.y);}
float fbm(vec2 p){float v=0.,a=.5;for(int i=0;i<4;i++){v+=a*n2(p);p=p*2.03+vec2(17.1,9.7);a*=.5;}return v;}
vec3 hsl(float h,float s,float l){h=fract(h);vec3 k=clamp(abs(mod(h*6.+vec3(0.,4.,2.),6.)-3.)-1.,0.,1.);return l+s*(k-.5)*(1.-abs(2.*l-1.));}
`;
  const BACKGROUNDS = {
    // tecido acetinado: dobras que fluem, com reflexo especular
    silk: `void main(){
  vec2 uv=(gl_FragCoord.xy-.5*R)/R.y;
  float t=T*.11+E*1.1;
  vec2 p=uv*2.6;
  for(int i=1;i<7;i++){float fi=float(i);
    p.x+=.62/fi*sin(fi*1.7*p.y+t+.3*fi)+.3;
    p.y+=.5/fi*cos(fi*1.3*p.x-t*.8+.7*fi)-.2;}
  float v=.5+.5*sin(p.x*1.15+p.y);
  float v2=.5+.5*sin(p.x*1.15+p.y+.18);
  float shade=clamp((v2-v)*6.+.5,0.,1.);
  float spec=pow(smoothstep(.55,1.,v)*shade,3.);
  vec3 c=mix(hsl(H+.04,.65,.035),hsl(H,.8,.27),smoothstep(.05,.8,v));
  c=mix(c,hsl(H-.05,.9,.6),smoothstep(.65,1.,v)*.8);
  c*=.55+.7*shade;
  c+=hsl(H+.08,.6,.92)*spec*.55;
  c*=.4+.6*smoothstep(1.3,.15,length(uv*vec2(1.25,.85)));
  c*=1.-(.38-M*.5)*smoothstep(.55,.0,length(uv*vec2(.9,.55)));
  gl_FragColor=vec4(c,1.);}`,

    // aurora boreal sobre céu estrelado
    aurora: `void main(){
  vec2 uv=gl_FragCoord.xy/R;float asp=R.x/R.y;float t=T*.05;
  vec3 c=mix(hsl(H+.6,.55,.07),hsl(H+.62,.6,.015),uv.y);
  vec2 sp=gl_FragCoord.xy/(2.+R.y/500.);float st=h21(floor(sp));
  c+=vec3(.9,.95,1.)*step(.9965,st)*(.45+.55*sin(T*1.7+st*90.))*smoothstep(.2,.9,uv.y);
  for(int k=0;k<4;k++){float fk=float(k);
    float x=uv.x*asp*1.7+fk*1.37;
    float y0=.36+fk*.1+.1*sin(x*1.2+t*3.+fk*2.)+.22*(fbm(vec2(x*.7+t,fk*3.1))-.5)-M*.12;
    float d=uv.y-y0;
    float cur=smoothstep(-.012,.004,d)*exp(-max(d,0.)*(4.5+fk*1.6));
    float rays=(.5+.5*n2(vec2(x*26.,t*5.+fk)))*(.65+.35*n2(vec2(x*6.,t*2.5)));
    vec3 col=mix(hsl(H+fk*.05,.95,.55),hsl(H+.22+fk*.04,.9,.62),clamp(d*3.5,0.,1.));
    c+=col*cur*rays*(.62-fk*.1)*(1.+E*.9);}
  c+=hsl(H,.8,.5)*pow(1.-uv.y,7.)*.1;
  gl_FragColor=vec4(c,1.);}`,

    // memória: luzes desfocadas (bokeh) subindo devagar + vazamento de luz de filme
    memory: `void main(){
  vec2 uv=(gl_FragCoord.xy-.5*R)/R.y;float t=T*.035;
  vec3 c=mix(hsl(H+.04,.55,.04),hsl(H-.03,.6,.16),smoothstep(-1.,1.2,uv.y-uv.x*.3));
  float lk=.5+.5*sin(T*.21);
  c+=hsl(H+.07,.95,.56)*pow(smoothstep(1.35,0.,length(uv-vec2(.62,.98))),1.8)*(.8+.4*lk);
  c+=hsl(H-.1,.9,.52)*pow(smoothstep(1.15,0.,length(uv-vec2(-.68,-1.02))),1.8)*(.6+.35*(1.-lk));
  c+=hsl(H+.12,1.,.6)*smoothstep(.12,0.,abs(uv.x*.5+uv.y*.2-.42+.05*sin(T*.15)))*.07;
  for(int i=0;i<36;i++){float fi=float(i);
    float a=h21(vec2(fi,1.3)),b=h21(vec2(fi,7.1)),z=h21(vec2(fi,3.7));
    vec2 p=vec2((a-.5)*1.25+.04*sin(T*.25*(.5+z)+fi),mod(b*2.6+t*(.35+z*.7)+E*.12*(1.-z),2.6)-1.3);
    float r=.03+.16*(1.-z)*(1.-z);
    float d=length(uv-p);
    float soft=.84-.34*(1.-z);
    float disk=smoothstep(r,r*soft,d);
    float rim=smoothstep(r*.6,r*.97,d)*disk;
    vec3 col=hsl(H+(a-.5)*.22+.02,.85,.66);
    c+=col*(disk*.5+rim*.38)*(.5+.5*z)*(.7+.3*sin(T*.6+fi*1.7));}
  c*=1.-.25*smoothstep(.6,.0,length(uv*vec2(.9,.5)));
  gl_FragColor=vec4(c,1.);}`,

    // gradiente editorial com grão de filme
    mesh: `void main(){
  vec2 uv=gl_FragCoord.xy/R;float ar=R.y/R.x;vec2 p=vec2(uv.x,uv.y*ar);
  float t=T*.06+E*.5;
  vec3 acc=vec3(0.);float ws=0.;
  for(int i=0;i<5;i++){float fi=float(i);
    vec2 q=vec2(.5+.48*sin(t*(.7+fi*.13)+fi*2.1),(.5+.5*cos(t*(.55+fi*.11)+fi*1.3))*ar);
    float w=1./pow(length(p-q)+.06,2.4);
    float hh=fi<.5?H:(fi<1.5?H+.04:(fi<2.5?H-.07:(fi<3.5?H+.36:H+.1)));
    float l=fi<.5?.55:(fi<1.5?.04:(fi<2.5?.3:(fi<3.5?.42:.12)));
    float sa=fi<3.5&&fi>2.5?.7:.9;
    acc+=hsl(hh,sa,l)*w*(fi>2.5&&fi<3.5?.55:1.);ws+=w*(fi>2.5&&fi<3.5?.55:1.);}
  vec3 c=acc/ws;
  c*=.88+.12*sin(uv.y*4.+fbm(uv*2.5+t)*5.);
  c+=(h21(gl_FragCoord.xy+fract(T*.7)*311.)-.5)*.07;
  gl_FragColor=vec4(c,1.);}`,

    // anéis do tempo: cada anel é um trecho do período; espessura e brilho vêm dos dados da retro
    rings: `float dat(float k){return texture2D(DT,vec2((k+.5)/64.,.5)).r;}
void main(){
  vec2 uv=(gl_FragCoord.xy-.5*R)/R.y;float t=T*.03;
  vec2 p=uv-vec2(-.42,-.86);
  float a=atan(p.y,p.x),r=length(p);
  float wob=.03*fbm(vec2(a*2.2+t,r*1.6))+.008*sin(a*7.+t*4.);
  float x=(r+wob-E*.05)/1.75*64.;
  float k=floor(x),f=fract(x);
  float d=x<64.?dat(k):0.;
  float sep=smoothstep(.09,0.,min(f,1.-f));
  vec3 band=hsl(H+k*.0012,.6,.035+.17*d);
  band+=hsl(H+.04+k*.001,.9,.56)*d*d*.3*sin(f*3.1416);
  vec3 c=mix(band,hsl(H+.12,.8,.7),sep*(.16+.55*d)*(x<64.?1.:.25));
  float grain=fbm(vec2(a*40.,r*3.))*.05; c+=grain*d;
  c*=smoothstep(2.1,.3,r);
  c*=1.-(.32-M*.4)*smoothstep(.6,0.,length(uv*vec2(1.,.6)));
  gl_FragColor=vec4(c,1.);}`,

    // cosmos: nebulosa, estrelas em camadas que cintilam e estrela cadente nas transições
    stars: `void main(){
  vec2 uv=(gl_FragCoord.xy-.5*R)/R.y;float t=T*.02;
  vec3 c=mix(hsl(H+.62,.5,.02),hsl(H+.55,.55,.07),smoothstep(-1.,1.,uv.y));
  float n=fbm(uv*1.3+vec2(t,-t*.6)),nb=fbm(uv*2.6-vec2(t*.5,t)+n);
  c+=hsl(H+.05+n*.2,.8,.45)*pow(nb,3.)*.6;
  c+=hsl(H-.15,.85,.5)*pow(fbm(uv*1.8+5.+t),4.)*.45;
  for(int L=0;L<3;L++){float fl=float(L);
    vec2 g=(uv+vec2(t*(.3+fl*.4),0.))*(26.+fl*22.);
    vec2 id=floor(g),f=fract(g)-.5;float h=h21(id+fl*17.);
    if(h>.86){float s=(h-.86)/.14;vec2 o=vec2(h21(id+3.1),h21(id+7.7))-.5;
      float dd=length(f-o*.6),tw=.6+.4*sin(T*(1.+h*3.)+h*40.);
      c+=vec3(.92,.95,1.)*smoothstep(.07+.05*s,0.,dd)*tw*(.55+s)*(1.-fl*.25);
      c+=hsl(H+.1,.6,.7)*smoothstep(.3,0.,dd)*s*.07;}}
  vec2 dir=normalize(vec2(-1.,-.45)),sp=uv-vec2(.75-E*1.5,.85-E*.68);
  float along=dot(sp,dir),across=abs(dot(sp,vec2(-dir.y,dir.x)));
  c+=vec3(1.)*E*smoothstep(.006,0.,across)*smoothstep(.5,0.,along)*step(-.02,along);
  c*=1.-(.3-M*.4)*smoothstep(.6,0.,length(uv*vec2(1.,.6)));
  gl_FragColor=vec4(c,1.);}`,

    // vidro líquido: bolhas que se fundem, com reflexo, borda brilhante e refração
    glass: `float fld(vec2 p,float t){float f=0.;for(int i=0;i<6;i++){float fi=float(i);
  vec2 q=vec2(.42*sin(t*(.5+fi*.11)+fi*1.7),.72*cos(t*(.43+fi*.07)+fi*2.3));
  float r=.2+.05*sin(fi*3.1);vec2 dd=p-q;f+=r*r/dot(dd,dd);}return f;}
void main(){
  vec2 uv=(gl_FragCoord.xy-.5*R)/R.y;float t=T*.16+E*.9;
  vec3 bg=mix(hsl(H+.6,.45,.04),hsl(H+.02,.55,.11),smoothstep(-1.,1.,uv.y+uv.x*.3));
  float f=fld(uv,t),e=.004;
  vec2 g=vec2(fld(uv+vec2(e,0.),t)-fld(uv-vec2(e,0.),t),fld(uv+vec2(0.,e),t)-fld(uv-vec2(0.,e),t))/(2.*e);
  float ins=smoothstep(.95,1.05,f);
  vec3 nr=normalize(vec3(-g*.012,1.));
  float fres=pow(1.-nr.z,1.6),spec=pow(max(dot(nr,normalize(vec3(-.5,.6,1.))),0.),48.);
  vec2 ru=uv+nr.xy*.16;
  float grid=smoothstep(.012,0.,abs(fract(ru.x*9.)-.5)-.485)+smoothstep(.012,0.,abs(fract(ru.y*9.)-.5)-.485);
  vec3 gc=hsl(H+.05+uv.y*.1,.55,.08)+bg*.6+hsl(H-.12,.95,.6)*fres*.75+hsl(H+.2,.9,.7)*pow(fres,3.)*.35+vec3(1.)*spec*.7+vec3(grid)*.09;
  vec3 c=mix(bg+vec3(grid)*.018,gc,ins);
  c+=hsl(H-.1,.9,.6)*smoothstep(.8,1.,f)*(1.-ins)*.3;
  c*=1.-(.25-M*.35)*smoothstep(.6,0.,length(uv*vec2(1.,.6)));
  c+=(h21(gl_FragCoord.xy+fract(T)*97.)-.5)*.045;
  gl_FragColor=vec4(c,1.);}`
  };
  const bgName = BACKGROUNDS[story.theme?.background] ? story.theme.background : "rings";  // "lines" (parecido com o Spotify) foi removido
  // série que alimenta o fundo "rings": calendário > evolução > relógio > semente
  function dataSeries() {
    const pick = scenes.find(s => s.type === "heatmap" && Array.isArray(s.days))?.days
      || scenes.find(s => s.type === "trend" && Array.isArray(s.points))?.points?.map(v => typeof v === "number" ? v : v.value)
      || scenes.find(s => s.type === "clock" && Array.isArray(s.hours))?.hours;
    let v;
    if (pick && pick.length) {
      v = Array.from({ length: 64 }, (_, i) => {
        const a = Math.floor(i * pick.length / 64), b = Math.max(a + 1, Math.floor((i + 1) * pick.length / 64));
        return pick.slice(a, b).reduce((x, y) => x + (+y || 0), 0) / (b - a);
      });
    } else { const r = rng(hash(story.title || "retro")); v = Array.from({ length: 64 }, (_, i) => .3 + .5 * r() * (0.6 + .4 * Math.sin(i / 6))); }
    const mx = Math.max(...v) || 1, mn = Math.min(...v);
    return v.map(x => Math.sqrt((x - mn) / ((mx - mn) || 1)));
  }
  function webgl() {
    const gl = cv.getContext("webgl", { antialias: false, alpha: false, preserveDrawingBuffer: true });
    if (!gl) return null;
    const sh = (type, src) => { const s = gl.createShader(type); gl.shaderSource(s, src); gl.compileShader(s); if (!gl.getShaderParameter(s, gl.COMPILE_STATUS)) { console.warn(gl.getShaderInfoLog(s)); return null; } return s; };
    const vs = sh(gl.VERTEX_SHADER, "attribute vec2 p;void main(){gl_Position=vec4(p,0.,1.);}"), fs = sh(gl.FRAGMENT_SHADER, GL_HEAD + BACKGROUNDS[bgName]);
    if (!vs || !fs) return null;
    const pr = gl.createProgram();
    gl.attachShader(pr, vs); gl.attachShader(pr, fs); gl.linkProgram(pr);
    if (!gl.getProgramParameter(pr, gl.LINK_STATUS)) return null;
    gl.useProgram(pr);
    gl.bindBuffer(gl.ARRAY_BUFFER, gl.createBuffer());
    gl.bufferData(gl.ARRAY_BUFFER, new Float32Array([-1, -1, 3, -1, -1, 3]), gl.STATIC_DRAW);
    gl.enableVertexAttribArray(0);
    gl.vertexAttribPointer(0, 2, gl.FLOAT, false, 0, 0);
    const u = Object.fromEntries(["R", "T", "H", "E", "M", "DT"].map(k => [k, gl.getUniformLocation(pr, k)]));
    const tex = gl.createTexture(), ser = dataSeries();
    gl.bindTexture(gl.TEXTURE_2D, tex);
    gl.texImage2D(gl.TEXTURE_2D, 0, gl.LUMINANCE, 64, 1, 0, gl.LUMINANCE, gl.UNSIGNED_BYTE, new Uint8Array(ser.map(x => Math.round(x * 255))));
    [gl.TEXTURE_MIN_FILTER, gl.TEXTURE_MAG_FILTER].forEach(k => gl.texParameteri(gl.TEXTURE_2D, k, gl.NEAREST));
    [gl.TEXTURE_WRAP_S, gl.TEXTURE_WRAP_T].forEach(k => gl.texParameteri(gl.TEXTURE_2D, k, gl.CLAMP_TO_EDGE));
    gl.uniform1i(u.DT, 0);
    return (t, h, e, m) => {
      gl.viewport(0, 0, cv.width, cv.height);
      gl.uniform2f(u.R, cv.width, cv.height);
      gl.uniform1f(u.T, t); gl.uniform1f(u.H, h / 360); gl.uniform1f(u.E, e); gl.uniform1f(u.M, m);
      gl.drawArrays(gl.TRIANGLES, 0, 3);
    };
  }
  function canvas2d() {
    cv.classList.add("soft");
    const cx = cv.getContext("2d"), rand = rng(hash(story.title || "retro"));
    const blobs = Array.from({ length: 5 }, (_, i) => ({ fx: .1 + rand() * .25, fy: .1 + rand() * .25, px: rand() * 6.3, py: rand() * 6.3, r: .6 + rand() * .5, off: [0, 55, -35, 110, 20][i] }));
    return (t, h) => {
      const W = cv.width, H = cv.height;
      cx.globalCompositeOperation = "source-over"; cx.fillStyle = `hsl(${h} 70% 6%)`; cx.fillRect(0, 0, W, H);
      cx.globalCompositeOperation = "lighter";
      for (const b of blobs) {
        const x = W / 2 + Math.sin(t * b.fx + b.px) * W / 2, y = H / 2 + Math.cos(t * b.fy + b.py) * H / 2;
        const g = cx.createRadialGradient(x, y, 0, x, y, b.r * W);
        g.addColorStop(0, `hsla(${h + b.off} 95% 52% / .6)`); g.addColorStop(1, "hsla(0 0% 0% / 0)");
        cx.fillStyle = g; cx.fillRect(0, 0, W, H);
      }
    };
  }
  const sizeBg = () => {
    const k = Math.min(devicePixelRatio || 1, 2) * .6;
    cv.width = Math.max(64, Math.round(stage.clientWidth * k));
    cv.height = Math.max(114, Math.round(stage.clientHeight * k));
  };
  sizeBg();
  addEventListener("resize", sizeBg);
  const paint = (story.theme?.background !== "soft" && webgl()) || canvas2d();

  // ---------- brilho holográfico: ponteiro, giroscópio ou movimento ocioso ----------
  let ptr = { x: 0, y: 0, t: -1e9 }, gyro = null;
  const tilt = { x: .5, y: .5, g: .5 };
  stage.addEventListener("pointermove", e => { ptr = { x: e.clientX, y: e.clientY, t: performance.now() }; });
  addEventListener("deviceorientation", e => {
    if (e.gamma != null) gyro = { x: clamp(e.gamma / 30, -1, 1), y: clamp((e.beta - 45) / 30, -1, 1) };
  });
  function holo(now) {
    const sc = els[idx];
    const card = sc && (sc.querySelector(".tc.front") || sc.querySelector(".tc"));
    if (!card) return;
    let tx, ty, tg;
    if (now - ptr.t < 2500) {
      const r = card.getBoundingClientRect();
      tx = (ptr.x - r.left) / r.width; ty = (ptr.y - r.top) / r.height; tg = 1;
    } else if (gyro) {
      tx = .5 + gyro.x * .5; ty = .5 + gyro.y * .5; tg = .9;
    } else {
      const s = still ? 0 : now / 1000;
      tx = .5 + Math.sin(s * .9) * .38; ty = .5 + Math.cos(s * .63) * .32; tg = .6;
    }
    tilt.x += (clamp(tx) - tilt.x) * .08;
    tilt.y += (clamp(ty) - tilt.y) * .08;
    tilt.g += (tg - tilt.g) * .05;
    const st = card.style;
    st.setProperty("--mx", (tilt.x * 100).toFixed(1) + "%");
    st.setProperty("--my", (tilt.y * 100).toFixed(1) + "%");
    st.setProperty("--rx", ((.5 - tilt.y) * 22).toFixed(2) + "deg");
    st.setProperty("--ry", ((tilt.x - .5) * 26).toFixed(2) + "deg");
    st.setProperty("--gl", tilt.g.toFixed(3));
  }

  let last = performance.now();
  function loop(now) {
    const dt = Math.min(100, now - last); last = now;
    const dh = ((hueTo - hue + 540) % 360) - 180;
    hue = (hue + dh * .04 + 360) % 360;
    energy *= Math.pow(.25, dt / 1000);
    glow += (glowTo - glow) * .03;
    paint(still ? 0 : now / 1000, hue, still ? 0 : energy, glow);
    holo(now);
    if (!held && !waiting && !sheet.classList.contains("open") && !stage.classList.contains("menu-open") && idx >= 0) {
      elapsed += dt;
      if (auto) {
        fills[idx].style.width = Math.min(100, (100 * elapsed) / dur) + "%";
        if (elapsed >= dur && idx < scenes.length - 1) go(idx + 1);
      } else if (elapsed > Math.min(dur * .6, 4200)) stage.classList.add("can-next");
    }
    requestAnimationFrame(loop);
  }

  // gestos: toque à direita avança, à esquerda volta; deslizar para os lados navega; segurar pausa (no automático)
  let downAt = 0, downX = 0, downY = 0;
  const menuOpen = v => { stage.classList.toggle("menu-open", v); };
  const setAuto = v => {
    auto = v; elapsed = 0;
    const b = stage.querySelector(".c-auto"); if (b) { b.innerHTML = auto ? I.pause : I.play; b.classList.toggle("on", auto); b.setAttribute("aria-label", auto ? tx("stopAuto") : tx("autoplay")); }
    fills.forEach((f, i) => (f.style.width = i < idx || (!auto && i === idx) ? "100%" : i === idx ? "0" : "0"));
  };
  if (auto && !EXPORT) setAuto(true);
  // ---------- toque, no padrão dos apps de stories ----------
  // · a cena segue o dedo enquanto arrasta (para os lados ou para cima/baixo) e volta com mola se o gesto não completar
  // · um gesto rápido (flick) vale mesmo curto; toque à esquerda volta, à direita avança
  // · segurar esconde a interface para ver a cena limpa (e pausa o automático)
  // · deslizar em cima de cartas, contagem, citações ou meses também navega; só o toque fica com eles
  const touchUI = matchMedia("(pointer:coarse)").matches;
  if (touchUI) stage.classList.add("touch");
  // dica de gesto na primeira visita (some no primeiro avanço e não volta mais)
  let hintEl = null;
  try {
    if (touchUI && !EXPORT && !localStorage.getItem("retro-hint")) {
      stage.insertAdjacentHTML("beforeend", `<div class="swipe-hint" aria-hidden="true"><i></i><span>${tx("swipe")}</span></div>`);
      hintEl = stage.querySelector(".swipe-hint");
      setTimeout(() => dropHint(), 6500);   // mostra uma vez e sai do caminho, mesmo sem gesto
    }
  } catch (_) {}
  const dropHint = () => { if (!hintEl) return; const h = hintEl; h.classList.add("out"); setTimeout(() => h.remove(), 400); hintEl = null; try { localStorage.setItem("retro-hint", "1"); } catch (_) {} };
  const buzz = () => { dropHint(); try { touchUI && navigator.vibrate?.(8); } catch (_) {} };
  let downStop = true, onTap = false, drag = null, swallowClick = false, peekT = 0;
  const dragEl = () => els[idx];
  const setDrag = (x, y) => {
    const el = dragEl(); if (!el) return;
    const ax = Math.abs(x) >= Math.abs(y);
    const v = ax ? x : y, edge = (ax ? (v > 0 ? idx === 0 : idx === scenes.length - 1) : (v > 0 ? idx === 0 : idx === scenes.length - 1));
    const k = edge ? .18 : .42;                                    // resistência na primeira e na última cena
    const tr = ax ? `translate3d(${(x * k).toFixed(1)}px,0,0) rotate(${(x * k * .012).toFixed(2)}deg)` : `translate3d(0,${(y * k).toFixed(1)}px,0)`;
    el.style.transform = tr; el.style.opacity = String(1 - Math.min(.35, Math.abs(v) / 900));
  };
  const releaseDrag = () => {
    const el = dragEl(); if (!el || !el.style.transform) return;
    el.style.transition = "transform .38s cubic-bezier(.2,.9,.25,1.2),opacity .3s";
    el.style.transform = ""; el.style.opacity = "";
    setTimeout(() => (el.style.transition = ""), 400);
  };
  const clearDrag = () => { const el = dragEl(); if (el) { el.style.transform = ""; el.style.opacity = ""; el.style.transition = ""; } };
  stage.addEventListener("pointerdown", e => {
    downAt = performance.now(); downX = e.clientX; downY = e.clientY;
    downStop = !!e.target.closest("[data-stop]");
    onTap = !!e.target.closest("[data-tap]");
    drag = null;
    if (!downStop) {
      held = auto;
      clearTimeout(peekT);
      if (!onTap) peekT = setTimeout(() => { stage.classList.add("peek"); held = true; }, 380);
    }
  });
  stage.addEventListener("pointermove", e => {
    if (downStop || !e.buttons && e.pointerType === "mouse") return;
    const dx = e.clientX - downX, dy = e.clientY - downY;
    if (!drag && Math.hypot(dx, dy) > 10) { drag = true; clearTimeout(peekT); }
    if (drag && !sheet.classList.contains("open")) setDrag(dx, dy);
  });
  const endPress = () => { clearTimeout(peekT); if (stage.classList.contains("peek")) { stage.classList.remove("peek"); held = false; return true; } return false; };
  stage.addEventListener("pointercancel", () => { endPress(); releaseDrag(); drag = null; });
  stage.addEventListener("pointerup", e => {
    const peeked = endPress();
    if (downStop || e.target.closest("[data-stop]")) { downStop = true; return; }
    downStop = true;
    held = false;
    if (sheet.classList.contains("open")) { releaseDrag(); return sheet.classList.remove("open"); }
    const dx = e.clientX - downX, dy = e.clientY - downY, dt = Math.max(1, performance.now() - downAt);
    const flick = v => Math.abs(v) > 24 && Math.abs(v) / dt > .45;      // gesto rápido vale mesmo curto
    const horiz = Math.abs(dx) > Math.abs(dy) * 1.1;
    const step = horiz ? (Math.abs(dx) > 60 || flick(dx) ? (dx < 0 ? 1 : -1) : 0) : (Math.abs(dy) > 60 || flick(dy) ? (dy < 0 ? 1 : -1) : 0);
    if (drag) {
      drag = null;
      if (onTap) swallowClick = true;                              // o arrasto não vira toque na carta
      const to = idx + step;
      if (step && to >= 0 && to < scenes.length) {
        const el = dragEl(); buzz(); go(to);                       // a transição parte de onde o dedo deixou a cena
        return setTimeout(() => { if (el !== els[idx]) { el.style.transform = ""; el.style.opacity = ""; } }, 1300);
      }
      return releaseDrag();
    }
    if (onTap || peeked || performance.now() - downAt > 320) return;
    const r = stage.getBoundingClientRect();
    const to = idx + ((e.clientX - r.left) / r.width < .3 ? -1 : 1);
    if (to >= 0 && to < scenes.length) buzz();
    go(to);
  });
  stage.addEventListener("click", e => { if (swallowClick) { swallowClick = false; e.stopPropagation(); e.preventDefault(); } }, true);
  stage.addEventListener("contextmenu", e => e.preventDefault());   // segurar não abre o menu do sistema
  stage.querySelector(".prog").addEventListener("click", e => {
    const segs = [...stage.querySelectorAll(".prog i")], k = segs.indexOf(e.target.closest("i"));
    if (k >= 0) go(k);
  });
  stage.querySelector(".prog").setAttribute("data-stop", "");
  const on = (sel, fn) => document.querySelectorAll(sel).forEach(b => b.addEventListener("click", ev => { ev.stopPropagation(); fn(ev); }));
  on(".c-prev, .side-prev", () => go(idx - 1));
  on(".c-next, .side-next", () => { dropHint(); go(idx + 1); });
  on(".c-auto", () => setAuto(!auto));
  on(".c-why", () => sheet.classList.toggle("open"));
  on(".c-menu", () => menuOpen(!stage.classList.contains("menu-open")));
  on(".mn-x", () => menuOpen(false));
  on(".menu button[data-go]", ev => { go(+ev.currentTarget.dataset.go); menuOpen(false); });
  // rolagem do mouse ou trackpad (vertical ou lateral) navega entre cenas, com trava para não pular várias
  let wheelAcc = 0, wheelLock = 0;
  stage.addEventListener("wheel", e => {
    if (e.target.closest(".menu")) return;
    e.preventDefault();
    const now = performance.now();
    if (now < wheelLock) return;
    wheelAcc += Math.abs(e.deltaY) > Math.abs(e.deltaX) ? e.deltaY : e.deltaX;
    if (Math.abs(wheelAcc) > 60) { go(idx + (wheelAcc > 0 ? 1 : -1)); wheelAcc = 0; wheelLock = now + 650; }
  }, { passive: false });
  addEventListener("keydown", e => {
    if (["ArrowRight", "ArrowDown", "PageDown", "Enter"].includes(e.key)) { go(idx + 1); e.preventDefault(); }
    else if (["ArrowLeft", "ArrowUp", "PageUp", "Backspace"].includes(e.key)) { go(idx - 1); e.preventDefault(); }
    else if (e.key === "Home") go(0);
    else if (e.key === "End") go(scenes.length - 1);
    else if (e.key === " ") { setAuto(!auto); e.preventDefault(); }
    else if (e.key.toLowerCase() === "m") menuOpen(!stage.classList.contains("menu-open"));
    else if (e.key === "Escape") { menuOpen(false); sheet.classList.remove("open"); }
  });
  why.onclick = () => sheet.classList.toggle("open");
  stage.addEventListener("click", e => { if (e.target.closest("[data-again]")) go(0); });

  // API para captura de vídeo/imagem por ferramentas externas
  const durOf = i => built[i].wait ? 2600 + 5000 : (scenes[i].duration ?? built[i].duration ?? 7000);
  window.RETRO = {
    go: n => go(n), get index() { return idx; }, count: scenes.length, pause: v => { held = v !== false; },
    durations: scenes.map((_, i) => durOf(i)),
    types: scenes.map(s => s.type),
    restart: (n = 0) => {
      if (typeof cleanup === "function") cleanup();
      cleanup = null;
      els.forEach(e => { e.classList.remove("active"); if (G) { G.killTweensOf(e); G.set(e, { clearProps: "all" }); } resetText(e); });
      idx = -1; go(n);
    }
  };

  let startAt = 1; try { startAt = parseInt(location.hash.slice(1), 10) || 1; } catch (_) {}
  go(Math.min(startAt, scenes.length) - 1);
  requestAnimationFrame(loop);
})();
