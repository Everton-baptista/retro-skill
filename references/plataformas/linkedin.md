# LinkedIn

Duas formas de pegar os dados, que se completam:

| Caminho | Traz | Limite |
|---|---|---|
| **Painel de análises no navegador** (ferramenta de navegador do seu agente, conta da pessoa já aberta) | impressões dia a dia do ano, alcance, rede × fora da rede, reações, comentários, salvamentos, cliques, seguidores novos por semana, demografia, posts recentes com números por post | a lista por post só cobre os meses mais recentes |
| **Export oficial** (Configurações → Privacidade de dados → Obter uma cópia dos seus dados) | todos os posts com data e texto (Shares.csv), conexões por data, empresa e cargo, reações, comentários e convites | não traz impressões; o arquivo completo pode levar até 24 h |

## 1. Painel no navegador (somente leitura)

Peça licença à pessoa e explique que só vai ler o painel dela. Abra uma aba nova com a ferramenta de navegador do seu agente (uma extensão de navegador do assistente, Playwright ou outra automação) e, em cada página, execute `scripts/navegador/linkedin.js` inteiro na aba:

1. `https://www.linkedin.com/dashboard/` → visão geral (seguidores, visitas ao perfil)
2. `https://www.linkedin.com/analytics/creator/content/?metricType=IMPRESSIONS&timeRange=past_365_days` → conteúdo (totais, série diária, destaques com data, demografia)
3. `https://www.linkedin.com/analytics/creator/audience/?timeRange=past_365_days` → público (seguidores novos)
4. `https://www.linkedin.com/analytics/post-performance/` → todos os posts listados (o script usa só "Carregar mais")

Junte as quatro saídas em `painel.json` (`{"visao-geral": …, "conteudo": …, "publico": …, "posts": …}`) e feche a aba.

Técnicas que o coletor usa, e que valem para outros painéis:

- **Série a partir do gráfico.** O painel não mostra os números dia a dia, mas desenha o gráfico em SVG. O coletor lê o traço e calibra pela faixa que a página anuncia para leitores de tela ("Data ranges from A to B"). Em gráfico cumulativo, a diferença entre dias dá a série diária. **Confira:** a soma da série tem de bater com o total da página. Para outros painéis, use `scripts/navegador/grafico.js`.
- **Data pelo ID do post.** O número em `urn:li:activity:<id>` guarda o momento da publicação: `data = id >> 22` (milissegundos desde 1970).

Regras: não clique em nada que publique, curta, comente, envie, siga ou altere configurações; não abra perfis de outras pessoas; não guarde nomes de terceiros (os posts às vezes citam pessoas: deixe-as fora da retro); se algo pedir login, permissão ou confirmação, pare e pergunte.

## 2. Export oficial

```bash
python3 scripts/importar.py Basic_LinkedInDataExport.zip -o eventos-linkedin.csv
```

Posts, conexões (só empresa e cargo, sem nomes), reações, comentários e convites viram eventos. Use para o ano completo de posts, para "com quais empresas você mais se conectou" e para a evolução da rede.

## 3. Receita

```bash
python3 scripts/receitas/linkedin.py painel.json -o pessoal/retros/linkedin.json                 # português
python3 scripts/receitas/linkedin.py painel.json --lang en -o pessoal/retros/linkedin.en.json     # inglês
python3 scripts/receitas/linkedin.py painel.json --export eventos-linkedin.csv -o …       # soma os posts do export
```

A receita monta as cenas de dados: chute do alcance, impressões, curva de seguidores, calendário com o dia recorde e o post que o causou, contagem regressiva dos posts, post do ano, contagem de posts e dia da semana, formato que mais rende, rede × fora da rede, recordes, fases, persona, recibo e resumo. A chave `_revisar` lista o que você deve reescrever com a voz da pessoa: nomes das fases, persona e, se quiser, um `place` tirado das palavras da própria pessoa.

## Perguntas próprias do LinkedIn

- Quantas pessoas diferentes me viram? (alcance) → `guess`
- Qual post bombou e por quê? (dia recorde × post do dia anterior) → `heatmap` + `hero`
- Qual formato rende mais por post? → `topList`
- Em que dia eu mais publico? → `tally`
- Fui visto pela minha rede ou por gente nova? → `versus`
- Quanto minha audiência cresceu? → `trend`
- Com que empresas mais me conectei? (export) → `topList` ou `deck`
