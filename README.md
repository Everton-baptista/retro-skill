# retro-skill

An AI agent skill that builds **navigable, stories-style retrospectives**, like Spotify Wrapped, about anything: your year on WhatsApp, food delivery or LinkedIn, a company's orders, your reading, your health, a project, or a whole public topic such as **the year of AI around the world**.

<p align="center">
  <img src="docs/images/ia-teaser.webp" width="300" alt="Animated preview of the retro “2026, the year of AI”: cover, model cards, the held-back model, the biggest checks and the summary">
</p>

Every retro is **a single HTML file** that opens on a phone or a desktop, offline, with nothing to install. Viewers move at their own pace: swipe sideways or up and down, tap to advance, press and hold to see the scene without controls. The skill also exports images, video and a ready-to-post kit for Instagram, LinkedIn, X and TikTok.

It works with **any AI agent that can read instructions and run commands**: Claude Code, Codex, Gemini CLI, Cursor, or your own agent. The instructions live in [`SKILL.md`](SKILL.md) (written in Portuguese) and the tools are plain Python and Node scripts, so nothing is tied to one assistant. Retros come out in **Portuguese or English**.

## Example: 2026, the year of AI

Built in **research mode**: 271 facts and 280 sources in 11 languages, organized into 13 chapters. Every number on screen links to its source through the ⓘ button of its scene.

<p align="center">
  <img src="docs/images/ia-cenas.jpg" alt="Six scenes from the AI retro: cover, the year in 12 covers, model cards, Claude Mythos Preview, the biggest checks, and US versus China">
</p>

## More examples

Sample data, marked with a “sample data” badge:

<p align="center">
  <img src="docs/images/whatsapp-familia.jpg" width="180" alt="Cover: the Oliveira family group chat year">
  <img src="docs/images/pedidos-empresa.jpg" width="180" alt="Cover: Café Aurora, a year of orders">
  <img src="docs/images/leitura.jpg" width="180" alt="Cover: your year in books">
  <img src="docs/images/perda-de-peso.jpg" width="180" alt="Cover: your year of self-care">
</p>

## Share it on social media

`scripts/redes.py` picks the strongest scenes and renders them in each network's format, with captions within each character limit and alt text for every image:

<p align="center">
  <img src="docs/images/redes.jpg" alt="Social kit: 9:16 stories, 4:5 carousel for Instagram and LinkedIn, square and 16:9 for X">
</p>

| Network | Format |
|---|---|
| Instagram and Facebook Stories, TikTok, WhatsApp Status, Shorts | 1080×1920 images and a teaser video |
| Instagram feed | 1080×1350 (4:5) carousel and 4:5 video |
| LinkedIn | PDF document that becomes a swipeable carousel, 4:5 images or video |
| X | up to four 4:5 images, a 16:9 image, or video |

## What's inside

- **30+ scene types:** giant numbers, rankings, countdowns, holographic collectible cards, clock, calendar heatmap, map, records, versus, headlines wall, quotes, the year in 12 months, chapters, receipt, summary and more.
- **Visuals:** generative WebGL backgrounds, 3D objects (Fluent Emoji), brand logos (Simple Icons), icons (Lucide) and GSAP animation.
- **Data without integrations:** importers for the official exports of WhatsApp, Spotify, Instagram, TikTok, YouTube, Netflix, Apple Health, Strava, Goodreads, calendars, email, photos, bank statements and git. It can also read an open LinkedIn analytics dashboard in the browser, read-only.
- **Research mode for public topics:** a facts base with source, language and confidence for every fact. A checker flags thin topics, dead links, and any number on screen that isn't backed by the base.
- **Portuguese and English**, with an automatic audit for clipped text on 5 screen sizes and a test suite.

## Install

Clone the repository wherever your agent can reach it. If your agent has a skills folder, put it there; otherwise point the agent to `SKILL.md` (or to [`AGENTS.md`](AGENTS.md), which many coding agents read automatically).

```bash
git clone https://github.com/Everton-baptista/retro-skill.git
```

For example, in Claude Code skills live in `~/.claude/skills/`. Agents without a skills folder just need to be told to follow `SKILL.md`.

To export images, video and the social kit, install Playwright and Pillow and have `ffmpeg` on your PATH (Python 3.10+, Node 18+):

```bash
cd retro-skill
npm install && npx playwright install chromium
pip install -r requirements.txt
npm test
```

Then just ask your agent: *“make a retro of my year on WhatsApp”*, *“a year-in-review for the company from this spreadsheet”* or *“the 2026 retrospective of the Brazilian economy”*.

## Use it directly

```bash
python3 scripts/build.py examples/whatsapp-familia.json                        # build the HTML
python3 scripts/entregar.py examples/leitura.json --out my-retros              # HTML, cover, images and gallery
python3 scripts/entregar.py examples/leitura.json --out my-retros --redes --video   # plus the social kit
python3 -m http.server -d my-retros                                             # open the gallery
```

Research mode for public topics:

```bash
python3 scripts/pesquisa.py novo "AI in the world" --de 2026-01-01 --ate 2026-12-02 -o research.json
python3 scripts/pesquisa.py conferir research.json --story retro.json --estrito   # every number on screen is in the base
python3 scripts/pesquisa.py links research.json                                  # dead links
```

## Project layout

| Path | Contents |
|---|---|
| `SKILL.md` | The skill's instructions for the AI agent |
| `AGENTS.md` | Entry point for agents that read AGENTS.md |
| `runtime/` | Player, styles, WebGL backgrounds and bundled libraries |
| `scripts/` | Build, delivery, export, social kit, importers, research checker, audit and tests |
| `references/` | Guides for data collection, storytelling and research mode |
| `examples/` | Sample stories with made-up data |
| `retros/` | The AI retro, with its facts base and generator |
| `pessoal/` | Your own retros with personal data (git-ignored) |
| `docs/images/` | Images for this README |

## Contributing

See [CONTRIBUTING.md](CONTRIBUTING.md). Run `npm test` before opening a pull request.

## Credits

GSAP (GreenSock/Webflow no-charge license), canvas-confetti (ISC), Lucide (ISC), Simple Icons (CC0), Microsoft Fluent Emoji (MIT), Natural Earth via world-atlas (public domain), Google Fonts (SIL OFL 1.1) and the Rive mascot listed in `examples/assets/CREDITOS.txt`. Brand logos identify the companies and platforms mentioned and do not imply any affiliation.

## License

MIT, see [LICENSE](LICENSE). Third-party libraries and assets under `runtime/vendor/` keep their own licenses.
