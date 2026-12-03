#!/usr/bin/env python3
"""Gera uma retro em HTML único a partir de um story.json.

    python3 scripts/build.py examples/whatsapp-familia.json            # -> dist/whatsapp-familia.html
    python3 scripts/build.py minha.json -o /caminho/saida.html

Valores no formato {"$mock": "days" | "hours", ...} são expandidos em séries
plausíveis e determinísticas (mesma seed, mesma série), para montar uma retro
inteira sem dados reais.
"""
import argparse, base64, hashlib, json, math, random, re, sys, urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

REQUIRED = {
    "cover": [],
    "bigNumber": ["value"],
    "topList": ["title", "items"],
    "guess": ["question", "options", "answer", "reveal"],
    "clock": ["title", "hours"],
    "heatmap": ["title", "days"],
    "persona": ["name", "description"],
    "card": ["card"],
    "deck": ["title", "cards"],
    "countdown": ["items"],
    "hero": ["label"],
    "place": ["place"],
    "connection": ["left", "right"],
    "timeMachine": ["years"],
    "trend": ["points"],
    "stamps": ["place", "count"],
    "tally": ["value"],
    "records": ["items"],
    "map": ["pins"],
    "mascot": [],
    "eras": ["title", "eras"],
    "versus": ["left", "right", "metrics"],
    "chapter": ["title"],
    "headlines": ["items"],
    "quotes": ["items"],
    "months": ["months"],
    "receipt": ["title", "lines"],
    "quote": ["text"],
    "summary": ["stats"],
}


def mock_days(o):
    """Série diária: sazonalidade + fim de semana + ruído + dia de pico opcional."""
    r = random.Random(o.get("seed", 1))
    n, base = o.get("n", 365), o.get("base", 20)
    out = []
    for i in range(n):
        season = 1 + o.get("season", 0.35) * math.sin(2 * math.pi * i / n + o.get("phase", 0))
        week = o.get("weekend", 1.3) if i % 7 in (5, 6) else 1
        v = base * season * week * r.lognormvariate(0, 0.45)
        out.append(0 if r.random() < o.get("quiet", 0.03) else round(v))
    if "peakIndex" in o:
        out[o["peakIndex"]] = o.get("peakValue", round(max(out) * 1.8))
    return out


def mock_hours(o):
    """Curva de 24h com um pico principal e um secundário, somando `total`."""
    r = random.Random(o.get("seed", 1))
    peak, second, spread = o.get("peak", 21), o.get("second", 12), o.get("spread", 3.2)
    w = []
    for h in range(24):
        d = min(abs(h - peak), 24 - abs(h - peak))
        d2 = min(abs(h - second), 24 - abs(h - second))
        v = math.exp(-d * d / (2 * spread * spread)) + 0.3 * math.exp(-d2 * d2 / 6) + 0.015
        w.append(v * (1 if h == peak else r.uniform(0.82, 1.0)))
    k = o.get("total", 1000) / sum(w)
    return [round(v * k) for v in w]


def mock_trend(o):
    """Série de evolução de `start` até `end` em `n` pontos, com ruído e platôs realistas."""
    r = random.Random(o.get("seed", 1))
    n, a, b = o.get("n", 48), o["start"], o["end"]
    dec, noise, curve = o.get("dec", 1), o.get("noise", 0.012), o.get("curve", 0.8)
    out, plateau = [], 0
    for i in range(n):
        t = i / (n - 1)
        base = a + (b - a) * (t ** curve)
        if r.random() < 0.08:
            plateau = r.randint(2, 4)
        if plateau and out:
            plateau -= 1
            base = out[-1] + (b - a) * 0.002
        v = base + r.gauss(0, abs(a - b) * noise)
        out.append(round(v, dec))
    out[0], out[-1] = round(a, dec), round(b, dec)
    return out


MOCKS = {"days": mock_days, "hours": mock_hours, "trend": mock_trend}


def expand(x):
    if isinstance(x, dict):
        if "$mock" in x:
            return MOCKS[x["$mock"]](x)
        return {k: expand(v) for k, v in x.items()}
    if isinstance(x, list):
        return [expand(v) for v in x]
    return x


MIME = {".png": "image/png", ".jpg": "image/jpeg", ".jpeg": "image/jpeg", ".webp": "image/webp", ".gif": "image/gif", ".svg": "image/svg+xml", ".avif": "image/avif"}


def inline_images(x, base):
    """Troca caminhos locais em campos 'image' por data URIs, para o HTML sair autossuficiente."""
    if isinstance(x, list):
        return [inline_images(v, base) for v in x]
    if not isinstance(x, dict):
        return x
    out = {k: inline_images(v, base) for k, v in x.items()}
    img = out.get("image")
    if isinstance(img, str) and not img.startswith(("http://", "https://", "data:")):
        p = (base / img).resolve()
        if not p.is_file():
            sys.exit(f"imagem não encontrada: {img}")
        out["image"] = f"data:{MIME.get(p.suffix.lower(), 'application/octet-stream')};base64,{base64.b64encode(p.read_bytes()).decode()}"
    return out


VENDOR = ROOT / "runtime/vendor"
BASE = Path(".")
GSAP_FILES = ["gsap", "SplitText", "ScrambleTextPlugin", "DrawSVGPlugin", "CustomEase"]


def vendor_js(story):
    """Embute GSAP (com plugins) e canvas-confetti. theme.motion = "lite" desliga e usa só CSS."""
    if (story.get("theme") or {}).get("motion") == "lite":
        return ""
    parts = [(VENDOR / "gsap" / f"{f}.min.js").read_text(encoding="utf-8") for f in GSAP_FILES]
    parts.append((VENDOR / "confetti.browser.js").read_text(encoding="utf-8"))
    return "\n".join(parts)


# mesmas famílias de runtime/retro.js (FONTS); manter em sincronia
FONT_QUERIES = {
    "pop": "family=Bricolage+Grotesque:opsz,wght@12..96,400..800&family=Instrument+Serif:ital@0;1",
    "editorial": "family=Fraunces:ital,opsz,wght@0,9..144,300..900;1,9..144,300..900",
    "tech": "family=Space+Grotesk:wght@300..700&family=Instrument+Serif:ital@0;1",
    "wide": "family=Unbounded:wght@300..900&family=Instrument+Serif:ital@0;1",
}
FONT_SUBSETS = ("latin", "latin-ext")   # português, inglês, espanhol, francês, alemão; outras escritas usam a fonte do sistema


def _get(url, binary=False):
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124 Safari/537.36"})
    with urllib.request.urlopen(req, timeout=20) as r:
        data = r.read()
    return data if binary else data.decode("utf-8")


def fonts_css(story):
    """Baixa as fontes do tema uma vez (cache em runtime/vendor/fonts) e embute em base64.
    Assim a retro abre sem internet e não chama o Google ao ser aberta. Sem rede e sem cache, cai no link externo."""
    theme = story.get("theme") or {}
    if theme.get("webfonts") is False:
        return ""
    q = FONT_QUERIES.get(theme.get("font"), FONT_QUERIES["pop"]) + "&family=JetBrains+Mono:wght@400;700&display=swap"
    cache = VENDOR / "fonts"; cache.mkdir(parents=True, exist_ok=True)
    key = hashlib.sha1(q.encode()).hexdigest()[:12]
    css_file = cache / f"{key}.css"
    try:
        if not css_file.exists():
            css_file.write_text(_get("https://fonts.googleapis.com/css2?" + q), encoding="utf-8")
        css = css_file.read_text(encoding="utf-8")
        out = []
        for sub, block in re.findall(r"/\*\s*([\w-]+)\s*\*/\s*(@font-face\s*{[^}]*})", css):
            if sub not in FONT_SUBSETS:
                continue
            def inline(m):
                url = m.group(1)
                f = cache / (hashlib.sha1(url.encode()).hexdigest()[:16] + ".woff2")
                if not f.exists():
                    f.write_bytes(_get(url, binary=True))
                return "url(data:font/woff2;base64," + base64.b64encode(f.read_bytes()).decode() + ")"
            out.append(re.sub(r"url\((https://[^)]+)\)", inline, block))
        if not out:
            raise ValueError("nenhuma fonte encontrada")
        return "\n".join(out)
    except Exception as e:
        print(f"aviso: fontes não embutidas ({e}); a retro vai buscá-las na internet ao abrir", file=sys.stderr)
        return None


def used_icons(x, acc):
    if isinstance(x, dict):
        for k, v in x.items():
            if k == "icon" and isinstance(v, str):
                acc.add(v)
            else:
                used_icons(v, acc)
    elif isinstance(x, list):
        for v in x:
            used_icons(v, acc)
    return acc


def icons_js(story):
    """Ícones próprios + os do Lucide (2.491) que a história usar. Avisa nomes desconhecidos."""
    own = (ROOT / "runtime/icons.js").read_text(encoding="utf-8")
    own_names = set(re.findall(r'^\s+"?([\w-]+)"?:', own, re.M))
    lucide = json.loads((VENDOR / "lucide/lucide.json").read_text(encoding="utf-8"))
    extra, missing = {}, []
    for name in sorted(n for n in used_icons(story, set()) - own_names if not n.startswith("brand:")):
        if name in lucide:
            extra[name] = lucide[name]
        else:
            missing.append(name)
    if missing:
        print(f"aviso: ícones desconhecidos (ignorados): {', '.join(missing)}. Veja runtime/icons.js ou lucide.dev/icons", file=sys.stderr)
    return own + "\nObject.assign(window.RETRO_ICONS, " + json.dumps(extra) + ");"


# ---------- recursos visuais (objetos 3D, marcas, mapa) ----------
FLUENT_RAW = "https://raw.githubusercontent.com/microsoft/fluentui-emoji/main/"


def walk_values(x, key, acc):
    if isinstance(x, dict):
        for k, v in x.items():
            if k == key and isinstance(v, str):
                acc.add(v)
            else:
                walk_values(v, key, acc)
    elif isinstance(x, list):
        for v in x:
            walk_values(v, key, acc)
    return acc


def object_slug(name, index):
    """Aceita slug ("sushi"), nome ("hot beverage") ou o próprio emoji ("🍣") e devolve o slug do Fluent 3D."""
    import unicodedata, difflib
    n = name.strip().lower()
    slug = re.sub(r"[^a-z0-9]+", "-", n).strip("-")
    if slug in index:
        return slug
    chars = [c for c in name if not unicodedata.category(c).startswith("M") and c not in "\ufe0f\u200d"]
    if chars and all(ord(c) > 0x2000 for c in chars):
        try:
            s2 = re.sub(r"[^a-z0-9]+", "-", unicodedata.name(chars[0]).lower()).strip("-")
            if s2 in index:
                return s2
        except ValueError:
            pass
    close = difflib.get_close_matches(slug, index.keys(), n=3, cutoff=0.75)
    return close[0] if close and len(close) == 1 else None


def assets_js(story):
    out = []
    # objetos 3D (Fluent Emoji, MIT): baixa só os usados, guarda em cache
    objs = walk_values(story, "object", set())
    if objs:
        index = json.loads((VENDOR / "fluent3d/index.json").read_text(encoding="utf-8"))
        cache = VENDOR / "fluent3d/cache"; cache.mkdir(exist_ok=True)
        found, missing = {}, []
        for name in sorted(objs):
            slug = object_slug(name, index)
            if not slug:
                import difflib
                sug = difflib.get_close_matches(re.sub(r"[^a-z0-9]+", "-", name.lower()), index.keys(), n=4, cutoff=0.5)
                missing.append(f"{name} (parecidos: {', '.join(sug) or '—'})"); continue
            f = cache / f"{slug}.png"
            if not f.exists():
                import urllib.request, urllib.parse
                url = FLUENT_RAW + urllib.parse.quote(index[slug])
                try:
                    with urllib.request.urlopen(url, timeout=30) as r:
                        f.write_bytes(r.read())
                except Exception as e:
                    missing.append(f"{name} (download falhou: {e})"); continue
            found[name] = "data:image/png;base64," + base64.b64encode(f.read_bytes()).decode()
        if missing:
            print("aviso: objetos 3D não encontrados: " + "; ".join(missing), file=sys.stderr)
        out.append("window.RETRO_OBJECTS=" + json.dumps(found) + ";")
    # versões animadas (fluentui-emoji-animated, MIT): APNG convertido para WebP animado, em cache
    anim_names = set()
    def find_anim(x):
        if isinstance(x, dict):
            if x.get("animated") and isinstance(x.get("object"), str):
                anim_names.add(x["object"])
            for v in x.values(): find_anim(v)
        elif isinstance(x, list):
            for v in x: find_anim(v)
    find_anim(story)
    if anim_names:
        import subprocess, urllib.request, urllib.parse
        aidx = json.loads((VENDOR / "fluent3d/animated-index.json").read_text(encoding="utf-8"))
        sidx = json.loads((VENDOR / "fluent3d/index.json").read_text(encoding="utf-8"))
        acache = VENDOR / "fluent3d/animated-cache"; acache.mkdir(exist_ok=True)
        anim, miss = {}, []
        for name in sorted(anim_names):
            slug = object_slug(name, aidx) or (object_slug(name, sidx) if object_slug(name, sidx) in aidx else None)
            if not slug:
                miss.append(name); continue
            webp = acache / f"{slug}.webp"
            if not webp.exists():
                url = "https://media.githubusercontent.com/media/microsoft/fluentui-emoji-animated/main/" + urllib.parse.quote(aidx[slug])
                tmp = acache / f"{slug}.apng"
                try:
                    with urllib.request.urlopen(url, timeout=60) as r:
                        tmp.write_bytes(r.read())
                    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "apng", "-i", str(tmp), "-vf", "scale=176:-1:flags=lanczos",
                                    "-c:v", "libwebp_anim", "-quality", "74", "-loop", "0", str(webp)], check=True)
                finally:
                    tmp.unlink(missing_ok=True)
            anim[name] = "data:image/webp;base64," + base64.b64encode(webp.read_bytes()).decode()
        if miss:
            print("aviso: sem versão animada (fica a estática): " + ", ".join(miss), file=sys.stderr)
        out.append("window.RETRO_OBJECTS=Object.assign(window.RETRO_OBJECTS||{}," + json.dumps(anim) + ");")

    # Rive (.riv): arquivos animados interativos; o runtime (MIT) só entra se a história usar
    rives = {}
    def find_rive(x):
        if isinstance(x, dict):
            r = x.get("rive")
            if isinstance(r, dict) and isinstance(r.get("src"), str):
                rives[r["src"]] = None
            for v in x.values(): find_rive(v)
        elif isinstance(x, list):
            for v in x: find_rive(v)
    find_rive(story)
    if rives:
        for src in rives:
            f = (BASE / src).resolve() if not src.startswith(("http://", "https://")) else None
            if not f or not f.is_file():
                sys.exit(f"arquivo Rive não encontrado: {src} (baixe o .riv e passe o caminho relativo ao JSON)")
            rives[src] = base64.b64encode(f.read_bytes()).decode()
        out.append((VENDOR / "rive/rive.js").read_text(encoding="utf-8"))
        out.append("window.RETRO_RIVE=" + json.dumps(rives) + ";")

    # marcas (Simple Icons, CC0): só as usadas
    names = walk_values(story, "brand", set()) | {v[6:] for v in walk_values(story, "icon", set()) if v.startswith("brand:")}
    if names:
        allb = json.loads((VENDOR / "brands/brands.json").read_text(encoding="utf-8"))
        norm = lambda s: re.sub(r"[^a-z0-9]", "", s.lower())
        by = {norm(k): k for k in allb} | {norm(v[0]): k for k, v in allb.items()}
        used, missing = {}, []
        for n in sorted(names):
            k = by.get(norm(n))
            (used.__setitem__(n, allb[k]) if k else missing.append(n))
        if missing:
            print("aviso: marcas não encontradas no Simple Icons: " + ", ".join(missing), file=sys.stderr)
        out.append("window.RETRO_BRANDS=" + json.dumps(used) + ";")
    # mapa: pontos de terra + cidades resolvidas
    if any(s.get("type") == "map" for s in story.get("scenes", [])):
        cities = json.loads((VENDOR / "map/cities.json").read_text(encoding="utf-8"))
        low = {k.lower(): k for k in cities}
        for s in story["scenes"]:
            if s.get("type") != "map":
                continue
            for pin in s.get("pins", []):
                if "lat" not in pin:
                    k = low.get(str(pin.get("city", pin.get("label", ""))).lower())
                    if not k:
                        sys.exit(f"cidade sem coordenadas: {pin.get('city') or pin.get('label')}. Passe lat/lon no pino.")
                    pin["lat"], pin["lon"] = cities[k]
        out.append("window.RETRO_MAP=" + (VENDOR / "map/land-dots.json").read_text(encoding="utf-8") + ";")
    return "\n".join(out)


def validate(story):
    errs = []
    for i, s in enumerate(story.get("scenes", []), 1):
        t = s.get("type")
        if t not in REQUIRED:
            errs.append(f"cena {i}: tipo desconhecido '{t}' (use: {', '.join(REQUIRED)})")
            continue
        errs += [f"cena {i} ({t}): falta '{f}'" for f in REQUIRED[t] if f not in s]
        for src in s.get("sources", []):
            if not (isinstance(src, dict) and str(src.get("url", "")).startswith(("https://", "http://"))):
                errs.append(f"cena {i} ({t}): cada fonte precisa de 'url' http(s) (modo pesquisa)")
        if t == "clock" and len(s.get("hours", [])) != 24:
            errs.append(f"cena {i} (clock): 'hours' precisa de 24 valores")
        if t == "guess" and not 0 <= s.get("answer", -1) < len(s.get("options", [])):
            errs.append(f"cena {i} (guess): 'answer' fora das opções")
        cards = s.get("cards", []) if t == "deck" else [s["card"]] if t == "card" and "card" in s else []
        errs += [f"cena {i} ({t}): carta {j} sem 'name'" for j, c in enumerate(cards, 1) if "name" not in c]
        if t == "deck" and not 2 <= len(cards) <= 8:
            errs.append(f"cena {i} (deck): use de 2 a 8 cartas")
    if not story.get("scenes"):
        errs.append("story sem cenas")
    return errs


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("story")
    ap.add_argument("-o", "--out")
    a = ap.parse_args()

    src = Path(a.story)
    global BASE
    BASE = src.parent
    story = inline_images(expand(json.loads(src.read_text(encoding="utf-8"))), src.parent)
    errs = validate(story)
    if errs:
        sys.exit("story inválido:\n  - " + "\n  - ".join(errs))

    css = (ROOT / "runtime/retro.css").read_text(encoding="utf-8")
    fcss = fonts_css(story)
    if fcss:
        css = fcss + "\n" + css
    js = ("window.RETRO_FONTS_INLINE=true;\n" if fcss else "") + vendor_js(story) + "\n" + icons_js(story) + "\n" + assets_js(story) + "\n" + (ROOT / "runtime/retro.js").read_text(encoding="utf-8")
    data = json.dumps(story, ensure_ascii=False).replace("</", "<\\/")
    title = story.get("title", "Retro").replace("<", "&lt;")
    html = (
        '<!doctype html><html lang="pt-BR"><head><meta charset="utf-8">'
        '<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">'
        f"<title>{title}</title><style>{css}</style></head><body><div id=\"retro\"></div>"
        f"<script>window.RETRO_STORY={data};</script><script>{js}</script></body></html>"
    )
    out = Path(a.out) if a.out else Path.cwd() / "dist" / (src.stem + ".html")
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(html, encoding="utf-8")
    print(f"{out}  ({len(story['scenes'])} cenas, {len(html) // 1024} KB)")


if __name__ == "__main__":
    main()
