# retro-skill

Uma skill para o Claude que cria **retrospectivas animadas no estilo stories** (como o Spotify Wrapped): cenas em tela cheia, contagens animadas, cartas colecionáveis e fundos generativos em WebGL, para qualquer tema: WhatsApp, tempo de tela, pedidos da empresa, leitura, saúde, um projeto, um relacionamento e mais.

Cada retro é um único arquivo HTML, sem dependências de JavaScript externas, que pode ser compartilhado ou exportado como vídeo vertical (1080×1920).

## Exemplos

Capas geradas a partir dos exemplos em `examples/` (dados fictícios, marcados com "Dados de exemplo"):

<p align="center">
  <img src="docs/images/whatsapp-familia.jpg" width="200" alt="Capa: O ano do grupo Família Oliveira">
  <img src="docs/images/pedidos-empresa.jpg" width="200" alt="Capa: Café Aurora, o ano em pedidos">
  <img src="docs/images/leitura.jpg" width="200" alt="Capa: Seu ano em livros">
  <img src="docs/images/perda-de-peso.jpg" width="200" alt="Capa: Seu ano de cuidado">
</p>

## Como funciona

Toda retro é um `story.json`: uma lista de cenas, cada uma com um `type` (por exemplo `bigNumber`, `topList`, `countdown`, `hero`, `heatmap`, `trend`, `persona`, `summary`) e seus dados. O runtime sabe desenhar e animar as cenas; o conteúdo decide o que é mostrado.

O fluxo da skill:

1. Entender o tema, o período e o tom.
2. Reunir os dados (exportações oficiais, prints, planilhas, arquivos locais ou entrevista), ou montar dados de exemplo coerentes.
3. Escolher de 8 a 12 cenas com arco narrativo.
4. Gerar o HTML com `scripts/build.py`.
5. Entregar pela galeria com `scripts/entregar.py`: HTML, capa, imagens de cada cena, vídeo opcional e uma página `index.html`.

Os detalhes ficam em [`SKILL.md`](SKILL.md), [`references/coleta.md`](references/coleta.md) (como coletar dados) e [`references/jornada.md`](references/jornada.md) (estrutura narrativa).

## Instalação

Clone o repositório na pasta de skills do Claude:

```bash
git clone https://github.com/Everton-baptista/retro-skill.git
```

Para exportar vídeo e imagens, instale as dependências (Playwright) e tenha `ffmpeg` disponível:

```bash
cd retro-skill
npm install
```

## Uso rápido

Gerar o HTML de um exemplo:

```bash
python3 scripts/build.py examples/whatsapp-familia.json
```

Entrega completa (HTML, capa, imagens e galeria):

```bash
python3 scripts/entregar.py examples/pedidos-empresa.json --out minhas-retros
```

Com vídeo MP4 e arquivo ZIP:

```bash
python3 scripts/entregar.py examples/leitura.json --out minhas-retros --video --zip
```

Para ver a galeria, sirva a pasta localmente:

```bash
python3 -m http.server -d minhas-retros
```

## Estrutura

| Pasta | Conteúdo |
|---|---|
| `SKILL.md` | Instruções da skill para o Claude |
| `runtime/` | Motor de animação, estilos e fundos WebGL |
| `scripts/` | Build, entrega, exportação, importação de dados e auditoria |
| `examples/` | Histórias de exemplo com dados fictícios |
| `retros/` | Retros de exemplo já geradas em JSON |
| `references/` | Guias de coleta de dados e de roteiro |
| `docs/images/` | Imagens usadas neste README |

## Dados de exemplo

Os arquivos em `examples/` usam dados fictícios e são marcados com o selo "Dados de exemplo" (`"mock": true`). Use-os como ponto de partida para criar a sua própria retro.
