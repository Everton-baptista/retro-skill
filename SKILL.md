---
name: retro
description: Cria retrospectivas navegáveis no estilo stories (como o Spotify Wrapped, só que melhor) em português ou inglês, para qualquer tema — da vida da pessoa (WhatsApp, Instagram, TikTok, LinkedIn, tempo de tela, delivery, leitura, música, treinos, peso, finanças, viagens, mecânico, um projeto) ou da empresa (pedidos, vendas, clientes), a partir de exports, prints, e-mails ou arquivos locais, sem integração; e de temas públicos e amplos (o ano da IA, da economia, de um esporte, de um país, de um setor), em modo pesquisa na web em várias línguas, com fonte em cada número e capítulos. Gera um HTML único com cartas holográficas, objetos 3D, mapas e fundos em WebGL, mais imagens, vídeo e galeria para compartilhar. Use quando pedirem "retro", "retrospectiva", "wrapped", "meu ano em…", "resumo do ano", "o ano de X", "year in review", "year recap" ou "wrapped" em inglês, ou quiserem ver como ficaria uma retro com dados de exemplo.
---

# retro

Esta skill funciona com qualquer agente de IA que consiga ler instruções e rodar comandos (Claude Code, Codex, Gemini CLI, Cursor ou um agente próprio). Tudo o que ela usa são estes arquivos e scripts em Python e Node. Onde o texto fala de uma ferramenta (subagentes, navegador, publicação de página), use a equivalente do seu ambiente ou o caminho sem ela.

Toda retro é um **`story.json`**: uma lista de cenas, cada uma com um `type` e seus dados. O runtime (`runtime/`) só sabe desenhar e animar cenas; quem decide *o que* mostrar é você. Dados reais e mockados preenchem o mesmo formato, então o fluxo é sempre:

1. Entender o tema, o período e o tom (afetuoso, engraçado, executivo).
2. Ter os números **sem integração**: siga `references/coleta.md` (export oficial, prints, e-mails, arquivos da máquina, planilha ou entrevista), converta com `scripts/importar.py` e calcule com `scripts/fatos.py`. Sem dados, monte um mundo mockado coerente (ver abaixo). **Tema público** (a IA no mundo, a Copa, as eleições, o mercado, um artista, uma cidade): use o **modo pesquisa** e leia `references/pesquisa.md`.
3. Decidir o tamanho (veja "Tamanho da retro") e escrever o texto de cada cena, com arco narrativo.
4. Salvar o JSON e gerar: `python3 <dir da skill>/scripts/build.py story.json -o retro.html`.
5. Conferir as cenas (veja "Conferir").
6. **Entregar sempre pela galeria:** `python3 <dir da skill>/scripts/entregar.py story.json --out <pasta> [--video] [--zip]`. Gera o HTML, a capa, as imagens de cada cena, o vídeo (com `--video`) e o `index.html` da galeria. Abra a galeria para a pessoa (servindo a pasta, por exemplo com `python3 -m http.server -d <pasta>`) e diga como baixar e compartilhar.

O build valida o JSON e falha com mensagens claras se faltar campo. O HTML final é um arquivo único, sem dependências de JavaScript; só as fontes vêm do Google Fonts (sem internet, cai na fonte do sistema). Caminhos locais em campos `image` são embutidos no HTML.

## Componentes

Todo texto aceita `*trecho*` para destaque em itálico. Qualquer cena aceita `kicker` (linha pequena acima do título), `receipt` (o "de onde veio esse número", aberto por um botão), `sources[{label,url,date?}]` (links clicáveis no mesmo botão; obrigatório no modo pesquisa), `duration` em ms e `hue` (0–360) para forçar a cor.

| type | campos | quando usar |
|---|---|---|
| `cover` | `subtitle?` | sempre a primeira cena |
| `bigNumber` | `value`, `unit?`, `caption?`, `compare?` | um número que impressiona; conta animada até o valor |
| `topList` | `title`, `items[{label,value,note?,image?}]`, `unit?`, `thumbs?` | rankings, até 5 itens, com barras proporcionais e capa opcional |
| `guess` | `question`, `options[]`, `answer` (índice), `reveal` | pausa até a pessoa chutar; use antes de revelar um número |
| `clock` | `title`, `hours[24]`, `peakLabel?`, `caption?` | distribuição por hora do dia em relógio radial |
| `heatmap` | `title`, `days[]`, `highlight?{index,label}`, `start?` (data ISO do 1º dia, padrão 1º de jan), `caption?` | calendário com uma linha por mês; o dia de pico pulsa |
| `deck` | `title`, `cards[]` (2 a 8 cartas, ver abaixo), `interval?` (ms) | o top de qualquer coisa como baralho: as cartas são distribuídas e passam uma a uma; toque troca |
| `card` | `card` (uma carta), `title?`, `caption?` | uma carta única que chega girando e vira; para o destaque máximo |
| `persona` | `name`, `description`, `emoji?`, `traits[]?`, `stats[]?`, `power?`, `label?`, `rarity?` | identidade do período, renderizada como carta que vira (raridade padrão `rainbow`) |
| `countdown` | `items[{label,sub?,note?,glyph?,image?,rank?}]` (do melhor para o pior), `startRank?` (padrão 2), `kicker?`, `interval?` | contagem regressiva em tela cheia, exibida do último para o primeiro; deixe o nº 1 para o `hero` |
| `hero` | `label`, `sub?`, `glyph?`/`image?`, `stats[{label,value}]?`, `caption?`, `rankLabel?` | a revelação do nº 1: arte com halo, raios e confete |
| `place` | `place`, `title?`, `code?` (3 letras), `from?`, `details[{label,value}]?` (até 3), `description?`, `stamp?` | cartão de embarque para o lugar que resume o período; carimbo e canhoto rasgando |
| `connection` | `left{name,sub?,glyph?,image?}`, `right{…}`, `match?` (%), `shared[]?`, `title?`, `caption?` | duas pontas ligadas: o gêmeo de gosto, a dupla que mais conversa, cliente e produto |
| `timeMachine` | `years[{year,label,sub?,note?,glyph?,image?,tab?}]`, `title?`, `interval?` | viagem pelos anos (ou meses) com abas para tocar |
| `trend` | `points[]` (números ou `{value,label}`), `unit?`, `startLabel?`, `endLabel?`, `goal?{value,label}`, `delta?`, `deltaLabel?`, `title?`, `caption?` | evolução de uma medida: peso, seguidores, faturamento, economia, km; a linha se desenha e o ponto final pulsa |
| `stamps` | `place`, `count`, `icon?`, `unit?` ("pedidos", "idas"), `title?`, `caption?`, `cardLabel?`, `per?`, `since?` | cartão fidelidade: carimbos batem um a um. "Quantas vezes no mesmo lugar" |
| `tally` | `value`, `icon`, `unit?`, `title?`, `caption?`, `per?` | contagem visual: um ícone por vez. "Pediu hot roll 24 vezes", "3 trocas de óleo" |
| `records` | `items[{label,value,sub?,icon?}]` (3–5), `title?`, `caption?` | painel de recordes: o mais caro, o mais tarde, a maior sequência |
| `map` | `pins[{city\|lat,lon,label?,value?,note?}]`, `region?`, `route?` (`hub`/`path`), `title?`, `caption?` | mapa de pontos com pinos pulsando e rotas: viagens, cidades dos clientes, de onde são os seguidores |
| `mascot` | `say[]` (falas), `rive?` ou `object?` + `animated?`, `name?`, `kicker?`, `title?`, `caption?` | personagem animado com balões de fala que aparecem um a um; abre ou fecha a retro |
| `eras` | `title`, `eras[{period,name,detail?}]` | fases do período em linha do tempo |
| `versus` | `left`, `right`, `metrics[{label,left,right,leftText?,rightText?}]`, `title?` | duelo entre pessoas, períodos ou produtos |
| `chapter` | `title`, `subtitle?`, `items[]?` (o que vem no capítulo), `number?`, `object?`/`brand?`/`icon?` | abre um capítulo em retros longas: número grande vazado, título e etiquetas; vira cabeçalho no índice |
| `headlines` | `items[{outlet,date,text,brand?,icon?,tone?}]` (até 7; `tone`: `alert`/`money`), `title?`, `caption?`, `interval?` | mural de manchetes: recortes de jornal que caem um a um. Notícias do ano, imprensa sobre a empresa |
| `quotes` | `items[{text,author,role?,context?,brand?,object?}]`, `title?`, `interval?` | frases de pessoas, uma por vez, com avatar (logo, objeto ou iniciais). Entrevistas, depoimentos de clientes |
| `months` | `months[{month,label,note?,brand?,object?,icon?}]` (até 12), `title?`, `interval?` | o ano em 12 capas: mosaico que acende mês a mês com o fato de cada um; toque num mês para ver |
| `receipt` | `title`, `lines[{label,value}]`, `total?`, `subtitle?`, `footer?` | cupom fiscal que imprime na tela |
| `quote` | `text`, `caption?` | uma palavra ou expressão do ano, letra a letra |
| `summary` | `stats[{label,value}]` (4 é o ideal), `title?`, `tagline?` | sempre a última; card para print |

Raiz do JSON: `title`, `period`, `mock` (true mostra o selo "dados de exemplo"), `locale` (padrão pt-BR), `scenes` e `theme`:

- `theme.hue`: cor base (0–360). Cada cena gira a cor; force com `hue` na cena.
- `theme.font`: `pop` (Bricolage Grotesque + Instrument Serif, padrão, divertido), `editorial` (Fraunces: livros, cultura, marcas premium), `tech` (Space Grotesk: apps, dados, produto), `wide` (Unbounded: empresa, esporte, impacto).
- `theme.background`: fundo generativo em WebGL, animado e reagindo a cada troca de cena. Todos são originais da skill:
  - `rings` (padrão): **anéis do tempo**. Como os anéis de uma árvore, cada anel é um trecho do período, e a espessura e o brilho vêm dos próprios dados da retro (calendário, evolução ou relógio). O fundo é feito do ano da pessoa.
  - `stars`: cosmos, com nebulosa, estrelas em camadas que cintilam e estrela cadente nas transições. Bom para noite, música, sonhos e conquistas.
  - `glass`: vidro líquido, com bolhas que se fundem, refração e borda luminosa. Bom para saúde, tecnologia e marcas modernas.
  - `memory`: luzes desfocadas e vazamento de luz de filme; nostálgico (família, leitura, viagens).
  - `silk`: cetim com dobras e brilho; premium (empresa, marca, finanças).
  - `aurora`: aurora boreal com céu estrelado; noturno (tempo de tela, sono).
  - `mesh`: gradiente editorial com grão; calmo (trabalho, grupos).
  - `soft`: manchas de cor sem WebGL; também é a reserva automática.
  Não imite fundos de outros produtos (como as linhas neon do Spotify Wrapped): a retro tem identidade própria.
- A cor de cada cena oscila suavemente em torno de `theme.hue`, mantendo a paleta harmônica.
- `theme.transition`: como uma cena entra e a anterior sai. Valores: `flow` (padrão: sobe e foca saindo do desfoque), `cube` (cubo 3D, como stories), `iris` (círculo que se abre a partir do toque), `wipe` (cortina diagonal), `zoom` (mergulho com desfoque), `glitch` (falha digital rápida) e `fade`.
- `theme.text`: como os títulos aparecem. Valores: `split` (padrão: letras sobem de dentro de uma máscara), `wave` (letras giram em 3D com rebote), `blur` (letras surgem do desfoque em ordem aleatória), `focus` (palavras se juntam vindo de um espaçamento largo), `scramble` (o texto se decodifica) e `rise` (só CSS, palavra a palavra). As chamadas pequenas (`kicker`) sempre se decodificam.
- `theme.numbers`: `roll` (padrão: dígitos rolam como odômetro) ou `count` (contagem). Em uma cena: `anim`.
- `theme.motion`: `lite` remove GSAP e confete do HTML e deixa só as animações em CSS (arquivo menor).
- Qualquer cena aceita `transition` e `text` para sobrepor o tema. Combine com o clima: `cube` + `wave` para grupos e festa, `wipe` + `focus` para empresa, `glitch` + `scramble` para tecnologia, `zoom` + `blur` para esporte e saúde, `iris` + `split` para comida e lazer, `flow` + `split` para leitura e memória.
- Confete físico dispara sozinho no `hero` (rajada com estrelas), no acerto do `guess` e no `summary` (canhões laterais), nas cores da cena.

Bibliotecas embutidas pelo build (em `runtime/vendor`, todas gratuitas para uso comercial): GSAP 3.15 com SplitText, ScrambleText, DrawSVG e CustomEase; canvas-confetti; ícones Lucide.
- Qualquer cena aceita `glow` (-0.3 a 0.4): quanto o fundo avança sobre o centro. Cenas de carta já usam -0.22, para o fundo não competir com elas.

## Arte e ícones

**Nunca use emoji.** Tudo que tem arte (`countdown`, `hero`, `deck`, `card`, `persona`, `connection`, `timeMachine`, `topList` com `thumbs`) ganha uma **capa generativa** única, criada a partir do nome nas cores do tema. Os estilos são esfera luminosa, arcos anos 70, Bauhaus, ondas, pôster tipográfico e meio-tom; force um com `art`.

- `icon`: emblema de traço sobre a capa e nas linhas de `stats`. Aceita os 102 ícones próprios de `runtime/icons.js` e qualquer um dos 2.491 do Lucide (nomes em lucide.dev/icons, como `guitar`, `dog`, `fuel`, `pill`, `wallet`, `instagram`). O build embute só os usados e avisa nomes desconhecidos. Próprios: `book`, `book-open`, `pen`, `feather`, `music`, `mic`, `headphones`, `play`, `video`, `camera`, `film`, `tv`, `game`, `heart`, `star`, `sparkle`, `crown`, `trophy`, `medal`, `target`, `flag`, `clock`, `calendar`, `hourglass`, `sun`, `moon`, `flame`, `candle`, `bolt`, `leaf`, `flower`, `wave`, `drop`, `mountain`, `globe`, `planet`, `rocket`, `plane`, `pin`, `map`, `home`, `building`, `bank`, `briefcase`, `laptop`, `phone`, `chat`, `mail`, `bell`, `user`, `users`, `smile`, `thumb`, `eye`, `key`, `question`, `repeat`, `trend-up`, `trend-down`, `chart`, `coin`, `card`, `cart`, `bag`, `box`, `gift`, `ban`, `coffee`, `bean`, `cherry`, `food`, `pizza`, `burger`, `fish`, `bowl`, `cake`, `glass`, `scale`, `dumbbell`, `run`, `bike`, `activity`, `bed`, `car`, `wrench`, `gear`, `fuel`, `scooter`, `paw`, `ball`, `ring`, `egg`, `gem`, `news`, `clipboard`, `cards`, `hands`, `hashtag`, `link`, `graduation`, `code`, `apple`.
- `image`: foto ou capa real (URL ou arquivo local, embutido no build). Use sempre que existir: capa do livro, foto do produto, avatar.
- `art`: `orb`, `arcs`, `bauhaus`, `waves`, `poster` ou `halftone`.

## Objetos 3D, logos de marcas e mapas

Três repositórios de recursos estão embutidos. O build inclui só o que a história usa.

- **`object`: objetos 3D coloridos** do [Fluent Emoji da Microsoft](https://github.com/microsoft/fluentui-emoji) (MIT), mais de 1.500: comida, bebidas, veículos, ferramentas, esportes, animais, objetos de casa e símbolos. Use o nome em inglês com hífen (`sushi`, `hamburger`, `pizza`, `takeout-box`, `hot-beverage`, `automobile`, `wrench`, `fuel-pump`, `books`, `trophy`, `money-bag`, `airplane`, `dumbbell`, `birthday-cake`) ou o próprio emoji (`"🍣"`), que vira o objeto 3D. Índice completo em `runtime/vendor/fluent3d/index.json`; o build sugere nomes parecidos quando não acha. Os PNGs são baixados uma vez e ficam em cache (`runtime/vendor/fluent3d/cache`). Funciona em toda capa (`countdown`, `hero`, `deck`, `card`, `persona`, `connection`, `timeMachine`, `topList` com `thumbs`) e em `tally`, `records` e `stamps`. **Prefira `object` a `icon` sempre que existir um objeto que represente a coisa.**
- **`brand`: logos oficiais** do [Simple Icons](https://simpleicons.org) (CC0), mais de 3.400 marcas na cor oficial: `instagram`, `tiktok`, `whatsapp`, `youtube`, `spotify`, `netflix`, `ifood`, `uber`, `nubank`, `gmail`, `linkedin`… Em capas vira o logo branco sobre a cor da marca; em ícones de linha use `"icon": "brand:instagram"`. Use para apps e plataformas, nunca para sugerir que a retro é oficial da marca.
- **`map`: mapa de pontos** do Natural Earth (domínio público, via world-atlas). Os pinos aceitam `city` (95 cidades já com coordenadas: capitais brasileiras, cidades turísticas e grandes cidades do mundo, em `runtime/vendor/map/cities.json`) ou `lat`/`lon`. Campos: `pins[{city|lat,lon,label?,value?,note?}]`, `region` (`brasil`, `américa do sul`, `americas`, `europa`, `mundo`; sem ela, enquadra os pinos), `route` (`hub`: tudo sai do primeiro pino; `path`: na ordem), `title`, `caption`. O tamanho do pino segue `value`, e os rótulos evitam colisão sozinhos.

- **`"animated": true`: objeto animado.** Junto de `object`, usa a versão animada oficial do [fluentui-emoji-animated](https://github.com/microsoft/fluentui-emoji-animated) (MIT, 446 animações: `party-popper`, `rocket`, `fire`, `birthday-cake`, `glowing-star`, `hundred-points`, `red-heart`, `hot-beverage`, `airplane`, `racing-car`, `sun`, `rainbow`, carinhas…). Lista em `runtime/vendor/fluent3d/animated-index.json`. O build converte o APNG oficial (cerca de 1,6 MB) em WebP animado (cerca de 300 KB) e guarda em cache. Use em momentos de comemoração (`hero`, `records`, `timeMachine`), sem exagero: 2 a 4 por retro. Sem versão animada, fica a estática e o build avisa.
- **`rive`: personagens e mascotes do [Rive](https://rive.app).** `"rive": {"src": "assets/mascote.riv", "stateMachine": "State Machine 1", "artboard": "..."}` em qualquer arte, principalmente no componente `mascot`. O `.riv` vem do usuário: criado no editor do Rive ou baixado do [Rive Community](https://rive.app/community), sempre respeitando a licença de cada arquivo (muitos exigem crédito; coloque-o no `caption`). O runtime oficial (MIT, cerca de 4 MB) só entra no HTML quando há Rive. Sem `stateMachine`, toca a primeira máquina de estados do arquivo. `examples/assets/birb.riv` é um exemplo oficial MIT.
- **Não use** pacotes de emoji sem licença clara, como coleções reunidas de sites de terceiros com "todos os direitos reservados". Prefira sempre o repositório oficial do autor.

Ainda não embutidos, mas bons candidatos: [DiceBear](https://github.com/dicebear/dicebear) para rostos de pessoas sem foto (código MIT, cada estilo com licença própria) e o [Noto Animated Emoji](https://googlefonts.github.io/noto-emoji-files/) como alternativa de animações (CC BY 4.0, exige atribuição).

## Cartas colecionáveis

Use cartas para tudo que tem "personagem": artistas, livros, pessoas do grupo, produtos, clientes, apps, jogos, cidades. Campos:

```json
{ "name": "Torto Arado", "rarity": "gold", "type": "Itamar Vieira Junior · romance",
  "icon": "leaf", "image": "capas/torto.jpg", "power": { "label": "nota", "value": "5,0" },
  "stats": [ { "icon": "book-open", "label": "Páginas", "value": 264 } ],
  "traits": ["noturna"], "flavor": "Texto curto com *destaque*.", "badge": "novo", "hue": 40, "number": 1, "set": "RETRO 2026" }
```

- Só `name` é obrigatório. Sem `image`, a arte é gerada a partir do nome (ver "Arte e ícones").
- `rarity` define o acabamento: `common` (sem foil), `holo` (foil arco-íris só na arte), `rainbow` (carta inteira iridescente, moldura pastel), `gold` (moldura e reflexo dourados), `galaxy` (escura com estrelas). Distribua como num pacote de verdade: 1 `gold` para o nº 1, 1 `galaxy` ou `rainbow` para algo especial, o resto `holo` e `common`.
- O brilho segue o mouse, o dedo ou o giroscópio; parado, ele se move sozinho (fica bonito em gravação de tela).
- `stats`: 2 ou 3 linhas. `power`: o número que vai no canto, como os pontos de vida.

## Tamanho da retro: curta por padrão, longa só quando o tema pede

Quem decide o tamanho é você, pelo contexto. Não pergunte, e não alongue por alongar.

| Situação | Tamanho |
|---|---|
| Retro pessoal ou de empresa (WhatsApp, delivery, leitura, vendas) | **curta**: 10 a 15 cenas, sem capítulos |
| Tema público de recorte estreito (a temporada de um time, um lançamento, um evento) | **curta**: 12 a 18 cenas |
| Tema público **amplo**, quando a pesquisa mostra várias frentes com fatos fortes (o ano da IA, da economia, do clima, de um país) | **longa**: capítulos (`chapter`), 2 a 4 cenas por frente, 25 a 50 cenas |
| A pessoa pediu "completa", "detalhada", "tudo" | longa |
| A pessoa pediu "rápida", "para postar", "resumo" | curta, mesmo em tema amplo |

Sinais de que o tema é amplo: o `pesquisa.py conferir` mostra 8 ou mais frentes com o mínimo de fatos, e cada uma rende pelo menos uma cena com número próprio. Se só 3 ou 4 frentes têm força, faça a versão curta com as melhores cenas de cada uma.

Na versão longa, a abertura (`cover`, `guess`, `months`, `headlines`) e o fechamento (`eras`, `quote`, `receipt`, `summary`) continuam valendo, e os capítulos ficam no meio. Uma frente fraca não vira capítulo: ela entra como uma cena dentro de outro capítulo ou fica de fora.

## A jornada (leia antes de montar)

**Leia `references/jornada.md`** antes de escolher as cenas. Ele traz a análise tela a tela do Spotify Wrapped 2026, os padrões que fazem a história funcionar e a tradução de cada etapa para música, livros, WhatsApp, empresa, tempo de tela, redes sociais, carreira, treinos, viagens e finanças.

Resumo do roteiro (★ = versão curta, 9–12 cenas; todos = versão completa, 18–26 cenas):

1. ★ **Promessa:** `cover`.
2. ★ **Quem você é:** `guess` → `bigNumber` com `compare` (idade literária, idade musical, ticket médio vs. ano passado).
3. **Amplitude:** `topList` com o volume no `kicker` ("Você passeou por 14 gêneros").
4. **Status:** `persona`, o primeiro rótulo de identidade.
5. ★ **Cascata principal:** `bigNumber` (volume) → `countdown` (nº 5 a nº 2) → `hero` (nº 1) → `topList` de resumo com `thumbs`.
6. **Cascata de personagens:** `bigNumber` → `deck` (cartas do 5º ao 2º, use `number`) → `hero`.
7. **Ritmo:** `heatmap`, `clock`, `versus`.
8. **Fuga:** `place`.
9. **Conexão:** `connection`.
10. **Tempo:** `timeMachine` ou `eras`.
11. ★ **Fecho:** `quote` → `receipt` → `summary`.

**Antes de montar, leia a seção 3b do guia: as perguntas que só aquele tema tem.** Pelo menos metade das cenas deve responder a uma delas (o prato favorito, quantas vezes no mesmo lugar, a peça mais trocada), com o vocabulário do tema. É isso que impede todas as retros de parecerem o mesmo modelo.

Padrões obrigatórios: uma interação a cada 4–6 cenas, nunca dois componentes iguais seguidos (salvo o `bigNumber` de volume antes de uma cascata), o primeiro `hero` até a metade da retro e o nº 1 coerente em `hero`, `topList`, `timeMachine` e `summary`.

## Como escrever

- **Traduza números em coisas.** "1.642 horas" vira "68 dias inteiros". "48 mil mensagens" vira "cinco Dom Casmurros". "42 km de feed" vira "subir o Everest quatro vezes".
- **Uma ideia por cena.** Título curto (até ~6 palavras), caption de uma frase.
- **Nomeie as coisas.** Personas e eras ganham nomes próprios e afetivos: "Clube do Bom Dia", "A era do Reels", "Coruja de Feed".
- **Humor com carinho.** Pode provocar ("limites: decorativos"), nunca humilhar.
- **Todo número calculado ganha `receipt`** com a conta que gerou o valor. É o que torna a retro confiável.

## Dados mockados que parecem reais

Quando não há dados, ou o usuário quer só ver como fica, invente um **mundo coerente**, não números soltos:

- Defina primeiro o elenco (nomes, produtos, apps) e as quantidades de base. Todo o resto deriva disso.
- **As contas têm que fechar:** soma do top ≤ total; média = total ÷ dias; linhas do recibo somam o total; o pico do `heatmap` bate com o `guess` e o `summary`.
- Use distribuições realistas: rankings seguem cauda longa (o 1º costuma ter 1,5–3× o 5º), uso cai no fim de semana para trabalho e sobe para lazer, existem sazonalidades (Black Friday, férias, Dia das Mães).
- Para séries longas, use os geradores do build em vez de escrever 365 números:
  - `{"$mock": "days", "n": 334, "base": 130, "seed": 11, "peakIndex": 284, "peakValue": 847}`. Opções: `season` (0–1), `phase`, `weekend` (multiplicador), `quiet` (fração de dias zerados).
  - `{"$mock": "hours", "peak": 21, "second": 7, "total": 48317, "seed": 4}`. Opção `spread` (largura do pico).
  - O índice do dia é `dias desde o início do período` (12 de outubro = 284 se começar em 1º de janeiro).
- Marque `"mock": true` na raiz.

## Dados reais, sem integração

A skill não usa API nem conta conectada. **Leia `references/coleta.md`** para escolher o caminho com a pessoa: export oficial (direito garantido pela LGPD), prints de tela que você lê e transforma em planilha, e-mails de recibo, arquivos da máquina (fotos com GPS, agenda, git, sessões do Claude Code), planilha ou diário, e entrevista quando não houver dado nenhum.

```bash
python3 <dir da skill>/scripts/importar.py --listar                 # fontes suportadas e onde baixar cada uma
# painel aberto no navegador (LinkedIn etc.): references/coleta.md, seção 4b, e references/plataformas/
python3 <dir da skill>/scripts/importar.py export.zip -o eventos.csv # detecta o tipo; aceita arquivo, pasta ou .zip
python3 <dir da skill>/scripts/importar.py --modelo pedidos         # planilha modelo para preencher (inclusive a partir de prints)
python3 <dir da skill>/scripts/fatos.py eventos.csv --date data --item item --value valor -o fatos.json
```

Importadores: WhatsApp, Spotify, Instagram, TikTok, YouTube/Google, Netflix, Apple Saúde, Strava, Goodreads/Skoob, agenda (.ics), e-mail (.mbox, com `--filtro`), fotos (data e GPS viram cidades e mapa), extrato bancário (OFX/CSV), git, Claude Code e qualquer CSV/JSON. Todos geram a mesma planilha de eventos (`data, item, valor, pessoa, grupo, texto, lat, lon, fonte`).

Regras: calcule sempre com script, nunca de cabeça, e coloque a conta no `receipt`. Nunca invente o que não está nos dados; o que vier de memória ou entrevista é marcado como relatado. Pergunte antes de ler pastas pessoais e antes de expor nomes de terceiros. Em saúde e corpo, comemore esforço e constância, nunca a aparência.

## Modo pesquisa: temas públicos

Para retros de assuntos públicos (o ano da IA, de um esporte, do clima, de um país, de uma empresa, de um setor), os dados vêm da web, não da pessoa. **Leia `references/pesquisa.md`.** O essencial:

- **Tema amplo pede método.** Quebre o tema em frentes (`python3 scripts/pesquisa.py novo …`). Pesquise uma frente por vez ou, se o seu agente tiver subagentes, uma por subagente em paralelo, e faça também varreduras regionais na língua local (China, Japão, Coreia, Índia, Europa, América Latina, Brasil, Oriente Médio, África).
- **Todo fato com número e com fonte aberta.** Prefira a fonte primária e guarde tudo em `pesquisa.json`, com língua, região e confiança.
- **Confira antes de escrever:** `python3 scripts/pesquisa.py conferir pesquisa.json` aponta frentes fracas, meses vazios, poucas línguas e fatos sem número. `python3 scripts/pesquisa.py links pesquisa.json` acha links mortos. Volte a pesquisar as lacunas.
- **Confira antes de entregar:** `conferir pesquisa.json --story retro.json --estrito` garante que todo número da tela está na base (contas da redação vão em `"derivados"`).
- **Escreva em capítulos** (`chapter`), um por frente. Marque `"frente"` em cada cena e ponha `"sources": [{label, url, date}]` em toda cena com número. As fontes viram links no ⓘ.
- Use `"asOf"` no topo para a data de corte. Rankings e fases são escolhas editoriais: diga isso no `receipt`. Conflitos entre fontes também vão para o `receipt`.

Exemplo: `retros/ia-mundo-2026.fontes.py` gera `retros/ia-mundo-2026.json` e `.en.json` a partir da base `retros/ia-mundo-2026.pesquisa.json`.

## Exemplos

`examples/` tem seis retros completas e mockadas, todas seguindo a jornada: `leitura.json` (editorial, memory, com mascote Rive), `whatsapp-familia.json` (pop, mesh), `pedidos-empresa.json` (wide, rings, com mapa), `tempo-de-tela.json` (tech, aurora, com logos de apps), `perda-de-peso.json` (pop, glass, com `trend`) e `comida-de-app.json` (pop, silk, com objetos 3D). `retros/` tem uma retro de tema público feita em modo pesquisa (a IA no mundo em 2026, PT e EN, com a base de fatos e o script que gera a story). Retros com dados pessoais de quem usa a skill vão em `pessoal/`, que fica fora do repositório. Use como referência de tom e de estrutura.

## Player: uma experiência navegável, não um vídeo

A retro é para a pessoa **navegar no próprio ritmo**. Cada cena anima, revela e espera; quando termina, o botão "continuar" pulsa de leve.

- **Avançar e voltar:** tocar à direita ou à esquerda; deslizar para os lados ou para cima e para baixo (para cima avança, como nos stories); rolagem do mouse ou trackpad; teclado (← → ↑ ↓, PageUp/PageDown, Enter, Home/End).
- **Controles na tela:** anterior, índice de cenas (☰, com título de cada cena para pular direto), avançar sozinho (▶) e próxima. No computador também há setas grandes dos lados.
- **Barra de progresso clicável:** cada segmento leva à sua cena. `#5` na URL abre direto na cena 5.
- **Avançar sozinho** é opcional: botão ▶, tecla espaço ou `theme.autoplay: true`. Nesse modo, segurar pausa.
- **Interações dentro das cenas:** responder o chute, tocar no baralho para trocar a carta, tocar na contagem regressiva, escolher o ano na máquina do tempo, mover o mouse ou o celular para o brilho das cartas.
- Respeita `prefers-reduced-motion`. A página expõe `window.RETRO` (`go(n)`, `index`, `count`, `durations`, `restart(n)`) para ferramentas.

O vídeo (`--video`) é um extra para postar em rede social; a entrega principal é o HTML navegável na galeria.

## Exportar vídeo e imagens

Para postar (Reels, TikTok, Stories, WhatsApp), exporte o HTML:

```bash
node <dir da skill>/scripts/export.mjs retro.html                      # retro.mp4, 1080x1920, 30 fps, H.264
node <dir da skill>/scripts/export.mjs retro.html --stills imagens/    # um PNG 1080x1920 por cena, no estado final
node <dir da skill>/scripts/export.mjs retro.html --scenes 1-6 --fps 60 --audio trilha.mp3 --out teaser.mp4
```

- O relógio do navegador é congelado e avançado quadro a quadro, e o próprio exportador troca as cenas no tempo certo. Nenhum quadro se perde, e transições, confete, texto e fundo ficam sincronizados.
- Usa a GPU quando disponível (aqui: NVIDIA via EGL, cerca de 1 s de render por segundo de vídeo); sem GPU, cai para software, que é bem mais lento.
- No modo exportação o chute é respondido sozinho e os botões e dicas de toque somem.
- `--audio`: trilha opcional, com corte e fade no fim do vídeo. Use só áudio que a pessoa tenha direito de usar.
- Requer `node` com as dependências da skill (`npm install` na pasta da skill, que instala o Playwright) e `ffmpeg`.

## Redes sociais: kit pronto para postar

Quando a pessoa quiser postar, gere o kit (ou use `entregar.py --redes`):

```bash
python3 <dir da skill>/scripts/redes.py dist/retro.html [--cenas 1,4,9,20] [--max 10] [--video]
```

| Rede | Formato | Arquivo |
|---|---|---|
| Instagram e Facebook Stories, TikTok, WhatsApp Status, YouTube Shorts | 1080×1920 | `stories/`, `teaser.mp4` |
| Feed do Instagram (carrossel de até 20) | 1080×1350 (4:5) | `carrossel-4x5/`, `teaser-4x5.mp4` |
| LinkedIn | documento PDF que vira carrossel deslizável (o formato que mais rende lá) | `linkedin-carrossel.pdf` |
| X | até 4 imagens 4:5 ou 1 em 16:9; vídeo de até 2min20 | `carrossel-4x5/`, `paisagem-16x9/`, `teaser-4x5.mp4` |
| Post único (LinkedIn, X, Facebook) | 1080×1080 | `quadrado-1x1/` |

- Sem `--cenas`, o script escolhe até 10: a capa, o resumo e as cenas mais fortes (destaque, número grande, cartas, recordes, evolução), no máximo 2 do mesmo tipo, sem capítulos. Uma cena pode forçar entrada ou saída com `"share": true/false`.
- Nos formatos que não são verticais, a cena entra inteira, com cantos arredondados, sobre o próprio fundo desfocado. Nada é cortado.
- `legendas.md` traz o texto de cada rede dentro do limite (X 280, Instagram 2.200, LinkedIn 3.000), as hashtags e o **texto alternativo de cada imagem**, para acessibilidade.
- O teaser vertical respeita o limite dos Reels (90 s) com até 10 cenas. Para mais cenas, use o carrossel.
- A galeria mostra o botão "Kit redes sociais" com tudo zipado.
- Antes de postar dados pessoais (conversas, saúde, finanças, nomes de terceiros), lembre a pessoa do que aparece nas imagens.

## Idiomas: português e inglês

Toda retro sai em português ou inglês. Defina `"locale": "pt-BR"` ou `"locale": "en-US"` na raiz do story: a interface (botões, controles, "Acertou!" / "Nailed it!", ticket, recibos, índice), os números (12.345 × 12,345) e as datas (10 de setembro × September 10) seguem o idioma. O texto das cenas você escreve no idioma escolhido.

- Para as duas versões, salve `minha-retro.json` (pt) e `minha-retro.en.json` (en) com o conteúdo traduzido de verdade: reescreva piadas, comparações e nomes de fases para soar natural no outro idioma. Mantenha títulos próprios (livro, post, produto) como são.
- A galeria junta as duas num card só, com seletor PT/EN. `gallery.py --lang en` gera a galeria com a interface em inglês.
- As receitas aceitam `--lang en`.

## Galeria: assistir, baixar e compartilhar

`scripts/entregar.py` (ou só `scripts/gallery.py --dir <pasta>`, se os arquivos já existem) monta `index.html` com todas as retros da pasta:

- capa, título, período, número de cenas e um selo dizendo se os dados são reais ou de exemplo;
- **Abrir**: a retro interativa, com um botão "← galeria" para voltar;
- **Compartilhar**: no celular abre o compartilhamento nativo já com o vídeo; no computador, copia o link;
- **Downloads**: HTML (arquivo único que funciona offline e pode ir por WhatsApp ou e-mail), vídeo MP4 1080x1920 e ZIP com as imagens de cada cena (para carrossel ou stories).

Todos os links são relativos, então a pasta inteira pode ser zipada (`--zip`) e enviada. Para um link na web, ofereça publicar o HTML onde o seu ambiente permitir (uma página privada do assistente, GitHub Pages, Netlify ou qualquer hospedagem estática): comece privado, e só a pessoa decide compartilhar. Quando houver dados pessoais (conversas, nomes de terceiros, saúde, finanças), pergunte antes de publicar e ofereça anonimizar.

## Conferir (obrigatório antes de entregar)

```bash
node <dir da skill>/scripts/auditar.mjs retro.html [outra.html …]
```

A auditoria abre a retro em cinco telas (360×640, 390×844, 820×1180, 1366×650, 1440×900), espera cada cena terminar de animar, responde o chute e aponta: texto fora da tela ou encostado na borda, cortado na largura ou na altura (inclusive pernas de letras como g, j, p), escondido sob a barra de controles, o progresso ou os selos, e textos sobrepostos. Sai com código 1 se houver problema. **Só entregue com tudo `ok`**; o `entregar.py` já roda a auditoria.

Proteções automáticas do player: textos grandes encolhem até caber na largura real da fonte; se a cena inteira passar da altura útil, ela se reduz até caber; o recibo de cada número abre pelo ícone ⓘ da barra de controles, sem cobrir o conteúdo. Se a auditoria ainda acusar algo, encurte o texto daquela cena.

Para ver o fundo WebGL e as animações em imagem: `node <dir da skill>/scripts/export.mjs retro.html --stills pasta --no-video`.
