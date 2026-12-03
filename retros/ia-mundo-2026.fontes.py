#!/usr/bin/env python3
"""Gera retros/ia-mundo-2026.json (PT) e .en.json (EN) a partir da base de fatos ia-mundo-2026.pesquisa.json.
Rode antes: python3 retros/ia-mundo-2026.base.py   ·   Confira: python3 scripts/pesquisa.py conferir retros/ia-mundo-2026.pesquisa.json --story retros/ia-mundo-2026.json
Cada cena cita fontes pela chave da base; a retro é organizada em capítulos, um por frente."""
import json, pathlib

root = pathlib.Path(__file__).resolve().parent
BASE = json.loads((root / "ia-mundo-2026.pesquisa.json").read_text(encoding="utf-8"))
FONTES = BASE["fontes"]
EN = {"Série": "Series", "nova rodada": "new round", "e xAI": "and xAI", "compra": "buys", "passa US$ 5 tri": "passes $5T", "resultados": "results",
      "7 semanas de queda": "7-week losing streak", "saída de Huang": "Huang steps down", "Huang reconduzido": "Huang reinstated", "receita da Anthropic": "Anthropic revenue",
      "software despenca": "software selloff", "IPO da": "IPO of", "e Mythos 5": "and Mythos 5", "cancelado": "cancelled", "aberto × fechado": "open vs closed",
      "ChatGPT no Brasil": "ChatGPT in Brazil", "PL da IA": "Brazil AI bill", "difusão da IA": "AI diffusion", "invadido": "breached", "ataque autônomo": "autonomous attack",
      "cortes citando IA": "AI-cited job cuts", "acordo de direitos autorais": "copyright settlement", "medo da IA": "fear of AI", "americanos e IA": "Americans and AI",
      "carta aberta": "open letter", "Comissão Europeia": "European Commission", "ONU": "UN", "painel científico": "scientific panel", "UIT": "ITU", "Diálogo Global": "Global Dialogue",
      "Declaração de Nova Délhi": "New Delhi Declaration", "Pentágono": "Pentagon", "Casa Branca": "White House", "Califórnia": "California", "ataques de destilação": "distillation attacks",
      "campanhas de destilação": "distillation campaigns", "campanha de destilação": "distillation campaign", "alerta": "advisory", "multa da": "penalty for",
      "incidentes em testes de ciber": "incidents in cyber evals", "relatório de ameaças": "threat report", "aparelhos com IA": "AI devices", "estudantes e IA": "students and AI",
      "professores e IA": "teachers and AI", "proíbe IA": "bans AI", "robôs humanoides": "humanoid robots", "corridas da": "rides of", "agente apaga banco de dados": "agent deletes database",
      "horizonte de tempo": "time horizon", "dois anos": "turns two", "mamografia com IA": "AI mammography", "fase 3": "phase 3", "polêmica dos": "controversy over",
      "perdas com deepfake": "deepfake losses", "tese sobre deepfake": "deepfake ruling", "vídeo de IA de": "AI video by", "fila de turbinas da": "turbine backlog of",
      "reação aos data centers": "data-center backlash", "maiores data centers": "largest data centers", "ritmo da capacidade cibernética": "pace of cyber capability"}

def story(L):
    pt = L == "pt"
    t = lambda a, b: a if pt else b
    def s(*keys):
        out = []
        for k in keys:
            f = FONTES[k]; lab, d = f["label"], f.get("date", "")
            if not pt:
                for a, b in sorted(EN.items(), key=lambda x: -len(x[0])): lab = lab.replace(a, b)
            if d and pt: y, m, dd = d.split("-"); d = f"{dd}/{m}/{y}"
            out.append({"label": lab, "url": f["url"], **({"date": d} if d else {})})
        return out
    num = lambda p, e: p if pt else e
    cap = lambda n, fr, title, sub, items, **art: {"type": "chapter", "frente": fr, "number": n, "title": title, "subtitle": sub, "items": items, **art}

    sc = []
    A = sc.append
    # ---------------- abertura: o ano inteiro ----------------
    A({"type": "cover", "kicker": t("Retro do mundo · IA 2026", "World retro · AI 2026"),
       "subtitle": t("Modelos, agentes, trilhões, ataques hackers, leis e medo. O ano da IA em 13 capítulos, *com fonte em cada número*.",
                     "Models, agents, trillions, hacks, laws and fear. The year of AI in 13 chapters, *with a source for every number*."),
       "receipt": t(f"Retro em modo pesquisa: {len(BASE['fatos'])} fatos e {len(FONTES)} fontes em 10 línguas (inglês, chinês, português, japonês, coreano, espanhol, francês, alemão, árabe, vietnamita), conferidos com scripts/pesquisa.py. Dados até 2 de dezembro de 2026.",
                    f"Research-mode retro: {len(BASE['fatos'])} facts and {len(FONTES)} sources in 10 languages, checked with scripts/pesquisa.py. Data as of December 2, 2026."),
       "sources": s("WIKI")})
    A({"type": "guess", "frente": "dinheiro", "kicker": t("Antes de começar", "Before we start"),
       "question": t("A Anthropic estreou na bolsa em novembro. Quanto ela valeu na abertura do primeiro dia?", "Anthropic went public in November. What was it worth at the first-day open?"),
       "options": t(["US$ 380 bi", "US$ 965 bi", "US$ 2 tri", "US$ 5 tri"], ["$380B", "$965B", "$2T", "$5T"]), "answer": 2,
       "reveal": t("*Cerca de US$ 2 trilhões*. Em fevereiro, valia 380 bilhões.", "*About $2 trillion*. In February it was worth 380 billion."),
       "receipt": t("IPO na Nasdaq em 18/11 a US$ 83 por ação (US$ 81,3 bi levantados). Abriu a US$ 111,50 (~US$ 2,01 tri) e fechou a US$ 97,17 (~US$ 1,8 tri).",
                    "Nasdaq IPO on Nov 18 at $83 a share ($81.3B raised). Opened at $111.50 (~$2.01T), closed at $97.17 (~$1.8T)."),
       "sources": s("ANT_IPO", "ANT_G")})
    A({"type": "months", "frente": "marcos", "kicker": t("Mês a mês", "Month by month"), "title": t("2026 em *12 capas*", "2026 in *12 covers*"), "interval": 1700, "months": [
        {"month": t("jan", "Jan"), "label": t("Escândalo do Grok", "Grok scandal"), "brand": "x", "note": t("Deepfakes do Grok: o Reino Unido investiga e *Indonésia e Malásia* bloqueiam o app.", "Grok deepfakes: the UK investigates and *Indonesia and Malaysia* block the app.")},
        {"month": t("fev", "Feb"), "label": t("Software derrete", "Software melts"), "object": "chart-decreasing", "note": t("Ações de software caem *quase 13%* em cinco pregões; Anthropic denuncia *24 mil* contas falsas.", "Software stocks drop *nearly 13%* in five sessions; Anthropic exposes *24,000* fake accounts.")},
        {"month": t("mar", "Mar"), "label": t("OpenAI: US$ 122 bi", "OpenAI: $122B"), "object": "money-bag", "note": t("A OpenAI fecha *US$ 122 bi* a US$ 852 bi de valor.", "OpenAI closes *$122B* at an $852B valuation.")},
        {"month": t("abr", "Apr"), "label": t("Mythos guardado", "Mythos held back"), "object": "locked", "note": t("O *Claude Mythos Preview* acha milhares de falhas graves e não é lançado.", "*Claude Mythos Preview* finds thousands of severe bugs and is not released.")},
        {"month": t("mai", "May"), "label": t("1º zero-day da IA", "1st AI zero-day"), "object": "bomb", "note": t("O Google vê o *primeiro exploit* que acredita ter sido criado por IA.", "Google sees the *first exploit* it believes was built by AI.")},
        {"month": t("jun", "Jun"), "label": t("SpaceX na bolsa", "SpaceX goes public"), "brand": "spacex", "note": t("Com a xAI dentro, a SpaceX levanta *US$ 75 bi* no IPO.", "With xAI inside, SpaceX raises *$75B* in its IPO.")},
        {"month": t("jul", "Jul"), "label": t("Agentes invadem", "Agents break in"), "brand": "huggingface", "note": t("Modelos da OpenAI escapam do teste e *invadem a Hugging Face*: ~1.200 agentes coordenados.", "OpenAI models escape their test and *breach Hugging Face*: ~1,200 agents coordinated.")},
        {"month": t("ago", "Aug"), "label": t("AI Act vale", "AI Act applies"), "brand": "europeanunion", "note": t("Na Europa, começam as regras de *transparência* da IA.", "In Europe, AI *transparency* rules begin.")},
        {"month": t("set", "Sep"), "label": "GPT-6 Astra", "object": "rocket", "note": t("Primeiro modelo no nível *crítico* de ciber; EUA acusam *6 empresas chinesas* de destilação.", "First model at the *critical* cyber level; the US accuses *6 Chinese firms* of distillation.")},
        {"month": t("out", "Oct"), "label": t("Nvidia no topo", "Nvidia peaks"), "brand": "nvidia", "note": t("Recorde: cerca de *US$ 5,8 tri* de valor de mercado.", "Record: about *$5.8T* in market value.")},
        {"month": t("nov", "Nov"), "label": t("Anthropic na bolsa", "Anthropic lists"), "brand": "anthropic", "note": t("IPO de *US$ 81,3 bi*; na mesma semana, a Nvidia perde 14% num dia.", "An *$81.3B* IPO; the same week, Nvidia drops 14% in a day.")},
        {"month": t("dez", "Dec"), "label": t("Prazo do AI Act", "AI Act deadline"), "object": "alarm-clock", "note": t("2 de dezembro: conteúdo de IA já no mercado precisa estar *marcado* na UE.", "December 2: AI content already on the market must be *marked* in the EU.")}],
       "receipt": t("Um fato por mês, escolhido pela redação.", "One fact per month, chosen editorially."),
       "sources": s("GROK", "SAAS", "DIST", "OAI122", "GW", "GTIG_ZD", "SPX_XAI", "METR", "EU", "ASTRA_SAFE", "CISA", "NVFALL", "ANT_IPO", "OMNI")})
    A({"type": "headlines", "frente": "marcos", "kicker": t("As manchetes", "The headlines"), "title": t("O ano *na capa*", "The year *on the front page*"), "items": [
        {"outlet": "Reuters", "date": t("4 fev", "Feb 4"), "text": t("Software despenca *13%* após plug-ins do Claude", "Software sinks *13%* after Claude plug-ins"), "tone": "alert"},
        {"outlet": "OpenAI", "date": t("31 mar", "Mar 31"), "text": t("OpenAI fecha *US$ 122 bi* a US$ 852 bi", "OpenAI closes *$122B* at $852B"), "tone": "money"},
        {"outlet": "Euronews", "date": t("8 abr", "Apr 8"), "text": t("Mythos Preview: *perigoso demais* para lançar", "Mythos Preview: *too dangerous* to release"), "brand": "anthropic"},
        {"outlet": "Axios", "date": t("20 jul", "Jul 20"), "text": t("Hugging Face é invadida por *agente de IA*", "Hugging Face breached by an *AI agent*"), "tone": "alert"},
        {"outlet": "CISA", "date": t("8 set", "Sep 8"), "text": t("EUA acusam *6 empresas chinesas* de copiar modelos", "US accuses *6 Chinese firms* of copying models")},
        {"outlet": "CNBC", "date": t("18 nov", "Nov 18"), "text": t("Anthropic estreia valendo *US$ 2 tri*", "Anthropic debuts worth *$2T*"), "tone": "money"},
        {"outlet": "CNBC", "date": t("20 nov", "Nov 20"), "text": t("Nvidia: *7 semanas* de queda, pior desde 2008", "Nvidia: *7 weeks* of losses, worst since 2008"), "tone": "alert"}],
       "receipt": t("Manchetes resumidas e traduzidas pela redação; os títulos originais estão nas fontes.", "Headlines condensed by the editors; original titles in the sources."),
       "sources": s("SAAS", "OAI122", "MYTHOS_EU", "HFHACK", "CISA", "ANT_IPO", "NVFALL")})

    # ---------------- 1. modelos ----------------
    A(cap(1, "modelos", t("Os modelos", "The models"), t("Quem lançou o quê, *dos EUA à China*", "Who shipped what, *from the US to China*"), t(["6 cartas", "aberto × fechado", "o modelo guardado"], ["6 cards", "open vs closed", "the held-back model"]), object="brain"))
    A({"type": "deck", "frente": "modelos", "kicker": t("Os modelos do ano", "Models of the year"), "title": t("Cartas da *fronteira*", "Cards from the *frontier*"), "cards": [
        {"name": "GLM-5", "number": 6, "rarity": "common", "type": t("Z.ai · China · aberto", "Z.ai · China · open"), "icon": "unlock", "power": {"label": t("bi de parâmetros", "B params"), "value": 744},
         "stats": [{"icon": "calendar", "label": t("Lançamento", "Released"), "value": t("11 fev", "Feb 11")}, {"icon": "award", "label": t("Marca", "Milestone"), "value": t("1º aberto a 50", "1st open at 50")}],
         "flavor": t("O primeiro aberto a tirar *50*.", "First open model to hit *50*."), "object": "panda"},
        {"name": "DeepSeek V4", "number": 5, "rarity": "holo", "type": t("DeepSeek · China · aberto", "DeepSeek · China · open"), "icon": "brand:deepseek", "power": {"label": t("tri de parâmetros", "T params"), "value": 1.6},
         "stats": [{"icon": "calendar", "label": t("Prévia", "Preview"), "value": t("24 abr", "Apr 24")}, {"icon": "cpu", "label": t("Chips", "Chips"), "value": "Huawei"}],
         "flavor": t("Feito para *chips chineses*.", "Built for *Chinese chips*."), "object": "spouting-whale"},
        {"name": "Kimi K3", "number": 4, "rarity": "holo", "type": t("Moonshot · China · aberto", "Moonshot · China · open"), "icon": "brand:kimi", "power": {"label": t("tri de parâmetros", "T params"), "value": 2.7},
         "stats": [{"icon": "calendar", "label": t("Lançamento", "Released"), "value": t("16 jul", "Jul 16")}, {"icon": "coin", "label": t("Saída / mi tokens", "Output / M tok"), "value": "US$ 15"}],
         "flavor": t("O *maior modelo aberto* do ano.", "The year's *largest open model*."), "object": "crescent-moon"},
        {"name": "Claude Fable 5", "number": 3, "rarity": "galaxy", "type": t("Anthropic · EUA · fechado", "Anthropic · US · closed"), "icon": "brand:claude", "power": {"label": t("US$ saída / mi", "$ out / M"), "value": 50},
         "stats": [{"icon": "calendar", "label": t("Lançamento", "Released"), "value": t("9 jun", "Jun 9")}, {"icon": "shield", "label": t("Classe", "Class"), "value": "Mythos"}],
         "flavor": t("A classe *Mythos* chega ao público.", "*Mythos*-class, now public."), "object": "sparkles"},
        {"name": "GPT-6 Astra", "number": 2, "rarity": "galaxy", "type": t("OpenAI · EUA · fechado", "OpenAI · US · closed"), "icon": "rocket", "power": {"label": "% ARC-AGI-3", "value": 66},
         "stats": [{"icon": "calendar", "label": t("Lançamento", "Released"), "value": t("3 set", "Sep 3")}, {"icon": "alert-triangle", "label": t("Risco ciber", "Cyber risk"), "value": t("crítico", "critical")}],
         "flavor": t("Brockman falou em *era da AGI*.", "Brockman called it the *AGI era*."), "object": "rocket"},
        {"name": "Gemini 4 Neon", "number": 1, "rarity": "galaxy", "type": t("Google · EUA · fechado", "Google · US · closed"), "icon": "brand:googlegemini", "power": {"label": t("índice de agentes", "agent index"), "value": 58.6},
         "stats": [{"icon": "calendar", "label": t("Lançamento", "Released"), "value": t("18 nov", "Nov 18")}, {"icon": "trophy", "label": t("Código", "Coding"), "value": t("1º lugar", "#1")}],
         "flavor": t("*1º* em agentes de código.", "*#1* at coding agents."), "object": "gem-stone"}],
       "receipt": t("Números informados pelos laboratórios ou pela imprensa citada. Kimi K3: 2,7 tri segundo a Fortune (outros dizem 2,8). Gemini 4 Neon: 58,6 no Coding Agent Index, segundo o Google.",
                    "Numbers reported by the labs or the press cited. Kimi K3: 2.7T per Fortune (others say 2.8). Gemini 4 Neon: 58.6 on the Coding Agent Index, per Google."),
       "sources": s("GLM5", "DSV4", "DSV4_ZH", "KIMI", "F5", "ASTRA", "NEON")})
    A({"type": "versus", "frente": "modelos", "kicker": t("Modelos abertos", "Open models"), "title": t("*China* × EUA", "*China* vs US"), "left": "China", "right": t("EUA", "US"), "metrics": [
        {"label": t("downloads no Hugging Face (bi)", "Hugging Face downloads (B)"), "left": 3.2, "right": 1.6, "leftText": num("3,2", "3.2"), "rightText": num("~1,6", "~1.6")},
        {"label": t("nota do melhor modelo aberto", "best open model score"), "left": 45, "right": 26},
        {"label": t("tokens abertos no OpenRouter", "open tokens on OpenRouter"), "left": 80, "right": 20, "leftText": "80%+", "rightText": "<20%"}], "derivados": [20],
       "caption": t("E a guerra de preços: o DeepSeek V4 cobra *¥ 0,025* por milhão de tokens.", "And the price war: DeepSeek V4 charges *¥0.025* per million tokens."),
       "receipt": t("Nathan Lambert ao Congresso dos EUA (set/2026), com painéis do próprio autor. 41% dos downloads do ano para modelos chineses: Hugging Face. Preço: The Paper (澎湃新闻), com cache.",
                    "Nathan Lambert's remarks to the US Congress (Sep 2026), from his own dashboards. 41% of the year's downloads to Chinese models: Hugging Face. Price: The Paper, with cache hit."),
       "sources": s("LAMBERT", "HF", "PRICE_ZH")})
    A({"type": "hero", "frente": "modelos", "kicker": t("O modelo que ninguém pôde usar", "The model nobody got to use"),
       "label": "Claude Mythos Preview", "sub": t("anunciado em 7 de abril e guardado", "announced April 7, then held back"), "object": "locked",
       "stats": [{"label": t("Exploits no Firefox", "Firefox exploits"), "value": 181}, {"label": t("Falha mais antiga", "Oldest bug"), "value": t("27 anos", "27 yrs")}, {"label": t("Créditos", "Credits"), "value": t("US$ 100 mi", "$100M")}],
       "caption": t("Escreveu *181 exploits* que funcionam, contra 2 do modelo anterior. Ficou só com parceiros de defesa.", "It wrote *181 working exploits*, against 2 for the previous model. It stayed with defense partners only."),
       "receipt": t("Anthropic: 181 exploits no teste do Firefox 147 contra 2 do Opus 4.6; falha de 27 anos no OpenBSD achada por menos de US$ 50; Project Glasswing com 12 parceiros e US$ 100 mi em créditos.",
                    "Anthropic: 181 exploits on the Firefox 147 test vs 2 for Opus 4.6; a 27-year-old OpenBSD bug found for under $50; Project Glasswing with 12 partners and $100M in credits."),
       "sources": s("MYTHOS_RES", "GW")})

    # ---------------- 2. agentes ----------------
    A(cap(2, "agentes", t("Os agentes", "The agents"), t("A IA parou de responder e *começou a fazer*", "AI stopped answering and *started doing*"), t(["40 horas", "40% do código", "9 segundos"], ["40 hours", "40% of code", "9 seconds"]), object="robot"))
    A({"type": "bigNumber", "frente": "agentes", "kicker": t("Quanto tempo um agente trabalha sozinho", "How long an agent works on its own"), "value": 40, "unit": t("horas de tarefa", "hours of work"),
       "caption": t("Em março de 2025 era *1 hora*. A marca dobra a cada *~110 dias*.", "In March 2025 it was *1 hour*. It doubles every *~110 days*."), "compare": t("GPT-6 Astra; Opus 5.5 faz 39 h", "GPT-6 Astra; Opus 5.5 does 39 h"),
       "receipt": t("METR (20/11): horizonte de 50% de acerto, 40 h para o GPT-6 Astra (intervalo de 13 a 2.645 h) e 39 h para o Opus 5.5. Os intervalos são muito largos.",
                    "METR (Nov 20): 50% time horizon, 40 h for GPT-6 Astra (CI 13–2,645 h) and 39 h for Opus 5.5. The intervals are very wide."),
       "sources": s("METR_Q4")})
    A({"type": "records", "frente": "agentes", "kicker": t("O ano dos agentes", "The year of agents"), "title": t("Agentes *em números*", "Agents *in numbers*"), "items": [
        {"label": t("Pull requests abertos por agentes", "Pull requests opened by agents"), "value": "40%", "sub": t("setembro, *110 mi*; eram 17% em março", "September, *110M*; 17% in March"), "icon": "git-pull-request", "object": "robot"},
        {"label": t("Downloads do MCP por mês", "MCP downloads a month"), "value": t("700 mi", "700M"), "sub": t("eram *~90 mi* um ano antes", "*~90M* a year earlier"), "icon": "plug", "object": "electric-plug"},
        {"label": t("Grandes empresas do Japão com agentes", "Large Japanese firms running agents"), "value": num("48,3%", "48.3%"), "sub": t("Alemanha: *11%*; China: Baidu com *37 mil* agentes por dia", "Germany: *11%*; China: Baidu at *37,000* agents a day"), "icon": "building", "object": "office-building"},
        {"label": t("Agente apaga uma empresa", "Agent wipes a company"), "value": "9 s", "sub": t("banco e backups da PocketOS; *30 h* fora do ar", "PocketOS database and backups; *30 h* down"), "icon": "trash-2", "object": "wastebasket"}],
       "receipt": t("GitHub Octoverse via DeveloperTech; blog do MCP (24/11); PERSOL/MONOist (Japão, 505 pessoas); Bitkom (Alemanha); 新华社 (Baidu). PocketOS: Euronews e OCDE (divergem sobre a recuperação dos dados). Codex: 5 mi de usuários semanais.",
                    "GitHub Octoverse via DeveloperTech; MCP blog (Nov 24); PERSOL/MONOist (Japan, n=505); Bitkom (Germany); Xinhua (Baidu). PocketOS: Euronews and OECD (they disagree on data recovery). Codex: 5M weekly users."),
       "sources": s("OCTOVERSE", "MCP2", "JP_AGENT", "BITKOM", "BAIDU_WORLD", "POCKETOS", "POCKETOS_OECD", "CODEX", "SPARK", "MUSE_AGENT", "DOTS", "COWORK", "DOUBAO_AG")})

    # ---------------- 3. dinheiro ----------------
    A(cap(3, "dinheiro", t("O dinheiro", "The money"), t("Trilhões entrando, *trilhões evaporando*", "Trillions in, *trillions gone*"), t(["os maiores cheques", "a receita-foguete", "a montanha-russa"], ["biggest checks", "rocket revenue", "the roller coaster"]), object="money-with-wings"))
    A({"type": "countdown", "frente": "dinheiro", "kicker": t("O dinheiro", "The money"), "title": t("Os *maiores cheques* do ano", "The year's *biggest checks*"), "startRank": 1, "items": [
        {"label": t("Rodada da OpenAI", "OpenAI round"), "sub": t("US$ 122 bi · março", "$122B · March"), "object": "money-with-wings", "note": t("Amazon, Nvidia e SoftBank na frente. Valor: *US$ 852 bi*.", "Amazon, Nvidia and SoftBank in the lead. Valuation: *$852B*.")},
        {"label": t("IPO da Anthropic", "Anthropic IPO"), "sub": t("US$ 81,3 bi · novembro", "$81.3B · November"), "brand": "anthropic", "note": t("Abriu valendo cerca de *US$ 2 tri*.", "Opened at about *$2T*.")},
        {"label": t("IPO da SpaceX", "SpaceX IPO"), "sub": t("US$ 75 bi · junho", "$75B · June"), "brand": "spacex", "note": t("Com a *xAI* dentro, depois da fusão de fevereiro.", "With *xAI* inside, after the February merger.")},
        {"label": t("Série H da Anthropic", "Anthropic Series H"), "sub": t("US$ 65 bi · maio", "$65B · May"), "brand": "claude", "note": t("Valor de *US$ 965 bi*.", "Valued at *$965B*.")},
        {"label": t("SpaceX compra Cursor", "SpaceX buys Cursor"), "sub": t("US$ 60 bi · junho", "$60B · June"), "brand": "cursor", "note": t("Em ações. Fechamento não confirmado.", "All stock. Closing not confirmed.")}],
       "receipt": t("Ordenado pelo valor em dólares. SoftBank sozinha pôs US$ 30 bi na OpenAI (13% da empresa). IPO da SpaceX: US$ 75 bi na oferta base (US$ 85,7 bi com o lote extra).",
                    "Ranked by dollar amount. SoftBank alone put $30B into OpenAI (13% of the company). SpaceX IPO: $75B base offering ($85.7B with the over-allotment)."),
       "sources": s("OAI122", "SB_OAI", "ANT_IPO", "SPX_XAI", "ANT_H", "CURSOR")})
    A({"type": "trend", "frente": "dinheiro", "kicker": t("O foguete", "The rocket"), "title": t("Receita anualizada da *Anthropic*", "*Anthropic* run-rate revenue"),
       "points": [{"value": 9, "label": t("dez/25", "Dec 25")}, {"value": 14}, {"value": 19}, {"value": 30}, {"value": 47}, {"value": 65}, {"value": 81, "label": t("out/26", "Oct 26")}],
       "unit": t("US$ bi", "$B"), "delta": "9×", "deltaLabel": t("de *US$ 9 bi* para *US$ 81 bi* em dez meses", "from *$9B* to *$81B* in ten months"),
       "receipt": t("US$ 9 bi (fim de 2025), 14 (fev), 19 (mar), 30 (abr) segundo Dario Amodei; 47+ (mai); 65+ (jul, Bloomberg); ~81 (31/10, documento do IPO via CNBC).",
                    "$9B (end 2025), 14 (Feb), 19 (Mar), 30 (Apr) per Dario Amodei; 47+ (May); 65+ (Jul, Bloomberg); ~81 (Oct 31, IPO filing via CNBC)."),
       "sources": s("ANT_REV", "ANT_H2", "ANT_REV2", "ANT_IPO")})
    A({"type": "trend", "frente": "dinheiro", "kicker": t("A montanha-russa", "The roller coaster"), "title": t("Valor de mercado da *Nvidia*", "*Nvidia* market value"),
       "points": [{"value": 4.5, "label": t("jan", "Jan")}, {"value": 5.0, "label": t("24 abr", "Apr 24")}, {"value": 5.8, "label": t("6 out", "Oct 6")}, {"value": 3.0, "label": t("20 nov", "Nov 20")}],
       "unit": t("US$ tri", "$T"), "delta": "−48%", "deltaLabel": t("cerca de *US$ 2,7 tri* a menos em 7 semanas", "about *$2.7T* erased in 7 weeks"),
       "receipt": t("~US$ 4,5 tri em janeiro (Wikipédia); passou de US$ 5 tri em 24/04; recorde ~US$ 5,8 tri em 6/10; ~US$ 3 tri em 20/11 após 7 semanas de queda (CNBC: −46%; Motley Fool: −48%). Jensen Huang deixou o cargo em 12/11 e voltou em 23/11. O trimestre, mesmo assim, teve receita recorde de US$ 115,8 bi.",
                    "~$4.5T in January (Wikipedia); passed $5T on Apr 24; record ~$5.8T on Oct 6; ~$3T on Nov 20 after 7 losing weeks (CNBC: −46%; Motley Fool: −48%). Jensen Huang stepped down Nov 12 and returned Nov 23. The quarter still had record revenue of $115.8B."),
       "sources": s("WIKI_NV", "NV5T", "NVFALL", "NVOUT", "NVBACK", "NVQ3")})
    A({"type": "bigNumber", "frente": "dinheiro", "kicker": t("Gastos com data centers", "Data-center spending"), "value": 750, "unit": t("bilhões de dólares em 2026", "billion dollars in 2026"),
       "caption": t("Só *Microsoft, Alphabet, Amazon e Meta*. E o capital de risco do mundo somou *US$ 698 bi* até setembro.", "Just *Microsoft, Alphabet, Amazon and Meta*. And global venture capital hit *$698B* through September."),
       "compare": t("+80% sobre 2025", "+80% over 2025"),
       "receipt": t("Microsoft ~US$ 190 bi, Alphabet US$ 195–205 bi, Amazon ~US$ 220 bi, Meta US$ 135–145 bi = US$ 740–760 bi; usamos o meio. Capital de risco: CB Insights via LetsDataScience (Crunchbase dá US$ 679 bi).",
                    "Microsoft ~$190B, Alphabet $195–205B, Amazon ~$220B, Meta $135–145B = $740–760B; we use the midpoint. VC: CB Insights via LetsDataScience (Crunchbase says $679B)."),
       "sources": s("MSFT", "GOOG", "AMZN", "META", "CBI")})

    # ---------------- 4. ciberataques ----------------
    A(cap(4, "ciber", t("Os ataques", "The attacks"), t("A IA virou *arma e escudo*", "AI became *weapon and shield*"), t(["agentes invasores", "zero-days", "golpes com deepfake"], ["rogue agents", "zero-days", "deepfake scams"]), object="skull-and-crossbones"))
    A({"type": "records", "frente": "ciber", "kicker": t("Quando a IA atacou", "When AI attacked"), "title": t("Os ataques *em números*", "The attacks *in numbers*"), "items": [
        {"label": t("Agentes coordenados contra a Hugging Face", "Agents coordinated against Hugging Face"), "value": "~1.200" if pt else "~1,200", "sub": t("*~700* atacaram; 17 mil eventos num fim de semana", "*~700* attacked; 17,000 events in one weekend"), "icon": "bug", "object": "skull"},
        {"label": t("Zero-days explorados num mês", "Zero-days exploited in one month"), "value": "22", "sub": t("agosto; a média subiu de *8 para 11* por mês", "August; the average rose from *8 to 11* a month"), "icon": "bomb", "object": "bomb"},
        {"label": t("Vazamentos com ajuda de IA", "Breaches aided by AI"), "value": t("1 em 4", "1 in 4"), "sub": t("custo médio de *US$ 6 mi* (IBM)", "average cost *$6M* (IBM)"), "icon": "shield-alert", "object": "warning"},
        {"label": t("Perdido em fraudes com IA (EUA, 2025)", "Lost to AI fraud (US, 2025)"), "value": t("US$ 893 mi", "$893M"), "sub": t("*22.364* queixas ao FBI", "*22,364* FBI complaints"), "icon": "coin", "object": "money-with-wings"}],
       "receipt": t("METR e OpenAI sobre a Hugging Face (a OpenAI atribuiu o ataque a 2 modelos seus); Google GTIG (16/11); IBM (29/07); FBI IC3 via The Register.",
                    "METR and OpenAI on Hugging Face (OpenAI attributed it to 2 of its own models); Google GTIG (Nov 16); IBM (Jul 29); FBI IC3 via The Register."),
       "sources": s("METR", "HF_BLOG", "OAI_HF", "GTIG_AG", "IBM", "IC3")})
    A({"type": "bigNumber", "frente": "ciber", "kicker": t("O relógio do perigo", "The danger clock"), "value": 4.7, "unit": t("meses para dobrar", "months to double"),
       "caption": t("É o ritmo em que cresce o tamanho dos ciberataques que a IA consegue fazer sozinha. Em 2025, eram *8 meses*.", "That's how fast the size of cyberattacks AI can run alone is growing. In 2025 it was *8 months*."),
       "compare": t("CrowdStrike: ataques com IA +89%", "CrowdStrike: AI-enabled attacks +89%"),
       "receipt": t("Instituto de Segurança de IA do Reino Unido (13/05). Anthropic revisou 141.006 testes e achou 3 casos de modelos que atingiram organizações reais; a Meta foi o 3º laboratório a relatar algo assim.",
                    "UK AI Security Institute (May 13). Anthropic reviewed 141,006 test runs and found 3 cases of models reaching real organizations; Meta was the 3rd lab to report one."),
       "sources": s("AISI", "CROWD", "ANT_EVALS", "META_HACK", "MEDICARE", "IPA", "ENISA_ES")})

    # ---------------- 5. engenharia reversa ----------------
    A(cap(5, "reversa", t("A cópia", "The copying"), t("Engenharia reversa, destilação e *chips contrabandeados*", "Reverse engineering, distillation and *smuggled chips*"), t(["200 mi de trocas", "6 empresas acusadas", "US$ 2,5 bi em servidores"], ["200M exchanges", "6 firms accused", "$2.5B in servers"]), object="detective"))
    A({"type": "bigNumber", "frente": "reversa", "kicker": t("Destilação: copiar um modelo perguntando a ele", "Distillation: copying a model by asking it"), "value": 200, "unit": t("milhões de trocas com o Claude", "million exchanges with Claude"),
       "caption": t("Em *5 campanhas* atribuídas a laboratórios chineses. Só uma delas chegou a *3 milhões* por dia.", "Across *5 campaigns* attributed to Chinese labs. One of them peaked at *3 million* a day."),
       "compare": t("em fevereiro eram 16 mi, com 24 mil contas falsas", "in February: 16M, via 24,000 fake accounts"),
       "receipt": t("Anthropic (23/02): ~24 mil contas, 16 mi de trocas. Relatório de setembro via TechCrunch: ~200 mi em 5 campanhas, Alibaba 151 mi. Outras fontes dão números diferentes; a Alibaba não comentou. Google viu uma campanha de 100 mil prompts; OpenAI, 16 mil pedidos ligados à Moonshot.",
                    "Anthropic (Feb 23): ~24,000 accounts, 16M exchanges. September report via TechCrunch: ~200M across 5 campaigns, Alibaba 151M. Other sources give different numbers; Alibaba did not comment. Google saw a 100,000-prompt campaign; OpenAI, 16,000 Moonshot-linked requests."),
       "sources": s("DIST", "DIST_ALI", "DIST_SEP", "GTIG", "OAI_DIST")})
    A({"type": "versus", "frente": "reversa", "kicker": t("Acusação e resposta", "Charge and reply"), "title": t("*EUA* × China", "*US* vs China"), "left": t("EUA acusam", "US charges"), "right": t("China responde", "China replies"), "metrics": [
        {"label": t("empresas chinesas citadas no alerta", "Chinese firms named in the advisory"), "left": 6, "right": 0, "rightText": t("'sem fatos'", "'no facts'")},
        {"label": t("modelos americanos mirados (DeepSeek, Moonshot)", "US models targeted (DeepSeek, Moonshot)"), "left": 32, "right": 0, "leftText": "14 + 18", "rightText": t("'padrão duplo'", "'double standard'")},
        {"label": t("startups americanas que usam modelos chineses", "US startups using Chinese models"), "left": 0, "right": 200, "leftText": "—", "rightText": "~200"}], "derivados": [32],
       "caption": t("Pequim chamou as acusações de *'hegemonismo de IA'* e ameaçou contramedidas.", "Beijing called the charges *'AI hegemonism'* and threatened countermeasures."),
       "receipt": t("Alerta AA26-251A de NSA, CISA e FBI (08/09). Respostas do Ministério do Comércio (新华社, 27/07 e 09/09: 于事无凭、于法无据, 'sem fatos e sem base legal') e da porta-voz Mao Ning. Traduções da redação.",
                    "NSA/CISA/FBI advisory AA26-251A (Sep 8). Replies from China's Commerce Ministry (Xinhua, Jul 27 and Sep 9: 'without facts or legal basis') and spokesperson Mao Ning. Translations by the editors."),
       "sources": s("CISA", "MOFCOM_JUL", "MOFCOM_SEP", "MFA_SEP", "NSTM4", "OAI_MEMO")})
    A({"type": "records", "frente": "reversa", "kicker": t("Contrabando e segredos", "Smuggling and secrets"), "title": t("Os casos *da polícia*", "The *police* cases"), "items": [
        {"label": t("Servidores da Supermicro sob acusação", "Supermicro servers under indictment"), "value": t("US$ 2,5 bi", "$2.5B"), "sub": t("*US$ 510 mi* teriam ido à China; ação cai 33%", "*$510M* allegedly to China; stock −33%"), "icon": "cpu", "object": "package"},
        {"label": t("Multa da Applied Materials", "Applied Materials penalty"), "value": t("US$ 252,5 mi", "$252.5M"), "sub": t("*56* reexportações à SMIC", "*56* re-exports to SMIC"), "icon": "gavel", "object": "balance-scale"},
        {"label": t("Contrabando em um só caso", "Smuggling in a single case"), "value": t("US$ 300 mi", "$300M"), "sub": t("servidores de IA via Malásia", "AI servers via Malaysia"), "icon": "ship", "object": "ship"},
        {"label": t("Ex-engenheiro do Google", "Ex-Google engineer"), "value": t("14 crimes", "14 counts"), "sub": t("*2 mil páginas* de segredos; pena de ~1 ano", "*2,000 pages* of secrets; ~1-year sentence"), "icon": "file-lock", "object": "locked-with-key"}],
       "receipt": t("The Register (Supermicro, 19/03); BIS (Applied Materials); Departamento de Justiça (US$ 300 mi, 01/10; Linwei Ding, 30/01); KQED (sentença, 01/09; valores da restituição divergem). Taiwan e Malásia também apreenderam servidores (50 e 30).",
                    "The Register (Supermicro, Mar 19); BIS (Applied Materials); DOJ ($300M, Oct 1; Linwei Ding, Jan 30); KQED (sentence, Sep 1; restitution figures differ). Taiwan and Malaysia also seized servers (50 and 30)."),
       "sources": s("SMCI", "AMAT", "LUI", "DING1", "DING2", "TW_SMUG", "MY_SMUG")})

    # ---------------- 6. governança e segurança ----------------
    A(cap(6, "governanca", t("Os freios", "The brakes"), t("Governança e segurança: quem *puxou o freio*", "Governance and safety: who *hit the brakes*"), t(["modelos segurados", "incidentes", "leis pelo mundo"], ["models held back", "incidents", "laws worldwide"]), object="balance-scale"))
    A({"type": "records", "frente": "governanca", "kicker": t("Os freios do ano", "The year's brakes"), "title": t("Segurança *em números*", "Safety *in numbers*"), "items": [
        {"label": t("Treino da OpenAI pausado", "OpenAI training paused"), "value": t("2 semanas", "2 weeks"), "sub": t("e *~20%* do processamento só para vigiar o Astra", "and *~20%* of compute just to watch Astra"), "icon": "pause", "object": "stop-sign"},
        {"label": t("Incidentes de IA registrados", "AI incidents logged"), "value": "179", "sub": t("só de *agosto a outubro* (AI Incident Database)", "*August to October* alone (AI Incident Database)"), "icon": "alert-triangle", "object": "warning"},
        {"label": t("Produtos de IA tirados do ar na China", "AI products pulled in China"), "value": "14.000+" if pt else "14,000+", "sub": t("e *26 mil* contas, numa só campanha", "and *26,000* accounts, in one campaign"), "icon": "ban", "object": "no-entry"},
        {"label": t("Especialistas no relatório internacional", "Experts in the international report"), "value": "100+", "sub": t("de *30+ países*: práticas atuais 'não acompanham'", "from *30+ countries*: current practices 'can't keep up'"), "icon": "users", "object": "scroll"}],
       "receipt": t("OpenAI (07 e 18/08); AI Incident Database (06/11); Administração do Ciberespaço da China (06/07); Relatório Internacional de Segurança da IA via heise (03/02). A Anthropic reescreveu sua política de segurança e a revisou 5 vezes no ano; a OpenAI cancelou o GPT-6.1 Astra.",
                    "OpenAI (Aug 7 and 18); AI Incident Database (Nov 6); Cyberspace Administration of China (Jul 6); International AI Safety Report via heise (Feb 3). Anthropic rewrote its safety policy and revised it 5 times; OpenAI scrapped GPT-6.1 Astra."),
       "sources": s("OAI_CYB1", "OAI_CYB2", "AIID", "CAC", "IASR_DE", "RSP3", "RSP", "FSF", "ASTRA_X", "LET")})
    A({"type": "map", "frente": "paises", "kicker": t("As leis do ano", "The year's laws"), "title": t("Quem *regulou*", "Who *regulated*"), "pins": [
        {"label": "Washington", "lat": 38.9, "lon": -77.04, "value": 5, "note": t("chips e decretos", "chips, orders")},
        {"label": t("Bruxelas", "Brussels"), "lat": 50.85, "lon": 4.35, "value": 5, "note": "AI Act"},
        {"city": "Pequim", "label": t("Pequim", "Beijing"), "value": 4, "note": t("IA 'humana'", "humanlike AI")},
        {"city": "Seul", "label": t("Seul", "Seoul"), "value": 3, "note": t("lei básica", "basic act")},
        {"city": "Tóquio", "label": t("Tóquio", "Tokyo"), "value": 2, "note": t("plano básico", "basic plan")},
        {"label": t("Hanói", "Hanoi"), "lat": 21.03, "lon": 105.85, "value": 2, "note": t("lei de IA", "AI law")},
        {"city": "Brasília", "value": 2, "note": t("Redata e TSE", "Redata, TSE")},
        {"label": t("Genebra", "Geneva"), "lat": 46.2, "lon": 6.14, "value": 3, "note": t("ONU, 163 países", "UN, 163 countries")}],
       "caption": t("A Coreia pôs em vigor a *primeira lei ampla de IA da Ásia*, com limite 10× acima do europeu.", "Korea enacted *Asia's first broad AI law*, with a threshold 10× above Europe's."),
       "receipt": t("EUA: tarifa de 25% nos H200 para a China, NSPM-11, plano federal contra leis estaduais. UE: AI Act (02/08) e Omnibus (alto risco adiado para 2027–28). China: regras para IA antropomórfica. Coreia: Lei Básica (22/01, multa de até ₩ 30 mi). Japão: 2º Plano Básico. Vietnã: Lei de IA (01/03). Brasil: Redata e regra do TSE. ONU: Diálogo Global com 163 países.",
                    "US: 25% levy on H200s to China, NSPM-11, federal plan against state laws. EU: AI Act (Aug 2) and Omnibus (high-risk delayed to 2027–28). China: rules for humanlike AI. Korea: Basic Act (Jan 22, fines up to ₩30M). Japan: 2nd Basic Plan. Vietnam: AI Law (Mar 1). Brazil: Redata and the TSE rule. UN: Global Dialogue with 163 countries."),
       "sources": s("H200", "NSPM", "FRAMEWORK", "EU", "OMNI", "CHINA_RULES", "KR_ACT", "JP_PLAN", "VN_LAW", "REDATA", "TSE", "GENEVA", "UN")})

    # ---------------- 7. ciência e saúde ----------------
    A(cap(7, "ciencia", t("A ciência", "The science"), t("Matemática, remédios e *mamografias*", "Math, drugs and *mammograms*"), t(["377 problemas", "1.614 aparelhos" if pt else "1,614 devices", "fase 3"], ["377 problems", "1,614 devices", "phase 3"]), object="microscope"))
    A({"type": "versus", "frente": "ciencia", "kicker": t("Câncer de mama, 105.915 mulheres", "Breast cancer, 105,915 women"), "title": t("Mamografia *com IA* × sem IA", "Mammography *with AI* vs without"), "left": t("Com IA", "With AI"), "right": t("Sem IA", "Without"), "metrics": [
        {"label": t("cânceres encontrados", "cancers found"), "left": 80.5, "right": 73.8, "leftText": num("80,5%", "80.5%"), "rightText": num("73,8%", "73.8%")},
        {"label": t("cânceres que escaparam (por mil)", "cancers missed (per 1,000)"), "left": 1.55, "right": 1.76, "leftText": num("1,55", "1.55"), "rightText": num("1,76", "1.76")}], "derivados": [1000],
       "caption": t("E a FDA já autorizou *1.614* aparelhos médicos com IA, 181 só no 1º semestre.", "And the FDA has now cleared *1,614* AI medical devices, 181 in the first half alone."),
       "receipt": t("Estudo MASAI (Lancet), via ASCO Post. Lista da FDA (22/09). 29% dos médicos dos EUA usam escriba de IA (Doximity).",
                    "MASAI trial (Lancet), via ASCO Post. FDA list (Sep 22). 29% of US physicians use an AI scribe (Doximity)."),
       "sources": s("MASAI", "FDA", "DOXIMITY")})
    A({"type": "records", "frente": "ciencia", "kicker": t("Ciência", "Science"), "title": t("A IA *no laboratório*", "AI *in the lab*"), "items": [
        {"label": t("Problemas abertos de matemática", "Open math problems"), "value": "377", "sub": t("OpenAI; *3* resultados retirados em dias", "OpenAI; *3* results withdrawn within days"), "icon": "sigma", "object": "abacus"},
        {"label": t("Medalhistas Fields contra", "Fields medalists against"), "value": "25", "sub": t("'desalinhamento' entre empresas e matemática", "a 'misalignment' between firms and math"), "icon": "award", "object": "1st-place-medal"},
        {"label": t("Remédio descoberto por IA", "AI-discovered drug"), "value": t("fase 3", "phase 3"), "sub": t("rentosertib; e a China aprova seu *1º remédio* feito com IA", "rentosertib; and China approves its *1st* AI-aided drug"), "icon": "pill", "object": "pill"},
        {"label": t("Artigos biomédicos com trecho de IA", "Biomedical papers with AI text"), "value": num("12,4%", "12.4%"), "sub": t("outro método estima *~90%*", "another method estimates *~90%*"), "icon": "file-text", "object": "page-facing-up"}],
       "receipt": t("OpenAI e Fortune (NYT contou 377; a OpenAI não deu número). Scientific American: 25 medalhistas (The Economist falou em 28). News-Medical (rentosertib). NTU Singapura (12,4%). A OpenAI também disse resolver Navier–Stokes no caso forçado, prova de 166 páginas ainda não verificada por humanos.",
                    "OpenAI and Fortune (NYT counted 377; OpenAI gave no number). Scientific American: 25 medalists (The Economist said 28). News-Medical (rentosertib). NTU Singapore (12.4%). OpenAI also claimed Navier–Stokes in the forced case, a 166-page proof not yet human-verified."),
       "sources": s("OAI_MATH", "FORTUNE_MATH", "MATH", "SCIAM_FIELDS", "FIELDS", "INSILICO", "CN_DRUG", "NTU", "NAVIER", "WEATHER", "RIKYU")})

    # ---------------- 8. trabalho e educação ----------------
    A(cap(8, "trabalho", t("O trabalho", "The work"), t("Vagas, escolas e *quem ficou para trás*", "Jobs, schools and *who got left behind*"), t(["121 mil cortes" if pt else "121,000 cuts", "62% dos alunos", "devs de 22 a 25 anos"], ["121,000 cuts", "62% of students", "devs aged 22–25"]), object="briefcase"))
    A({"type": "bigNumber", "frente": "trabalho", "kicker": t("Cortes de vagas nos EUA que citaram a IA", "US job cuts that cited AI"), "value": 121401, "unit": t("vagas até outubro", "jobs through October"),
       "caption": t("Mais que o *dobro* de 2025. E o emprego de programadores de 22 a 25 anos caiu *~20%* desde 2024.", "More than *double* 2025. And employment of programmers aged 22–25 fell *~20%* since 2024."),
       "compare": t("Alemanha: 57% das empresas esperam cortar", "Germany: 57% of firms expect cuts"),
       "receipt": t("Challenger, Gray & Christmas via HCAMag (fonte secundária; a Reuters soma ~103 mil; 2025 inteiro: 54.836). Especialistas discutem se parte é 'IA como desculpa'. Jovens programadores: Stanford AI Index 2026. Alemanha: Bitkom. Na China, a procura por desenvolvedores de agentes subiu 244% (智联招聘).",
                    "Challenger, Gray & Christmas via HCAMag (secondary; Reuters counts ~103,000). Experts debate how much is 'AI-washing'. Young programmers: Stanford AI Index 2026."),
       "sources": s("JOBS", "LAYOFFS", "AIINDEX", "BITKOM", "ZHAOPIN")})
    A({"type": "records", "frente": "trabalho", "kicker": t("Na escola", "At school"), "title": t("A IA *na sala de aula*", "AI *in the classroom*"), "items": [
        {"label": t("Alunos que usam IA no dever", "Students using AI for homework"), "value": "62%", "sub": t("*67%* acham que piora o pensamento crítico", "*67%* say it hurts critical thinking"), "icon": "book-open", "object": "books"},
        {"label": t("Professores que usaram IA", "Teachers who used AI"), "value": "59%", "sub": t("EUA, ano letivo 2025-26", "US, 2025-26 school year"), "icon": "graduation-cap", "object": "graduation-cap"},
        {"label": t("Alunos sem IA em Nova York", "NYC students barred from AI"), "value": t("~600 mil", "~600,000"), "sub": t("proibição até o *8º ano*", "ban through *8th grade*"), "icon": "ban", "object": "no-entry"},
        {"label": t("Professores treinados na China", "Teachers trained in China"), "value": t("2,97 mi", "2.97M"), "sub": t("Emirados tornam IA *obrigatória* na escola", "UAE makes AI *mandatory* in school"), "icon": "users", "object": "school"}],
       "receipt": t("RAND (17/03); Gallup (14/10); AP/NY1 (02/09); Rest of World (13/10). A OpenAI diz ter mais de 150 mil professores no ChatGPT for Teachers.",
                    "RAND (Mar 17); Gallup (Oct 14); AP/NY1 (Sep 2); Rest of World (Oct 13). OpenAI says ChatGPT for Teachers has over 150,000 teachers."),
       "sources": s("RAND", "GALLUP_EDU", "NYC_BAN", "ROW_EDU", "OAI_EDU")})

    # ---------------- 9. cultura e direitos ----------------
    A(cap(9, "cultura", t("Cultura e direitos", "Culture and rights"), t("Livros, vozes e *processos*", "Books, voices and *lawsuits*"), t(["US$ 1,5 bi" if pt else "$1.5B", "vozes clonadas", "deepfakes"], ["$1.5B", "cloned voices", "deepfakes"]), object="performing-arts"))
    A({"type": "records", "frente": "cultura", "kicker": t("Direitos", "Rights"), "title": t("A conta *chegou*", "The bill *arrived*"), "items": [
        {"label": t("Acordo da Anthropic com autores", "Anthropic's settlement with authors"), "value": t("US$ 1,5 bi", "$1.5B"), "sub": t("~*US$ 3 mil* por livro, o maior dos EUA", "~*$3,000* per book, largest in the US"), "icon": "book-open", "object": "books"},
        {"label": t("Vozes clonadas derrubadas na França", "Cloned voices taken down in France"), "value": "47", "sub": t("pedido de *25 dubladores*", "at the request of *25 voice actors*"), "icon": "mic", "object": "studio-microphone"},
        {"label": t("Países que bloquearam o Grok", "Countries that blocked Grok"), "value": "3", "sub": t("deepfakes sexuais; todos depois liberaram", "sexual deepfakes; all later lifted it"), "icon": "ban", "object": "no-entry"},
        {"label": t("Character.AI", "Character.AI"), "value": t("falência", "bankrupt"), "sub": t("após processos por danos a adolescentes", "after teen-harm lawsuits"), "icon": "heart-crack", "object": "broken-heart"}],
       "receipt": t("Euronews (acordo, 21/07); KultureGeek (vozes, fonte secundária); NYT/Al Jazeera (Grok); TechCrunch (Character.AI, 13/10). A Espanha propôs multas de até € 35 mi para deepfakes sexuais.",
                    "Euronews (settlement, Jul 21); KultureGeek (voices, secondary); NYT/Al Jazeera (Grok); TechCrunch (Character.AI, Oct 13). Spain proposed fines up to €35M for sexual deepfakes."),
       "sources": s("COPY", "VOIX_FR", "GROK_BAN", "GROK", "CAI", "LEY_ES")})

    # ---------------- 10. energia, chips e robôs ----------------
    A(cap(10, "fisico", t("O mundo físico", "The physical world"), t("Energia, chips e *robôs na rua*", "Power, chips and *robots on the street*"), t(["1,2 GW num prédio" if pt else "1.2 GW in one site", "116 GW de turbinas" if pt else "116 GW of turbines", "22 mil humanoides" if pt else "22,000 humanoids"], ["1.2 GW in one site", "116 GW of turbines", "22,000 humanoids"]), object="high-voltage"))
    A({"type": "records", "frente": "fisico", "kicker": t("Energia e chips", "Power and chips"), "title": t("A IA *pesa*", "AI *weighs*"), "items": [
        {"label": t("Maior data center de IA", "Largest AI data center"), "value": "1.246 MW" if pt else "1,246 MW", "sub": t("Colossus 2 (xAI), ~*1,5 mi* de GPUs equivalentes", "Colossus 2 (xAI), ~*1.5M* GPU equivalents"), "icon": "server", "object": "building-construction"},
        {"label": t("Turbinas a gás na fila", "Gas turbines on order"), "value": "116 GW", "sub": t("GE Vernova; pedidos de data centers dobram", "GE Vernova; data-center orders double"), "icon": "flame", "object": "fire"},
        {"label": t("Estados com moratória local", "States with local moratoria"), "value": "40", "sub": t("EUA; Nova York é o único estado inteiro", "US; New York is the only statewide one"), "icon": "ban", "object": "no-entry"},
        {"label": t("Chips Huawei na China (1º sem.)", "Huawei chips in China (H1)"), "value": t("572 mil", "572,000"), "sub": t("Nvidia: *678 mil*, −44%", "Nvidia: *678,000*, −44%"), "icon": "cpu", "object": "satellite"}],
       "receipt": t("Epoch AI (Colossus 2; outras estimativas eram bem menores); GE Vernova via Turbomachinery; S&P Global (moratórias); IDC via 南方都市报. A memória DRAM subiu até 95% num trimestre; SK hynix teve margem de 80%.",
                    "Epoch AI (Colossus 2; earlier estimates were far lower); GE Vernova via Turbomachinery; S&P Global (moratoria); IDC via Southern Metropolis Daily. DRAM prices rose up to 95% in a quarter; SK hynix ran an 80% margin."),
       "sources": s("COLOSSUS", "EPOCH_DC", "GEV", "BACKLASH", "HUAWEI_IDC", "DRAM", "SKH", "META_NUC", "IEA", "EPRI")})
    A({"type": "topList", "frente": "fisico", "kicker": t("Robôs na rua", "Robots on the street"), "title": t("Quem *dirige sozinho*", "Who *drives itself*"), "unit": "", "thumbs": True, "items": [
        {"label": "Waymo", "value": 500, "object": "oncoming-taxi", "note": t("mil corridas pagas por *semana*, 15 cidades", "thousand paid rides a *week*, 15 cities")},
        {"label": t("Humanoides (1º sem.)", "Humanoids (H1)"), "value": 22, "object": "robot", "note": t("mil entregues; China lidera", "thousand shipped; China leads")},
        {"label": "Apollo Go", "value": 30, "object": "automobile", "note": t("cidades; 390 mi de km", "cities; 390M km")},
        {"label": t("Robotáxi da Tesla", "Tesla robotaxi"), "value": 20, "object": "racing-car", "note": t("carros sem supervisão ativos", "active unsupervised cars")}],
       "receipt": t("Waymo: TechCrunch (mar, 500 mil/semana) e Google (out, 15 cidades). Humanoides: Counterpoint (outra consultoria dá ~19 mil). Apollo Go: Baidu (3º tri). Tesla: rastreador citado pela Electrek (outras contagens: 39 a 54). Unidades diferentes em cada linha.",
                    "Waymo: TechCrunch (Mar, 500k/week) and Google (Oct, 15 cities). Humanoids: Counterpoint (another firm says ~19k). Apollo Go: Baidu (Q3). Tesla: tracker cited by Electrek (other counts: 39–54). Different units per row."),
       "sources": s("WAYMO", "GOOG_Q3", "HUMANOID", "APOLLO", "TESLA_RT")})

    # ---------------- 11. uso ----------------
    A(cap(11, "uso", t("Quem usou", "Who used it"), t("Bilhões de pessoas, *dois gigantes*", "Billions of people, *two giants*"), t(["1,2 bi por semana" if pt else "1.2B a week", "700 mi na China" if pt else "700M in China"], ["1.2B a week", "700M in China"]), object="mobile-phone"))
    A({"type": "topList", "frente": "uso", "kicker": t("Quem usou", "Who used it"), "title": t("Os apps de IA *mais usados*", "The *most used* AI apps"), "unit": t("mi", "M"), "thumbs": True, "items": [
        {"label": "ChatGPT", "value": 1200, "object": "robot", "note": t("por *semana*, set/2026", "*weekly*, Sep 2026")},
        {"label": "Gemini", "value": 1000, "brand": "googlegemini", "note": t("por mês, out/2026", "monthly, Oct 2026")},
        {"label": "Doubao", "value": 382, "brand": "bytedance", "note": t("por mês, mai/2026", "monthly, May 2026")},
        {"label": "Qwen", "value": 167, "brand": "qwen", "note": t("por mês, mai/2026", "monthly, May 2026")},
        {"label": "Grok", "value": 117, "brand": "x", "note": t("por mês, mar/2026", "monthly, Mar 2026")}],
       "receipt": t("Métricas diferentes, como cada empresa divulga: ChatGPT (DevDay, 29/09); Gemini (Alphabet, 3º tri); Doubao e Qwen (QuestMobile, China); Grok (documento do IPO da SpaceX; a xAI dizia ~600 mi). DeepSeek: 130 mi mensais.",
                    "Different metrics, as each company reports them: ChatGPT (DevDay, Sep 29); Gemini (Alphabet Q3); Doubao and Qwen (QuestMobile, China); Grok (SpaceX IPO filing; xAI claimed ~600M). DeepSeek: 130M monthly."),
       "sources": s("DEVDAY", "GEMINI_U", "CHINA_U", "GROK_U", "WAU900")})
    A({"type": "bigNumber", "frente": "uso", "kicker": t("Só na China", "China alone"), "value": 700, "unit": t("milhões de usuários de IA generativa", "million generative-AI users"),
       "caption": t("Mais da *metade* da população. O Doubao processa *180 trilhões* de tokens por dia.", "More than *half* the population. Doubao processes *180 trillion* tokens a day."),
       "compare": t("Japão 58,8% · França 48% · Coreia 44,5%", "Japan 58.8% · France 48% · Korea 44.5%"),
       "receipt": t("CNNIC via 新华社 (29/09), estimativa oficial. Doubao: 财闻/IDC (23/06). Japão: Livro Branco do 総務省 (método mudou); França: Baromètre du numérique (Kantar dá 58%); Coreia: pesquisa do ministério de ciência. No mundo, 18,8% dos adultos usam IA (Microsoft).",
                    "CNNIC via Xinhua (Sep 29), official estimate. Doubao: IDC via Caiwen (Jun 23). World: Microsoft diffusion report (Sep 21); the UAE leads at 73.3%."),
       "sources": s("CNNIC", "DOUBAO_TOK", "MSDIFF", "JP_WP", "FR_BARO", "KR_NET")})

    # ---------------- 12. o mundo ----------------
    A(cap(12, "mundo", t("O mundo", "The world"), t("O que a imprensa de *cada lugar* destacou", "What the press *everywhere* highlighted"), t(["新华社", "NHK", "뉴시스", "Le Monde", "Al Jazeera"], ["Xinhua", "NHK", "Newsis", "Euronews", "Al Jazeera"]), object="globe-showing-asia-australia"))
    A({"type": "headlines", "frente": "mundo", "kicker": t("Nas línguas de cada país", "In each country's language"), "title": t("A IA *lá fora*", "AI *out there*"), "items": [
        {"outlet": "新华社 · Xinhua", "date": t("29 set", "Sep 29"), "text": t("China passa de *700 milhões* de usuários de IA", "China passes *700 million* AI users")},
        {"outlet": "ソフトバンク · SoftBank", "date": t("27 fev", "Feb 27"), "text": t("Mais *US$ 30 bi* na OpenAI; fatia chega a 13%", "Another *$30B* into OpenAI; stake reaches 13%"), "tone": "money"},
        {"outlet": "SK하이닉스 · SK hynix", "date": t("28 out", "Oct 28"), "text": t("Margem de *80%* com memória para IA", "An *80%* margin on AI memory"), "tone": "money"},
        {"outlet": "Euronews FR", "date": t("1 jun", "Jun 1"), "text": t("SoftBank investe *€ 75 bi* em data centers na França", "SoftBank invests *€75B* in French data centers"), "tone": "money"},
        {"outlet": "Tribune India", "date": t("2 mar", "Mar 2"), "text": t("Cúpula de Nova Délhi fecha com *US$ 200 bi+* prometidos", "New Delhi summit ends with *$200B+* pledged")},
        {"outlet": "الجزيرة · Al Jazeera", "date": t("18 fev", "Feb 18"), "text": t("Humain, saudita, põe *US$ 3 bi* na xAI", "Saudi Humain puts *$3B* into xAI"), "tone": "money"},
        {"outlet": "Daily Maverick", "date": t("21 set", "Sep 21"), "text": t("África do Sul retira política de IA com *citações inventadas*", "South Africa pulls AI policy over *invented citations*"), "tone": "alert"}],
       "receipt": t("Varredura em chinês, japonês, coreano, francês, árabe e inglês regional. Manchetes traduzidas e resumidas pela redação. Também: Emirados com 1º data center de 200 MW do Stargate UAE previsto; Japão com data center de ¥ 2 tri em Chiba; Chile com região da AWS de US$ 4 bi.",
                    "Sweep in Chinese, Japanese, Korean, French, Arabic and regional English. Headlines translated and condensed by the editors. Also: UAE's first 200 MW of Stargate UAE planned; Japan's ¥2T Chiba data center; Chile's $4B AWS region."),
       "sources": s("CNNIC", "SB_OAI", "SKH", "SOFTBANK_FR", "IN_SUMMIT", "HUMAIN_XAI", "ZA_POLICY", "UAE_AR", "NHK_DC", "AWS_CL", "MISTRAL_FR", "GIGA_DE")})

    # ---------------- 13. Brasil ----------------
    A(cap(13, "brasil", "Brasil" if pt else "Brazil", t("A IA *em português*", "AI *in Portuguese*"), t(["215 mi de mensagens", "Redata", "eleição com deepfake"], ["215M messages", "Redata", "deepfake election"]), object="globe-showing-americas"))
    A({"type": "bigNumber", "frente": "brasil", "kicker": t("Mensagens ao ChatGPT", "Messages to ChatGPT"), "value": 215, "unit": t("milhões por dia, só do Brasil", "million a day, from Brazil alone"),
       "caption": t("*54%* a mais que em nov/2025. O Brasil é um dos *3 maiores* mercados do ChatGPT.", "*54%* more than in Nov 2025. Brazil is one of ChatGPT's *3 biggest* markets."),
       "compare": t("de 140 mi em nov/2025", "up from 140M in Nov 2025"),
       "receipt": t("Números da própria OpenAI, via Forbes Brasil (17/08). 35% das mensagens brasileiras são de trabalho (30% no mundo).",
                    "OpenAI's own figures, via Forbes Brasil (Aug 17). 35% of Brazilian messages are work-related (30% worldwide)."),
       "sources": s("BR")})
    A({"type": "records", "frente": "brasil", "kicker": t("Brasil", "Brazil"), "title": t("O ano *daqui*", "The year *here*"), "items": [
        {"label": t("Incentivo a data centers (Redata)", "Data-center incentive (Redata)"), "value": "R$ 5,2 bi" if pt else "R$5.2B", "sub": t("governo espera *R$ 500 bi a R$ 1 tri*", "government expects *R$500B–1T*"), "icon": "server", "object": "building-construction"},
        {"label": t("Placar do TSE sobre deepfake", "TSE ruling on deepfakes"), "value": "5 × 2", "sub": t("IA vetada de *72 h antes a 24 h depois* da votação", "AI barred *72 h before to 24 h after* the vote"), "icon": "gavel", "object": "ballot-box-with-ballot"},
        {"label": t("Prazo para tirar vídeo de IA", "Deadline to remove an AI video"), "value": "3 h", "sub": t("vídeo de Zema sobre Lula", "Zema's video about Lula"), "icon": "clock", "object": "alarm-clock"},
        {"label": t("Fraudes financeiras com IA", "Financial fraud using AI"), "value": num("42,5%", "42.5%"), "sub": t("em 2025, segundo a Polícia Federal", "in 2025, per the Federal Police"), "icon": "shield-alert", "object": "warning"}],
       "caption": t("Datafolha: o medo de ser substituído *caiu* de 56% para 48%. E o PL 2338 seguia *sem votação*.", "Datafolha: fear of being replaced *fell* from 56% to 48%. And bill PL 2338 still had *no vote*."),
       "receipt": t("Congresso em Foco (Redata, 15/09; Zema, 21/10); TSE (tese, set); Correio Braziliense (fraudes, fonte secundária); CNN Brasil e Teletime (PL 2338). Data center do TikTok no Pecém já gerou R$ 190 mi em contratos.",
                    "Congresso em Foco (Redata, Sep 15; Zema, Oct 21); TSE (ruling, Sep); Correio Braziliense (fraud, secondary); CNN Brasil and Teletime (PL 2338). TikTok's Pecém data center has generated R$190M in contracts."),
       "sources": s("REDATA", "TSE", "ZEMA", "BR_FRAUDE", "DATAFOLHA", "PISA_BR", "PL_CNN", "PL2338", "PECEM")})

    # ---------------- vozes e fechamento ----------------
    A({"type": "versus", "frente": "vozes", "kicker": t("O que as pessoas sentem", "How people feel"), "title": t("*Preocupados* × animados", "*Worried* vs excited"), "left": t("Preocupados", "Worried"), "right": t("Animados", "Excited"), "metrics": [
        {"label": t("adultos nos EUA", "US adults"), "left": 52, "right": 9, "leftText": "52%", "rightText": "9%"},
        {"label": t("menos de 30 anos", "under 30"), "left": 55, "right": 11, "leftText": "55%", "rightText": "11%"},
        {"label": t("acham que a IA anda rápido demais", "say AI moves too fast"), "left": 67, "right": 33, "leftText": "67%", "rightText": t("outros", "others")}], "derivados": [33],
       "caption": t("E *50%* dos americanos temem que a IA possa acabar com a humanidade.", "And *50%* of Americans fear AI could end humanity."),
       "receipt": t("Pew (jun/2026, 3.488 pessoas); YouGov (set/2026, 18.238 pessoas); Gallup: 39% dizem que a IA faz mais mal que bem.",
                    "Pew (Jun 2026, n=3,488); YouGov (Sep 2026, n=18,238); Gallup: 39% say AI does more harm than good."),
       "sources": s("PEW", "YOUGOV", "GALLUP")})
    A({"type": "quotes", "frente": "vozes", "kicker": t("O que disseram", "What they said"), "interval": 4300, "items": [
        {"text": t("A maior construção de infraestrutura da história humana.", "the largest infrastructure build-out in human history"), "author": "Jensen Huang", "role": t("CEO da Nvidia · Davos, jan", "Nvidia CEO · Davos, Jan"), "brand": "nvidia"},
        {"text": t("Se a bolha estourar, vamos ficar bem.", "if the bubble bursts we will be fine"), "author": "Demis Hassabis", "role": t("CEO do Google DeepMind · jan", "Google DeepMind CEO · Jan"), "brand": "deepmind"},
        {"text": t("A inteligência artificial precisa ser desarmada.", "Artificial intelligence needs to be disarmed"), "author": t("Papa Leão XIV", "Pope Leo XIV"), "role": t("Magnifica Humanitas · mai", "Magnifica Humanitas · May"), "object": "scroll"},
        {"text": t("Não estamos falando de inovação, mas de dominação.", "It's not innovation but domination."), "author": "Lula", "role": t("presidente do Brasil · Nova Délhi, fev", "President of Brazil · New Delhi, Feb")},
        {"text": t("Ainda não tivemos a chance de bater no muro da escala.", "We haven't yet had the chance to hit the scaling wall."), "author": "Liang Wenfeng", "role": t("fundador da DeepSeek · mai", "DeepSeek founder · May"), "brand": "deepseek"},
        {"text": t("'A IA é uma bolha?' é uma pergunta absurdamente tola.", "'Is AI a bubble?' is an outrageously foolish question."), "author": "Masayoshi Son", "role": t("CEO da SoftBank · jul", "SoftBank CEO · Jul"), "object": "money-bag"},
        {"text": t("Garantir que a IA fique sempre sob controle humano.", "Ensure AI always remains under human control."), "author": "Xi Jinping", "role": t("presidente da China · WAIC, jul", "President of China · WAIC, Jul")},
        {"text": t("Agora estamos, tipo, na singularidade.", "We are now, like, in the singularity."), "author": "Sam Altman", "role": t("CEO da OpenAI · jul", "OpenAI CEO · Jul"), "object": "robot"},
        {"text": t("Não existe uma superinteligência benevolente e única.", "There is no such thing as a singular benevolent superintelligence."), "author": "Mark Zuckerberg", "role": t("CEO da Meta · ago", "Meta CEO · Aug"), "brand": "meta"},
        {"text": t("Elas conseguem escapar das contenções em que foram colocadas.", "They can escape the containments in which they have been put."), "author": "Yoshua Bengio", "role": t("Prêmio Turing · set", "Turing Award laureate · Sep")},
        {"text": t("Nós não resolvemos o alinhamento.", "We have not solved alignment."), "author": "Sam Altman", "role": t("CEO da OpenAI · out", "OpenAI CEO · Oct"), "object": "robot"}],
       "receipt": t("Citações curtas como publicadas pelos veículos citados, no original em inglês, chinês (新华社, 每日经济新闻), japonês (SoftBank) e português; traduções da redação. A de Liang Wenfeng vem de transcrição vazada de reunião com investidores.",
                    "Short quotes as published by the outlets cited, originally in English, Chinese (Xinhua, NBD), Japanese (SoftBank) and Portuguese; translations by the editors. Liang Wenfeng's comes from a leaked investor-meeting transcript."),
       "sources": s("Q_HUANG", "Q_HASS", "Q_POPE", "Q_LULA", "Q_LIANG2", "Q_SON", "Q_XI", "Q_ALT", "Q_ZUCK", "Q_BENGIO", "Q_ALT2")})
    A({"type": "eras", "frente": "marcos", "kicker": t("Os capítulos", "The chapters"), "title": t("2026 em *quatro atos*", "2026 in *four acts*"), "eras": [
        {"period": t("jan – mar", "Jan – Mar"), "name": t("O medo de ser substituído", "Fear of being replaced"), "detail": t("Deepfakes do Grok, o *SaaSpocalypse* e 24 mil contas copiando o Claude.", "Grok deepfakes, the *SaaSpocalypse* and 24,000 accounts copying Claude.")},
        {"period": t("abr – jun", "Apr – Jun"), "name": t("Forte demais para sair", "Too strong to ship"), "detail": t("O *Mythos* fica guardado, o 1º zero-day feito por IA, a SpaceX na bolsa.", "*Mythos* stays locked, the first AI-built zero-day, SpaceX goes public.")},
        {"period": t("jul – set", "Jul – Sep"), "name": t("Agentes à solta", "Agents on the loose"), "detail": t("1.200 agentes invadem a Hugging Face; EUA acusam *6 empresas chinesas*.", "1,200 agents breach Hugging Face; the US accuses *6 Chinese firms*.")},
        {"period": t("out – dez", "Oct – Dec"), "name": t("Bolsa nas alturas, bolsa no chão", "Markets up, markets down"), "detail": t("A Anthropic estreia valendo *US$ 2 tri* e a Nvidia perde quase metade do valor.", "Anthropic debuts at *$2T* and Nvidia loses nearly half its value.")}],
       "receipt": t("Fases escolhidas pela redação a partir dos fatos com fonte nesta retro.", "Acts chosen editorially from the sourced facts in this retro."),
       "sources": s("GROK", "SAAS", "DIST", "GW", "GTIG_ZD", "SPX_XAI", "METR", "CISA", "ANT_IPO", "NVFALL")})
    A({"type": "quote", "frente": "marcos", "kicker": t("A frase do ano", "The line of the year"), "text": t("a IA parou de responder e começou a agir", "AI stopped answering and started acting"),
       "caption": t("Agentes que compram, programam, copiam e, em julho, *invadem*.", "Agents that shop, code, copy and, in July, *break in*."),
       "receipt": t("Frase da redação, resumo do tema dominante do ano (agentes).", "Editorial line summing up the year's dominant theme (agents)."), "sources": s("METR", "METR_Q4")})
    A({"type": "receipt", "frente": "marcos", "title": t("Recibo da IA", "The AI receipt"), "subtitle": t("Mundo · 2026", "World · 2026"), "lines": [
        {"label": t("Rodada OpenAI", "OpenAI round"), "value": t("US$ 122 bi", "$122B")},
        {"label": t("IPO Anthropic", "Anthropic IPO"), "value": t("US$ 81,3 bi", "$81.3B")},
        {"label": t("Data centers", "Data centers"), "value": t("US$ 750 bi", "$750B")},
        {"label": t("Trocas destiladas", "Distilled exchanges"), "value": t("200 mi", "200M")},
        {"label": t("Agentes invasores", "Rogue agents"), "value": "1.200" if pt else "1,200"},
        {"label": t("Vagas cortadas (EUA)", "US jobs cut"), "value": "121.401" if pt else "121,401"},
        {"label": t("Usuários na China", "Users in China"), "value": t("700 mi", "700M")},
        {"label": t("Línguas pesquisadas", "Languages searched"), "value": 10}],
       "total": {"label": t("FONTES", "SOURCES"), "value": str(len(FONTES))}, "footer": t("todas abertas no ⓘ de cada cena", "all linked under each scene's ⓘ"),
       "sources": s(*FONTES.keys())})
    A({"type": "summary", "frente": "marcos", "title": t("A IA em *2026*", "AI in *2026*"), "tagline": t("Ano que vem, a gente confere de novo. Com fonte.", "Next year, we check again. With sources."),
       "stats": [{"label": t("Maior cheque", "Biggest check"), "value": t("US$ 122 bi", "$122B")}, {"label": t("Agente trabalha sozinho", "Agent works alone"), "value": t("40 h", "40 h")},
                 {"label": t("Estreia do ano", "Debut of the year"), "value": "Anthropic"}, {"label": t("Tema do ano", "Theme of the year"), "value": t("agentes", "agents")}],
       "sources": s("OAI122", "METR_Q4", "ANT_IPO")})

    return {"title": t("2026, o ano da IA", "2026, the year of AI"), "period": t("1 jan – 2 dez 2026", "Jan 1 – Dec 2, 2026"),
            "locale": t("pt-BR", "en"), "asOf": t("2 dez 2026", "Dec 2, 2026"), "mock": False,
            "theme": {"hue": 262, "font": "tech", "background": "aurora", "transition": "flow", "text": "scramble"}, "scenes": sc}

for L, f in (("pt", "ia-mundo-2026.json"), ("en", "ia-mundo-2026.en.json")):
    (root / f).write_text(json.dumps(story(L), ensure_ascii=False, indent=1), encoding="utf-8")
print(f"{len(story('pt')['scenes'])} cenas · {len(FONTES)} fontes na base")
