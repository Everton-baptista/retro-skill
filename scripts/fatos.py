#!/usr/bin/env python3
"""Calcula os fatos de uma retro a partir de QUALQUER lista de eventos.

Um evento é uma linha com data e, opcionalmente, item, valor, pessoa e grupo.
Exemplos: pedidos de comida, idas ao mecânico, pesagens, treinos, posts do
TikTok, músicas, mensagens, vendas, commits.

    # CSV com colunas data,prato,restaurante,valor
    python3 scripts/fatos.py pedidos.csv --date data --item restaurante --value valor --period 2026

    # série de medidas (peso, seguidores): use --measure para tratar valor como nível, não soma
    python3 scripts/fatos.py pesagens.csv --date dia --value kg --measure

    # conversa exportada do WhatsApp: pessoas, palavras, horários
    python3 scripts/fatos.py conversa.txt --whatsapp --words --period 2026

Saída: JSON com tudo que os componentes pedem (heatmap, clock, topList,
countdown, hero, versus, timeMachine, trend, connection), mais o recibo de
cada conta. Depois disso, o trabalho é escolher e escrever as cenas.
"""
import argparse, csv, json, re, sys
from collections import Counter, defaultdict
from datetime import datetime, date, timedelta
from pathlib import Path

DATE_FORMATS = [
    "%Y-%m-%d %H:%M:%S", "%Y-%m-%dT%H:%M:%S", "%Y-%m-%d %H:%M", "%Y-%m-%dT%H:%M", "%Y-%m-%d",
    "%d/%m/%Y %H:%M:%S", "%d/%m/%Y %H:%M", "%d/%m/%Y", "%d/%m/%y %H:%M", "%d/%m/%y",
    "%m/%d/%Y %H:%M", "%m/%d/%Y", "%d-%m-%Y", "%d.%m.%Y",
]
STOP = set("""a o e é de da do das dos que em um uma para pra por com não na no nas nos se mas eu tu ele ela nós vocês eles elas
me te lhe meu minha seu sua isso isto esse essa aqui ali lá já vai vou foi ser ter tem tá to ta ok sim né então quando como mais
muito bem só também até ou ao aos à às mídia oculta omitted media image audio sticker figurinha null http https www com br
the and for with from into this that are was were not but you your our its all can has have had will just use using get set new add
of to in on at by an is it as be or if""".split())
WA = re.compile(r"^\[?(\d{1,2}/\d{1,2}/\d{2,4})[,\s]+(\d{1,2}:\d{2})(?::\d{2})?\]?\s*(?:-\s*)?([^:]{1,60}?):\s(.*)$")


def parse_date(s):
    s = str(s).strip().replace("Z", "")
    if re.fullmatch(r"\d{10}(\.\d+)?", s):
        return datetime.fromtimestamp(float(s))
    if re.fullmatch(r"\d{13}", s):
        return datetime.fromtimestamp(int(s) / 1000)
    s = re.sub(r"[+-]\d{2}:?\d{2}$", "", s).split(".")[0]
    for f in DATE_FORMATS:
        try:
            return datetime.strptime(s, f)
        except ValueError:
            pass
    return None


def num(v):
    if v is None or v == "":
        return None
    if isinstance(v, (int, float)):
        return float(v)
    s = re.sub(r"[^\d,.\-]", "", str(v))
    if s.count(",") == 1 and (s.count(".") == 0 or s.rfind(",") > s.rfind(".")):
        s = s.replace(".", "").replace(",", ".")
    else:
        s = s.replace(",", "")
    try:
        return float(s)
    except ValueError:
        return None


def load_rows(path, a):
    p = Path(path)
    if a.whatsapp:
        rows, cur = [], None
        for line in p.read_text(encoding="utf-8", errors="ignore").splitlines():
            line = line.replace("‎", "").replace(" ", " ")
            m = WA.match(line)
            if m:
                cur = {"date": f"{m[1]} {m[2]}", "person": m[3].strip(), "text": m[4]}
                rows.append(cur)
            elif cur:
                cur["text"] += "\n" + line
        a.date, a.person, a.text = "date", "person", "text"
        return rows
    if p.suffix.lower() in (".json", ".jsonl"):
        txt = p.read_text(encoding="utf-8")
        data = [json.loads(l) for l in txt.splitlines() if l.strip()] if p.suffix.lower() == ".jsonl" else json.loads(txt)
        if isinstance(data, dict):  # pega a primeira lista dentro do objeto
            data = next((v for v in data.values() if isinstance(v, list)), [data])
        return data
    with p.open(encoding="utf-8-sig", errors="ignore") as f:
        sample = f.read(4096); f.seek(0)
        try:
            dialect = csv.Sniffer().sniff(sample, delimiters=",;\t|")
        except csv.Error:
            dialect = csv.excel
        return list(csv.DictReader(f, dialect=dialect))


def guess_col(rows, *names):
    keys = list(rows[0].keys()) if rows else []
    for n in names:
        for k in keys:
            if n in k.lower():
                return k
    return None


def kind_of(text):
    t = text.lower()
    if "áudio omitido" in t or "audio omitted" in t or t.endswith(".opus") or "ptt-" in t:
        return "audio"
    if "figurinha omitida" in t or "sticker omitted" in t or t.endswith(".webp"):
        return "sticker"
    if "mídia oculta" in t or "media omitted" in t or "arquivo de mídia oculto" in t:
        return "media"
    if "imagem omitida" in t or "image omitted" in t or "vídeo omitido" in t or "video omitted" in t or t.endswith((".jpg", ".mp4")):
        return "media"
    if "mensagem apagada" in t or "message was deleted" in t:
        return "deleted"
    return "text"


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("file")
    ap.add_argument("--date", help="coluna da data (padrão: adivinha)")
    ap.add_argument("--item", help="coluna do item ranqueado (música, prato, produto, serviço…)")
    ap.add_argument("--value", help="coluna numérica (valor, minutos, km, kg…); sem ela, conta eventos")
    ap.add_argument("--person", help="coluna de pessoa (quem mandou, cliente, vendedor…)")
    ap.add_argument("--group", help="coluna que agrupa eventos (nº do pedido); gera pares que aparecem juntos")
    ap.add_argument("--text", help="coluna de texto livre (para --words)")
    ap.add_argument("--sub", help="coluna de detalhe dentro do item (prato dentro do restaurante, peça dentro da oficina)")
    ap.add_argument("--words", action="store_true", help="usa as palavras do texto como itens")
    ap.add_argument("--whatsapp", action="store_true", help="arquivo é um export de conversa do WhatsApp (.txt)")
    ap.add_argument("--measure", action="store_true", help="valor é uma medida (peso, seguidores): gera evolução em vez de soma")
    ap.add_argument("--period", help="ano (2026) ou intervalo AAAA-MM-DD:AAAA-MM-DD; padrão: o último ano dos dados")
    ap.add_argument("--max", type=float, help="descarta eventos com valor acima disso (importações, outliers); fica registrado no recibo")
    ap.add_argument("--top", type=int, default=10)
    ap.add_argument("-o", "--out")
    a = ap.parse_args()

    rows = load_rows(a.file, a)
    if not rows:
        sys.exit("nenhuma linha encontrada")
    a.date = a.date or guess_col(rows, "date", "data", "dia", "time", "hora", "timestamp", "created")
    if not a.date:
        sys.exit(f"não achei a coluna de data; use --date. Colunas: {list(rows[0].keys())}")

    events = []
    for r in rows:
        d = parse_date(r.get(a.date, ""))
        if not d:
            continue
        text = str(r.get(a.text, "") or "") if a.text else ""
        ev = {"t": d, "item": str(r.get(a.item, "")).strip() if a.item else "", "person": str(r.get(a.person, "")).strip() if a.person else "",
              "group": str(r.get(a.group, "")).strip() if a.group else "", "text": text, "sub": str(r.get(a.sub, "")).strip() if a.sub else "",
              "v": (num(r.get(a.value)) if a.value else 1.0)}
        if ev["v"] is None:
            continue
        events.append(ev)
    dropped = 0
    if a.max is not None:
        kept = [e for e in events if e["v"] <= a.max]
        dropped = len(events) - len(kept); events = kept
    if not events:
        sys.exit("nenhuma data reconhecida; confira --date e o formato")
    events.sort(key=lambda e: e["t"])

    # período
    if a.period and ":" in a.period:
        s, e = a.period.split(":"); start, end = date.fromisoformat(s), date.fromisoformat(e)
    else:
        y = int(a.period) if a.period else events[-1]["t"].year
        start, end = date(y, 1, 1), min(date(y, 12, 31), events[-1]["t"].date())
    cur = [e for e in events if start <= e["t"].date() <= end]
    prev_start, prev_end = date(start.year - 1, start.month, start.day), date(end.year - 1, end.month, min(end.day, 28) if end.month == 2 else end.day)
    prev = [e for e in events if prev_start <= e["t"].date() <= prev_end]
    if not cur:
        sys.exit(f"nenhum evento entre {start} e {end}")
    agg = (lambda xs: xs[-1]) if a.measure else sum

    n_days = (end - start).days + 1
    by_day = defaultdict(list)
    for e in cur:
        by_day[e["t"].date()].append(e["v"])
    days = [round(agg(by_day[start + timedelta(i)]), 2) if by_day.get(start + timedelta(i)) else 0 for i in range(n_days)]
    hours = [0.0] * 24
    for e in cur:
        hours[e["t"].hour] += 1 if a.measure else e["v"]
    total = sum(e["v"] for e in cur)

    out = {
        "period": {"start": str(start), "end": str(end), "days": n_days},
        "events": len(cur),
        "total": None if a.measure else round(total, 2),
        "active_days": len(by_day),
        "per_day": None if a.measure else round(total / n_days, 2),
        "receipts": {},
    }
    if dropped:
        out["dropped_over_max"] = dropped
        out["receipts"]["max"] = f"{dropped} eventos acima de {a.max:g} foram desconsiderados (importações ou valores fora da curva)."
    if not a.measure:
        out["receipts"]["total"] = f"Soma de {len(cur)} eventos entre {start:%d/%m/%Y} e {end:%d/%m/%Y}: {total:,.2f}. Média por dia: {total:,.2f} ÷ {n_days} = {total / n_days:,.2f}."
        if prev:
            pt = sum(e["v"] for e in prev)
            out["previous"] = {"total": round(pt, 2), "events": len(prev), "change_pct": round(100 * (total - pt) / pt, 1) if pt else None}
            out["receipts"]["previous"] = f"Mesmo período do ano anterior ({prev_start:%d/%m/%Y}–{prev_end:%d/%m/%Y}): {pt:,.2f}."

    # heatmap e pico
    peak_i = max(range(n_days), key=lambda i: days[i])
    out["heatmap"] = {"start": str(start), "days": days, "peak": {"index": peak_i, "date": str(start + timedelta(peak_i)), "value": days[peak_i]}}
    # sequência
    best, run, best_end = 0, 0, None
    for i in range(n_days):
        run = run + 1 if days[i] else 0
        if run > best:
            best, best_end = run, start + timedelta(i)
    if best:
        out["streak"] = {"days": best, "start": str(best_end - timedelta(best - 1)), "end": str(best_end)}
    out["clock"] = {"hours": [round(h, 2) for h in hours], "peak_hour": max(range(24), key=lambda h: hours[h]),
                    "night_share_pct": round(100 * sum(hours[h] for h in list(range(0, 6)) + [22, 23]) / (sum(hours) or 1), 1)}
    wd = [e for e in cur if e["t"].weekday() < 5]; we = [e for e in cur if e["t"].weekday() >= 5]
    wdn = sum(1 for i in range(n_days) if (start + timedelta(i)).weekday() < 5); wen = n_days - wdn
    out["versus_weekday_weekend"] = {"weekday_per_day": round(sum(e["v"] for e in wd) / max(wdn, 1), 2), "weekend_per_day": round(sum(e["v"] for e in we) / max(wen, 1), 2)}
    out["first"] = {"date": str(cur[0]["t"]), "item": cur[0]["item"] or None, "person": cur[0]["person"] or None}

    def ranking(key):
        c, s, first = Counter(), defaultdict(float), {}
        for e in cur:
            for k in key(e):
                if not k:
                    continue
                c[k] += 1; s[k] += e["v"]; first.setdefault(k, str(e["t"].date()))
        order = sorted(c, key=lambda k: (-(s[k] if a.value and not a.measure else c[k]), k))
        return {"distinct": len(c), "top": [{"label": k, "count": c[k], "sum": round(s[k], 2), "first": first[k]} for k in order[:a.top]]}

    if a.item:
        out["items"] = ranking(lambda e: [e["item"]])
    if a.words or (a.whatsapp and not a.item):
        def toks(e):
            t = e["text"].lower()
            if a.whatsapp and kind_of(e["text"]) != "text":
                return []
            return [w for w in re.findall(r"[a-záàâãéêíóôõúç]{3,}|k{3,}", t) if w not in STOP]
        out["words"] = ranking(toks)

        def bigrams(e):
            if a.whatsapp and kind_of(e["text"]) != "text":
                return []
            ws = re.findall(r"[a-záàâãéêíóôõúç]+", e["text"].lower())
            return list({f"{x} {y}" for x, y in zip(ws, ws[1:]) if not (x in STOP and y in STOP) and len(x + y) > 5})
        out["phrases"] = ranking(bigrams)
    if a.person or a.whatsapp:
        out["people"] = ranking(lambda e: [e["person"]])
    if a.whatsapp:
        kinds = Counter(kind_of(e["text"]) for e in cur)
        out["kinds"] = dict(kinds)
        per = defaultdict(Counter)
        for e in cur:
            per[e["person"]][kind_of(e["text"])] += 1
        out["kinds_by_person"] = {p: dict(c) for p, c in per.items()}
        # quem responde a quem (mensagem seguida de outra pessoa em até 10 min) e tempo de resposta
        pairs, gaps = Counter(), defaultdict(list)
        for x, y in zip(cur, cur[1:]):
            if x["person"] != y["person"]:
                dt = (y["t"] - x["t"]).total_seconds() / 60
                if dt <= 10:
                    pairs[tuple(sorted((x["person"], y["person"])))] += 1
                if dt <= 24 * 60:
                    gaps[y["person"]].append(dt)
        out["pairs"] = [{"a": p[0], "b": p[1], "exchanges": n} for p, n in pairs.most_common(5)]
        out["reply_minutes_median"] = {p: round(sorted(g)[len(g) // 2], 1) for p, g in gaps.items() if g}
    if a.group and a.item:
        baskets = defaultdict(set)
        for e in cur:
            baskets[e["group"]].add(e["item"])
        pc, single = Counter(), Counter()
        for b in baskets.values():
            for i in b:
                single[i] += 1
            items = sorted(b)
            for i in range(len(items)):
                for j in range(i + 1, len(items)):
                    pc[(items[i], items[j])] += 1
        out["pairs"] = [{"a": x, "b": y, "together": n, "pct_of_a": round(100 * n / single[x], 1), "pct_of_b": round(100 * n / single[y], 1)} for (x, y), n in pc.most_common(5)]

    # fidelidade, repetição e recordes (as perguntas que cada tema tem)
    def visits(key):
        """Eventos agrupados em 'visitas' (um pedido = um grupo). Sem --group, cada evento é uma visita."""
        seen, out_ = set(), []
        for e in cur:
            k = e["group"] or id(e)
            if k in seen:
                continue
            seen.add(k); out_.append(e)
        return out_
    vis = visits(None)
    if a.item:
        cnt = Counter(e["item"] for e in vis if e["item"])
        fav, favn = cnt.most_common(1)[0]
        best, run, prev_i, best_item = 0, 0, None, None
        for e in vis:
            run = run + 1 if e["item"] == prev_i else 1
            prev_i = e["item"]
            if run > best:
                best, best_item = run, e["item"]
        top3 = sum(n for _, n in cnt.most_common(3))
        fav_ev = [e for e in vis if e["item"] == fav]
        gaps = [(y["t"] - x["t"]).days for x, y in zip(fav_ev, fav_ev[1:])]
        out["repeat"] = {
            "visits": len(vis), "distinct": len(cnt),
            "favorite": {"label": fav, "times": favn, "share_pct": round(100 * favn / len(vis), 1),
                          "first": str(fav_ev[0]["t"].date()), "last": str(fav_ev[-1]["t"].date()),
                          "median_gap_days": sorted(gaps)[len(gaps) // 2] if gaps else None},
            "top3_share_pct": round(100 * top3 / len(vis), 1),
            "once_only": sum(1 for n in cnt.values() if n == 1),
            "longest_same_in_a_row": {"label": best_item, "times": best},
        }
        out["receipts"]["repeat"] = f"{len(vis)} visitas/pedidos no período; {favn} em {fav} ({100 * favn / len(vis):.1f}%). Os 3 favoritos somam {top3}. {sum(1 for n in cnt.values() if n == 1)} lugares/itens apareceram uma única vez."
    if a.sub:
        subs = Counter(e["sub"] for e in cur if e["sub"])
        out["subs"] = {"distinct": len(subs), "top": [{"label": k, "count": n} for k, n in subs.most_common(a.top)]}
        if a.item and out.get("repeat"):
            fav = out["repeat"]["favorite"]["label"]
            fs = Counter(e["sub"] for e in cur if e["item"] == fav and e["sub"])
            if fs:
                k, n = fs.most_common(1)[0]
                out["repeat"]["favorite"]["favorite_sub"] = {"label": k, "count": n}
    recs = {}
    if a.value and not a.measure:
        tot_by = defaultdict(float); when = {}
        for e in cur:
            k = e["group"] or id(e); tot_by[k] += e["v"]; when.setdefault(k, e)
        kmax = max(tot_by, key=tot_by.get); kmin = min(tot_by, key=tot_by.get)
        recs["max"] = {"value": round(tot_by[kmax], 2), "date": str(when[kmax]["t"]), "item": when[kmax]["item"] or None}
        recs["min"] = {"value": round(tot_by[kmin], 2), "date": str(when[kmin]["t"]), "item": when[kmin]["item"] or None}
    late = max(vis, key=lambda e: ((e["t"].hour - 5) % 24, e["t"].minute))
    early = min(vis, key=lambda e: ((e["t"].hour - 5) % 24, e["t"].minute))
    recs["latest"] = {"time": late["t"].strftime("%H:%M"), "date": str(late["t"].date()), "item": late["item"] or None}
    recs["earliest"] = {"time": early["t"].strftime("%H:%M"), "date": str(early["t"].date()), "item": early["item"] or None}
    recs["busiest_day"] = {"date": str(start + timedelta(peak_i)), "value": days[peak_i]}
    out["records"] = recs

    # meses (eras) e anos (máquina do tempo) — anos usam todos os dados
    months = defaultdict(list)
    for e in cur:
        months[e["t"].strftime("%Y-%m")].append(e)
    out["months"] = [{"month": m, "value": round(agg([e["v"] for e in es]), 2), "top_item": Counter(e["item"] for e in es if e["item"]).most_common(1)[0][0] if a.item and any(e["item"] for e in es) else None} for m, es in sorted(months.items())]
    years = defaultdict(list)
    for e in events:
        years[e["t"].year].append(e)
    if len(years) > 1:
        out["years"] = [{"year": y, "value": round(agg([e["v"] for e in es]), 2), "events": len(es), "top_item": Counter(e["item"] for e in es if e["item"]).most_common(1)[0][0] if a.item and any(e["item"] for e in es) else None} for y, es in sorted(years.items())]

    if a.measure:
        weekly = []
        for i in range(0, n_days, 7):
            vals = [v for j in range(i, min(i + 7, n_days)) for v in by_day.get(start + timedelta(j), [])]
            if vals:
                weekly.append(round(vals[-1], 2))
        first_v, last_v = cur[0]["v"], cur[-1]["v"]
        lo = min(cur, key=lambda e: e["v"]); hi = max(cur, key=lambda e: e["v"])
        out["trend"] = {"points": weekly, "first": first_v, "last": last_v, "change": round(last_v - first_v, 2),
                        "min": {"value": lo["v"], "date": str(lo["t"].date())}, "max": {"value": hi["v"], "date": str(hi["t"].date())}}
        out["receipts"]["trend"] = f"Primeira medida em {cur[0]['t']:%d/%m/%Y}: {first_v}. Última em {cur[-1]['t']:%d/%m/%Y}: {last_v}. Variação: {last_v - first_v:+.2f}."

    js = json.dumps(out, ensure_ascii=False, indent=1, default=str)
    if a.out:
        Path(a.out).write_text(js, encoding="utf-8"); print(a.out)
    else:
        print(js)


if __name__ == "__main__":
    main()
