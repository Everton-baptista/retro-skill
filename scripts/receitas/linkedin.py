#!/usr/bin/env python3
"""Receita: dados do LinkedIn → retro completa, em português ou inglês.

    python3 scripts/receitas/linkedin.py painel.json -o retros/linkedin.json            # português
    python3 scripts/receitas/linkedin.py painel.json --lang en -o retros/linkedin.en.json
    python3 scripts/receitas/linkedin.py painel.json --export eventos-linkedin.csv ...  # soma o export oficial (ano completo de posts)

painel.json junta as saídas de scripts/navegador/linkedin.js: {"visao-geral": {...}, "conteudo": {...}, "publico": {...}, "posts": {...}}
(ou uma lista com os objetos devolvidos em cada página).

Gera as cenas de dados prontas. As cenas interpretativas (fases e persona) saem com um texto neutro, feito dos
dados, e ficam listadas em "_revisar" para o agente reescrever com a voz da pessoa. Nada é inventado.
"""
import argparse, collections, csv, json, sys
from datetime import date, timedelta
from pathlib import Path

L = {
 "pt": dict(locale="pt-BR", title="Seu ano no LinkedIn", kick="Retro LinkedIn · {y}", sub="{imp} impressões, {nf} seguidores novos. A gente leu o seu *painel de análises*.",
   gk="Antes de começar", gq="Quantas pessoas diferentes viram seus posts nos últimos 12 meses?", gr="*{reach} pessoas*. E {out}% delas nem eram da sua rede.",
   bk="Seus posts apareceram", bu="vezes no feed", bc="Uma média de *{pd} impressões por dia*.", bcmp="{var:+d}% que os 12 meses anteriores",
   tk="Sua audiência", tt="Seguidores *semana a semana*", tu="seguidores", tdl="de cerca de *{a}* para *{b}* seguidores",
   hk="Seu calendário", ht="O ano *dia a dia*", hl="{d} · *{v} impressões*", hc="O dia seguinte ao post *{t}*.", hc0="Seu dia de maior alcance.",
   ck="Seus posts do ano", csub="{i} impressões · {d}", cnote="*{r} reações* e {c} comentários.",
   hek="O post do seu ano", hs=["Impressões", "Reações", "Do ano"], hcap="Um em cada *{k}* views do seu ano veio desse post.",
   yk="De {a} a {b}", yt="Cada folha aqui é *uma publicação*", yu="posts", yc="*{wd}* é o seu dia: {n} posts.",
   fk="{f} em {n} dos {t} posts", ft="O formato que mais *rende*", fu="por post",
   vk="Quem te viu", vt="Sua rede contra *o resto do LinkedIn*", vl="Na rede", vr="Fora da rede", vm="impressões",
   rk="Seus recordes", rt="As marcas *do ano*", r1="Dia recorde", r2="Post mais comentado", r3="Semana mais intensa", r3v="{n} posts em {d} dias", r4="Maior engajamento", r5="Posts salvos", r5v="{n} vezes",
   ek="Suas fases", et="O ano em *{n} capítulos*", en="A fase de “{t}”", ed="{n} posts; o destaque teve *{i} impressões*.",
   pk="Você e o LinkedIn têm um jeito", pl="Seu status no LinkedIn · {y}", pn="Criador das {wd}", pd="Publica com mais força às {wd}s, sobretudo em {f}. {out}% das suas impressões vêm de fora da sua rede.", pt=["{n} posts", "{wd}", "{out}% fora da rede"],
   rec="Recibo do LinkedIn", recl=["Impressões", "Pessoas alcançadas", "Reações", "Comentários", "Salvamentos", "Cliques em links"], rect="SEGUIDORES", recf="nos vemos no feed",
   sut="Seu ano no *LinkedIn*", sutag="Até o próximo post.", sus=["Impressões", "Post do ano", "Seguidores", "Status"],
   wd=["segunda", "terça", "quarta", "quinta", "sexta", "sábado", "domingo"], wdp=["Segunda-feira", "Terça-feira", "Quarta-feira", "Quinta-feira", "Sexta-feira", "Sábado", "Domingo"],
   months=["janeiro", "fevereiro", "março", "abril", "maio", "junho", "julho", "agosto", "setembro", "outubro", "novembro", "dezembro"],
   fmt={"Imagem": "Imagem", "Vídeo": "Vídeo", "Artigo": "Artigo", "Documento": "Documento", "Texto": "Texto", "Compartilhar": "Compartilhamento", "Contratando": "Vaga", "Enquete": "Enquete"},
   rcpt_b="Análise de conteúdos do LinkedIn, {p}: {imp} impressões ({var:+d}% sobre o período anterior). Média: {pd} por dia.",
   rcpt_t="Análise de público: {nf} seguidores novos no período (curva lida do gráfico). Total atual: {tot}. O início é aproximado: o painel não mostra quem deixou de seguir.",
   rcpt_h="Impressões diárias reconstruídas do gráfico cumulativo do LinkedIn (UTC). A soma bate com o total: {s}.",
   rcpt_y="Lista de desempenho por publicação: {n} posts de {a} a {b}."),
 "en": dict(locale="en-US", title="Your year on LinkedIn", kick="LinkedIn Retro · {y}", sub="{imp} impressions, {nf} new followers. We read your *analytics dashboard*.",
   gk="Before we start", gq="How many different people saw your posts in the last 12 months?", gr="*{reach} people*. And {out}% of them weren't even in your network.",
   bk="Your posts showed up", bu="times in the feed", bc="That's *{pd} impressions a day* on average.", bcmp="{var:+d}% vs. the previous 12 months",
   tk="Your audience", tt="Followers *week by week*", tu="followers", tdl="from about *{a}* to *{b}* followers",
   hk="Your calendar", ht="The year *day by day*", hl="{d} · *{v} impressions*", hc="The day after your post *{t}*.", hc0="Your biggest reach day.",
   ck="Your posts of the year", csub="{i} impressions · {d}", cnote="*{r} reactions* and {c} comments.",
   hek="Your post of the year", hs=["Impressions", "Reactions", "Of the year"], hcap="One in every *{k}* views this year came from this post.",
   yk="From {a} to {b}", yt="Each page here is *one post*", yu="posts", yc="*{wd}* is your day: {n} posts.",
   fk="{f} in {n} of {t} posts", ft="The format that *performs*", fu="per post",
   vk="Who saw you", vt="Your network vs. *the rest of LinkedIn*", vl="In network", vr="Out of network", vm="impressions",
   rk="Your records", rt="The year's *highlights*", r1="Record day", r2="Most commented post", r3="Busiest week", r3v="{n} posts in {d} days", r4="Top engagement", r5="Posts saved", r5v="{n} times",
   ek="Your eras", et="The year in *{n} chapters*", en="The “{t}” era", ed="{n} posts; the standout reached *{i} impressions*.",
   pk="You and LinkedIn have a style", pl="Your LinkedIn status · {y}", pn="The {wd} Creator", pd="You post hardest on {wd}s, mostly as {f}. {out}% of your impressions come from outside your network.", pt=["{n} posts", "{wd}", "{out}% out of network"],
   rec="LinkedIn Receipt", recl=["Impressions", "People reached", "Reactions", "Comments", "Saves", "Link clicks"], rect="FOLLOWERS", recf="see you in the feed",
   sut="Your year on *LinkedIn*", sutag="Until the next post.", sus=["Impressions", "Post of the year", "Followers", "Status"],
   wd=["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"], wdp=["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"],
   months=["January", "February", "March", "April", "May", "June", "July", "August", "September", "October", "November", "December"],
   fmt={"Imagem": "Image", "Vídeo": "Video", "Artigo": "Article", "Documento": "Document", "Texto": "Text", "Compartilhar": "Repost", "Contratando": "Job post", "Enquete": "Poll"},
   rcpt_b="LinkedIn content analytics, {p}: {imp} impressions ({var:+d}% vs. the previous period). Average: {pd} a day.",
   rcpt_t="Audience analytics: {nf} new followers in the period (curve read from the chart). Current total: {tot}. The starting point is approximate: the dashboard doesn't show unfollows.",
   rcpt_h="Daily impressions rebuilt from LinkedIn's cumulative chart (UTC). The sum matches the total: {s}.",
   rcpt_y="Per-post performance list: {n} posts from {a} to {b}."),
}
OBJ = {"Imagem": "framed-picture", "Vídeo": "video-camera", "Artigo": "newspaper", "Documento": "page-facing-up", "Texto": "memo", "Compartilhar": "link", "Contratando": "briefcase", "Enquete": "bar-chart"}


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("painel"); ap.add_argument("--lang", default="pt", choices=["pt", "en"]); ap.add_argument("--export"); ap.add_argument("-o", "--out", required=True)
    ap.add_argument("--hue", type=int, default=212); ap.add_argument("--background", default="rings")
    a = ap.parse_args(); T = L[a.lang]
    raw = json.loads(Path(a.painel).read_text(encoding="utf-8"))
    if isinstance(raw, list):
        raw = {x.get("pagina"): x for x in raw}
    vg, ct, pb, ps = (raw.get(k) or {} for k in ("visao-geral", "conteudo", "publico", "posts"))
    nf_ = lambda v: f"{int(round(v)):,}".replace(",", "." if a.lang == "pt" else ",")
    def dstr(iso, short=False):
        d = date.fromisoformat(iso[:10])
        if a.lang == "pt":
            return f"{d.day} {T['months'][d.month - 1][:3]}" if short else f"{d.day} de {T['months'][d.month - 1]}"
        return f"{T['months'][d.month - 1][:3]} {d.day}" if short else f"{T['months'][d.month - 1]} {d.day}"
    posts = list(ps.get("posts") or [])
    if a.export:   # export oficial: completa a lista com posts fora da janela do painel (sem números de alcance)
        seen = {p["data"] for p in posts}
        for r in csv.DictReader(open(a.export, encoding="utf-8")):
            if r.get("fonte") == "linkedin:post" and r["data"][:10] not in seen:
                posts.append({"data": r["data"][:10], "formato": "Texto", "titulo": (r.get("texto") or "")[:120], "impressoes": None, "reacoes": None, "comentarios": None})
    for p in posts:
        p["d"] = date.fromisoformat(p["data"])
        p["titulo"] = (p.get("titulo") or "").strip()
    year = (ct.get("serie") or {}).get("fim", str(date.today()))[:4]
    imp, reach, var = ct.get("impressoes") or 0, ct.get("alcance") or 0, ct.get("variacao_pct") or 0
    days = (ct.get("serie") or {}).get("diario") or []
    start = (ct.get("serie") or {}).get("inicio") or str(date.today() - timedelta(len(days) - 1))
    pd = round(imp / max(len(days), 1)) if days else 0
    out_pct = ct.get("fora_rede_pct") or 0
    novos = (pb.get("serie_novos") or {}).get("acumulado") or []
    tot = pb.get("seguidores") or vg.get("seguidores") or 0
    nfol = (novos[-1] if novos else 0)
    base = tot - nfol
    foll = [base] + [base + v for i, v in enumerate(novos) if i % 7 == 0 or i == len(novos) - 1]
    rated = [p for p in posts if p.get("impressoes")]
    top = sorted(rated, key=lambda p: -p["impressoes"])
    short = lambda t, n=42: (t[:n].rsplit(" ", 1)[0] + "…") if len(t) > n else t
    scenes, revisar = [], []
    S = scenes.append
    S({"type": "cover", "kicker": T["kick"].format(y=year), "subtitle": T["sub"].format(imp=nf_(imp), nf=nf_(nfol))})
    if reach:
        opts = sorted({round(reach / 4, -3), round(reach, -3), round(imp, -3), round(imp * 2.2, -3)})
        lab = lambda v: (f"{int(v / 1000)} mil" if a.lang == "pt" else f"{int(v / 1000)}K")
        S({"type": "guess", "kicker": T["gk"], "question": T["gq"], "options": [lab(v) for v in opts], "answer": opts.index(round(reach, -3)), "reveal": T["gr"].format(reach=nf_(reach), out=out_pct)})
    S({"type": "bigNumber", "kicker": T["bk"], "value": imp, "unit": T["bu"], "caption": T["bc"].format(pd=nf_(pd)), "compare": T["bcmp"].format(var=var),
       "receipt": T["rcpt_b"].format(p=f"{start} – {(ct.get('serie') or {}).get('fim', '')}", imp=nf_(imp), var=var, pd=nf_(pd))})
    if novos:
        S({"type": "trend", "kicker": T["tk"], "title": T["tt"], "points": foll, "startLabel": dstr(start, True), "endLabel": dstr((ct.get('serie') or {}).get('fim', start), True),
           "unit": T["tu"], "delta": f"+{nf_(nfol)}", "deltaLabel": T["tdl"].format(a=nf_(base), b=nf_(tot)), "receipt": T["rcpt_t"].format(nf=nf_(nfol), tot=nf_(tot))})
    if days:
        k = max(range(len(days)), key=lambda i: days[i]); dk = date.fromisoformat(start) + timedelta(k)
        before = [p for p in posts if timedelta(0) <= dk - p["d"] <= timedelta(1)]
        S({"type": "heatmap", "kicker": T["hk"], "title": T["ht"], "days": days, "start": start, "highlight": {"index": k, "label": T["hl"].format(d=dstr(str(dk)), v=nf_(days[k]))},
           "caption": T["hc"].format(t=short(before[0]["titulo"], 38)) if before else T["hc0"], "receipt": T["rcpt_h"].format(s=nf_(sum(days)))})
    if len(top) >= 5:
        S({"type": "countdown", "kicker": T["ck"], "startRank": 2, "items": [
            {"label": short(p["titulo"], 40), "sub": T["csub"].format(i=nf_(p["impressoes"]), d=dstr(p["data"], True)), "object": OBJ.get(p["formato"], "memo"),
             "note": T["cnote"].format(r=nf_(p.get("reacoes") or 0), c=nf_(p.get("comentarios") or 0))} for p in top[1:5]]})
    if top:
        h = top[0]; share = round(100 * h["impressoes"] / imp) if imp else 0
        S({"type": "hero", "kicker": T["hek"], "label": short(h["titulo"], 44), "sub": dstr(h["data"]), "object": OBJ.get(h["formato"], "memo"),
           "stats": [{"label": T["hs"][0], "value": h["impressoes"]}, {"label": T["hs"][1], "value": h.get("reacoes") or 0}, {"label": T["hs"][2], "value": f"{share}%"}],
           "caption": T["hcap"].format(k=max(1, round(100 / max(share, 1))))})
    if posts:
        wdc = collections.Counter(p["d"].weekday() for p in posts); wd, wn = wdc.most_common(1)[0]
        a0, b0 = min(p["d"] for p in posts), max(p["d"] for p in posts)
        S({"type": "tally", "kicker": T["yk"].format(a=T["months"][a0.month - 1], b=T["months"][b0.month - 1]), "title": T["yt"], "value": len(posts), "object": "memo", "unit": T["yu"],
           "caption": T["yc"].format(wd=T["wdp"][wd], n=wn), "receipt": T["rcpt_y"].format(n=len(posts), a=a0, b=b0)})
        fc = collections.Counter(p["formato"] for p in rated)
        avg = sorted(((f, round(sum(p["impressoes"] for p in rated if p["formato"] == f) / n)) for f, n in fc.items() if n >= 1), key=lambda x: -x[1])[:5]
        f0, n0 = fc.most_common(1)[0]
        S({"type": "topList", "kicker": T["fk"].format(f=T["fmt"].get(f0, f0), n=n0, t=len(rated)), "title": T["ft"], "unit": T["fu"], "thumbs": True,
           "items": [{"label": T["fmt"].get(f, f), "value": v, "object": OBJ.get(f, "memo")} for f, v in avg]})
    if out_pct:
        S({"type": "versus", "kicker": T["vk"], "title": T["vt"], "left": T["vl"], "right": T["vr"],
           "metrics": [{"label": T["vm"], "left": 100 - out_pct, "right": out_pct, "leftText": f"{100 - out_pct}%", "rightText": f"{out_pct}%"}]})
    if rated:
        items = []
        if days:
            items.append({"label": T["r1"], "value": f"{nf_(days[k])} " + ("impressões" if a.lang == "pt" else "impressions"), "sub": dstr(str(dk)), "object": "fire", "animated": True})
        mc = max(rated, key=lambda p: p.get("comentarios") or 0)
        if mc.get("comentarios"):
            items.append({"label": T["r2"], "value": f"{mc['comentarios']} " + ("comentários" if a.lang == "pt" else "comments"), "sub": short(mc["titulo"], 40), "object": "speech-balloon"})
        best = (0, None, None)
        for i, p in enumerate(sorted(posts, key=lambda p: p["d"])):
            win = [q for q in posts if timedelta(0) <= q["d"] - p["d"] <= timedelta(6)]
            if len(win) > best[0]:
                best = (len(win), p["d"], max(q["d"] for q in win))
        if best[0] >= 3:
            items.append({"label": T["r3"], "value": T["r3v"].format(n=best[0], d=(best[2] - best[1]).days + 1), "sub": f"{dstr(str(best[1]), True)} – {dstr(str(best[2]), True)}", "object": "high-voltage"})
        eng = [p for p in rated if p["impressoes"] >= 300]
        if eng:
            e = max(eng, key=lambda p: ((p.get("reacoes") or 0) + (p.get("comentarios") or 0)) / p["impressoes"])
            rate = 100 * ((e.get("reacoes") or 0) + (e.get("comentarios") or 0)) / e["impressoes"]
            items.append({"label": T["r4"], "value": f"{rate:.1f}%".replace(".", "," if a.lang == "pt" else "."), "sub": short(e["titulo"], 40), "object": "handshake"})
        if ct.get("salvamentos"):
            items.append({"label": T["r5"], "value": T["r5v"].format(n=nf_(ct["salvamentos"])), "sub": "", "object": "bookmark"})
        S({"type": "records", "kicker": T["rk"], "title": T["rt"], "items": items[:5]})
    if len(posts) >= 8:
        srt = sorted(posts, key=lambda p: p["d"]); q = len(srt) // 4; eras = []
        for j in range(4):
            chunk = srt[j * q:(j + 1) * q] if j < 3 else srt[3 * q:]
            tp = max([p for p in chunk if p.get("impressoes")] or chunk, key=lambda p: p.get("impressoes") or 0)
            per = f"{T['months'][chunk[0]['d'].month - 1][:3]} – {T['months'][chunk[-1]['d'].month - 1][:3]}"
            eras.append({"period": per, "name": T["en"].format(t=short(tp["titulo"], 30)), "detail": T["ed"].format(n=len(chunk), i=nf_(tp.get("impressoes") or 0))})
        S({"type": "eras", "kicker": T["ek"], "title": T["et"].format(n=4), "eras": eras}); revisar.append("eras: dê nomes afetivos às fases a partir dos temas dos posts")
    if posts:
        fname = T["fmt"].get(f0, f0).lower()
        S({"type": "persona", "kicker": T["pk"], "object": "loudspeaker", "name": T["pn"].format(wd=T["wd"][wd] if a.lang == "en" else T["wd"][wd]), "rarity": "gold", "label": T["pl"].format(y=year),
           "description": T["pd"].format(wd=T["wd"][wd], f=fname, out=out_pct), "traits": [x.format(n=len(posts), wd=T["wd"][wd], out=out_pct) for x in T["pt"]]})
        revisar.append("persona: reescreva o nome e a descrição com a voz da pessoa (temas, tom, papel)")
    revisar.append("place (opcional): um lugar concreto tirado das palavras da própria pessoa nos posts")
    S({"type": "receipt", "title": T["rec"], "subtitle": f"{dstr(start, True)} – {dstr((ct.get('serie') or {}).get('fim', start), True)} {year}",
       "lines": [{"label": l, "value": v} for l, v in zip(T["recl"], [imp, reach, ct.get("reacoes"), ct.get("comentarios"), ct.get("salvamentos"), ct.get("cliques_link")]) if v],
       "total": {"label": T["rect"], "value": f"+{nf_(nfol)}"}, "footer": T["recf"]})
    S({"type": "summary", "title": T["sut"], "tagline": T["sutag"], "stats": [{"label": T["sus"][0], "value": imp}, {"label": T["sus"][1], "value": short(top[0]["titulo"], 30) if top else "—"},
       {"label": T["sus"][2], "value": f"+{nf_(nfol)}"}, {"label": T["sus"][3], "value": next((s["name"] for s in scenes if s["type"] == "persona"), "—")}]})
    story = {"title": T["title"], "period": f"{dstr(start, True)} {start[:4]} – {dstr((ct.get('serie') or {}).get('fim', start), True)} {year}", "locale": T["locale"], "mock": False,
             "theme": {"hue": a.hue, "font": "pop", "background": a.background, "transition": "flow", "text": "split"}, "scenes": scenes, "_revisar": revisar}
    Path(a.out).write_text(json.dumps(story, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"{a.out}: {len(scenes)} cenas ({a.lang}). Revisar: " + "; ".join(revisar))


if __name__ == "__main__":
    main()
