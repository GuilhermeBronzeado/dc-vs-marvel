# DC x Marvel: jogos

> Autor: **Guilherme de Andrade Bronzeado** · [← voltar ao README principal](../README.md)

Esta é a parte de **jogos** do projeto *DC vs Marvel*. Ela cobre a coleta e a preparação da lista de jogos baseados nas duas editoras.

---

## 1. Sobre o conjunto de dados

O arquivo final, `data/processed/jogos_dc_marvel.csv`, reúne **292 jogos**: **175 da Marvel e 117 da DC**, com lançamentos entre 1979 e 2027 (alguns já anunciados e ainda não lançados). Cada linha é um jogo, com título, ano, plataformas, publicadora e universo.

**Esta base é uma referência.** Ela serve de lista base para buscar informações na API da IGDB. Esses bancos de dados não têm uma busca que permita filtrar só os jogos relevantes para o projeto, então a lista da Wikipedia indica quais jogos procurar.

## 2. Processo de coleta

**Fontes:**
- Marvel: [Marvel Games](https://pt.wikipedia.org/wiki/Marvel_Games) (Wikipedia em português)
- DC: [List of video games based on DC Comics](https://en.wikipedia.org/wiki/List_of_video_games_based_on_DC_Comics) (Wikipedia em inglês)
- API da IGDB (https://www.igdb.com), consultada com autenticação da Twitch.

**Data da coleta:** 03/11/2026 e 06/12/2026 (coleta dos dados do IGDB)

### Em relação à coleta da wikipedia:

A coleta foi feita por web scraping no notebook `01_coleta_jogos.ipynb`:

- `requests` baixa as páginas da Wikipedia;
- `BeautifulSoup` extrai o HTML e localiza as tabelas;
- `pandas` lê as tabelas e monta o DataFrame.

Cada página tem uma tabela por década. O script percorre todas as tabelas, registra de qual seção cada linha veio (`secao_wikipedia`) e gera **um CSV bruto por página**: `wikipedia_jogos_marvel.csv` e `wikipedia_jogos_dc.csv`.

### Em relação à coleta do IGDB:

A coleta foi feita pela API do IGDB

- `requests` requisita as buscas à API;
- `pandas` monta os data frames e csvs;
- `dotenv` e `os` impede a divulgação do secret do cliente da twitch.
- `time` para dar um tempo entre as requisições.

## 3. Limpeza

### Em relação à coleta da wikipedia:

Feita no `02_limpeza_jogos.ipynb`:

1. Padroniza os nomes das colunas das duas páginas (uma está em português e a outra em inglês).
2. Mantém só as colunas presentes nos dois arquivos e cria a coluna `universo` (`Marvel` ou `DC`).
3. Junta as duas bases.
4. Remove as notas de rodapé da Wikipedia (ex.: `[1]`) e os espaços extras.
5. Confere se há duplicatas. Há 47 linhas com títulos repetidos, mas nenhuma duplicata real: são jogos diferentes com o mesmo nome (ver limitações).
6. Remove as linhas vazias, coletadas por engano, e os jogos sem ano definido (`TBA`, `Upcoming`, `Ainda não lançado`).
7. Cria a coluna `ano_lancamento`, com o primeiro ano de quatro dígitos encontrado na coluna `ano`.

Os CSVs brutos foram mantidos em `data/raw/` porque têm informações que não entraram na base final e podem ser úteis na análise (ex.: a coluna *Propriedades* da página da Marvel).

### Em relação à coleta do IGDB:

1. Apenas filtra jogos com pontuação igual ou menor a 3 e os separa da lista principal.
2. Apenas 19 jogos foram separados, 12 deles com buscas inconclusivas.

## 4. Dicionário de dados

### Em relação à coleta da wikipedia:

Arquivo: `data/processed/jogos_dc_marvel.csv`

| Coluna | Tipo | Descrição | Exemplo |
|---|---|---|---|
| `titulo` | texto | Nome do jogo | `Superman` |
| `ano` | texto | Ano(s) de lançamento como aparece na Wikipedia. Pode ter mais de um ano quando o jogo saiu em datas diferentes | `2011, 2013` |
| `ano_lancamento` | inteiro | Primeiro ano de lançamento. **É a coluna indicada para a análise** | `2011` |
| `plataformas` | texto | Plataformas do lançamento original. Vazio em 1 jogo | `PS5, PS4` |
| `publicadoras` | texto | Empresa(s) que publicaram o jogo. Vazio em 2 jogos | `Atari` |
| `universo` | texto | `Marvel` ou `DC` | `DC` |
| `secao_wikipedia` | texto | Seção (década) da página de onde a linha foi tirada. Os nomes vêm como estão em cada página: em inglês na DC (`1990s`) e em português na Marvel (`década de 1990`) | `1990s` |
| `url_fonte` | texto | Endereço da página da Wikipedia de origem | `https://en.wikipedia.org/...` |
| `data_coleta` | texto (AAAA-MM-DD) | Dia em que a página foi baixada | `2026-11-03` |

### Em relação à coleta do IGDB:

Arquivo: `data/processed/coleta_jogos_igdb.csv`

Cada linha corresponde a **um jogo da lista-mestra** (`jogos_dc_marvel.csv`), pareado com o registro mais provável da IGDB.

| Coluna | Descrição | Observações |
|---|---|---|
| `titulo_lista` | Título do jogo como aparece na lista-mestra (Wikipédia) | Usado na busca na IGDB |
| `ano_lista` | Ano de lançamento na lista-mestra | Inteiro; pode estar vazio |
| `universo` | Universo do jogo: DC ou Marvel | Definido pela página de origem na Wikipédia |
| `plataformas_lista` | Plataformas segundo a lista-mestra | Texto livre; pode haver várias separadas por vírgula |
| `publicadoras_lista` | Publicadoras segundo a lista-mestra | Texto livre; pode haver várias |
| `igdb_id` | Identificador único do jogo na IGDB | Inteiro; chave para ligar os dados à IGDB |
| `igdb_nome` | Nome do jogo registrado na IGDB | Pode diferir de `titulo_lista` (subtítulos, pontuação) |
| `igdb_tipo` | Tipo do registro na IGDB (`game_type`) | Valores aceitos: 0 = jogo principal, 8 = remake, 9 = remaster. DLCs, expansões e bundles foram descartados |
| `igdb_ano` | Ano da primeira data de lançamento na IGDB | Inteiro; pode divergir de `ano_lista` em até 1 ano (critério de pareamento) |
| `igdb_plataformas` | Plataformas em que o jogo foi lançado, segundo a IGDB | Nomes separados por vírgula |
| `igdb_franquias` | Franquias às quais o jogo pertence na IGDB | Nomes separados por vírgula; vazio quando a IGDB não informa |
| `igdb_empresas` | Empresas envolvidas (desenvolvedoras e publicadoras) | Nomes separados por vírgula; a coluna não distingue o papel de cada empresa |
| `igdb_url` | Página do jogo na IGDB | Serve para conferir o pareamento manualmente |
| `data_coleta_igdb` | Data em que a consulta à API foi feita | Formato AAAA-MM-DD |


## 5. Limitações

1. **Critérios diferentes entre as páginas.** A Wikipedia é a única fonte encontrada que separa os jogos por editora, mas as duas páginas usam critérios diferentes. Por isso aparecem alguns jogos que não são do universo de super-heróis. Exemplo: *Men in Black*, que é propriedade da Marvel, está na base.
2. **Não são todos os jogos.** As páginas listam os títulos mais relevantes de cada época e deixam de fora jogos menores.
3. **Títulos repetidos.** Jogos diferentes podem ter o mesmo nome. Existem, por exemplo, 7 jogos chamados *Batman*, com anos, publicadoras e plataformas diferentes. Para identificar um jogo, use o título **e** o ano.
4. **Jogos ainda não lançados.** Há 7 jogos com lançamento previsto para 2026 ou 2027, que podem não ter dados.
5. **Não é garantida 100% correspondência entre fontes** Essa etapa não garante que 100% dos jogos possuam sua correspondência correta no csv, devido a erros de catalogação no IGDB e algumas discordâncias entre os jogos na wikipedia e no IGDB, deixando alguns jogos para serem verificados um a um manualmente. Tais jogos ficam separados em ../data/raw/jogos_a_revisar


## 6. Como reproduzir

### Coleta da Wikipedia:

1. Na raiz do repositório, instale as dependências: `pip install -r requirements.txt`
2. No `01_coleta_jogos.ipynb`, coloque o seu e-mail no campo indicado. Ele vai no cabeçalho `User-Agent`, como a Wikipedia pede para coletas automatizadas.
3. Rode os notebooks de dentro da pasta `notebooks/`, em ordem: `01_coleta_jogos.ipynb` e depois `02_limpeza_jogos.ipynb`.

> Rodar o `01_coleta_jogos.ipynb` de novo baixa a versão **atual** da Wikipedia e sobrescreve os dados brutos. Para reproduzir exatamente esta base, rode só o `02_limpeza_jogos.ipynb`.

### Coleta do IGDB:

A coleta foi feita pela API da [IGDB](https://www.igdb.com), utilizando autenticação da Twitch. O processo procura individualmente cada jogo da lista já tratada da Wikipedia e tenta encontrar seu registro correspondente na IGDB.

1. Na raiz do repositório, instale as dependências: `pip install -r requirements.txt`.
2. Crie uma aplicação no [Twitch Developer Console](https://dev.twitch.tv/console) para obter o `Client ID` e o `Client Secret`. É necessário ter uma conta Twitch e habilitar a autenticação de dois fatores (2FA).
3. Na raiz do repositório, crie um arquivo chamado `secret_key.env` com as credenciais obtidas:

   ```env
   TWITCH_CLIENT_ID=seu_client_id
   TWITCH_CLIENT_SECRET=seu_client_secret
   ```

   **Não compartilhe esse arquivo nem envie suas credenciais ao GitHub.** Ele é utilizado pela biblioteca `python-dotenv` para carregar as chaves sem deixá-las diretamente no código.

4. Abra o Jupyter e execute os notebooks de dentro da pasta `notebooks/`. A coleta da IGDB depende da lista já limpa pela etapa anterior, portanto, execute primeiro `01_coleta_jogos.ipynb` e `02_limpeza_jogos.ipynb`, caso ainda não tenha gerado `data/processed/jogos_dc_marvel.csv`.
5. Execute `01_coleta_jogos_igdb.ipynb`. O notebook importa as funções de `src/igdb_funcoes.py`, autentica na Twitch, obtém um token de acesso e pesquisa cada jogo da lista-mestra na API da IGDB.
6. Os resultados são avaliados por um sistema de pontuação que considera a semelhança entre os títulos, a proximidade entre os anos de lançamento e a correspondência das empresas publicadoras. São aceitos apenas registros classificados pela IGDB como jogo principal, remake ou remaster. A coleta também inclui uma pausa entre as requisições para evitar consultas consecutivas excessivas.

Ao final, são gerados três arquivos:

| Arquivo | Pasta | Conteúdo |
|---|---|---|
| `coleta_total_jogos_igdb.csv` | `data/raw` | Todos os jogos pesquisados, independentemente do resultado do pareamento |
| `jogos_a_revisar.csv` | `data/raw` | Jogos com correspondência incerta ou não encontrados. Inclui candidatos alternativos para auxiliar na revisão manual |
| `coleta_jogos_igdb.csv` | `data/processed` | Apenas os jogos aprovados automaticamente, utilizados nas análises |

> **Importante:** executar novamente `01_coleta_jogos_igdb.ipynb` realiza novas consultas à API e sobrescreve os três arquivos gerados. Os resultados podem variar conforme as informações disponíveis na IGDB e a lista de jogos utilizada. Para reproduzir exatamente a base já presente no repositório, não execute novamente a coleta; utilize diretamente `data/processed/coleta_jogos_igdb.csv`.

### Testes e análise do pareamento:

O notebook `02_limpeza_jogos_igdb.ipynb` é utilizado para testar as funções de busca, verificar os resultados encontrados e analisar os jogos que receberam pontuação baixa. Ele **não realiza a limpeza definitiva nem grava arquivos CSV**. A coleta definitiva e a separação dos resultados são realizadas em `01_coleta_jogos_igdb.ipynb`.
