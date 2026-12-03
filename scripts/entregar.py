#!/usr/bin/env python3
"""Entrega completa de uma retro: HTML, capa, imagens, vídeo (opcional) e galeria navegável.

    python3 scripts/entregar.py historia.json                 # HTML + capa + imagens + galeria
    python3 scripts/entregar.py historia.json --video         # + vídeo MP4 1080x1920
    python3 scripts/entregar.py a.json b.json --out minhas-retros --zip

Tudo vai para --out (padrão ./dist): <nome>.html, capas/, <nome>-imagens/, videos/, pacotes/ e index.html.
Com --zip, gera também <out>.zip com a pasta inteira, pronta para enviar.
"""
import argparse, shutil, subprocess, sys
from pathlib import Path

SKILL = Path(__file__).resolve().parent.parent
ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
ap.add_argument("stories", nargs="+")
ap.add_argument("--out", default="dist")
ap.add_argument("--video", action="store_true", help="exporta o MP4 (cerca de 1 s de render por segundo de vídeo com GPU)")
ap.add_argument("--no-images", action="store_true")
ap.add_argument("--zip", action="store_true", help="compacta a pasta de saída inteira")
ap.add_argument("--redes", action="store_true", help="gera o kit para Instagram, LinkedIn, X e TikTok (scripts/redes.py)")
a = ap.parse_args()
out = Path(a.out).resolve(); out.mkdir(parents=True, exist_ok=True)

def run(cmd):
    print("→", " ".join(str(c) for c in cmd[:4]), "…", flush=True)
    r = subprocess.run([str(c) for c in cmd], cwd=SKILL)
    if r.returncode:
        sys.exit(f"falhou: {' '.join(str(c) for c in cmd)}")

for st in a.stories:
    src = Path(st).resolve(); name = src.stem
    html = out / f"{name}.html"
    run([sys.executable, SKILL / "scripts/build.py", src, "-o", html])
    tmp = out / "capas" / f".tmp-{name}"
    run(["node", SKILL / "scripts/export.mjs", html, "--scenes", "1-1", "--stills", tmp, "--no-video"])
    (out / "capas").mkdir(exist_ok=True)
    shutil.move(str(next(tmp.glob("*.png"))), out / "capas" / f"{name}.png"); shutil.rmtree(tmp, ignore_errors=True)
    if not a.no_images:
        run(["node", SKILL / "scripts/export.mjs", html, "--stills", out / f"{name}-imagens", "--no-video"])
    if a.video:
        (out / "videos").mkdir(exist_ok=True)
        run(["node", SKILL / "scripts/export.mjs", html, "--out", out / "videos" / f"{name}.mp4"])

if a.redes:
    for st in a.stories:
        cmd = [sys.executable, SKILL / "scripts/redes.py", out / f"{Path(st).stem}.html"] + (["--video"] if a.video else [])
        run(cmd)

print("→ auditoria de textos cortados", flush=True)
subprocess.run(["node", str(SKILL / "scripts/auditar.mjs")] + [str(out / f"{Path(s).stem}.html") for s in a.stories], cwd=SKILL)
run([sys.executable, SKILL / "scripts/gallery.py", "--dir", out])
if a.zip:
    z = shutil.make_archive(str(out), "zip", root_dir=out.parent, base_dir=out.name)
    print("pacote:", z)
print(f"\npronto: abra {out / 'index.html'} (ou sirva a pasta: python3 -m http.server -d {out})")
