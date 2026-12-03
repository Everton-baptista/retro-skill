#!/usr/bin/env python3
"""Kit para redes sociais: transforma uma retro em formatos prontos para postar.

    python3 scripts/redes.py dist/ia-mundo-2026.html                 # escolhe até 10 cenas sozinho
    python3 scripts/redes.py dist/ia-mundo-2026.html --cenas 1,3,8,51 --video
    python3 scripts/redes.py dist/leitura.html --max 6 --out dist/redes

Gera em <out>/<nome>/:
  stories/            1080×1920  Instagram e Facebook Stories, TikTok, WhatsApp Status, Shorts
  carrossel-4x5/      1080×1350  carrossel do Instagram, LinkedIn e X (o formato que ocupa mais tela no feed)
  quadrado-1x1/       1080×1080  post único no LinkedIn, X e Facebook
  paisagem-16x9/      1600×900   X e LinkedIn com uma imagem só, capa de vídeo, apresentação
  linkedin-carrossel.pdf          post de documento do LinkedIn (as páginas viram carrossel deslizável)
  teaser.mp4 / teaser-4x5.mp4     (com --video) Reels, TikTok, Shorts / feed do Instagram, LinkedIn e X
  legendas.md                     texto pronto por rede, dentro do limite de cada uma, e texto alternativo de cada imagem

As imagens vêm de <nome>-imagens/ quando já existem (entregar.py gera); senão o script tira na hora.
Uma cena pode forçar entrada ou saída com "share": true/false no story.
"""
import argparse, json, re, shutil, subprocess, sys
from pathlib import Path
from PIL import Image, ImageDraw, ImageFilter

ROOT = Path(__file__).resolve().parents[1]
FORA = {"chapter"}                                    # capítulos são navegação, não conteúdo para postar
PESO = {"cover": 9, "summary": 9, "hero": 8, "bigNumber": 7, "countdown": 6, "deck": 6, "records": 6, "trend": 6, "versus": 5,
        "topList": 5, "map": 5, "headlines": 5, "months": 5, "quote": 4, "quotes": 4, "card": 6, "persona": 6, "stamps": 5,
        "tally": 4, "heatmap": 4, "clock": 4, "place": 5, "timeMachine": 4, "connection": 4, "eras": 3, "receipt": 3, "guess": 2, "mascot": 2}
LIM = {"x": 280, "instagram": 2200, "linkedin": 3000}


def story_de(html):
    m = re.search(r"window\.RETRO_STORY=(\{.*?\});</script>", html.read_text(encoding="utf-8"), re.S)
    if not m:
        sys.exit("não achei a story dentro do HTML (gere com scripts/build.py)")
    return json.loads(m.group(1).replace("<\\/", "</"))


def escolher(scenes, cenas, maximo):
    if cenas:
        return [n for n in cenas if 1 <= n <= len(scenes)]
    idx = [i + 1 for i, s in enumerate(scenes) if s.get("share") is not False and s["type"] not in FORA]
    forcadas = [i + 1 for i, s in enumerate(scenes) if s.get("share") is True]
    if len(idx) <= maximo:
        return idx
    # sempre a capa e o resumo; o resto pelo peso do tipo, espalhado pela retro, sem repetir tipo em sequência
    primeiro, ultimo = idx[0], idx[-1]
    meio = [i for i in idx[1:-1] if i not in forcadas]
    meio.sort(key=lambda i: (-PESO.get(scenes[i - 1]["type"], 3), i))
    pegos, tipos = list(forcadas), {}
    for i in meio:
        if len(pegos) >= maximo - 2:
            break
        t = scenes[i - 1]["type"]
        if tipos.get(t, 0) >= 2:                      # no máximo 2 cenas do mesmo tipo
            continue
        tipos[t] = tipos.get(t, 0) + 1
        pegos.append(i)
    return sorted(set([primeiro, ultimo] + pegos))


def plain(s):
    return re.sub(r"\*(.+?)\*", r"\1", str(s or "")).strip()


def alt_de(s):
    """Texto alternativo curto: o que a imagem diz, para leitores de tela."""
    partes = [s.get("kicker"), s.get("title") or s.get("label") or s.get("question") or s.get("text")]
    if s.get("value") is not None and s["type"] in ("bigNumber", "tally"):
        partes.append(f"{s['value']} {s.get('unit', '')}")
    if s.get("caption"):
        partes.append(s["caption"])
    for k in ("items", "stats", "metrics", "cards"):
        if isinstance(s.get(k), list):
            nomes = [plain(x.get("label") or x.get("name") or x.get("text") or "") for x in s[k][:4] if isinstance(x, dict)]
            if any(nomes):
                partes.append(", ".join(n for n in nomes if n))
    return plain(". ".join(plain(p) for p in partes if p))[:420]


def compor(img, W, H, raio=36, margem=56):
    """Põe a cena vertical no meio de um quadro W×H, sobre o próprio fundo dela desfocado (fica nativo em qualquer rede)."""
    base = img.convert("RGB")
    esc = max(W / base.width, H / base.height)
    fundo = base.resize((round(base.width * esc), round(base.height * esc)), Image.LANCZOS)
    fundo = fundo.crop(((fundo.width - W) // 2, (fundo.height - H) // 2, (fundo.width - W) // 2 + W, (fundo.height - H) // 2 + H))
    fundo = fundo.filter(ImageFilter.GaussianBlur(48)).point(lambda v: int(v * .55))
    h = H - 2 * margem
    w = round(base.width * h / base.height)
    carta = base.resize((w, h), Image.LANCZOS)
    masc = Image.new("L", (w, h), 0); ImageDraw.Draw(masc).rounded_rectangle((0, 0, w - 1, h - 1), raio, fill=255)
    sombra = Image.new("L", (W, H), 0)
    x, y = (W - w) // 2, (H - h) // 2
    ImageDraw.Draw(sombra).rounded_rectangle((x, y + 18, x + w, y + h + 18), raio, fill=170)
    fundo.paste(Image.new("RGB", (W, H), (0, 0, 0)), (0, 0), sombra.filter(ImageFilter.GaussianBlur(28)))
    fundo.paste(carta, (x, y), masc)
    return fundo


def legendas(st, sel, scenes, nome, lang):
    pt = lang == "pt"
    titulo, periodo = plain(st.get("title")), plain(st.get("period", ""))
    summ = next((s for s in scenes if s["type"] == "summary"), {})
    stats = [f"{plain(x['label'])}: {plain(x['value'])}" for x in summ.get("stats", [])][:4]
    pesquisa = bool(st.get("asOf"))
    STOP = {"o", "a", "os", "as", "de", "da", "do", "das", "dos", "e", "em", "seu", "sua", "meu", "minha", "the", "of", "in", "my", "your", "year", "ano", "and"}
    palavras = [w for w in re.findall(r"[A-Za-zÀ-ÿ0-9]+", titulo) if w.lower() not in STOP and not w.isdigit() and len(w) > 1]
    ano = next(iter(re.findall(r"20\d\d", titulo + " " + periodo)), "")
    extra = ([f"#{ano}"] if ano else []) + ([f"#{palavras[-1]}"] if palavras else [])
    tags_pt, tags_en = ["#retrospectiva", "#wrapped"] + extra, ["#yearinreview", "#wrapped"] + extra
    tags = tags_pt if pt else tags_en
    fonte = (f"Cada número tem fonte (dados até {st['asOf']})." if pt else f"Every number is sourced (data as of {st['asOf']}).") if pesquisa else ""
    cta = "Deslize para ver tudo →" if pt else "Swipe through →"
    x = f"{titulo} ({periodo})\n" + " · ".join(stats[:2]) + (f"\n{fonte}" if fonte else "") + "\n" + " ".join(tags[:2])
    if len(x) > LIM["x"]:
        x = f"{titulo}\n" + " · ".join(stats[:2]) + "\n" + " ".join(tags[:2])
    insta = f"{titulo} ✦ {periodo}\n\n" + "\n".join(f"• {s}" for s in stats) + (f"\n\n{fonte}" if fonte else "") + f"\n\n{cta}\n\n" + " ".join(tags)
    link = f"{titulo} — {periodo}\n\n" + ("Fiz uma retrospectiva no estilo stories. Os destaques:\n" if pt else "I made a stories-style retrospective. Highlights:\n") + \
        "\n".join(f"→ {s}" for s in stats) + (f"\n\n{fonte} " + ("As fontes estão em cada cena da versão interativa (link nos comentários)." if pt else "Sources are in every scene of the interactive version (link in the comments).") if pesquisa else "") + \
        f"\n\n{cta}\n\n" + " ".join(tags)
    alts = "\n".join(f"{k + 1}. {alt_de(scenes[i - 1])}" for k, i in enumerate(sel))
    H = (lambda a, b: a if pt else b)
    return f"""# {H('Legendas', 'Captions')}: {titulo}

## X ({len(x)}/{LIM['x']})
{x}

{H('Imagens: até 4 do `carrossel-4x5/` (ou 1 do `paisagem-16x9/`). Vídeo: `teaser-4x5.mp4` (até 2min20).', 'Images: up to 4 from `carrossel-4x5/` (or 1 from `paisagem-16x9/`). Video: `teaser-4x5.mp4` (up to 2m20s).')}

## Instagram ({len(insta)}/{LIM['instagram']})
{insta}

{H('Feed: `carrossel-4x5/` (até 20 imagens). Stories: `stories/`. Reels: `teaser.mp4` (até 90 s).', 'Feed: `carrossel-4x5/` (up to 20 images). Stories: `stories/`. Reels: `teaser.mp4` (up to 90 s).')}

## LinkedIn ({len(link)}/{LIM['linkedin']})
{link}

{H('Melhor formato: publicar como documento o `linkedin-carrossel.pdf` (vira carrossel). Também: `carrossel-4x5/` ou `teaser-4x5.mp4`.', 'Best format: post `linkedin-carrossel.pdf` as a document (it becomes a carousel). Also: `carrossel-4x5/` or `teaser-4x5.mp4`.')}

## {H('Texto alternativo (cole em cada imagem)', 'Alt text (paste into each image)')}
{alts}
"""


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("html"); ap.add_argument("--cenas", help="lista de cenas, base 1 (ex.: 1,3,8,51)")
    ap.add_argument("--max", type=int, default=10, help="cenas no kit quando escolhe sozinho (Instagram aceita até 20; X, 4 por post)")
    ap.add_argument("--video", action="store_true", help="gera também o teaser em vídeo (vertical e 4:5)")
    ap.add_argument("--out", default=None)
    a = ap.parse_args()
    html = Path(a.html).resolve(); nome = html.stem
    st = story_de(html); scenes = st["scenes"]
    lang = "en" if str(st.get("locale", "pt")).startswith("en") else "pt"
    sel = escolher(scenes, [int(x) for x in a.cenas.split(",")] if a.cenas else None, a.max)
    out = Path(a.out or html.parent / "redes") / nome
    if out.exists():
        shutil.rmtree(out)
    for d in ("stories", "carrossel-4x5", "quadrado-1x1", "paisagem-16x9"):
        (out / d).mkdir(parents=True, exist_ok=True)

    # imagens 1080×1920 de cada cena escolhida
    pasta = html.parent / f"{nome}-imagens"
    def still(i):
        f = next(iter(sorted(pasta.glob(f"{i:02d}-*.png"))), None) if pasta.exists() else None
        return f
    faltam = [i for i in sel if not still(i)]
    if faltam:
        tmp = out / ".cenas"
        subprocess.run(["node", str(ROOT / "scripts/export.mjs"), str(html), "--list", ",".join(map(str, faltam)), "--stills", str(tmp), "--no-video"], check=True)
        pasta = tmp
    paginas = []
    for k, i in enumerate(sel, 1):
        img = Image.open(still(i))
        tag = f"{k:02d}"
        img.convert("RGB").save(out / "stories" / f"{tag}.jpg", quality=92)
        c45 = compor(img, 1080, 1350); c45.save(out / "carrossel-4x5" / f"{tag}.jpg", quality=92); paginas.append(c45)
        compor(img, 1080, 1080, margem=48).save(out / "quadrado-1x1" / f"{tag}.jpg", quality=92)
        compor(img, 1600, 900, margem=44).save(out / "paisagem-16x9" / f"{tag}.jpg", quality=92)
    paginas[0].save(out / "linkedin-carrossel.pdf", save_all=True, append_images=paginas[1:], resolution=150)
    (out / "legendas.md").write_text(legendas(st, sel, scenes, nome, lang), encoding="utf-8")
    if (out / ".cenas").exists():
        shutil.rmtree(out / ".cenas")

    if a.video:
        v = out / "teaser.mp4"
        subprocess.run(["node", str(ROOT / "scripts/export.mjs"), str(html), "--list", ",".join(map(str, sel)), "--max-seconds", "88", "--out", str(v)], check=True)   # Reels: até 90 s
        # versão 4:5 para o feed: a cena vertical sobre o próprio fundo desfocado
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(v), "-filter_complex",
                        "[0:v]scale=1080:1350:force_original_aspect_ratio=increase,crop=1080:1350,boxblur=40:2,eq=brightness=-0.25[bg];"
                        "[0:v]scale=-2:1238[fg];[bg][fg]overlay=(W-w)/2:(H-h)/2",
                        "-c:v", "libx264", "-crf", "20", "-pix_fmt", "yuv420p", "-movflags", "+faststart", str(out / "teaser-4x5.mp4")], check=True)

    print(f"{out}  ·  {len(sel)} cenas ({', '.join(map(str, sel))})")
    for f in sorted(out.rglob("*")):
        if f.is_file() and f.parent == out:
            print("  ", f.name, f"{f.stat().st_size // 1024} KB")


if __name__ == "__main__":
    main()
