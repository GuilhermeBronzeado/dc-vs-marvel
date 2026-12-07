# DC x Marvel: vendas de HQs

> Autora: **Gabriely Medeiros Amorim** · [← voltar ao README principal](../README.md)

Esta é a parte de **HQs** do projeto *DC vs Marvel*. Ela cobre a coleta e a preparação dos dados de vendas mensais de quadrinhos.

---

## 1. Sobre o conjunto de dados

Os dados cobrem o **ranking mensal de vendas de quadrinhos entre janeiro de 1997 e dezembro de 2019**: 23 anos, 276 meses. Cada linha representa um título que apareceu no ranking dos mais vendidos daquele mês, com posição, título, edição, preço de capa e editora.

| Arquivo | Linhas | Conteúdo |
|---|---|---|
| `data/raw/total_comics_1997_2019.csv` | 90.833 | Ranking completo, com **todas as editoras** |
| `data/processed/marvel_dc_1997_2019.csv` | **45.841** | Só Marvel (22.443) e DC (23.398) |

**Por que 1997–2019?** Antes de 1997, o formato das tabelas do site muda várias vezes, o que quebra o parser. A partir de 2020, o site passa a publicar num formato completamente diferente.

## 2. Processo de coleta

**Fonte:** [ComicChron](https://www.comichron.com/monthlycomicssales/), que publica rankings mensais baseados em dados do mercado direto (vendas para as lojas especializadas de quadrinhos, as *comic shops*).

A coleta foi feita por web scraping no notebook `01_coleta_hqs.ipynb`, com as funções auxiliares de `src/coletaComics.py`:

- `requests` baixa a página HTML de cada mês;
- `BeautifulSoup` extrai as tabelas;
- `pandas` junta tudo num CSV único.

O script percorre os 276 meses, com uma requisição por mês e uma pausa de 1 segundo entre elas (`time.sleep(1)`) para não sobrecarregar o servidor.

Detalhes do parser:
- **Colunas lidas pelo nome, não pela posição.** A ordem e a presença das colunas mudam ao longo do período, então o cabeçalho de cada tabela é lido dinamicamente.
- **Tabelas sem a coluna "Issue" são descartadas.** Isso exclui tabelas das páginas que não fazem parte do ranking.
- **O rank vem da posição da linha na tabela**, porque o HTML não tem uma coluna de rank explícita em todas as épocas.

## 3. Limpeza

Feita no `02_limpeza_hqs.ipynb`:

1. Remove espaços extras no nome da editora.
2. Mantém só as linhas com editora `Marvel` ou `DC`.
3. **O rank original é mantido.** Ele continua sendo a posição entre **todas** as editoras, e não um ranking só de Marvel e DC.
4. Os nomes das colunas passam para minúsculas, no padrão do projeto.

## 4. Dicionário de dados

Arquivo: `data/processed/marvel_dc_1997_2019.csv`

| Coluna | Tipo | Descrição | Exemplo |
|---|---|---|---|
| `ano` | inteiro | Ano do ranking (1997 a 2019) | `1997` |
| `mes` | inteiro | Mês do ranking (1 a 12) | `1` |
| `rank` | inteiro | Posição do título no ranking do mês, entre **todas** as editoras. O ranking tem cerca de 300 posições por mês | `1` |
| `titulo` | texto | Nome da revista | `X-Men` |
| `edicao` | texto | Número da edição. Vazio em 716 linhas | `62` |
| `preco` | decimal (US$) | Preço de capa em dólares. Vazio em 22 linhas, principalmente em edições antigas | `1.95` |
| `editora` | texto | `Marvel` ou `DC` | `Marvel` |

## 5. Análise dos dados

A análise foi realizada no notebook `03_analise_hqs.ipynb`, utilizando os registros da Marvel e da DC para comparar a presença das editoras nos rankings mensais, observar sua evolução ao longo dos anos e identificar as franquias com maior frequência.

### 5.1. Metodologia

Foram realizadas as seguintes análises:

- Contagem total de registros por editora.
- Contagem anual de registros por editora.
- Cálculo da posição média das HQs nos rankings, de forma geral e por ano.
- Variação anual da quantidade de registros.
- Padronização da quantidade anual de registros por meio do z-score e comparação das diferenças relativas entre as editoras.
- Identificação dos anos de maior crescimento e queda.
- Classificação dos títulos em franquias por meio de palavras-chave.
- Identificação das dez franquias com maior quantidade de registros de cada editora.

A quantidade de registros permite avaliar a frequência com que cada editora aparece nos rankings. A posição média complementa essa análise, indicando a colocação que suas HQs costumam alcançar. Quanto menor o valor da posição média, melhor a colocação.

Para a classificação das franquias, foram utilizadas expressões regulares aplicadas aos títulos das HQs. Cada título foi associado à primeira franquia correspondente encontrada no dicionário de palavras-chave.

As bibliotecas utilizadas foram:

- **Pandas:** manipulação, agrupamento e análise dos dados.
- **Seaborn:** construção dos gráficos estatísticos.
- **Matplotlib:** configuração e apresentação dos gráficos.

### 5.2. Qual editora apresentou maior presença no mercado de HQs?

A DC apresentou a maior quantidade acumulada de registros durante o período analisado, totalizando **23.398 registros**, enquanto a Marvel apresentou **22.443**.

Portanto, considerando a quantidade de registros nos rankings mensais, a DC apresentou maior presença acumulada no mercado de HQs entre 1997 e 2019.

Entretanto, a quantidade de registros não representa, isoladamente, o desempenho comercial das editoras. Para complementar essa comparação, também foi analisada a posição média das HQs nos rankings.

#### Comparação da posição média

A posição média permite observar qual editora costuma alcançar melhores colocações nos rankings. Como o ranking considera todas as editoras, uma posição média menor representa um posicionamento relativamente melhor.

Essa métrica complementa a quantidade de registros: uma editora pode aparecer mais vezes nos rankings, enquanto a outra pode apresentar melhores posições médias.

A comparação deve considerar também que o tamanho dos rankings varia ao longo dos anos, o que exige cautela na interpretação das posições médias.

### 5.3. Como evoluiu a diferença de desempenho entre Marvel e DC ao longo dos anos?

Para comparar o desempenho relativo das editoras ao longo dos anos, foi utilizado o z-score sobre a quantidade anual de registros nos rankings de HQs. Essa padronização permite observar o quanto cada editora se destacou em relação à sua própria média histórica, utilizando uma escala expressa em desvios padrão.

A diferença foi calculada subtraindo o z-score da DC do z-score da Marvel em cada ano. Dessa forma, valores positivos indicam maior destaque relativo da Marvel, enquanto valores negativos indicam maior destaque relativo da DC.

A diferença média entre as editoras foi de aproximadamente **0,00 desvio padrão**. Esse resultado ocorre porque as diferenças positivas e negativas se compensam no cálculo da média, não significando que os desempenhos foram iguais.

Ao analisar os anos individualmente, a Marvel apresentou maior destaque relativo em **13 anos**, enquanto a DC apresentou maior destaque relativo em **10 anos**. Não houve anos de empate.

A maior diferença a favor da Marvel ocorreu em **2016**, com **1,56 desvio padrão**. Já a maior diferença a favor da DC ocorreu em **2000**, com **-1,55 desvio padrão**.

Para avaliar a distância entre as editoras sem que as diferenças positivas e negativas se anulem, também foi calculada a média das diferenças absolutas entre os z-scores. Esse indicador representa a distância relativa média entre Marvel e DC ao longo do período, independentemente de qual editora apresentou maior destaque em cada ano.

Assim, a diferença absoluta média permite comparar a distância entre as editoras no mercado de HQs com as observadas nos mercados de filmes e jogos.

### 5.4. Quais são as maiores franquias de cada editora?

Para identificar as franquias de maior presença, os títulos foram classificados por meio de palavras-chave e agrupados de acordo com a editora.

Foram selecionadas as dez franquias com maior quantidade de registros de cada empresa, desconsiderando os títulos que não puderam ser classificados.

Na Marvel, destacam-se franquias como **X-Men, Spider-Man e Wolverine**.

Na DC, destacam-se principalmente **Batman e Superman**, além de outras franquias importantes da editora.

A classificação permite observar quais personagens e universos concentram maior frequência nos rankings mensais durante o período analisado.

## 6. Principais conclusões

A análise dos rankings mensais de HQs entre 1997 e 2019 mostrou que:

- A DC apresentou maior quantidade acumulada de registros, com 23.398, contra 22.443 da Marvel.
- A posição média complementa a comparação de presença, pois permite avaliar as colocações alcançadas pelas HQs de cada editora.
- A Marvel apresentou seu maior crescimento em 2019, enquanto a DC teve seu maior crescimento em 2003.
- As maiores quedas também ocorreram em anos diferentes: 2012 para a Marvel e 2001 para a DC.
- Na comparação dos desempenhos relativos anuais por z-score, a Marvel apresentou maior destaque em 13 anos, enquanto a DC apresentou maior destaque em 10 anos.
- Entre as franquias classificadas, X-Men, Spider-Man e Wolverine se destacam na Marvel, enquanto Batman e Superman estão entre as principais franquias da DC.

Assim, considerando a quantidade de registros, a DC apresentou maior presença acumulada nos rankings de HQs. A análise da posição média e das principais franquias acrescenta outras perspectivas à comparação, permitindo observar não apenas a frequência de aparição, mas também o posicionamento e a concentração dos registros.

Esses resultados correspondem exclusivamente ao mercado de HQs. A conclusão sobre qual editora apresenta maior presença no mercado como um todo depende da integração com as análises de filmes e jogos.


## 7. Limitações

A análise apresenta algumas limitações relacionadas à origem dos dados e aos métodos utilizados.

1. **Cobertura do mercado:** os dados do ComicChron representam o mercado direto, ou seja, vendas para lojas especializadas em quadrinhos. Ficam de fora vendas em bancas, livrarias e formatos digitais.

2. **Quantidade de registros:** a frequência de aparição nos rankings não representa necessariamente o número total de lançamentos publicados, a quantidade de exemplares vendidos ou a receita obtida por cada editora. Uma mesma HQ pode aparecer em diferentes rankings mensais.

3. **Tamanho dos rankings:** a quantidade de posições disponíveis varia entre os meses. Por isso, a comparação das posições médias ao longo dos anos exige cautela, pois a extensão do ranking pode influenciar os resultados.

4. **Ausência de dados de vendas efetivas:** a base não disponibiliza a quantidade exata de cópias vendidas por título. Dessa forma, não é possível calcular o volume total de vendas nem determinar qual editora obteve maior faturamento.

5. **Classificação das franquias:** o agrupamento foi realizado automaticamente por meio de palavras-chave presentes nos títulos. Como essa classificação depende dos padrões definidos manualmente, alguns títulos podem ter sido associados incorretamente ou não identificados.

6. **Registros não classificados:** aproximadamente 15.000 registros permaneceram na categoria "Não classificada". Isso significa que uma parcela considerável da base não foi associada a nenhuma das franquias definidas. Consequentemente, a análise das maiores franquias representa apenas os registros que puderam ser classificados, não abrangendo toda a presença das editoras.

7. **Classificação exclusiva:** cada título foi associado à primeira correspondência encontrada no dicionário de franquias. Assim, títulos que poderiam estar relacionados a mais de uma franquia foram atribuídos a apenas uma categoria.

8. **Período analisado:** os dados abrangem somente 1997 a 2019, devido às mudanças no formato das publicações do site ComicChron.

Portanto, os resultados permitem comparar a frequência de aparição e o posicionamento das HQs nos rankings, além de identificar tendências entre as franquias classificadas. Entretanto, não permitem determinar diretamente o desempenho econômico total de cada editora.

## 8. Como reproduzir

1. Na raiz do repositório, instale as dependências: `pip install -r requirements.txt`
2. Rode os notebooks de dentro da pasta `notebooks/`, em ordem: 
    - `01_coleta_hqs.ipynb`, 
    - `02_limpeza_hqs.ipynb`, 
    - `03_coleta_hqs`.

> O `01_coleta_hqs.ipynb` faz 276 requisições (cerca de 5 minutos) e **sobrescreve** o arquivo bruto. Para reproduzir exatamente a base já utilizada, rode somente o `03_analise_hqs.ipynb`, desde que o arquivo processado já esteja disponível.

## 9. Arquivos da análise

- **Coleta:** `01_coleta_hqs.ipynb`
- **Limpeza:** `02_limpeza_hqs.ipynb`
- **Análise:** `03_analise_hqs.ipynb`
- **Base bruta:** `data/raw/total_comics_1997_2019.csv`
- **Base processada:** `data/processed/marvel_dc_1997_2019.csv`
- **Funções auxiliares de coleta:** `src/coletaComics.py`
- **Gráficos:** disponíveis no notebook de análise.