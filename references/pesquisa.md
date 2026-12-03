# Modo pesquisa: retros de temas públicos

Quando o tema não é a vida da pessoa, mas algo público (o ano da IA, a temporada de um time, as eleições, o clima, um setor, um artista, uma cidade), os dados vêm de pesquisa na web. A retro continua sendo uma jornada; o que muda é que **cada número tem fonte**, a fonte vai junto, e a pesquisa precisa cobrir o tema inteiro, no mundo inteiro.

Tema estreito (a temporada de um time): uma rodada de pesquisa e uma retro curta, de 12 a 18 cenas.
Tema amplo (o ano da IA, do clima, da economia): siga o método completo abaixo, com 150 fatos ou mais na base. A retro só vira longa, em capítulos, se a pesquisa mostrar muitas frentes fortes (veja "Tamanho da retro" no SKILL.md). Senão, fica curta com o melhor de cada frente.

## 1. Quebrar o tema em frentes

Comece pelo esqueleto:

```bash
python3 scripts/pesquisa.py novo "IA no mundo" --de 2026-01-01 --ate 2026-12-02 -o retros/ia-2026.pesquisa.json
```

Ele cria 11 frentes genéricas: atores, marcos, dinheiro, regras, riscos, uso, impacto por área, infraestrutura física, lugares, vozes e recorte local. **Adapte ao tema**: divida as frentes que rendem muito e acrescente as que são próprias do assunto. Para a IA, por exemplo:

| Frente | Perguntas que viram cena |
|---|---|
| modelos | O que cada laboratório lançou (EUA, China, Europa, aberto e fechado)? Quem liderou no fim do ano? |
| agentes | Que agentes saíram, quantos usam, quanto código é escrito por IA, o que deu errado? |
| dinheiro | Rodadas, IPOs, receita, gastos com data centers, bolha e quedas |
| governança | Leis por país, regras das próprias empresas, modelos segurados por risco, institutos de segurança |
| ciberataques | Ataques feitos por IA, falhas achadas por IA, fraudes com deepfake, perdas em dólares |
| engenharia reversa | Destilação, roubo de modelos e segredos, contrabando de chips, processos |
| ciência e saúde | Descobertas, remédios em teste, aparelhos aprovados |
| trabalho e educação | Vagas, cortes, greves, escolas |
| cultura e direitos | Música, cinema, direitos autorais, acordos, deepfakes em eleições |
| energia, chips e robôs | Consumo, usinas, clusters, robôs e carros autônomos |
| uso | Usuários por app e país, participação de mercado |
| vozes | Citações de quem fez o ano e pesquisas de opinião |
| mundo | O que a imprensa da China, do Japão, da Coreia, da Índia, da Europa, da América Latina, da África e do Oriente Médio destacou |
| Brasil | Uso, leis, investimentos, eleições, casos locais |

## 2. Pesquisar em paralelo, no mundo todo

Dispare **uma pesquisa por frente**, todas de uma vez: se o seu agente tem subagentes ou tarefas em paralelo, use um por frente; se não tem, faça as frentes em sequência, com o mesmo roteiro. Cada briefing deve trazer:

- o período exato e a data de hoje;
- a lista do que cobrir, com nomes de empresas, eventos e relatórios conhecidos, para o agente não ficar no óbvio;
- **línguas obrigatórias**: inglês e pelo menos mais duas línguas onde o assunto acontece. Use os termos na língua local (por exemplo 人工智能, 大模型, 生成AI, 인공지능, inteligencia artificial, Künstliche Intelligenz, الذكاء الاصطناعي);
- **"todo fato com número"**: valor, %, contagem, data-limite. Um fato sem número só entra se for um marco (lançamento, lei, decisão);
- **"abra a página"**: resultado de busca não confirma nada. Prefira a fonte primária;
- o formato da resposta: `data | fato | NÚMERO | veículo (língua) | URL | confiança`, com os conflitos anotados.

Para não ficar só na imprensa americana, faça também **varreduras regionais** na língua local:

| Região | Veículos de referência |
|---|---|
| EUA | Reuters, AP, Bloomberg, WSJ, NYT, CNBC, The Verge, TechCrunch, Axios |
| Reino Unido | BBC, FT, The Guardian, The Economist |
| China | Xinhua (新华社), Caixin (财新), 36Kr, Jiemian (界面), SCMP |
| Japão | Nikkei (日経), NHK, Asahi |
| Coreia | Yonhap (연합뉴스), Chosun, JoongAng, Korea Herald |
| Índia | The Hindu, Economic Times, Times of India |
| França | Le Monde, Les Echos, Le Figaro |
| Alemanha | FAZ, Handelsblatt, Der Spiegel, heise |
| Espanha e América Latina | El País, Expansión, Clarín, El Universal |
| Brasil e Portugal | Folha, Estadão, G1, Valor Econômico, Público |
| Oriente Médio | Al Jazeera (árabe e inglês), Asharq, The National |
| África | TechCabal, Daily Maverick, Nation |
| Fontes primárias | sites das empresas, relações com investidores, órgãos públicos (whitehouse.gov, EUR-Lex, consilium, planalto, camara.leg.br), tribunais, artigos científicos, relatórios (Stanford AI Index, IEA, OCDE, FMI), institutos de pesquisa de opinião (Pew, Gallup, YouGov, Datafolha) |

## 3. Montar a base de fatos

Passe tudo o que os agentes trouxeram para o `pesquisa.json` (veja o formato em `scripts/pesquisa.py`):

- **fontes**: `label`, `url`, `date`, `tipo` (`primaria`, `grande` ou `secundaria`), `idioma` e `regiao`;
- **fatos**: `id`, `frente`, `data`, `fato`, `numero`, a lista de `fontes`, `confianca` e, se houver, `conflito`.

Depois confira:

```bash
python3 scripts/pesquisa.py conferir retros/ia-2026.pesquisa.json
```

O script mostra fatos por frente, confiança, fontes primárias, línguas e regiões por frente, fatos por mês, a porcentagem de fatos com número e os conflitos. Ele acusa:

- frente abaixo do mínimo de fatos;
- frente só com fontes de confiança baixa ou sem nenhuma fonte primária;
- frente pesquisada em uma língua só;
- mês sem nenhum fato;
- menos de 85% dos fatos com número;
- menos de 4 línguas na base inteira.

Confira também os links (abre cada fonte, em paralelo):

```bash
python3 scripts/pesquisa.py links retros/ia-2026.pesquisa.json --gravar
```

`bloqueado` (401, 403, 429) quase sempre é o site barrando robôs: a página abre no navegador. `morto` (404, 410) e `fora do ar` não servem. Troque por outra fonte do mesmo fato, de preferência a primária, ou por uma cópia no web.archive.org. O script sai com erro enquanto houver link morto.

**Volte a pesquisar as lacunas** antes de escrever. Peça à mesma pesquisa (ou ao mesmo subagente) só o que falta.

Regras de conferência:

- **Duas fontes discordam:** fique com a primária. Se não houver primária, use a faixa ("entre X e Y") ou deixe o número de fora. Anote em `conflito`.
- **Só fonte secundária:** o fato entra com `confianca: baixa`, e o `receipt` da cena diz isso.
- **Recordes e superlativos** ("o maior", "o primeiro") só com fonte que diga isso, e atribuídos ("segundo a própria OpenAI").
- **Não complete com memória.** O que não está na base não vai para a tela.
- **Assuntos sensíveis** (mortes, processos, vida pessoal): fato e número, sem adjetivo. Motivos pessoais ficam de fora.

## 4. Escrever em capítulos

Tema amplo vira **capítulos**: uma cena `chapter` abre cada frente, com número grande, título e a lista do que vem. Depois vêm de 2 a 4 cenas da frente. O índice do player agrupa as cenas por capítulo.

- **Os números da tela vêm da base.** `conferir --story` lê cada número que a cena mostra e procura nos fatos das fontes que ela cita. Número sem fato vira aviso, ou erro com `--estrito`: é assim que um erro de digitação ou um fato corrigido na base aparecem. Contas feitas pela redação (complementos, somas, "por mil") vão em `"derivados": [33, 32]` e são explicadas no `receipt`. Para amarrar uma cena a fatos específicos, use `"fatos": ["f12", "f40"]`.
- Marque `"frente": "<id>"` em cada cena. Assim `conferir --story` mostra quais frentes têm fatos mas ficaram sem cena.
- Abra com o ano inteiro antes dos capítulos: `cover`, `guess`, `months` (um fato por mês) e `headlines`.
- Feche juntando tudo: `eras`, `quote`, um `receipt` com os números principais e o total de fontes, e `summary`.
- **Toda cena com número leva `sources`**. O script dá erro se faltar.
- Varie os componentes dentro de cada capítulo e use o que cada um tem de melhor:

| Para mostrar | Use |
|---|---|
| um número que impressiona | `bigNumber` |
| a evolução no ano | `trend` |
| um ranking real (por valor) | `countdown` ou `topList` |
| protagonistas (modelos, empresas, times) | `deck` |
| o momento | `hero` |
| dois lados (país × país, aberto × fechado, medo × entusiasmo) | `versus` |
| marcas e perdas | `records` |
| quantas pessoas ou casos | `tally` |
| o que saiu na imprensa | `headlines` |
| quem disse o quê (até 15 palavras, com veículo e data) | `quotes` |
| onde | `map` (cidades fora da tabela: passe `lat`/`lon`) |

Monte a story por script quando houver muitos fatos: um arquivo Python lê a base e gera as versões PT e EN. O exemplo é `retros/ia-mundo-2026.fontes.py`.

```bash
python3 scripts/pesquisa.py conferir retros/ia-2026.pesquisa.json --story retros/ia-2026.json --estrito
```

Só entregue com `--estrito` passando.

## 5. Exemplo de cena

```json
{
  "type": "bigNumber", "frente": "uso",
  "value": 1.2, "unit": "bilhão de pessoas por semana no ChatGPT",
  "receipt": "OpenAI, DevDay (29/09/2026). Métrica semanal, como a empresa divulga.",
  "sources": [{ "label": "OpenAI · DevDay 2026", "url": "https://openai.com/index/devday-2026-recap/", "date": "29/09/2026" }]
}
```

`asOf` no topo da story ("2 dez 2026") faz o player mostrar "dados públicos até…" no canto.
