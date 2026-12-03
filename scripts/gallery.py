#!/usr/bin/env python3
"""Monta <pasta>/index.html: galeria navegável com todas as retros, em português ou inglês.

    python3 scripts/gallery.py                     # ./dist, interface em português
    python3 scripts/gallery.py --dir pasta --lang en

Versões da mesma retro em idiomas diferentes ficam num card só, com seletor de idioma:
    minha-retro.html (pt) + minha-retro.en.html (en)
Para cada versão: abrir, compartilhar e baixar HTML, vídeo (videos/<nome>.mp4) e imagens (<nome>-imagens/).
"""
import argparse, html, json, re, zipfile
from pathlib import Path

UI = {
    "pt": {"title": "Retro · galeria", "h1": "Retro <em>galeria</em>",
           "sub": "Abra uma retro e navegue no seu ritmo: cada cena anima, revela e espera você. Toque, deslize ou role para seguir; abra o índice para pular direto a qualquer momento. Para o fundo animado em WebGL, abra no Chrome ou no celular.",
           "keys": ["deslize ← → ou ↑ ↓", "toque à direita: próxima", "toque à esquerda: anterior", "rolagem do mouse", "setas do teclado", "☰ índice de cenas", "▶ avançar sozinho"],
           "real": "dados reais", "mock": "dados de exemplo", "scenes": "cenas", "open": "Abrir", "share": "Compartilhar", "video": "Vídeo para postar", "images": "Imagens", "kit": "Kit redes sociais",
           "foot": "retros · a pasta inteira pode ser zipada e enviada; os links são relativos", "copied": "Link copiado", "noshare": "Não deu para compartilhar aqui; use os downloads"},
    "en": {"title": "Retro · gallery", "h1": "Retro <em>gallery</em>",
           "sub": "Open a retro and move at your own pace: every scene animates, reveals and waits for you. Tap, swipe or scroll to continue; open the index to jump anywhere. For the animated WebGL background, open it in Chrome or on your phone.",
           "keys": ["swipe ← → or ↑ ↓", "tap right: next", "tap left: back", "mouse wheel", "arrow keys", "☰ scene index", "▶ auto-advance"],
           "real": "real data", "mock": "sample data", "scenes": "scenes", "open": "Open", "share": "Share", "video": "Video to post", "images": "Images", "kit": "Social media kit",
           "foot": "retros · zip the whole folder to send it; all links are relative", "copied": "Link copied", "noshare": "Sharing isn't available here; use the downloads"},
}

ap = argparse.ArgumentParser()
ap.add_argument("--dir", default="dist")
ap.add_argument("--lang", default="pt", choices=sorted(UI))
a = ap.parse_args()
D, U = Path(a.dir), UI[a.lang]
esc = lambda s: html.escape(str(s))


def info(f):
    txt = f.read_text(encoding="utf-8", errors="ignore")
    m = re.search(r"window\.RETRO_STORY=(\{.*?\});</script>", txt, re.S)
    if not m:
        return None
    st = json.loads(m.group(1).replace("<\\/", "</"))
    name = f.stem
    lang = "en" if re.search(r"^en", st.get("locale", "") or "", re.I) or name.endswith(".en") else "pt"
    base = re.sub(r"\.(en|pt)$", "", name)
    cover = None
    for cand in [D / "capas" / f"{name}.png", D / "capas" / f"{base}.png"]:
        if cand.exists():
            jpg = cand.with_suffix(".jpg")
            if not jpg.exists() or jpg.stat().st_mtime < cand.stat().st_mtime:
                try:
                    from PIL import Image
                    Image.open(cand).convert("RGB").resize((432, 768)).save(jpg, quality=86)
                except Exception:
                    jpg = cand
            cover = f"capas/{jpg.name}"; break
    video = f"videos/{name}.mp4" if (D / "videos" / f"{name}.mp4").exists() else None
    imgs = next((d for d in [D / f"{name}-imagens", D / "videos" / f"{name}-imagens"] if d.is_dir() and any(d.glob("*.png"))), None)
    zipf = None
    if imgs:
        z = D / "pacotes" / f"{name}-imagens.zip"; z.parent.mkdir(exist_ok=True)
        newest = max(x.stat().st_mtime for x in imgs.glob("*.png"))
        if not z.exists() or z.stat().st_mtime < newest:
            with zipfile.ZipFile(z, "w", zipfile.ZIP_STORED) as zf:
                for x in sorted(imgs.glob("*.png")):
                    zf.write(x, f"{name}/{x.name}")
        zipf = f"pacotes/{z.name}"
    kit = None                                         # kit para redes sociais (scripts/redes.py)
    rd = D / "redes" / name
    if rd.is_dir() and any(rd.rglob("*.jpg")):
        z = D / "pacotes" / f"{name}-redes.zip"; z.parent.mkdir(exist_ok=True)
        newest = max(x.stat().st_mtime for x in rd.rglob("*") if x.is_file())
        if not z.exists() or z.stat().st_mtime < newest:
            with zipfile.ZipFile(z, "w", zipfile.ZIP_DEFLATED) as zf:
                for x in sorted(rd.rglob("*")):
                    if x.is_file():
                        zf.write(x, f"{name}-redes/{x.relative_to(rd)}")
        kit = f"pacotes/{z.name}"
    th = st.get("theme") or {}
    return {"name": name, "base": base, "lang": lang, "title": st.get("title", name), "period": st.get("period", ""), "scenes": len(st.get("scenes", [])),
            "real": not st.get("mock", False), "cover": cover, "video": video, "zip": zipf, "kit": kit, "hue": th.get("hue", 260),
            "tags": " · ".join(x for x in [th.get("background"), th.get("transition"), th.get("font")] if x)}


groups = {}
for f in sorted(D.glob("*.html")):
    if f.name == "index.html":
        continue
    i = info(f)
    if i:
        groups.setdefault(i["base"], []).append(i)

cards = []
for base, vs in groups.items():
    vs.sort(key=lambda v: (v["lang"] != a.lang, v["lang"]))   # a versão no idioma da galeria vem primeiro
    cards.append(vs)
cards.sort(key=lambda vs: (not vs[0]["real"], vs[0]["title"]))


def card(vs):
    v0 = vs[0]
    langs = "".join(f'<button class="lg{" on" if i == 0 else ""}" data-k="{i}">{v["lang"].upper()}</button>' for i, v in enumerate(vs)) if len(vs) > 1 else ""
    panes = "".join(f'''<div class="pane{" on" if i == 0 else ""}" data-k="{i}">
        <h2>{esc(v["title"])}</h2><p>{esc(v["period"])} · {v["scenes"]} {U["scenes"]}</p><p class="tags">{esc(v["tags"])}</p>
        <div class="acts"><a class="btn" href="{esc(v["name"])}.html?g=1">{U["open"]}</a>
          <button class="btn ghost share" data-title="{esc(v["title"])}" data-url="{esc(v["name"])}.html" data-video="{esc(v["video"] or "")}">{U["share"]}</button></div>
        <div class="dl"><a href="{esc(v["name"])}.html" download>HTML</a>{f'<a href="{esc(v["video"])}" download>{U["video"]}</a>' if v["video"] else ""}{f'<a href="{esc(v["zip"])}" download>{U["images"]}</a>' if v["zip"] else ""}{f'<a href="{esc(v["kit"])}" download title="Instagram · LinkedIn · X · TikTok">{U["kit"]}</a>' if v.get("kit") else ""}</div>
      </div>''' for i, v in enumerate(vs))
    covers = "".join(f'<a class="cover{" on" if i == 0 else ""}" data-k="{i}" href="{esc(v["name"])}.html?g=1" aria-label="{U["open"]} {esc(v["title"])}">'
                      + (f'<img src="{esc(v["cover"])}" alt="" loading="lazy">' if v["cover"] else '<div class="ph"></div>') + '<span class="play">▶</span></a>' for i, v in enumerate(vs))
    return f'''<article class="card" style="--h:{v0["hue"]}">
    <div class="cv">{covers}<span class="badge {"real" if v0["real"] else ""}">{U["real"] if v0["real"] else U["mock"]}</span>{f'<div class="langs">{langs}</div>' if langs else ""}</div>
    <div class="meta">{panes}</div></article>'''


page = f"""<!doctype html><html lang="{a.lang}"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{U["title"]}</title>
<style>
*{{box-sizing:border-box;margin:0;padding:0}}
body{{background:#07070b;color:#f2f0f7;font-family:ui-sans-serif,system-ui,-apple-system,"Segoe UI",Roboto,sans-serif;min-height:100vh;
  background-image:radial-gradient(60rem 30rem at 10% -10%,#3b1f6a55,transparent),radial-gradient(50rem 30rem at 100% 0%,#0f4d5f44,transparent)}}
header{{max-width:1200px;margin:0 auto;padding:56px 24px 24px}}
h1{{font-size:clamp(36px,6vw,64px);letter-spacing:-.04em;line-height:1}}
h1 em{{font-family:Georgia,serif;font-weight:400;color:#c8a6ff}}
.sub{{margin-top:14px;max-width:720px;color:#b9b4c8;line-height:1.5}}
.keys{{display:flex;flex-wrap:wrap;gap:8px;margin-top:18px}}
.keys span{{font:500 12px ui-monospace,Menlo,monospace;padding:6px 10px;border:1px solid #ffffff22;border-radius:99px;color:#d8d3e6;background:#ffffff08}}
main{{max-width:1200px;margin:0 auto;padding:12px 24px 80px;display:grid;grid-template-columns:repeat(auto-fill,minmax(230px,1fr));gap:22px}}
.card{{background:#ffffff08;border:1px solid #ffffff14;border-radius:22px;overflow:hidden;transition:transform .25s,border-color .25s}}
.card:hover{{transform:translateY(-4px);border-color:hsl(var(--h) 90% 70% / .6)}}
.cv{{position:relative;aspect-ratio:9/16;background:#111}}
.cover{{position:absolute;inset:0;display:none}}
.cover.on{{display:block}}
.cover img,.ph{{width:100%;height:100%;object-fit:cover;display:block}}
.ph{{background:linear-gradient(160deg,hsl(var(--h) 80% 40%),hsl(calc(var(--h) + 60) 80% 15%))}}
.badge{{position:absolute;top:10px;left:10px;font:600 10px ui-monospace,Menlo,monospace;letter-spacing:.08em;text-transform:uppercase;padding:5px 9px;border-radius:99px;background:#000a;border:1px solid #ffffff30;pointer-events:none}}
.badge.real{{background:#2bd67b;color:#06210f;border:0}}
.langs{{position:absolute;top:8px;right:8px;display:flex;gap:4px;padding:3px;border-radius:99px;background:#000b;border:1px solid #ffffff30}}
.lg{{font:700 11px ui-monospace,Menlo,monospace;color:#fff;background:none;border:0;border-radius:99px;padding:4px 9px;cursor:pointer}}
.lg.on{{background:#fff;color:#000}}
.play{{position:absolute;inset:auto 12px 12px auto;width:44px;height:44px;border-radius:50%;display:grid;place-items:center;background:#fff;color:#000;font-size:16px;opacity:0;transform:scale(.8);transition:.25s}}
.card:hover .play{{opacity:1;transform:none}}
.meta{{padding:14px 16px 18px}}
.pane{{display:none}}.pane.on{{display:block}}
.meta h2{{font-size:17px;letter-spacing:-.02em;line-height:1.2}}
.meta p{{font-size:13px;color:#a9a4b8;margin-top:5px}}
.meta .tags{{font:500 11px ui-monospace,Menlo,monospace;color:#8b86a0}}
.acts{{display:flex;gap:8px;margin-top:12px;flex-wrap:wrap}}
.btn{{font-size:13px;font-weight:700;text-decoration:none;color:#0b0b10;background:#fff;padding:8px 13px;border-radius:99px}}
.btn.ghost{{background:transparent;color:#fff;border:1px solid #ffffff40}}
button.btn{{cursor:pointer;font-family:inherit}}
.dl{{display:flex;flex-wrap:wrap;gap:12px;margin-top:10px;font:500 12px ui-monospace,Menlo,monospace}}
.dl a{{color:#c8a6ff;text-decoration:none}}.dl a:hover{{text-decoration:underline}}
footer{{max-width:1200px;margin:0 auto;padding:0 24px 40px;color:#77728a;font-size:12px}}
.toast{{position:fixed;left:50%;bottom:24px;transform:translate(-50%,40px);opacity:0;background:#fff;color:#000;font-weight:700;font-size:14px;padding:10px 16px;border-radius:99px;transition:.3s}}
.toast.on{{opacity:1;transform:translate(-50%,0)}}
</style></head><body>
<header><h1>{U["h1"]}</h1><p class="sub">{U["sub"]}</p><div class="keys">{"".join(f"<span>{k}</span>" for k in U["keys"])}</div></header>
<main>{"".join(card(vs) for vs in cards)}</main>
<footer>{len(cards)} {U["foot"]}</footer>
<div class="toast" id="toast"></div>
<script>
const toast = t => {{ const e = document.getElementById("toast"); e.textContent = t; e.classList.add("on"); setTimeout(() => e.classList.remove("on"), 2200); }};
document.querySelectorAll(".card").forEach(c => c.querySelectorAll(".lg").forEach(b => b.onclick = () => {{
  c.querySelectorAll("[data-k]").forEach(x => x.classList.toggle("on", x.dataset.k === b.dataset.k));
}}));
document.querySelectorAll(".share").forEach(b => b.onclick = async () => {{
  const url = new URL(b.dataset.url, location.href).href, title = b.dataset.title;
  try {{
    if (b.dataset.video && navigator.canShare) {{
      const blob = await (await fetch(b.dataset.video)).blob();
      const file = new File([blob], title.replace(/[^a-z0-9 -]/gi, "").trim() + ".mp4", {{ type: "video/mp4" }});
      if (navigator.canShare({{ files: [file] }})) {{ await navigator.share({{ files: [file], title }}); return; }}
    }}
    if (navigator.share && !location.protocol.startsWith("file")) {{ await navigator.share({{ title, url }}); return; }}
    await navigator.clipboard.writeText(url); toast({json.dumps(U["copied"])});
  }} catch (e) {{ if (e.name !== "AbortError") toast({json.dumps(U["noshare"])}); }}
}});
</script>
</body></html>"""
(D / "index.html").write_text(page, encoding="utf-8")
print(f"{D / 'index.html'}  ({len(cards)} retros, {sum(len(v) for v in cards)} versões, interface {a.lang})")
