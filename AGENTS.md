# AGENTS.md

This repository is an **AI agent skill** that builds navigable, stories-style retrospectives (Wrapped-like) about anything, in Portuguese or English.

If you are an AI agent and the user asks for a retro, retrospective, year in review, "wrapped" or "o ano de X":

1. Read [`SKILL.md`](SKILL.md) and follow it. It is written in Portuguese; reply to the user in their own language.
2. Use the scripts in `scripts/` (Python 3.10+ and Node 18+). Build with `python3 scripts/build.py <story.json> -o <out.html>` and deliver with `python3 scripts/entregar.py`.
3. For public topics, follow `references/pesquisa.md` (research mode: every number with a source).
4. Never send the user's personal data anywhere. Retros made from someone's own data go in `pessoal/`, which git ignores.

Before changing code, run `npm test`. See [`CONTRIBUTING.md`](CONTRIBUTING.md).
