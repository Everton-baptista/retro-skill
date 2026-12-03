#!/usr/bin/env python3
"""Base de fatos para retros de temas públicos e amplos (modo pesquisa).

A pesquisa vira um arquivo só, `pesquisa.json`, com as frentes do tema, as fontes e os fatos.
Este script cria o esqueleto e confere a base antes de montar a retro:

    python3 scripts/pesquisa.py novo "IA no mundo" --de 2026-01-01 --ate 2026-12-02 -o pesquisa.json
    python3 scripts/pesquisa.py conferir pesquisa.json                       # cobertura, fontes, lacunas
    python3 scripts/pesquisa.py conferir pesquisa.json --story retro.json    # e se a retro cobre as frentes
    python3 scripts/pesquisa.py links pesquisa.json [--gravar]                # abre cada fonte e aponta links mortos

Formato:
{
  "tema": "IA no mundo", "periodo": {"de": "2026-01-01", "ate": "2026-12-02"},
  "frentes": [{"id": "modelos", "nome": "Modelos", "perguntas": ["O que saiu?"], "minimo": 6}],
  "fontes": {"ANT_H": {"label": "Anthropic · Série H", "url": "https://…", "date": "2026-05-28", "tipo": "primaria",
                        "idioma": "en", "regiao": "eua"}},
  "fatos": [{"id": "f1", "frente": "dinheiro", "data": "2026-05-28", "fato": "Anthropic levanta US$ 65 bi a US$ 965 bi",
             "numero": "65", "fontes": ["ANT_H"], "confianca": "alta", "conflito": "opcional: o que diverge"}]
}
tipo: primaria (a própria empresa, órgão, documento, artigo científico) | grande (grande veículo) | secundaria
confianca: alta (fonte primária ou dois grandes veículos) | media (um grande veículo) | baixa (só secundária)
idioma: código da língua da fonte (en, pt, zh, ja, ko, es, fr, de, ar, hi…); regiao: eua, europa, china, asia, latam, brasil, africa, oriente-medio, global
numero: todo fato deve ter um número (valor, %, contagem, data-limite). O script mede quantos têm.
marco: true para fato sem número que mesmo assim importa (lançamento, lei, citação). Conta à parte.

Nas cenas da story, marque `"frente": "<id>"` para o script medir a cobertura.
"""
import argparse, json, re, sys
from collections import Counter, defaultdict
from pathlib import Path

# frentes que quase todo tema amplo tem; apague as que não fazem sentido e acrescente as próprias
FRENTES_AMPLAS = [
    ("atores", "Quem fez o ano", ["Quem foram os protagonistas (empresas, pessoas, times, países)?", "Quem subiu e quem caiu?"]),
    ("marcos", "Lançamentos e marcos", ["O que saiu ou aconteceu, com data?", "Qual foi o momento do ano?"]),
    ("dinheiro", "Dinheiro", ["Quanto foi investido, faturado, perdido?", "Quais os maiores valores, em ranking real?"]),
    ("regras", "Regras e governança", ["Que leis, decisões e órgãos mudaram o jogo?", "Como as próprias organizações se regularam?"]),
    ("riscos", "Riscos, medo e polêmicas", ["O que deu errado?", "O que assustou as pessoas e os mercados?"]),
    ("uso", "Uso e adoção", ["Quantas pessoas usaram, onde, com que frequência?"]),
    ("areas", "Impacto por área", ["O que mudou em saúde, ciência, educação, trabalho, cultura…? (divida em frentes próprias se render)"]),
    ("fisico", "Infraestrutura física", ["Energia, materiais, fábricas, lugares: o lado concreto do tema"]),
    ("lugares", "Países e lugares", ["Onde as coisas aconteceram? (vira mapa)"]),
    ("vozes", "Vozes e opinião", ["Frases curtas de quem fez o ano (até 15 palavras, com veículo e data)", "Pesquisas de opinião com %"]),
    ("local", "Recorte local", ["E no país ou na cidade de quem vai ver a retro?"]),
]
TIPOS = {"primaria", "grande", "secundaria"}
CONF = {"alta", "media", "baixa"}
NUMERICAS = {"bigNumber", "trend", "records", "topList", "countdown", "versus", "tally", "guess", "receipt", "deck", "months", "headlines", "quotes", "map", "summary"}

# ---------- números: o que a cena mostra tem de estar na base ----------
MESES = r"(?:jan(?:eiro|uary)?|fev(?:ereiro)?|feb(?:ruary)?|mar(?:ço|ch)?|abr(?:il)?|apr(?:il)?|mai(?:o)?|may|jun(?:ho|e)?|jul(?:ho|y)?|ago(?:sto)?|aug(?:ust)?|set(?:embro)?|sep(?:tember)?|out(?:ubro)?|oct(?:ober)?|nov(?:embro|ember)?|dez(?:embro)?|dec(?:ember)?)\b\.?"
ESCALA = {"mil": 1e3, "k": 1e3, "thousand": 1e3, "mi": 1e6, "milhão": 1e6, "milhões": 1e6, "m": 1e6, "million": 1e6,
          "bi": 1e9, "bilhão": 1e9, "bilhões": 1e9, "b": 1e9, "billion": 1e9, "tri": 1e12, "trilhão": 1e12, "trilhões": 1e12, "t": 1e12, "trillion": 1e12}
NUM = re.compile(r"(?<![\w.,])(\d{1,3}(?:[.,]\d{3})+(?:[.,]\d+)?|\d+(?:[.,]\d+)?)")
SKIP_KEYS = {"type", "frente", "sources", "object", "brand", "icon", "rarity", "hue", "number", "startRank", "answer", "options", "interval", "duration",
             "lat", "lon", "fatos", "derivados", "per", "slots", "pins"}
SEM_CONTA = {"cover", "chapter", "receipt", "quote", "eras"}   # sem número próprio a conferir (o recibo soma o que já foi conferido)


def _float(tok, lang):
    t = tok
    if re.fullmatch(r"\d{1,3}(?:[.,]\d{3})+", t) and not (lang == "pt" and "," in t) and not (lang == "en" and "." in t):
        return float(re.sub(r"[.,]", "", t))           # separador de milhar
    if lang == "pt":
        t = t.replace(".", "").replace(",", ".") if "," in t else (t.replace(".", "") if re.fullmatch(r"\d{1,3}(\.\d{3})+", t) else t)
    else:
        t = t.replace(",", "")
    try:
        return float(t)
    except ValueError:
        return None


def numeros(texto, lang):
    """Números de um texto, sem datas nem anos. Devolve a mantissa (16 em '16 mi') e o valor por extenso."""
    texto = re.sub(r"\d{1,2}/\d{1,2}(/\d{2,4})?", " ", texto)                          # 23/02, 23/02/2026
    texto = re.sub(rf"{MESES}\s*/\s*\d{{2,4}}", " ", texto, flags=re.I)                     # dez/25, out/2026
    texto = re.sub(r"\b(19|20)\d{2}\s*[-–]\s*\d{2}\b", " ", texto)                          # 2025-26
    texto = re.sub(rf"\b\d{{1,2}}\s*(?:de\s+)?{MESES}", " ", texto, flags=re.I)              # 24 abr, 3 de março
    texto = re.sub(rf"\b{MESES}\s*\d{{1,2}}\b(?!\s*(?:mi|bi|tri|%))", " ", texto, flags=re.I)   # Apr 24
    out = []
    for m in NUM.finditer(texto):
        v = _float(m.group(1), lang)
        if v is None or (1990 <= v <= 2100 and float(v).is_integer()):
            continue
        rest = texto[m.end():m.end() + 12].lower().strip()
        esc = next((k for k in sorted(ESCALA, key=len, reverse=True) if re.match(rf"{re.escape(k)}\b", rest)), None)
        out.append((v, v * ESCALA[esc] if esc else v))
    return out


def _texts(o, acc):
    if isinstance(o, dict):
        for k, v in o.items():
            if k not in SKIP_KEYS:
                _texts(v, acc)
    elif isinstance(o, list):
        for v in o:
            _texts(v, acc)
    elif isinstance(o, (int, float)) and not isinstance(o, bool):
        acc.append(str(o))
    elif isinstance(o, str):
        acc.append(o)
    return acc


def _bate(v, alvo):
    return any(abs(v - a) <= max(.051 * abs(a), 1e-9) for a in alvo)   # tolera arredondamento (1,475 mi → ~1,5 mi)


def novo(a):
    base = {
        "tema": a.tema, "periodo": {"de": a.de, "ate": a.ate},
        "frentes": [{"id": i, "nome": n, "perguntas": q, "minimo": 4} for i, n, q in FRENTES_AMPLAS],
        "fontes": {}, "fatos": [],
    }
    Path(a.o).write_text(json.dumps(base, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"{a.o}: {len(FRENTES_AMPLAS)} frentes. Ajuste as frentes ao tema e dispare um subagente de pesquisa por frente.")


def meses(de, ate):
    y, m = int(de[:4]), int(de[5:7])
    while (y, m) <= (int(ate[:4]), int(ate[5:7])):
        yield f"{y}-{m:02d}"
        y, m = (y + 1, 1) if m == 12 else (y, m + 1)


def conferir(a):
    P = json.loads(Path(a.arquivo).read_text(encoding="utf-8"))
    de, ate = P["periodo"]["de"], P["periodo"]["ate"]
    frentes = {f["id"]: f for f in P["frentes"]}
    fontes, fatos = P.get("fontes", {}), P.get("fatos", [])
    erros, avisos = [], []

    for k, f in fontes.items():
        if not str(f.get("url", "")).startswith(("https://", "http://")):
            erros.append(f"fonte {k}: sem url")
        if f.get("tipo") not in TIPOS:
            avisos.append(f"fonte {k}: tipo '{f.get('tipo')}' (use {', '.join(sorted(TIPOS))})")
    urls = Counter(f.get("url") for f in fontes.values())
    for u, n in urls.items():
        if n > 1: avisos.append(f"url repetida em {n} fontes: {u}")

    por_frente, por_mes, usadas, sem_numero, marcos = defaultdict(list), Counter(), set(), [], 0
    for k, f in fontes.items():
        if not f.get("idioma"): avisos.append(f"fonte {k}: sem 'idioma'")
    for x in fatos:
        fid = x.get("id", "?")
        if x.get("frente") not in frentes: erros.append(f"fato {fid}: frente '{x.get('frente')}' não existe")
        if not x.get("fontes"): erros.append(f"fato {fid}: sem fonte")
        for k in x.get("fontes", []):
            if k not in fontes: erros.append(f"fato {fid}: fonte '{k}' não está em 'fontes'")
            usadas.add(k)
        d = str(x.get("data", ""))
        if not re.match(r"^\d{4}-\d{2}(-\d{2})?$", d): avisos.append(f"fato {fid}: data '{d}' fora do formato AAAA-MM-DD")
        elif not (de[:len(d)] <= d <= ate[:len(d)]): avisos.append(f"fato {fid}: data {d} fora do período")
        else: por_mes[d[:7]] += 1
        if x.get("confianca") not in CONF: avisos.append(f"fato {fid}: confianca '{x.get('confianca')}'")
        if x.get("marco"): marcos += 1
        elif not str(x.get("numero", "")).strip(): sem_numero.append(fid)
        por_frente[x.get("frente")].append(x)

    print(f"\n{P['tema']} · {de} a {ate} · {len(fatos)} fatos · {len(fontes)} fontes\n")
    print(f"{'frente':<14}{'fatos':>6}{'alta':>6}{'média':>7}{'baixa':>7}{'primár.':>9}{'línguas':>9}{'regiões':>9}  situação")
    for fid, f in frentes.items():
        xs = por_frente.get(fid, [])
        c = Counter(x.get("confianca") for x in xs)
        prim = sum(1 for x in xs if any(fontes.get(k, {}).get("tipo") == "primaria" for k in x.get("fontes", [])))
        minimo = f.get("minimo", 4)
        fs = [fontes.get(k, {}) for x in xs for k in x.get("fontes", [])]
        langs, regs = {q.get("idioma") for q in fs if q.get("idioma")}, {q.get("regiao") for q in fs if q.get("regiao")}
        sit = "ok"
        if len(xs) < minimo: sit = f"LACUNA: faltam {minimo - len(xs)}"; erros.append(f"frente {fid}: {len(xs)} fatos (mínimo {minimo})")
        elif xs and c["baixa"] == len(xs): sit = "só confiança baixa"; avisos.append(f"frente {fid}: só fatos de confiança baixa")
        elif not prim: sit = "sem fonte primária"; avisos.append(f"frente {fid}: nenhuma fonte primária")
        elif len(langs) < f.get("linguas", 2): sit = "poucas línguas"; avisos.append(f"frente {fid}: fontes em {len(langs)} língua(s); pesquise em pelo menos {f.get('linguas', 2)}")
        print(f"{fid:<14}{len(xs):>6}{c['alta']:>6}{c['media']:>7}{c['baixa']:>7}{prim:>9}{len(langs):>9}{len(regs):>9}  {sit}")

    L = Counter(f.get("idioma") for f in fontes.values()); R = Counter(f.get("regiao") for f in fontes.values())
    print("\nfontes por língua: " + ", ".join(f"{k} {v}" for k, v in L.most_common()))
    print("fontes por região: " + ", ".join(f"{k} {v}" for k, v in R.most_common()))
    com_num = len(fatos) - len(sem_numero) - marcos
    pct = 100 * com_num / max(len(fatos), 1)
    print(f"fatos com número: {com_num} de {len(fatos)} ({pct:.0f}%) · marcos sem número (lançamento, lei, citação): {marcos}")
    if marcos > .25 * len(fatos): avisos.append(f"{marcos} marcos sem número: procure o número de cada um (usuários, valor, votos, prazo)")
    if pct < 85: avisos.append(f"só {pct:.0f}% dos fatos têm número (meta: 85%+): {', '.join(sem_numero[:10])}")
    if len(L) < 4: avisos.append(f"fontes em só {len(L)} línguas; tema amplo pede o mundo todo (meta: 4+)")
    vazios = [m for m in meses(de, ate) if not por_mes[m]]
    print("\nfatos por mês: " + "  ".join(f"{m[5:]}:{por_mes[m]}" for m in meses(de, ate)))
    if vazios: avisos.append(f"meses sem fato: {', '.join(vazios)} (a cena 'months' precisa de um fato por mês)")
    conflitos = [x for x in fatos if x.get("conflito")]
    if conflitos:
        print(f"\nconflitos anotados ({len(conflitos)}): diga no receipt qual valor foi usado e por quê")
        for x in conflitos: print(f"  {x.get('id')}: {x['conflito']}")
    sobras = set(fontes) - usadas
    if sobras: avisos.append(f"{len(sobras)} fontes sem fato: {', '.join(sorted(sobras)[:8])}{'…' if len(sobras) > 8 else ''}")

    for sp in a.story or []:
        st = json.loads(Path(sp).read_text(encoding="utf-8"))
        urls_base = {f.get("url") for f in fontes.values()}
        cob = Counter(s.get("frente") for s in st["scenes"] if s.get("frente"))
        print(f"\n{sp}: {len(st['scenes'])} cenas · cenas por frente: " + ", ".join(f"{k} {cob[k]}" for k in frentes if cob[k]))
        faltam = [k for k in frentes if not cob[k] and por_frente.get(k)]
        if faltam: avisos.append(f"{Path(sp).name}: frentes com fatos mas sem cena: {', '.join(faltam)}")
        if not st.get("asOf"): avisos.append(f"{Path(sp).name}: falta 'asOf' (data de corte)")
        lang = "en" if str(st.get("locale", "pt")).startswith("en") else "pt"
        url2key = {f.get("url"): k for k, f in fontes.items()}
        fatos_por_id = {x.get("id"): x for x in fatos}
        soltos = 0
        for i, s in enumerate(st["scenes"], 1):
            src = s.get("sources") or []
            # números da cena × fatos das fontes que ela cita (ou dos fatos que ela nomeia em "fatos")
            if s["type"] not in SEM_CONTA and src:
                chaves = {url2key.get(x.get("url")) for x in src}
                cand = [x for x in fatos if set(x.get("fontes", [])) & chaves] + [fatos_por_id[f] for f in s.get("fatos", []) if f in fatos_por_id]
                for f in s.get("fatos", []):
                    if f not in fatos_por_id: erros.append(f"{Path(sp).name} cena {i}: fato '{f}' não existe na base")
                alvo = set()
                for x in cand:
                    for mant, full in numeros(x.get("fato", ""), "pt"): alvo |= {mant, full}
                    try:
                        n = float(str(x.get("numero", "")).replace(",", "."))
                        alvo |= {n} | {n / d for d in (1e3, 1e6, 1e9, 1e12) if n >= d}
                    except ValueError:
                        pass
                vistos = set(float(d) for d in s.get("derivados", []))   # contas da redação, explicadas no receipt
                uesc = next((ESCALA[w] for w in re.findall(r"[a-zá-ú]+", str(s.get("unit", "")).lower()) if w in ESCALA), 1)
                for txt in _texts({k: v for k, v in s.items() if k != "receipt"}, []):
                    achados = numeros(txt, lang)
                    if re.fullmatch(r"-?\d+(\.\d+)?", txt.strip()) and uesc != 1:   # valor numérico com a unidade em outro campo ("1200" + "mi")
                        achados = [(v, v * uesc) for v, _ in achados]
                    for mant, full in achados:
                        if mant in vistos or mant <= 1: continue
                        vistos.add(mant)
                        if not (_bate(mant, alvo) or _bate(full, alvo)):
                            soltos += 1
                            msg = f"{Path(sp).name} cena {i} ({s['type']}): '{txt[:60]}' mostra {mant:g} sem fato correspondente nas fontes citadas"
                            (erros if a.estrito else avisos).append(msg)
            if s["type"] in NUMERICAS and not src:
                erros.append(f"{Path(sp).name} cena {i} ({s['type']}): sem 'sources'")
            for x in src:
                if x.get("url") not in urls_base:
                    avisos.append(f"{Path(sp).name} cena {i}: fonte fora da base ({x.get('url')})")

    if avisos:
        print(f"\navisos ({len(avisos)}):"); [print("  - " + m) for m in avisos]
    if erros:
        print(f"\nERROS ({len(erros)}):"); [print("  - " + m) for m in erros]
        sys.exit(1)
    print("\nbase ok")


def links(a):
    """Visita cada URL da base (em paralelo) e classifica. 401/403/429 costuma ser bloqueio a robôs, não link morto:
    esses ficam para abrir no navegador. 404, 410 e falha de DNS são mortos de verdade."""
    import urllib.request, urllib.error, urllib.parse, socket, datetime
    from concurrent.futures import ThreadPoolExecutor
    P = json.loads(Path(a.arquivo).read_text(encoding="utf-8"))
    fontes = P.get("fontes", {})
    UA = "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124 Safari/537.36"

    def visita(item):
        k, f = item
        url = f.get("url", "")
        url = urllib.parse.quote(url, safe=":/?#[]@!$&'()*+,;=%~")   # endereços com acentos ou outros alfabetos
        try:
            req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept": "text/html,*/*", "Accept-Language": "en,pt;q=0.8"})
            with urllib.request.urlopen(req, timeout=a.timeout) as r:
                r.read(2048)
                return k, "ok", r.status
        except urllib.error.HTTPError as e:
            return k, ("bloqueado" if e.code in (401, 403, 429, 451, 999) else "morto" if e.code in (404, 410) else "erro"), e.code
        except (urllib.error.URLError, socket.timeout, TimeoutError, ConnectionError) as e:
            r = str(getattr(e, "reason", e))
            return k, ("fora do ar" if "Name or service" in r or "nodename" in r or "getaddrinfo" in r else "tempo esgotado" if "timed out" in r else "erro"), r[:60]
        except Exception as e:
            return k, "erro", str(e)[:60]

    with ThreadPoolExecutor(a.paralelo) as ex:
        res = sorted(ex.map(visita, fontes.items()), key=lambda x: (x[1] != "morto", x[1] != "fora do ar", x[1], x[0]))
    cont = Counter(r[1] for r in res)
    print(f"{len(res)} links: " + ", ".join(f"{k} {v}" for k, v in cont.most_common()))
    for k, st, cod in res:
        if st != "ok":
            print(f"  {st:<15} {k:<14} {cod}  {fontes[k]['url'][:90]}")
    if a.gravar:
        hoje = datetime.date.today().isoformat()
        for k, st, cod in res:
            fontes[k]["link"] = {"status": st, "codigo": str(cod), "visto": hoje}
        Path(a.arquivo).write_text(json.dumps(P, ensure_ascii=False, indent=1), encoding="utf-8")
        print(f"status gravado em {a.arquivo} (campo 'link' de cada fonte)")
    if cont.get("morto") or cont.get("fora do ar"):
        print("\nTroque os links mortos por outra fonte do mesmo fato (ou um arquivo do web.archive.org) antes de publicar.")
        sys.exit(1)


ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
sub = ap.add_subparsers(dest="cmd", required=True)
n = sub.add_parser("novo"); n.add_argument("tema"); n.add_argument("--de", required=True); n.add_argument("--ate", required=True); n.add_argument("-o", default="pesquisa.json")
c = sub.add_parser("conferir"); c.add_argument("arquivo"); c.add_argument("--story", action="append")
c.add_argument("--estrito", action="store_true", help="número da cena sem fato na base vira erro")
l = sub.add_parser("links"); l.add_argument("arquivo"); l.add_argument("--gravar", action="store_true", help="grava o status em cada fonte")
l.add_argument("--paralelo", type=int, default=16); l.add_argument("--timeout", type=float, default=15)
a = ap.parse_args()
{"novo": novo, "conferir": conferir, "links": links}[a.cmd](a)
