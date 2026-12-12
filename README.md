# DC vs Marvel: presença e popularidade

Projeto da disciplina **Introdução à Ciência de Dados**, UFPB, turma 2026.2.

## Objetivo

> **Qual editora, Marvel ou DC, tem mais presença e é mais popular em cada mídia: HQs, jogos e cinema?**

Para responder, o grupo coletou e preparou três bases de dados, uma para cada mídia. A entrega final é uma Análise Exploratória de Dados (EDA), apresentada em sala. Este repositório documenta o **processo**: de onde vieram os dados, como foram coletados e limpos, e como reproduzir tudo.

📊 **Relatório final:** [`notebooks/04_relatorio_final.ipynb`](notebooks/04_relatorio_final.ipynb) reúne todo o processo, da coleta e limpeza dos dados às análises das três mídias, organizadas por pergunta, e a conclusão do projeto.

## Integrantes

| Nome | Responsável por |
|---|---|
| Gabriely Medeiros Amorim | HQs |
| Guilherme de Andrade Bronzeado | Jogos |
| Sofia Lima | Filmes |
| Claudio Junior | Documentação, relatório final e slides |

## Bases de dados

| Base | Arquivo final | Linhas | Período | Fonte | Documentação |
|---|---|---|---|---|---|
| HQs | `data/processed/marvel_dc_1997_2019.csv` | 45.841 | 1997–2019 | [ComicChron](https://www.comichron.com/monthlycomicssales/) | [docs/hqs.md](docs/hqs.md) |
| Jogos (lista) | `data/processed/jogos_dc_marvel.csv` | 292 | 1979–2027 | Wikipedia | [docs/jogos.md](docs/jogos.md) |
| Jogos (IGDB) | `data/processed/coleta_jogos_igdb.csv` | 273 | 1979–2027 | [IGDB](https://www.igdb.com) | [docs/jogos.md](docs/jogos.md) |
| Filmes | `data/processed/filmes_dc_marvel.csv` | 120 | 1978–2026 | Wikipedia + OMDb (IMDb) | [docs/filmes.md](docs/filmes.md) |

### HQs
Ranking mensal dos quadrinhos mais vendidos nas lojas especializadas dos EUA, filtrado para Marvel (22.443 linhas) e DC (23.398 linhas). Cada linha é um título que entrou no ranking de um mês, com posição, edição, preço e editora. → [documentação completa](docs/hqs.md)

### Jogos
Lista de jogos baseados nas duas editoras, tirada da Wikipedia: 175 da Marvel e 117 da DC. Cada jogo da lista foi procurado na API da IGDB, que acrescenta franquias, empresas e plataformas. Os 273 jogos pareados com segurança estão em `coleta_jogos_igdb.csv`. Os outros 19 ficaram para revisão manual. → [documentação completa](docs/jogos.md)

### Filmes
Filmes de cinema baseados nas duas editoras: 78 da Marvel e 42 da DC. Para cada filme, a base traz bilheteria, orçamento, lucro, ROI, notas da crítica (Rotten Tomatoes e Metacritic) e do público (IMDb). → [documentação completa](docs/filmes.md)

### Padrão das colunas
Em todas as bases, os nomes das colunas estão **em minúsculas, sem acento e com `_`** (ex.: `ano`, `editora`, `bilheteria_mundial`). A editora aparece como `Marvel` ou `DC`, na coluna `editora` (HQs) ou `universo` (jogos e filmes).

## Estrutura de pastas

```
dc-vs-marvel/
├── data/
│   ├── raw/                            # dados brutos, como vieram das fontes (nunca editar à mão)
│   │   ├── total_comics_1997_2019.csv      # HQs
│   │   ├── wikipedia_jogos_dc.csv          # jogos (Wikipedia)
│   │   ├── wikipedia_jogos_marvel.csv      # jogos (Wikipedia)
│   │   ├── coleta_total_jogos_igdb.csv     # jogos (todos os resultados da IGDB)
│   │   ├── jogos_a_revisar.csv             # jogos (pareamento incerto, para revisão manual)
│   │   ├── dc_bilheteria_wiki.csv          # filmes
│   │   ├── dc_criticas_wiki.csv            # filmes
│   │   ├── marvel_bilheteria_wiki.csv      # filmes
│   │   ├── marvel_criticas_wiki.csv        # filmes
│   │   └── omdb.csv                        # filmes (respostas da API OMDb)
│   └── processed/                      # bases finais, limpas, usadas na análise
│       ├── marvel_dc_1997_2019.csv
│       ├── jogos_dc_marvel.csv
│       ├── coleta_jogos_igdb.csv
│       ├── filmes_dc_marvel.csv
│       └── filmes_por_ano.csv              # filmes por ano e universo (gerado na análise)
├── notebooks/                          # 01_ = coleta, 02_ = limpeza, 03_ = análise, 04_ = relatório final
│   ├── 01_coleta_hqs.ipynb
│   ├── 02_limpeza_hqs.ipynb
│   ├── 03_analise_hqs.ipynb
│   ├── 01_coleta_jogos.ipynb
│   ├── 02_limpeza_jogos.ipynb
│   ├── 01_coleta_jogos_igdb.ipynb
│   ├── 02_limpeza_jogos_igdb.ipynb         # testes e checagem da pontuação da IGDB (não grava CSV)
│   ├── 03_analise_jogos.ipynb
│   ├── 01_coleta_filmes.ipynb
│   ├── 02_limpeza_filmes.ipynb
│   ├── 03_analise_filmes.ipynb
│   └── 04_relatorio_final.ipynb            # junta as três análises e a conclusão
├── src/
│   ├── coletaComics.py                 # funções auxiliares da coleta de HQs
│   └── igdb_funcoes.py                 # funções de busca e pareamento na API da IGDB
├── docs/                               # documentação detalhada de cada base
│   ├── hqs.md
│   ├── jogos.md
│   └── filmes.md
├── requirements.txt
└── README.md
```

**Dados brutos x dados limpos.** `data/raw/` guarda os dados exatamente como vieram das fontes. Os notebooks de limpeza leem o bruto e gravam o resultado em `data/processed/`, sem alterar o bruto. Assim, qualquer pessoa pode refazer a limpeza do zero.

## Como reproduzir

1. Clone o repositório e instale as dependências (Python 3.11 ou mais novo):
   ```bash
   pip install -r requirements.txt
   ```
2. **Só para as coletas por API:** crie, na raiz do repositório, os arquivos com as suas chaves. Eles não vão para o GitHub.
   - `.env`, para os filmes (chave gratuita em omdbapi.com/apikey.aspx):
     ```
     OMDB_KEY=sua_chave
     ```
   - `secret_key.env`, para os jogos (IGDB; crie um app em dev.twitch.tv/console):
     ```
     TWITCH_CLIENT_ID=seu_client_id
     TWITCH_CLIENT_SECRET=seu_secret
     ```
3. Abra o Jupyter e rode os notebooks **de dentro da pasta `notebooks/`**. Todos os caminhos são relativos a ela (`../data/...`).
4. Ordem dos notebooks:
   - **HQs:** `01_coleta_hqs` → `02_limpeza_hqs` → `03_analise_hqs`
   - **Jogos:** `01_coleta_jogos` → `02_limpeza_jogos` → `01_coleta_jogos_igdb` → `03_analise_jogos`. A coleta da IGDB usa a lista limpa da Wikipedia, por isso vem depois da limpeza.
   - **Filmes:** `01_coleta_filmes` → `02_limpeza_filmes` → `03_analise_filmes`
   - **Relatório final:** `04_relatorio_final` roda sozinho. Ele traz o código de coleta e limpeza das três bases (seção 2) e confere que o resultado é igual aos arquivos de `data/processed/`. A coleta fica desligada por padrão (`REFAZER_COLETA = False`), então ele usa os dados brutos salvos e não precisa de chaves.

> ⚠️ **Os notebooks `01_coleta_*` baixam os dados de novo da internet e sobrescrevem os arquivos que geram.** Como os sites mudam, os números podem sair diferentes dos deste repositório. Para reproduzir exatamente as bases e análises daqui, rode **só os notebooks `02_limpeza_*`, `03_analise_*` e `04_relatorio_final`**.

## Links

- 📁 [Google Drive da turma](https://drive.google.com/drive/folders/1uBvs5oCj5a46YaxwvjYN_9kjNVaAx8Li)
- Fontes: [ComicChron](https://www.comichron.com/monthlycomicssales/) · [Marvel Games (Wikipedia)](https://pt.wikipedia.org/wiki/Marvel_Games) · [Video games based on DC Comics (Wikipedia)](https://en.wikipedia.org/wiki/List_of_video_games_based_on_DC_Comics) · [IGDB](https://www.igdb.com) · [Films based on Marvel Comics (Wikipedia)](https://en.wikipedia.org/wiki/List_of_films_based_on_Marvel_Comics_publications) · [Films based on DC Comics (Wikipedia)](https://en.wikipedia.org/wiki/List_of_films_based_on_DC_Comics_publications) · [OMDb API](https://www.omdbapi.com/)

## Como o grupo trabalha no Git

Para ninguém sobrescrever o trabalho de outra pessoa:

1. **Nunca trabalhe direto na `main`.** Crie uma branch para a sua tarefa:
   ```bash
   git checkout main
   git pull
   git checkout -b nome-da-tarefa      # ex.: vendas-jogos
   ```
2. Faça as alterações e salve no Git:
   ```bash
   git add arquivo1 arquivo2
   git commit -m "Descreve o que mudou"
   git push -u origin nome-da-tarefa
   ```
3. No GitHub, abra um **Pull Request** da sua branch para a `main`. Alguém do grupo revisa e faz o merge.
4. **Cada um mexe nos seus arquivos.** O README principal é mantido por Claudio. Se quiser mudar algo nele, avise ou abra um Pull Request.

**Se o Git avisar que há conflito:** o arquivo fica com trechos marcados com `<<<<<<<`, `=======` e `>>>>>>>`. Antes do commit, escolha qual versão fica, **apague as três marcas** e confira se o arquivo está certo. Na dúvida, pergunte no grupo antes de fazer o merge.
