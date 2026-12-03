# Contributing

Thanks for helping improve retro-skill.

## Setup

```bash
npm install && npx playwright install chromium
pip install -r requirements.txt
npm test
```

You also need `ffmpeg` on your PATH to export video and the social kit.

## Before opening a pull request

- Run `npm test`. For changes to the player or CSS, also run `npm run test:completo`, which audits clipped text on 5 screen sizes.
- New scene types need: the renderer in `runtime/retro.js`, styles in `runtime/retro.css`, the required fields in `REQUIRED` (`scripts/build.py`), a row in the components table in `SKILL.md`, and a use in one of the `examples/`.
- Keep retros single-file and offline: assets are embedded by `scripts/build.py`, never loaded from the network at view time.
- Don't commit personal data. Retros made from someone's own exports belong in `pessoal/`, which git ignores.
- New third-party assets must have a license that allows redistribution. Add the license file next to the asset in `runtime/vendor/`.

## Research mode

Facts for public topics live in a `*.pesquisa.json` base. Every number shown on screen must come from that base: `python3 scripts/pesquisa.py conferir <base> --story <story> --estrito` must pass, and `python3 scripts/pesquisa.py links <base>` must report no dead links.

## Style

- Python: standard library plus Pillow, no other dependencies.
- JavaScript: no build step; `runtime/retro.js` runs as is in the browser.
- The skill's own text (`SKILL.md`, `references/`) is written in Portuguese; code comments may be in Portuguese or English.
