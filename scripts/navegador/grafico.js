// Extrai a série de dados de um gráfico de linha desenhado em SVG (LinkedIn, YouTube Studio, TikTok Studio,
// Google Analytics, painéis em geral). Cole no javascript_tool da aba já aberta na página do gráfico.
//
// Calibração, nesta ordem:
//   1. faixa anunciada para leitores de tela ("Data ranges from A to B", "Os dados variam de A a B");
//   2. valores passados em RETRO_CAL = { min, max } ou { first, last } antes de rodar;
//   3. sem calibração: devolve a série relativa (0 a 1) e avisa.
// Se o gráfico for cumulativo, também devolve a diferença dia a dia (`diario`). Somar `diario` deve dar o total da página:
// use isso para conferir.
(() => {
  const paths = [...document.querySelectorAll("svg path")]
    .map(p => ({ p, d: p.getAttribute("d") || "" }))
    .filter(x => (x.d.match(/[ML]/g) || []).length > 20)
    .sort((a, b) => b.d.length - a.d.length);
  if (!paths.length) return { erro: "nenhum gráfico de linha encontrado nesta página (role até ele aparecer)" };
  const out = [];
  for (const { p, d } of paths.slice(0, 3)) {
    const pts = [...d.matchAll(/[ML]\s*(-?[\d.]+)[ ,]+(-?[\d.]+)/g)].map(m => [+m[1], +m[2]]);
    const ys = pts.map(q => q[1]);
    // texto de acessibilidade mais próximo com a faixa de valores
    let range = null, label = "";
    for (let el = p; el && !range; el = el.parentElement) {
      const t = el.innerText || el.getAttribute?.("aria-label") || "";
      const m = t.match(/(?:Data ranges from|dados? (?:variam|vão) de)\s*(-?[\d.,]+)\s*(?:to|a|até)\s*(-?[\d.,]+)/i);
      if (m) { range = [m[1], m[2]].map(v => +String(v).replace(/[.,](?=\d{3}\b)/g, "").replace(",", ".")); label = t.slice(0, 160); }
    }
    const cal = window.RETRO_CAL || {};
    let val;
    const yMin = Math.min(...ys), yMax = Math.max(...ys);
    if (cal.first != null && cal.last != null) val = y => cal.first + (ys[0] - y) * (cal.last - cal.first) / ((ys[0] - ys.at(-1)) || 1);
    else if (range || (cal.min != null && cal.max != null)) {
      const [lo, hi] = range || [cal.min, cal.max];
      val = y => lo + (yMax - y) * (hi - lo) / ((yMax - yMin) || 1);
    } else val = y => (yMax - y) / ((yMax - yMin) || 1);
    const serie = ys.map(y => Math.round(val(y) * 100) / 100);
    const crescente = serie.every((v, i) => !i || v >= serie[i - 1] - 1e-6);
    out.push({
      pontos: serie.length, calibrado: !!(range || cal.min != null || cal.first != null), faixa: range, rotulo: label,
      cumulativo_provavel: crescente, serie, diario: crescente ? serie.map((v, i) => Math.max(0, Math.round(i ? v - serie[i - 1] : v))) : null
    });
  }
  return out.length === 1 ? out[0] : out;
})();
