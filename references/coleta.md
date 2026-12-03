# Como conseguir os dados sem integração

A skill não se conecta a nenhuma conta nem usa API. Ela trabalha com o que a pessoa já consegue tirar sozinha, e tudo é lido localmente. São seis caminhos, do mais completo ao mais simples. Ofereça na ordem e use o primeiro que a pessoa tiver à mão.

| Caminho | Quando usar | Ferramenta |
|---|---|---|
| 1. Export oficial ("baixar seus dados") | A plataforma oferece download | `importar.py <arquivo ou .zip>` |
| 2. Prints de tela | O app mostra o histórico, mas não exporta (delivery, banco, tempo de tela no iPhone, Uber) | Você (o agente) lê as imagens e preenche o modelo |
| 3. E-mails de recibo | Os pedidos ou viagens chegam por e-mail | `importar.py caixa.mbox --filtro "pedido\|recibo"` |
| 4. Arquivos da própria máquina | Fotos, agenda, repositórios, sessões do Claude Code | `importar.py <pasta>` (pergunte antes) |
| 5. Planilha ou diário | A pessoa anotou, ou vai anotar | `importar.py --modelo <tema>` |
| 6. Entrevista | Não existe dado nenhum | Perguntas guiadas (abaixo) |

## 1. Exports oficiais

Pela LGPD (art. 18), toda empresa que trata dados de uma pessoa no Brasil tem de entregá-los quando ela pede. A maioria já tem um botão para isso:

| Fonte | Onde pedir | Chega em | O que importa |
|---|---|---|---|
| WhatsApp | Conversa → ⋮ ou nome → Exportar conversa → Sem mídia | na hora | `.txt` da conversa |
| Spotify | Conta → Privacidade → Baixar seus dados (marque "histórico estendido" para o ano todo) | 5 a 30 dias | `StreamingHistory*.json` ou `Streaming_History_Audio_*.json` |
| Instagram | Sua atividade → Baixar suas informações → JSON | minutos a 2 dias | posts, seguidores, curtidas, comentários, mensagens |
| TikTok | Configurações → Conta → Baixar seus dados → JSON | 1 a 3 dias | vídeos vistos, curtidas, comentários |
| YouTube / Google | takeout.google.com → YouTube → histórico em JSON | horas | `watch-history.json` |
| Netflix | Conta → Perfil → Atividade de visualização → Baixar tudo | na hora | `ViewingActivity.csv` |
| Apple Saúde | Saúde → Perfil → Exportar todos os dados | minutos | `export.xml` (peso, passos, sono) |
| Strava | Configurações → Minha conta → Baixar ou excluir → Solicitar arquivo | horas | `activities.csv` |
| Goodreads / Skoob | My Books → Import and export → Export | na hora | CSV da estante |
| Banco | App → Extrato → Exportar (OFX ou CSV) | na hora | `.ofx` ou `.csv` |
| Agenda | Google Agenda → Configurações → Exportar; Apple Calendário → Exportar | na hora | `.ics` |
| Gmail | takeout.google.com → Gmail (pode escolher uma etiqueta) | horas | `.mbox` |

Empresas sem botão (delivery, operadora, companhia aérea, loja): a pessoa pode pedir pelo canal de privacidade ou do encarregado de dados (DPO). Um modelo curto:

> Com base no art. 18 da LGPD, solicito a cópia dos meus dados pessoais, incluindo o histórico de pedidos/uso de 2026 com datas e valores, em formato eletrônico.

Sempre que o export chegar, rode `python3 scripts/importar.py <arquivo>`. O tipo é detectado sozinho, e o script mostra o próximo comando do `fatos.py`.

## 2. Prints de tela (o caminho universal)

Quase todo app mostra o histórico na tela, mesmo sem exportar. Peça para a pessoa rolar o histórico e tirar prints (no iPhone, um print de página inteira quando der) e mandar as imagens. Depois:

1. Crie o modelo: `python3 scripts/importar.py --modelo pedidos -o pedidos.csv` (`pedidos`, `mecanico`, `peso`, `treinos`, `leitura`, `viagens` ou `geral`).
2. Leia cada imagem e preencha uma linha por evento: data, item, valor e o que mais aparecer.
3. **Nunca invente.** Se algo estiver ilegível, deixe o campo vazio e conte para a pessoa no fim ("3 pedidos sem valor legível").
4. Confira com o que o app mostra de total (por exemplo, "você fez 154 pedidos") e diga se bateu.
5. Mostre um resumo do que entrou (período, quantidade, primeiros itens) antes de seguir.

Exemplos que funcionam bem por print: histórico do iFood ou do Rappi, viagens do Uber ou da 99, Tempo de Uso do iPhone (tela por semana e por app), extrato de cartão, histórico de corridas de apps que não exportam, notas fiscais e ordens de serviço do mecânico (foto do papel também vale).

## 3. E-mails de recibo

Recibos de delivery, transporte, compras e assinaturas ficam no e-mail. Exporte a caixa (ou só uma etiqueta) em `.mbox` e filtre:

```bash
python3 scripts/importar.py Takeout/Mail/Todos.mbox --filtro "pedido|recibo|order|receipt|viagem"
```

O importador pega a data, o remetente (vira o item: iFood, Uber, Amazon) e o valor em reais quando ele está no assunto. Para valores dentro do corpo, leia os e-mails mais relevantes e complete a planilha.

## 4. Arquivos da própria máquina

Pergunte antes de ler qualquer pasta pessoal e explique o que será lido (só metadados).

- **Fotos** (`importar.py <pasta de fotos>`): data e GPS de cada foto viram calendário, horário e mapa. Cada lugar é aproximado para a cidade mais próxima da tabela; o resto fica com as coordenadas. É ótimo para retros de viagem, do bebê, do pet e do ano em geral.
- **Agenda** (`.ics`): compromissos recorrentes, horas em reuniões, aulas, treinos.
- **Repositórios** (`importar.py <pasta> --autor "nome|email"`): commits por projeto e horário.
- **Claude Code** (`importar.py --tipo claudecode`): pedidos por projeto; com `--metrica ferramentas`, as ferramentas usadas. Só metadados; o Claude Code guarda apenas as sessões recentes.

## 4b. Painel aberto no navegador

Quando o seu ambiente tem uma ferramenta que lê o navegador da pessoa (por exemplo, uma extensão de navegador do assistente, como a Claude in Chrome, ou uma automação com Playwright, sempre com permissão dela), a conta já está aberta e a plataforma tem um painel de análises (LinkedIn, YouTube Studio, TikTok Studio, Instagram profissional, Google Analytics, Spotify for Artists), dá para ler os números sem export e sem integração:

1. Peça licença, abra uma aba nova e só leia. Nunca clique em nada que publique, envie, curta, siga ou altere configurações.
2. Use o texto da página (a ferramenta de leitura de página do seu ambiente) para os totais.
3. Para séries que só aparecem em gráfico, rode `scripts/navegador/grafico.js` na página (qualquer ferramenta que execute JavaScript na aba serve). Ele lê o traço do SVG e calibra pela faixa anunciada para leitores de tela. Confira sempre que a soma bate com o total da página.
4. Listas com "Carregar mais" podem ser expandidas; é só leitura.
5. Feche a aba no fim e conte à pessoa o que foi lido.

Plataformas com roteiro pronto: [LinkedIn](plataformas/linkedin.md) (coletor `scripts/navegador/linkedin.js` + receita `scripts/receitas/linkedin.py`).

## 5. Planilha ou diário

Para temas sem registro digital (mecânico, cuidados com a casa, um hobby), a pessoa pode anotar numa planilha. Gere o modelo, compartilhe e, no fim do período, importe:

```bash
python3 scripts/importar.py --modelo mecanico -o mecanico.csv
python3 scripts/importar.py mecanico.csv --data data --item item --valor valor
```

Google Sheets e Excel exportam CSV direto (Arquivo → Baixar → CSV).

## 6. Entrevista

Quando não há dado nenhum, a retro pode ser feita de memória. Faça perguntas curtas, uma por vez, e marque na retro que os números são relatados (no `kicker` ou na `caption`, por exemplo "segundo você"). Nunca apresente memória como medição.

Perguntas que rendem cenas:

1. Qual foi o momento do ano? → `hero`
2. O que mais se repetiu (lugar, prato, música, pessoa)? E quantas vezes, mais ou menos? → `stamps` ou `tally`
3. Qual foi o recorde: o mais caro, o mais longe, o mais tarde? → `records`
4. Como o ano se dividiu em fases? → `eras`
5. Quem esteve junto? → `connection`
6. Onde você mais esteve? → `place` ou `map`
7. Uma palavra ou frase que resume o ano? → `quote`
8. Comparando com o ano passado, o que mudou? → `versus`
9. Se o seu ano fosse um personagem, como ele seria? → `persona`

## Privacidade

- Tudo é lido localmente; nada vai para fora da máquina.
- Antes de usar nomes de terceiros (contatos, clientes), pergunte se a retro vai ser compartilhada e ofereça anonimizar (iniciais ou apelidos).
- Conversas, saúde e finanças são sensíveis: não publique sem a pessoa pedir.
- Apague as planilhas intermediárias quando a pessoa quiser; o HTML final só contém o que aparece nas cenas.
