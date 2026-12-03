// Coletor do painel de análises do LinkedIn (somente leitura).
// Rode com a ferramenta de navegador do seu agente (extensão de navegador do assistente, Playwright ou outra automação), numa aba nova, com a pessoa já logada. Em cada uma destas páginas, rode este arquivo
// inteiro no javascript_tool e guarde o JSON devolvido (a skill junta tudo em linkedin-painel.json):
//
//   1. https://www.linkedin.com/dashboard/
//   2. https://www.linkedin.com/analytics/creator/content/?metricType=IMPRESSIONS&timeRange=past_365_days
//   3. https://www.linkedin.com/analytics/creator/audience/?timeRange=past_365_days
//   4. https://www.linkedin.com/analytics/post-performance/      (carrega a lista inteira sozinho)
//
// Não clica em nada que publique, envie ou altere a conta. Na página 4, só usa o botão "Carregar mais".
(async () => {
  const sleep = ms => new Promise(r => setTimeout(r, ms));
  const num = s => s == null ? null : +String(s).replace(/\./g, "").replace(",", ".").replace(/[^\d.-]/g, "");
  const after = (txt, label, back = false) => {
    // número imediatamente antes (back) ou depois de um rótulo no texto da página
    const re = back ? new RegExp(`([\\d.,]+)%?\\s*\\n+\\s*${label}`, "i") : new RegExp(`${label}\\s*\\n+\\s*([\\d.,]+)`, "i");
    const m = txt.match(re); return m ? num(m[1]) : null;
  };
  const series = () => {
    const paths = [...document.querySelectorAll("main svg path")].map(p => ({ p, d: p.getAttribute("d") || "" }))
      .filter(x => (x.d.match(/[ML]/g) || []).length > 20).sort((a, b) => b.d.length - a.d.length);
    if (!paths.length) return null;
    const { p, d } = paths[0];
    const ys = [...d.matchAll(/[ML]\s*(-?[\d.]+)[ ,]+(-?[\d.]+)/g)].map(m => +m[2]);
    const t = document.querySelector("main").innerText;
    const m = t.match(/Data ranges from\s*(-?[\d.,]+)\s*to\s*(-?[\d.,]+)/i) || t.match(/variam de\s*(-?[\d.,]+)\s*a\s*(-?[\d.,]+)/i);
    const x = t.match(/Data ranges from (\d{4}-\d{2}-\d{2})[^\n]*? to (\d{4}-\d{2}-\d{2})/);
    if (!m) return { relativa: true, serie: ys };
    const [lo, hi] = [num(m[1]), num(m[2])], yMin = Math.min(...ys), yMax = Math.max(...ys);
    const acum = ys.map(y => lo + (yMax - y) * (hi - lo) / ((yMax - yMin) || 1));
    return { inicio: x?.[1], fim: x?.[2], acumulado: acum.map(v => Math.round(v)), diario: acum.map((v, i) => Math.max(0, Math.round(i ? v - acum[i - 1] : v))) };
  };
  const dateFromActivity = urn => { const id = (urn.match(/activity:(\d+)/) || [])[1]; if (!id) return null; return new Date(Number(BigInt(id) >> 22n)).toISOString().slice(0, 10); };
  const url = location.pathname, txt = () => document.querySelector("main")?.innerText || "";
  window.scrollTo(0, document.body.scrollHeight); await sleep(2200); window.scrollTo(0, 0); await sleep(400);
  const T = txt();

  if (url.startsWith("/dashboard")) {
    return { pagina: "visao-geral", seguidores: after(T, "Total de seguidores", true), visitas_perfil_90d: after(T, "Pessoas que viram seu perfil", true),
      impressoes_7d: after(T, "Impressões da publicação", true), aparicoes_busca: after(T, "Ocorrências em resultados", true),
      titulo: (document.querySelector("main")?.innerText.split("\n").filter(Boolean).slice(1, 2)[0]) || null };
  }
  if (url.includes("/analytics/creator/content")) {
    const demo = {};
    for (const k of ["Localidade", "Nível de experiência", "Tamanho da empresa", "Setor", "Cargo", "Empresa"]) {
      const m = T.match(new RegExp(`\\n${k}\\n+([^\\n]+)\\n+(\\d+)%`)); if (m) demo[k] = [m[1].trim(), +m[2]];
    }
    const destaques = [...document.querySelectorAll('a[href*="post-summary/urn:li:activity"]')].map(a => {
      const m = a.textContent.match(/([\d.]+)\s*impress[^•]*•\s*([\d.]+)\s*engaj/i);
      const card = a.closest("li, div")?.parentElement; const corpo = card ? card.innerText.split("\n").filter(Boolean) : [];
      const iTit = corpo.findIndex(l => /Publicação no feed/.test(l));
      return { data: dateFromActivity(a.href), impressoes: m ? num(m[1]) : null, engajamentos: m ? num(m[2]) : null, titulo: (corpo[iTit + 1] || "").slice(0, 140), link: a.href.split("?")[0] };
    });
    return { pagina: "conteudo", impressoes: after(T, "Impressões", true), variacao_pct: (T.match(/Impressões\s*\n+\s*(-?\d+)%/) || [])[1] ? +T.match(/Impressões\s*\n+\s*(-?\d+)%/)[1] : null,
      alcance: after(T, "Usuários alcançados", true), na_rede_pct: (T.match(/Na rede[^\n]*\n+\s*(\d+)%/) || [])[1] * 1 || null, fora_rede_pct: (T.match(/Fora da rede\s*\n+\s*(\d+)%/) || [])[1] * 1 || null,
      reacoes: after(T, "Reações"), comentarios: after(T, "Comentários"), compartilhamentos: after(T, "Compartilhamentos"), salvamentos: after(T, "Salvamentos"),
      envios: after(T, "Envios no LinkedIn"), cliques_link: after(T, "Visitas a links em todas as publicações"), serie: series(), demografia: demo, destaques };
  }
  if (url.includes("/analytics/creator/audience")) {
    return { pagina: "publico", seguidores: after(T, "Total de seguidores", true), serie_novos: series() };
  }
  if (url.includes("/analytics/post-performance")) {
    for (let i = 0; i < 60; i++) {
      const b = [...document.querySelectorAll("button")].find(x => /Carregar mais|Load more|Show more/i.test(x.textContent));
      if (!b) break; b.click(); await sleep(1800);
    }
    const parts = txt().split(/\n(?=\d{2}\/\d{2}\/\d{4}\n)/).slice(1);
    const posts = parts.map(p => {
      const L = p.split("\n").map(s => s.trim()).filter(Boolean);
      const [dd, mm, yy] = L[0].split("/");
      const k = L.findIndex((x, i) => i > 3 && /^[\d.]+$/.test(x));
      const n = L.slice(k).filter(x => /^([\d.]+|-|\d+%|.*seg)$/.test(x));
      // colunas: impressões, % na rede, % fora, alcance, visualizações, tempo, tempo médio, seguidores, visitas, reações, comentários, compart., salvamentos, envios, botão
      const tail = n.slice(-10);
      return { data: `${yy}-${mm}-${dd}`, formato: L[2], titulo: L.slice(4, k).join(" ").slice(0, 160), impressoes: num(n[0]), alcance: num(n[3]),
        seguidores_ganhos: num(tail[0]), visitas_perfil: num(tail[1]), reacoes: num(tail[2]), comentarios: num(tail[3]), compartilhamentos: num(tail[4]), salvamentos: num(tail[5]), envios: num(tail[6]) };
    });
    return { pagina: "posts", total: posts.length, de: posts.at(-1)?.data, ate: posts[0]?.data, posts };
  }
  return { erro: "abra uma das páginas listadas no topo deste arquivo" };
})();
