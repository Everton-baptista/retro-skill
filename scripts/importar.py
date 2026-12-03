#!/usr/bin/env python3
"""Importa dados SEM integração: lê exports oficiais, e-mails, agenda, fotos, extratos e planilhas
e devolve uma planilha única de eventos (data, item, valor, pessoa, grupo, texto, lat, lon, fonte)
que o fatos.py entende.

    python3 scripts/importar.py <arquivo ou pasta> [--tipo X] [-o eventos.csv]
    python3 scripts/importar.py --listar          # fontes suportadas
    python3 scripts/importar.py --modelo pedidos  # planilha modelo para preencher à mão ou a partir de prints

O tipo é detectado pelo nome e conteúdo; force com --tipo quando precisar.
Nada sai da máquina: tudo é lido localmente.
"""
import argparse, csv, email.header, email.utils, json, mailbox, re, sys, zipfile, io
from datetime import datetime, timezone, timedelta
from pathlib import Path

COLS = ["data", "item", "valor", "pessoa", "grupo", "texto", "lat", "lon", "fonte"]
SKILL = Path(__file__).resolve().parent.parent

FONTES = {
    "whatsapp":  "Conversa exportada do WhatsApp (.txt). Celular: conversa > ⋮/nome > Exportar conversa > Sem mídia.",
    "spotify":   "Spotify > Conta > Privacidade > Baixar seus dados. Arquivos StreamingHistory*.json ou Streaming_History_Audio_*.json.",
    "instagram": "Instagram > Sua atividade > Baixar suas informações > formato JSON. Posts, seguidores, curtidas, comentários e mensagens.",
    "tiktok":    "TikTok > Configurações > Conta > Baixar seus dados > JSON (user_data*.json).",
    "youtube":   "Google Takeout > YouTube > histórico (watch-history.json).",
    "netflix":   "Netflix > Conta > Perfil > Atividade de visualização > Baixar tudo (ViewingActivity.csv).",
    "saude":     "Apple Saúde > Perfil > Exportar todos os dados (export.xml): peso, passos, sono. Use --medida para peso.",
    "strava":    "Strava > Configurações > Minha conta > Baixar ou excluir conta > Solicitar arquivo (activities.csv).",
    "goodreads": "Goodreads > My Books > Import and export > Export Library (CSV). Skoob: exportar estante.",
    "agenda":    "Calendário exportado em .ics (Google Agenda > Configurações > Importar e exportar; Apple Calendário > Exportar).",
    "email":     "Caixa de e-mail em .mbox (Google Takeout > Gmail, ou exportar uma pasta/etiqueta). Bom para recibos: iFood, Uber, compras.",
    "fotos":     "Uma pasta de fotos: lê data e GPS (EXIF) de cada uma. Vira calendário, horários e mapa de lugares.",
    "extrato":   "Extrato bancário em OFX ou CSV (app do banco > extrato > exportar).",
    "git":       "Uma pasta com repositórios git: commits por projeto, horário e linguagem.",
    "linkedin":  "LinkedIn > Configurações > Privacidade de dados > Obter uma cópia dos seus dados (ZIP): posts, conexões, reações, comentários. Painel de análises: scripts/navegador/linkedin.js.",
    "claudecode": "Sessões do Claude Code nesta máquina (~/.claude/projects): pedidos por projeto e, com --metrica ferramentas, as ferramentas usadas. Só metadados.",
    "csv":       "Qualquer planilha CSV/JSON: informe --data, --item, --valor (nomes das colunas).",
}

MODELOS = {
    "pedidos":  ["data", "item", "valor", "grupo", "texto"],          # restaurante, total, nº do pedido, prato
    "mecanico": ["data", "item", "valor", "texto", "km"],             # oficina, custo, serviço, km do carro
    "peso":     ["data", "valor"],
    "treinos":  ["data", "item", "valor", "texto"],                   # atividade, minutos, local
    "leitura":  ["data", "item", "valor", "pessoa", "texto"],         # livro, páginas, autor, nota
    "viagens":  ["data", "item", "valor", "lat", "lon", "texto"],     # cidade, gasto, coordenadas
    "geral":    COLS[:-1],
}


def row(data, item="", valor="", pessoa="", grupo="", texto="", lat="", lon="", fonte=""):
    if isinstance(data, datetime):
        if data.tzinfo:
            data = data.astimezone().replace(tzinfo=None)
        data = data.strftime("%Y-%m-%d %H:%M:%S")
    return {"data": data, "item": item, "valor": valor, "pessoa": pessoa, "grupo": grupo, "texto": (texto or "")[:300], "lat": lat, "lon": lon, "fonte": fonte}


def ts(v):
    """Aceita epoch (s/ms), ISO e formatos comuns."""
    if v in (None, ""):
        return None
    if isinstance(v, (int, float)) or re.fullmatch(r"\d{10,13}", str(v)):
        v = float(v); v = v / 1000 if v > 1e11 else v
        return datetime.fromtimestamp(v)
    s = str(v).strip().replace("Z", "+00:00").replace(" UTC", "+00:00")
    for f in (None, "%Y-%m-%d %H:%M", "%Y-%m-%d", "%d/%m/%Y %H:%M:%S", "%d/%m/%Y %H:%M", "%d/%m/%Y", "%m/%d/%Y", "%Y/%m/%d", "%b %d, %Y", "%b %d, %Y, %I:%M:%S %p", "%d %b %Y", "%Y%m%dT%H%M%S", "%Y%m%d"):
        try:
            d = datetime.fromisoformat(s) if f is None else datetime.strptime(s, f)
            return d.astimezone().replace(tzinfo=None) if d.tzinfo else d
        except ValueError:
            continue
    return None


def fix_meta(s):
    """O export JSON da Meta (Instagram/Facebook) vem com texto em latin-1 duplo; desfaz."""
    try:
        return s.encode("latin-1").decode("utf-8")
    except (UnicodeEncodeError, UnicodeDecodeError, AttributeError):
        return s


def files_of(path, pattern):
    p = Path(path)
    if p.is_dir():
        return sorted(p.rglob(pattern))
    if p.suffix == ".zip":
        z = zipfile.ZipFile(p)
        return [(z, n) for n in z.namelist() if Path(n).match(pattern)]
    return [p]


def read(f):
    if isinstance(f, tuple):
        return f[0].read(f[1]).decode("utf-8", "ignore")
    return Path(f).read_text(encoding="utf-8", errors="ignore")


# ---------------- adaptadores ----------------
def imp_whatsapp(path, a):
    pat = re.compile(r"^\[?(\d{1,2}/\d{1,2}/\d{2,4})[,\s]+(\d{1,2}:\d{2})(?::\d{2})?\]?\s*(?:-\s*)?([^:]{1,60}?):\s(.*)$")
    out, cur = [], None
    for f in files_of(path, "*.txt"):
        for line in read(f).splitlines():
            line = line.replace("‎", "").replace(" ", " ")
            m = pat.match(line)
            if m:
                d = ts(f"{m[1]} {m[2]}") or ts(m[1])
                cur = row(d, item=m[3].strip(), pessoa=m[3].strip(), texto=m[4], fonte="whatsapp"); out.append(cur)
            elif cur:
                cur["texto"] = (cur["texto"] + " " + line)[:300]
    return out


def imp_spotify(path, a):
    out = []
    for f in files_of(path, "*.json"):
        if "Streaming" not in str(f) and "endsong" not in str(f):
            continue
        for e in json.loads(read(f)):
            artist = e.get("artistName") or e.get("master_metadata_album_artist_name") or e.get("episode_show_name")
            track = e.get("trackName") or e.get("master_metadata_track_name") or e.get("episode_name")
            ms = e.get("msPlayed", e.get("ms_played", 0)) or 0
            if not artist or ms < 30000:            # como o Spotify: só conta acima de 30 s
                continue
            out.append(row(ts(e.get("endTime") or e.get("ts")), item=artist, valor=round(ms / 60000, 2), texto=track, grupo=e.get("master_metadata_album_album_name", ""), fonte="spotify"))
    return out


def imp_instagram(path, a):
    out = []
    for f in files_of(path, "*.json"):
        name = str(f[1] if isinstance(f, tuple) else f).lower()
        try:
            data = json.loads(read(f))
        except json.JSONDecodeError:
            continue
        if "message_" in name and isinstance(data, dict) and "messages" in data:
            conv = fix_meta(data.get("title", ""))
            for m in data["messages"]:
                out.append(row(ts(m.get("timestamp_ms")), item=fix_meta(m.get("sender_name", "")), pessoa=fix_meta(m.get("sender_name", "")), grupo=conv, texto=fix_meta(m.get("content", "")), fonte="instagram:mensagens"))
            continue
        def walk(x, kind):
            if isinstance(x, dict):
                if "timestamp" in x and ("value" in x or "href" in x):
                    out.append(row(ts(x["timestamp"]), item=kind, pessoa=fix_meta(x.get("value") or ""), texto=x.get("href", ""), fonte=f"instagram:{kind}"))
                elif "creation_timestamp" in x:
                    out.append(row(ts(x["creation_timestamp"]), item=kind, texto=fix_meta(x.get("title", "")), fonte=f"instagram:{kind}"))
                    return
                for v in x.values():
                    walk(v, kind)
            elif isinstance(x, list):
                for v in x:
                    walk(v, kind)
        kind = next((k for k in ["followers", "following", "liked_posts", "liked_comments", "post_comments", "posts", "stories", "reels", "saved"] if k in name), Path(name).stem)
        walk(data, kind)
    return out


def imp_tiktok(path, a):
    out = []
    for f in files_of(path, "*.json"):
        data = json.loads(read(f))
        def walk(x, label):
            if isinstance(x, dict):
                if "Date" in x and len(x) <= 6:
                    out.append(row(ts(x["Date"]), item=label, texto=x.get("Link") or x.get("VideoLink") or x.get("Comment", ""), fonte=f"tiktok:{label}"))
                    return
                for k, v in x.items():
                    walk(v, k)
            elif isinstance(x, list):
                for v in x:
                    walk(v, label)
        walk(data, "atividade")
    nomes = {"VideoList": "vídeo assistido", "ItemFavoriteList": "curtida", "ShareHistoryList": "compartilhamento", "CommentsList": "comentário",
             "FavoriteVideoList": "vídeo salvo", "SearchList": "busca", "Following": "seguindo", "FansList": "seguidor"}
    for r in out:
        r["item"] = nomes.get(r["item"], r["item"])
    return out


def imp_youtube(path, a):
    out = []
    for f in files_of(path, "*watch-history*.json"):
        for e in json.loads(read(f)):
            ch = (e.get("subtitles") or [{}])[0].get("name", "")
            out.append(row(ts(e.get("time")), item=ch or "(sem canal)", texto=re.sub(r"^(Watched|Assistiu a|Assistiu)\s+", "", e.get("title", "")), fonte="youtube"))
    return out


def imp_netflix(path, a):
    out = []
    for f in files_of(path, "*.csv"):
        for r in csv.DictReader(io.StringIO(read(f))):
            t = r.get("Title", ""); d = r.get("Duration", "0:0:0").split(":")
            mins = int(d[0]) * 60 + int(d[1]) if len(d) >= 2 and d[0].isdigit() else ""
            out.append(row(ts(r.get("Start Time")), item=t.split(":")[0].strip(), valor=mins, pessoa=r.get("Profile Name", ""), texto=t, fonte="netflix"))
    return out


def imp_saude(path, a):
    import xml.etree.ElementTree as ET
    want = {"HKQuantityTypeIdentifierBodyMass": "peso", "HKQuantityTypeIdentifierStepCount": "passos", "HKQuantityTypeIdentifierActiveEnergyBurned": "calorias",
            "HKQuantityTypeIdentifierDistanceWalkingRunning": "km", "HKCategoryTypeIdentifierSleepAnalysis": "sono"}
    out = []
    for f in files_of(path, "export*.xml"):
        src = f if not isinstance(f, tuple) else io.BytesIO(f[0].read(f[1]))
        for _, el in ET.iterparse(src, events=("end",)):
            if el.tag == "Record" and el.get("type") in want:
                k = want[el.get("type")]
                if a.metrica and k != a.metrica:
                    el.clear(); continue
                v = el.get("value")
                if k == "sono":
                    s, e = ts(el.get("startDate")), ts(el.get("endDate"))
                    v = round((e - s).total_seconds() / 3600, 2) if s and e else ""
                out.append(row(ts(el.get("startDate")), item=k, valor=v, fonte="saude"))
            el.clear()
    return out


def imp_strava(path, a):
    out = []
    for f in files_of(path, "activities.csv"):
        for r in csv.DictReader(io.StringIO(read(f))):
            out.append(row(ts(r.get("Activity Date")), item=r.get("Activity Type", ""), valor=r.get("Distance", ""), texto=r.get("Activity Name", ""), grupo=r.get("Elapsed Time", ""), fonte="strava"))
    return out


def imp_goodreads(path, a):
    out = []
    for f in files_of(path, "*.csv"):
        for r in csv.DictReader(io.StringIO(read(f))):
            d = r.get("Date Read") or r.get("Data de leitura") or r.get("Data leitura")
            if not d:
                continue
            out.append(row(ts(d), item=r.get("Title") or r.get("Título", ""), valor=r.get("Number of Pages") or r.get("Páginas", ""), pessoa=r.get("Author") or r.get("Autor", ""), texto=f"nota {r.get('My Rating', '')}", fonte="leitura"))
    return out


def imp_agenda(path, a):
    out = []
    for f in files_of(path, "*.ics"):
        txt = re.sub(r"\r?\n[ \t]", "", read(f))
        for ev in re.findall(r"BEGIN:VEVENT(.*?)END:VEVENT", txt, re.S):
            g = lambda k: (re.search(rf"^{k}[^:]*:(.*)$", ev, re.M) or [None, ""])[1].strip()
            s, e = ts(g("DTSTART")), ts(g("DTEND"))
            dur = round((e - s).total_seconds() / 3600, 2) if s and e else ""
            out.append(row(s, item=g("SUMMARY").replace("\\,", ","), valor=dur, texto=g("LOCATION").replace("\\,", ","), fonte="agenda"))
    return out


def imp_email(path, a):
    out = []
    for f in files_of(path, "*.mbox"):
        for msg in mailbox.mbox(str(f)):
            name, addr = email.utils.parseaddr(msg.get("From", ""))
            dom = addr.split("@")[-1].lower() if "@" in addr else ""
            subj = str(email.header.make_header(email.header.decode_header(msg.get("Subject", "") or "")))
            if a.filtro and not re.search(a.filtro, subj + " " + name + " " + dom, re.I):
                continue
            try:
                d = email.utils.parsedate_to_datetime(msg.get("Date"))
            except Exception:
                continue
            valor = ""
            m = re.search(r"R\$\s?([\d.]+,\d{2})", subj)
            if m:
                valor = m[1].replace(".", "").replace(",", ".")
            out.append(row(d, item=name or dom, grupo=dom, valor=valor, texto=subj, fonte="email"))
    return out


def imp_fotos(path, a):
    from PIL import Image, ExifTags
    cities = json.loads((SKILL / "runtime/vendor/map/cities.json").read_text(encoding="utf-8"))
    def near(lat, lon):
        import math
        best = min(cities.items(), key=lambda kv: (kv[1][0] - lat) ** 2 + ((kv[1][1] - lon) * math.cos(math.radians(lat))) ** 2)
        d = math.dist((best[1][0], best[1][1] * math.cos(math.radians(lat))), (lat, lon * math.cos(math.radians(lat)))) * 111
        return best[0] if d < 80 else f"{lat:.2f},{lon:.2f}"
    def dms(v, ref):
        x = float(v[0]) + float(v[1]) / 60 + float(v[2]) / 3600
        return -x if ref in ("S", "W") else x
    out = []
    p = Path(path)
    for f in sorted(x for x in p.rglob("*") if x.suffix.lower() in (".jpg", ".jpeg", ".heic", ".png", ".tif", ".webp")):
        try:
            im = Image.open(f); ex = im.getexif()
        except Exception:
            continue
        d = ts((ex.get_ifd(0x8769).get(36867) or ex.get(306) or "").replace(":", "-", 2)) if ex else None
        if not d:
            d = datetime.fromtimestamp(f.stat().st_mtime) if a.data_arquivo else None
        if not d:
            continue
        lat = lon = ""; place = ""
        gps = ex.get_ifd(0x8825) if ex else {}
        if gps and 2 in gps and 4 in gps:
            lat, lon = round(dms(gps[2], gps.get(1, "N")), 5), round(dms(gps[4], gps.get(3, "E")), 5)
            place = near(lat, lon)
        out.append(row(d, item=place or "sem local", lat=lat, lon=lon, texto=f.name, fonte="fotos"))
    return out


def imp_extrato(path, a):
    out = []
    p = Path(path)
    if p.suffix.lower() == ".ofx":
        txt = read(p)
        for tr in re.findall(r"<STMTTRN>(.*?)</STMTTRN>", txt, re.S | re.I):
            g = lambda k: (re.search(rf"<{k}>([^<\r\n]*)", tr, re.I) or [None, ""])[1].strip()
            out.append(row(ts(g("DTPOSTED")[:8]), item=g("NAME") or g("MEMO"), valor=g("TRNAMT"), texto=g("MEMO"), fonte="extrato"))
        return out
    return imp_csv(path, a)


def imp_git(path, a):
    import subprocess
    out = []
    base = Path(path)
    gits = [g for g in base.rglob(".git") if g.is_dir() and not any(x.startswith(".") for x in g.parent.relative_to(base).parts)]
    # originais antes de cópias (backup, worktree), para o commit ficar com o repositório certo
    gits.sort(key=lambda g: (any(w in g.parent.name.lower() for w in ("backup", "worktree", "copy", "copia")), str(g)))
    for g in gits:
        repo = g.parent
        log = subprocess.run(["git", "-C", str(repo), "log", "--all", "--no-merges", "--date=iso-strict", "--pretty=format:%H|%ad|%an|%ae|%s"], capture_output=True, text=True, errors="ignore").stdout
        for line in log.splitlines():
            h, d, an, ae, s = (line.split("|", 4) + [""] * 5)[:5]
            if a.autor and not re.search(a.autor, an + " " + ae, re.I):
                continue
            out.append(row(ts(d), item=repo.name, pessoa=an, grupo=h, texto=s, fonte="git"))
    seen, uniq = set(), []
    for r in out:
        if r["grupo"] not in seen:
            seen.add(r["grupo"]); uniq.append(r)
    return uniq


def imp_linkedin(path, a):
    """Export oficial do LinkedIn (Configurações > Privacidade de dados > Obter uma cópia dos seus dados).
    Posts (Shares.csv), conexões (Connections.csv, só empresa e cargo, sem nomes), reações, comentários e convites."""
    out = []
    def table(f):
        lines = read(f).splitlines()
        k = next((i for i, l in enumerate(lines) if l.count(",") >= 2 and not l.lower().startswith("notes")), 0)  # pula as notas do topo
        return list(csv.DictReader(io.StringIO("\n".join(lines[k:]))))
    for f in files_of(path, "*.csv"):
        n = Path(f[1] if isinstance(f, tuple) else f).name.lower()
        if n == "shares.csv":
            for r in table(f):
                out.append(row(ts(r.get("Date")), item="post", texto=(r.get("ShareCommentary") or "").replace("\n", " "), grupo=r.get("ShareLink", ""), fonte="linkedin:post"))
        elif n == "connections.csv":
            for r in table(f):
                out.append(row(ts(r.get("Connected On")), item="conexão", grupo=r.get("Company", ""), texto=r.get("Position", ""), fonte="linkedin:conexao"))
        elif n == "reactions.csv":
            for r in table(f):
                out.append(row(ts(r.get("Date")), item="reação", texto=r.get("Type", ""), fonte="linkedin:reacao"))
        elif n == "comments.csv":
            for r in table(f):
                out.append(row(ts(r.get("Date")), item="comentário", texto=(r.get("Message") or "")[:200], fonte="linkedin:comentario"))
        elif n == "invitations.csv":
            for r in table(f):
                out.append(row(ts(r.get("Sent At")), item="convite " + ("enviado" if (r.get("Direction") or "").upper().startswith("OUT") else "recebido"), fonte="linkedin:convite"))
    return out


def imp_claudecode(path, a):
    """Metadados das sessões do Claude Code (~/.claude/projects): seus pedidos e as ferramentas usadas. Não guarda o texto."""
    import os, glob
    base = Path(path or Path.home() / ".claude/projects")
    out, seen = [], set()
    def proj(cwd):
        m = re.search(r"/projetos/([^/]+)", cwd or "")
        return m.group(1) if m else (os.path.basename((cwd or "").rstrip("/")) or "?")
    for f in glob.glob(str(base / "*/*.jsonl")) + glob.glob(str(base / "*/*/*.jsonl")):
        for line in open(f, errors="ignore"):
            try:
                d = json.loads(line)
            except Exception:
                continue
            m, t = d.get("message"), d.get("type")
            if not isinstance(m, dict) or not d.get("timestamp"):
                continue
            c, pj, sid = m.get("content"), proj(d.get("cwd")), d.get("sessionId", "")
            if t == "user" and not d.get("isSidechain"):
                human = isinstance(c, str) or (isinstance(c, list) and any(isinstance(b, dict) and b.get("type") == "text" for b in c) and not any(isinstance(b, dict) and b.get("type") == "tool_result" for b in c))
                if human and not (isinstance(c, str) and c.startswith(("<command-", "<local-command", "<system-reminder", "Caveat:"))):
                    out.append(row(ts(d["timestamp"]), item=pj, grupo=sid, fonte="claude:pedido"))
            elif t == "assistant" and a.metrica == "ferramentas":
                for b in c if isinstance(c, list) else []:
                    if isinstance(b, dict) and b.get("type") == "tool_use" and b.get("id") not in seen:
                        seen.add(b.get("id")); n = b.get("name", "")
                        out.append(row(ts(d["timestamp"]), item=("mcp:" + n.split("__")[1]) if n.startswith("mcp__") else n, pessoa=pj, grupo=sid, fonte="claude:ferramenta"))
    return out


def imp_csv(path, a):
    p = Path(path)
    txt = read(p)
    if p.suffix.lower() in (".json", ".jsonl"):
        data = [json.loads(l) for l in txt.splitlines() if l.strip()] if p.suffix == ".jsonl" else json.loads(txt)
        if isinstance(data, dict):
            data = next((v for v in data.values() if isinstance(v, list)), [data])
    else:
        dialect = csv.Sniffer().sniff(txt[:4096], delimiters=",;\t|") if txt.strip() else csv.excel
        data = list(csv.DictReader(io.StringIO(txt), dialect=dialect))
    keys = list(data[0].keys()) if data else []
    guess = lambda *ns: next((k for n in ns for k in keys if n in k.lower()), None)
    cd = a.data or guess("data", "date", "dia", "time", "hora")
    ci = a.item or guess("item", "nome", "name", "produto", "restaurante", "título", "title", "categoria", "descri")
    cv = a.valor or guess("valor", "value", "total", "preço", "price", "amount", "quantidade", "km", "kg")
    if not cd:
        sys.exit(f"não achei a coluna de data; use --data. Colunas: {keys}")
    return [row(ts(r.get(cd)), item=r.get(ci, "") if ci else "", valor=r.get(cv, "") if cv else "", texto=" · ".join(str(r[k]) for k in keys if k not in (cd, ci, cv))[:300], fonte="csv") for r in data]


ADAPT = {"linkedin": imp_linkedin, "claudecode": imp_claudecode, "whatsapp": imp_whatsapp, "spotify": imp_spotify, "instagram": imp_instagram, "tiktok": imp_tiktok, "youtube": imp_youtube, "netflix": imp_netflix,
         "saude": imp_saude, "strava": imp_strava, "goodreads": imp_goodreads, "agenda": imp_agenda, "email": imp_email, "fotos": imp_fotos,
         "extrato": imp_extrato, "git": imp_git, "csv": imp_csv}


def detect(path):
    p = Path(path); n = p.name.lower()
    if p.is_dir():
        if any(p.rglob(".git")):
            return "git"
        names = " ".join(x.name.lower() for x in list(p.rglob("*"))[:3000])
        if "shares.csv" in names or "connections.csv" in names:
            return "linkedin"
        for k, keys in [("spotify", ["streaminghistory", "streaming_history"]), ("instagram", ["followers_1", "liked_posts", "message_1.json", "posts_1"]),
                        ("tiktok", ["user_data"]), ("youtube", ["watch-history"]), ("netflix", ["viewingactivity"]), ("saude", ["export.xml"]),
                        ("strava", ["activities.csv"])]:
            if any(x in names for x in keys):
                return k
        if any(x.suffix.lower() in (".jpg", ".jpeg", ".heic") for x in list(p.rglob("*"))[:3000]):
            return "fotos"
    if n.endswith(".txt"):
        return "whatsapp"
    if n.endswith(".ics"):
        return "agenda"
    if n.endswith(".mbox"):
        return "email"
    if n.endswith(".ofx"):
        return "extrato"
    if "user_data" in n:
        return "tiktok"
    if "viewingactivity" in n:
        return "netflix"
    if "watch-history" in n:
        return "youtube"
    if "streaminghistory" in n or "streaming_history" in n:
        return "spotify"
    if n.startswith("export") and n.endswith(".xml"):
        return "saude"
    if "goodreads" in n or "skoob" in n:
        return "goodreads"
    if n == "activities.csv":
        return "strava"
    if n.endswith(".zip"):
        z = " ".join(zipfile.ZipFile(p).namelist()).lower()
        if "shares.csv" in z or "connections.csv" in z:
            return "linkedin"
        for k, key in [("spotify", "streaming"), ("instagram", "followers_1"), ("youtube", "watch-history"), ("tiktok", "user_data")]:
            if key in z:
                return k
    return "csv"


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("caminho", nargs="?", help="arquivo, pasta ou .zip do export (claudecode: opcional)")
    ap.add_argument("--tipo", choices=sorted(ADAPT))
    ap.add_argument("-o", "--out")
    ap.add_argument("--listar", action="store_true")
    ap.add_argument("--modelo", choices=sorted(MODELOS))
    ap.add_argument("--data"); ap.add_argument("--item"); ap.add_argument("--valor")
    ap.add_argument("--filtro", help="e-mail: regex no assunto/remetente (ex.: 'pedido|recibo|order')")
    ap.add_argument("--metrica", help="saúde: peso, passos, calorias, km ou sono")
    ap.add_argument("--autor", help="git: regex de nome/e-mail do autor")
    ap.add_argument("--data-arquivo", action="store_true", help="fotos sem EXIF usam a data do arquivo")
    a = ap.parse_args()
    if a.listar:
        for k, v in FONTES.items():
            print(f"{k:10} {v}")
        return
    if a.modelo:
        out = Path(a.out or f"modelo-{a.modelo}.csv")
        with out.open("w", newline="", encoding="utf-8") as f:
            csv.writer(f).writerow(MODELOS[a.modelo])
        print(out, "— preencha uma linha por evento (data no formato 2026-03-15 20:30)")
        return
    if not a.caminho and a.tipo != "claudecode":
        ap.error("informe um arquivo ou pasta (ou --listar)")
    tipo = a.tipo or detect(a.caminho)
    rows = [r for r in ADAPT[tipo](a.caminho, a) if r["data"]]
    rows.sort(key=lambda r: r["data"])
    out = Path(a.out or f"eventos-{tipo}.csv")
    with out.open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=COLS); w.writeheader(); w.writerows(rows)
    from collections import Counter
    top = Counter(r["item"] for r in rows if r["item"]).most_common(5)
    print(f"{tipo}: {len(rows)} eventos de {rows[0]['data'][:10] if rows else '—'} a {rows[-1]['data'][:10] if rows else '—'} → {out}")
    if top:
        print("mais frequentes:", ", ".join(f"{k} ({n})" for k, n in top))
    has_val = any(r["valor"] not in ("", None) for r in rows)
    print(f"próximo passo: python3 scripts/fatos.py {out} --date data --item item" + (" --value valor" if has_val else "") + (" --group grupo" if any(r['grupo'] for r in rows) else "") + " -o fatos.json")


if __name__ == "__main__":
    main()
