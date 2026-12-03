#!/usr/bin/env python3
"""Testes da skill (npm test). Rápido por padrão; --completo roda também a auditoria visual de texto cortado.

1. build de todos os exemplos e retros do repositório
2. leitura de números do conferidor de pesquisa (datas, unidades, separadores)
3. retro da IA: todo número da tela tem fato na base (--estrito), em PT e EN
4. player: abre sem internet, num iframe isolado, passa por todas as cenas sem erro
"""
import subprocess, sys, tempfile, importlib.util
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
completo = "--completo" in sys.argv
falhas = []


def etapa(nome, ok, detalhe=""):
    print(f"{'ok   ' if ok else 'FALHA'} {nome}{' · ' + detalhe if detalhe else ''}", flush=True)
    if not ok:
        falhas.append(nome)


tmp = Path(tempfile.mkdtemp(prefix="retro-teste-"))
stories = sorted(ROOT.glob("examples/*.json")) + sorted(p for p in ROOT.glob("retros/*.json") if not p.name.endswith(".pesquisa.json"))
htmls = []
print(f"1. build ({len(stories)} retros)")
for s in stories:
    out = tmp / (s.stem + ".html")
    r = subprocess.run([sys.executable, str(ROOT / "scripts/build.py"), str(s), "-o", str(out)], capture_output=True, text=True)
    etapa(s.name, r.returncode == 0 and out.exists(), (r.stderr or r.stdout).strip().splitlines()[-1] if r.returncode else "")
    if out.exists():
        htmls.append(str(out))

print("2. leitura de números")
spec = importlib.util.spec_from_file_location("pesquisa", ROOT / "scripts/pesquisa.py")
src = (ROOT / "scripts/pesquisa.py").read_text(encoding="utf-8").split("\nap = argparse.ArgumentParser")[0]
P = {}; exec(compile(src, "pesquisa.py", "exec"), P)
casos = [
    ("US$ 1,5 bi", "pt", [(1.5, 1.5e9)]), ("121.401 vagas", "pt", [(121401, 121401)]), ("121,401 jobs", "en", [(121401, 121401)]),
    ("$1.5B", "en", [(1.5, 1.5e9)]), ("entre os 3 maiores", "pt", [(3, 3)]), ("em 24 abr e 23/02/2026", "pt", []),
    ("dez/25 a out/26", "pt", []), ("ano letivo 2025-26", "pt", []), ("Apr 24", "en", []), ("16 mi de trocas", "pt", [(16, 16e6)]),
]
for txt, lang, esperado in casos:
    got = P["numeros"](txt, lang)
    etapa(f'numeros("{txt}")', got == esperado, f"veio {got}" if got != esperado else "")

print("3. retro da IA amarrada à base")
base = ROOT / "retros/ia-mundo-2026.pesquisa.json"
for st in ("ia-mundo-2026.json", "ia-mundo-2026.en.json"):
    r = subprocess.run([sys.executable, str(ROOT / "scripts/pesquisa.py"), "conferir", str(base), "--story", str(ROOT / "retros" / st), "--estrito"], capture_output=True, text=True)
    etapa(st, r.returncode == 0, r.stdout.strip().splitlines()[-1] if r.returncode else "")

print("4. player")
r = subprocess.run(["node", str(ROOT / "scripts/testar-player.mjs"), *htmls], text=True)
etapa("player em iframe isolado e sem internet", r.returncode == 0)

if completo:
    print("5. auditoria visual (5 telas, demora)")
    r = subprocess.run(["node", str(ROOT / "scripts/auditar.mjs"), *htmls], text=True)
    etapa("auditoria de texto cortado", r.returncode == 0)

print(f"\n{'tudo certo' if not falhas else str(len(falhas)) + ' falha(s): ' + ', '.join(falhas)}")
sys.exit(1 if falhas else 0)
