# A jornada de uma retrospectiva

Uma retro não é um relatório com animação: é uma história sobre a pessoa, com começo, suspense, clímax e fecho. Este guia parte da análise do Spotify Wrapped 2026 e vira um roteiro reutilizável para qualquer tema.

## 1. Como o Wrapped 2026 conta a história

Sequência real, gravada de um celular (≈ 30 telas, ~6 minutos se a pessoa tocar em tudo):

| # | Tela | O que faz por quem assiste |
|---|---|---|
| 1 | "Neste ano, você ouviu muitas músicas. A gente acompanhou tudo." | Promessa: "isto é sobre você e nós prestamos atenção". |
| 2 | Chute: sua idade musical subiu ou desceu? → "Você deu uma crescidinha: **25**" | Interação logo de cara + comparação com o ano anterior. |
| 3 | "Você alternou entre **283** gêneros" → top 5 gêneros (toque para ver cada um) | Amplitude: mostra que o ano foi rico antes de ranquear. |
| 4 | "Você e sua música tinham química" → status "**Relacionamento à distância**" | Rótulo de identidade, ilustrado. Algo que dá vontade de postar. |
| 5 | "**1.218** músicas te fizeram companhia" | Volume da categoria. |
| 6 | Nº 3, Nº 2 em tela cheia, com capa e trecho tocando | Contagem regressiva: suspense. |
| 7 | "Sua música mais ouvida" + lista do top 5 + playlist de presente | Clímax, depois resumo e um presente que fica. |
| 8 | Top playlists (carrossel com nº de plays) | Mesma cascata em outra categoria. |
| 9 | "Você ouviu **6** álbuns" → Nº 5 a Nº 1 com capas | De novo: volume → contagem → nº 1. |
| 10 | "Você ouviu **886** artistas" → cartas colecionáveis Nº 6…Nº 2 (toque para virar) → "Quem você mais ouviu" | De novo, agora com objeto colecionável. |
| 11 | "A gente comprou uma passagem só de ida pro seu lugar favorito" → um lugar real filmado | Fuga para o mundo físico: metáfora do ano. |
| 12 | "Era muito assunto pra comentar" (podcasts) | Outra faceta da pessoa. |
| 13 | Globo girando → "Seu outro eu está perto de Wichita, EUA" → como vocês se conectaram → música da biblioteca dele | Conexão com outra pessoa + descoberta. |
| 14 | Máquina do tempo: "Seu primeiro ano: 2018" → 2019 … 2025 | Perspectiva: o ano dentro da história inteira. |
| 15 | Resumo compartilhável + Wrapped Party | Fecho e convite social. |

### Os padrões que fazem funcionar

1. **Cascata volume → contagem → nº 1 → resumo.** Toda categoria abre com o total ("886 artistas"), desce do 5º ao 2º e só então revela o 1º em tela cheia. É o principal gerador de suspense.
2. **Uma interação a cada 4–6 telas.** Chutar, tocar para explorar, virar carta, escolher ano. Quem toca presta atenção.
3. **Rótulos, não só números.** Idade musical, status, lugar favorito, gêmeo. São as telas mais compartilhadas porque dizem *quem* a pessoa é.
4. **Comparação.** Consigo mesmo ("deu uma crescidinha", vs. ano anterior) e com os outros (gêmeo, top % de fãs).
5. **Respiros.** Entre cascatas vêm telas de outra natureza (lugar, globo, tempo) para o ritmo não cansar.
6. **Uma frase por tela.** Chamada pequena + uma afirmação grande + uma linha de apoio. Sempre há algo para compartilhar.
7. **Detalhes íntimos.** "Ouvida pela primeira vez em 28 de janeiro", "327 minutos". O dado pequeno e específico emociona mais que o total.

## 2. O roteiro da retro (vale para qualquer tema)

Nove atos. Use todos para uma retro completa (18–26 cenas) ou os marcados com ★ para uma curta (9–12 cenas).

| Ato | Objetivo | Componentes |
|---|---|---|
| 1 ★ **Promessa** | Dizer do que se trata e que tudo foi acompanhado | `cover` |
| 2 ★ **Quem você é** | Chute + um número-identidade com comparação | `guess` → `bigNumber` (com `compare`) |
| 3 **Amplitude** | O tamanho do mundo explorado | `bigNumber` → `topList` |
| 4 **Status** | Primeiro rótulo de identidade | `persona` ou `quote` |
| 5 ★ **Cascata principal** | A categoria mais importante | `bigNumber` (volume) → `countdown` (nº 5–2) → `hero` (nº 1) → `topList` (resumo) |
| 6 **Cascata de personagens** | Pessoas, autores, artistas, produtos | `bigNumber` → `deck` (cartas) → `hero` |
| 7 **Ritmo** | Quando aconteceu: dia recorde, hora, sequência | `heatmap`, `clock`, `versus` |
| 8 **Fuga** | Uma metáfora no mundo: um lugar | `place` |
| 9 **Conexão** | Alguém parecido, alguém próximo | `connection` |
| 10 **Tempo** | O período dentro da história maior | `timeMachine` ou `eras` |
| 11 ★ **Fecho** | Prova, resumo e convite | `receipt` → `persona` (se não usada) → `summary` |

Regras de ritmo:
- Nunca dois componentes iguais seguidos (exceção: `bigNumber` de volume antes de uma cascata).
- Um `guess` nas primeiras 4 cenas e outro interativo (`deck`, `countdown`, `timeMachine`) no meio.
- O primeiro `hero` aparece até a metade da retro: é o clímax que segura a pessoa até o fim.
- Feche com o `summary`; ele é o card que vai para o story.

## 3. Traduzindo para cada tema

| Tema | Quem você é | Cascata principal | Personagens (`deck`) | Lugar (`place`) | Conexão | Tempo |
|---|---|---|---|---|---|---|
| **Música** | idade musical | músicas | artistas | onde sua música mora | gêmeo de gosto | primeiro ano no app |
| **Livros** | idade literária (ano médio de publicação) | livros | autores | o lugar de leitura que seu ano parece | leitor com mais livros em comum | livro marcante de cada ano |
| **WhatsApp (grupo)** | idade do grupo, hora em que acorda | dias mais agitados ou palavras | membros | o lugar que o grupo seria (praça, cozinha de vó) | a dupla que mais conversa | o grupo a cada ano |
| **WhatsApp (casal/amigo)** | quem responde mais rápido | palavras e emojis | — | o lugar de vocês | vocês dois (afinidade = reciprocidade) | a conversa mês a mês |
| **Empresa / pedidos** | ticket médio vs. ano anterior | produtos | clientes, vendedores, produtos | a cidade que mais comprou | cliente parecido com o melhor cliente | faturamento ano a ano |
| **Tempo de tela** | idade digital (apps de qual geração) | apps | apps como personagens | o "lugar" onde você mais esteve (feed, fila, sofá) | o app que puxa o outro | celular ano a ano |
| **Instagram / TikTok** | idade de conteúdo, formato favorito | posts ou vídeos | seguidores que mais interagem | a cidade dos seus seguidores | o perfil mais parecido | os posts de cada ano |
| **LinkedIn / carreira** | senioridade das conexões | posts, conquistas | pessoas que mais te apoiaram | a empresa ou cidade da rede | mentor ou par | carreira ano a ano |
| **Treinos** | idade de condicionamento | treinos, recordes | modalidades | a trilha ou o percurso do ano | parceiro de treino | progresso ano a ano |
| **Viagens** | estilo de viajante | cidades | companhias de viagem | o próximo destino que seu ano sugere | quem mais viajou com você | mapa de cada ano |
| **Finanças** | idade financeira (perfil de gasto) | categorias de gasto | estabelecimentos | onde seu dinheiro mais morou | quem divide contas com você | patrimônio ano a ano |
| **TikTok** | idade de conteúdo (de que geração são as trends que você vê) | vídeos assistidos ou postados | criadores que você mais viu | o "lugar" do seu feed (cozinha, academia, palco) | o criador mais parecido com você | sua trend de cada ano |
| **Instagram** | formato favorito (foto, reels, stories) | posts mais curtidos (`trend` de seguidores) | quem mais curtiu e comentou | a cidade dos seus seguidores | o perfil que mais interage com você | o post de cada ano |
| **YouTube** | idade de conteúdo | vídeos e canais | canais | o lugar dos seus vídeos (madrugada, aula, cozinha) | o canal que puxa o outro | o vídeo de cada ano |
| **Comida de aplicativo** | ticket médio vs. ano anterior | restaurantes | pratos como cartas | a cozinha do mundo que seu ano parece | o combo inseparável (prato + bebida) | o prato de cada ano |
| **Carro e mecânico** | idade do carro em km | idas ao mecânico, peças trocadas | oficinas, peças, postos | a estrada do ano | carro e posto favorito | km rodados ano a ano |
| **Perda de peso e saúde** | idade de condicionamento | `trend` do peso com meta | atividades | a trilha ou o parque do ano | parceiro de treino | o corpo ano a ano |
| **Corrida, bike, academia** | ritmo médio vs. ano anterior | treinos e recordes | percursos, tênis, exercícios | o percurso favorito | quem treina com você | km ano a ano |
| **Sono** | cronotipo (coruja ou cotovia) | noites (`trend` de horas) | hábitos antes de dormir | onde você dorme melhor | o hábito que mais ajuda | a média de cada ano |
| **Séries e filmes** | idade cinéfila (ano médio dos títulos) | títulos | atores e diretores | o cenário do ano | quem assiste junto | o título de cada ano |
| **Games** | estilo de jogador | jogos (`hero` com horas) | personagens, conquistas | o mapa favorito | o parceiro de squad | o jogo de cada ano |
| **Podcasts** | idade dos assuntos | episódios | apresentadores | o lugar onde você escuta (trânsito, academia) | o podcast que puxa o outro | o assunto de cada ano |
| **Estudos e cursos** | idade de aprendiz | horas por matéria | professores, cursos | a biblioteca do ano | colega de estudo | o que aprendeu em cada ano |
| **Pets** | idade do pet em "anos humanos" | passeios, petiscos, vet | brinquedos | o parque favorito | o melhor amigo de quatro patas | o pet ano a ano |
| **Bebê / primeiro ano do filho** | idade em dias | mamadas, fraldas, sonecas | primeiras palavras e conquistas | o lugar preferido do bebê | quem mais faz dormir | mês a mês |
| **Casa (energia, água, mercado)** | consumo vs. ano anterior | contas, compras | produtos do mercado | o cômodo mais usado | o produto que vai junto | gasto ano a ano |
| **Vendas / CRM** | ticket médio | negócios fechados | clientes e vendedores | a região do ano | par vendedor-cliente | receita ano a ano |
| **Suporte / atendimento** | tempo médio de resposta | chamados | atendentes, motivos | o canal mais usado | o motivo que puxa o outro | chamados ano a ano |
| **Código (GitHub)** | idade do repositório | commits, PRs | linguagens, colaboradores | o arquivo mais mexido | quem revisa quem | commits ano a ano |
| **Uber / mobilidade** | km médio por corrida | corridas | destinos | o trajeto do ano | o destino que puxa o volta | corridas ano a ano |
| **Time amador / esporte** | média de gols | jogos | jogadores como cartas | o campo do ano | a dupla que mais tabela | temporada a temporada |

### Qualquer outra coisa: a receita

Toda retro, de qualquer assunto, sai de uma **lista de eventos com data**. Responda a seis perguntas:

1. **Qual é o evento?** Um pedido, uma pesagem, uma mensagem, uma ida ao mecânico, um treino, uma venda.
2. **O que se ranqueia?** O `item` (restaurante, peça, música, produto). Vira `countdown` + `hero` + `topList`.
3. **Quem são os personagens?** Pessoas, lugares ou coisas com estatísticas próprias. Viram `deck`.
4. **Existe uma medida que evolui?** Peso, seguidores, km, saldo. Vira `trend`.
5. **Qual rótulo diria quem a pessoa é?** "Idade de…", "status", "persona". Vira `guess` + `bigNumber` + `persona`.
6. **Que lugar seria a metáfora do período?** Vira `place`.

Depois rode o analisador sobre os dados (ou invente dados coerentes) e preencha a jornada:

```bash
python3 scripts/fatos.py eventos.csv --date data --item restaurante --value valor --group pedido --period 2026 -o fatos.json
```

| Saída de `fatos.py` | Vira |
|---|---|
| `total`, `per_day`, `previous.change_pct` | `bigNumber` com `compare` e `receipt` |
| `items.top` (ou `words`, `phrases`, `people`) | `countdown` (2º–5º), `hero` (1º), `topList`, `deck` |
| `heatmap.days`, `heatmap.peak`, `streak` | `heatmap` com `highlight` e caption da sequência |
| `clock.hours`, `clock.night_share_pct` | `clock` |
| `versus_weekday_weekend` | `versus` |
| `pairs` (com `--group`, ou conversas do WhatsApp) | `connection` |
| `months` | `eras` |
| `years` | `timeMachine` |
| `trend` (com `--measure`) | `trend` |
| `receipts` | campo `receipt` das cenas |

Para um tema que não está aqui, pergunte também: qual é a **categoria principal** (o que se ranqueia), quem são os **personagens**, qual **rótulo** diria quem a pessoa é, e que **lugar** seria a metáfora do período.

## 3b. As perguntas que só aquele tema tem (o que faz a retro não parecer modelo)

A jornada dá o ritmo; **o conteúdo tem que ser nativo do tema**. Antes de escolher componentes, liste as perguntas que a pessoa faria sobre aquele assunto e que só fazem sentido ali. Regra: **pelo menos metade das cenas responde a uma pergunta do tema**, com a palavra que a pessoa usaria ("pedido", "ida ao mecânico", "pesagem"), nunca com "itens" e "eventos".

| Tema | Perguntas nativas → componente |
|---|---|
| **Delivery** | Qual seu prato favorito? → `tally` (um ícone por vez que pediu) · Quantas vezes pediu do mesmo lugar? → `stamps` (cartão fidelidade) · Quantos pedidos no ano? → `bigNumber` · Pedido mais caro, mais tarde, mais rápido, maior sequência no mesmo lugar → `records` · Fiel ou explorador (% nos 3 favoritos vs. lugares novos)? → `versus` · Quanto foi só de taxa de entrega e gorjeta? → `receipt` · Combo inseparável (prato + bebida) → `connection` |
| **Carro / mecânico** | Quantas idas ao mecânico? → `stamps` da oficina · Peça mais trocada → `tally` · Revisão mais cara, km entre idas, maior tempo sem problema → `records` · Km rodados no ano → `trend` ou `bigNumber` com comparação ("dar a volta no Brasil") · Combustível: litros e posto favorito → `stamps` do posto · Gasto por categoria (peças, mão de obra, pneus) → `receipt` |
| **Perda de peso / saúde** | Quanto perdeu e quanto falta para a meta? → `trend` com `goal` · Semanas seguidas na direção certa → `records` · Atividade favorita → `tally` (treinos) · Treinos no mesmo lugar (academia) → `stamps` · Antes e depois em hábitos (sono, água, passos) → `versus` · O dia do primeiro número novo na balança → `hero` |
| **Academia / corrida** | Check-ins na academia → `stamps` · Exercício mais feito → `tally` · Maior carga, treino mais longo, pace mais rápido → `records` · Km acumulados → `bigNumber` · Evolução da carga ou do pace → `trend` |
| **Instagram / TikTok** | Post que mais viralizou → `hero` · Quantos posts → `tally` por formato · Seguidores ao longo do ano → `trend` · Quem mais comentou (fã nº 1) → `stamps` com os comentários dessa pessoa · Melhor horário de postar → `clock` · Maior sequência postando → `records` |
| **WhatsApp** | Quem mais falou → `hero` · Quantos áudios a vó mandou → `tally` · Quantas vezes "bom dia" → `bigNumber` · Maior áudio, mensagem mais longa, conversa mais tarde → `records` · Quem responde quem → `connection` · Dia que explodiu → `heatmap` |
| **Música / podcasts** | Artista que mais ouviu → `hero` · Quantas vezes ouviu a música nº 1 → `tally` · Álbum repetido em dias seguidos → `records` · Gêneros → `topList` · Gêmeo de gosto → `connection` |
| **Leitura** | Livros terminados → `tally` (um livro por ícone) · Autor mais lido → `stamps` · Livro mais longo, mais rápido, mais grifado → `records` · Páginas ao longo do ano → `trend` |
| **Séries e filmes** | Títulos vistos → `tally` · Série maratonada (episódios em um dia) → `records` · Sessões no mesmo cinema → `stamps` · Ator que mais apareceu → `hero` |
| **Finanças** | Onde o dinheiro mais foi → `stamps` do estabelecimento · Maior compra, mês mais caro, maior economia → `records` · Saldo ou investimento ao longo do ano → `trend` · Assinaturas pagas → `tally` |
| **Viagens / Uber** | Cidades visitadas → `tally` · Destino mais repetido → `stamps` · Viagem mais longa, corrida mais cara → `records` · Km ou horas em deslocamento → `bigNumber` |
| **Empresa / vendas** | Cliente mais fiel → `stamps` · Produto mais vendido → `tally` por unidade (`per`) · Maior pedido, dia recorde, venda mais rápida → `records` · Faturamento mês a mês → `trend` |
| **Pets / bebê** | Passeios, mamadas, fraldas → `tally` · Visitas ao veterinário ou pediatra → `stamps` · Primeiras vezes (primeiro passo, primeira palavra) → `records` · Peso ou altura → `trend` |

Para um tema fora da tabela, escreva primeiro 6 perguntas como a própria pessoa perguntaria a um amigo ("quantas vezes eu fui no…", "qual foi o mais caro…", "qual eu mais repeti…"). Elas viram as cenas; a jornada só decide a ordem.

`fatos.py` já responde boa parte: `repeat.favorite` (lugar favorito, vezes, % e o item favorito dentro dele com `--sub`), `repeat.top3_share_pct` (fiel ou explorador), `repeat.longest_same_in_a_row`, `records` (mais caro, mais barato, mais tarde, mais cedo, dia mais cheio).

## 4. Como escrever cada tipo de tela

- **Volume** (`bigNumber`): "1.218 músicas te fizeram companhia". Verbo de afeto, não "você teve".
- **Contagem** (`countdown`): itens do 2º ao 5º, com um detalhe íntimo em `note` ("descoberto numa terça chuvosa de março").
- **Nº 1** (`hero`): chamada que crie expectativa ("O livro que mais te marcou"); `stats` com 2–3 números pequenos e específicos.
- **Status** (`persona`): nome curto e afetivo, descrição de uma frase com humor carinhoso.
- **Lugar** (`place`): `title` como convite ("Compramos uma passagem só de ida para o lugar que mais parece o seu ano"), `place` concreto e visual ("Um sebo de esquina em dia de chuva"), `details` como dados do bilhete (Portão = gênero, Assento = horário favorito, Embarque = dia recorde).
- **Conexão** (`connection`): diga por que estão ligados em `shared` (itens em comum) e termine com uma descoberta em `caption` ("Da estante dela para a sua: …").
- **Tempo** (`timeMachine`): um item por ano com uma linha de memória em `note`.
- **Cartão fidelidade** (`stamps`): `place` com o nome do lugar, `count` com as vezes, `icon` do tema; `caption` com um detalhe íntimo ("o entregador já sabe o portão"). Acima de 40 vezes, cada carimbo vale mais de uma (`per`).
- **Contagem visual** (`tally`): `value` com as vezes, `unit` dizendo do quê ("hot rolls", "trocas de óleo"), `icon` do objeto. Mostra o tamanho da coisa melhor que um número sozinho.
- **Recordes** (`records`): 3 a 5 recordes com data em `sub`. Os melhores são extremos com história: o mais caro foi no aniversário, o mais tarde foi às 3h08.
- **Evolução** (`trend`): `delta` grande ("−14,2 kg"), `deltaLabel` com o de/para, `goal` quando houver meta. Em temas de corpo e saúde, comemore o esforço e a constância, nunca o corpo em si; nada de piada com peso.
- **Arte:** não use emoji. Cada item ganha capa generativa automática; acrescente `icon` com um nome da biblioteca (`runtime/icons.js`) para um emblema, ou `image` para foto ou capa real.

## 5. Dados mockados para a jornada

Quando inventar dados, mantenha a jornada coerente: o nº 1 do `hero` precisa estar no topo do `topList` de resumo, o volume da cascata deve ser maior que a soma do top 5, e o `timeMachine` termina no ano atual com o mesmo nº 1 do `hero`.
