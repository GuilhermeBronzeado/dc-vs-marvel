"""Funções para buscar e pontuar jogos na API da IGDB.

Usadas pelos notebooks:
- notebooks/igdb_testes_analise.ipynb (testes e análise da pontuação)
- notebooks/igdb_coleta_final.ipynb (coleta definitiva e montagem dos CSVs)

Como importar a partir de um notebook dentro de notebooks/:
    import sys
    sys.path.append("..")
    from src.igdb_funcoes import autenticar_igdb, coletar_registros
"""

import os
import re
import time

import pandas as pd
import requests
from dotenv import load_dotenv

URL_IGDB = "https://api.igdb.com/v4/games"

TIPOS_ACEITOS = (0, 8, 9)      # jogo principal, remake, remaster


# ---------------------------------------------------------------------------
# Autenticação
# ---------------------------------------------------------------------------

def autenticar_igdb(caminho_env="../secret_key.env"):
    """Lê as credenciais do arquivo .env, pede o token à Twitch e devolve os headers da IGDB."""
    load_dotenv(caminho_env)

    client_id = os.getenv("TWITCH_CLIENT_ID")
    client_secret = os.getenv("TWITCH_CLIENT_SECRET")

    if not client_id or not client_secret:
        raise ValueError("Credenciais não encontradas. Confira o arquivo secret_key.env")
    print("Credenciais carregadas.")

    url_token = "https://id.twitch.tv/oauth2/token"
    dados = {
        "client_id": client_id,
        "client_secret": client_secret,
        "grant_type": "client_credentials",
    }

    resposta = requests.post(url_token, data=dados, timeout=30)
    resposta.raise_for_status()

    access_token = resposta.json()["access_token"]
    print("Token obtido com sucesso.")

    return {
        "Client-ID": client_id,
        "Authorization": f"Bearer {access_token}",
    }


# ---------------------------------------------------------------------------
# Comparação de textos
# ---------------------------------------------------------------------------

def normalizar(texto):
    """Deixa o título em minúsculas e sem pontuação, para poder comparar."""
    texto = texto.lower()
    texto = texto.replace("&", " and ")
    texto = texto.replace("/", " ")
    texto = re.sub(r"[^a-z0-9 ]", " ", texto)
    return " ".join(texto.split())


def publicadora_confere(publicadoras_lista, candidato):
    """True se alguma publicadora da lista aparece entre as empresas do jogo candidato."""
    if pd.isna(publicadoras_lista):
        return False
    alvo = normalizar(publicadoras_lista)
    for item in candidato.get("involved_companies", []):
        nome = normalizar(item.get("company", {}).get("name", ""))
        # Compara palavras inteiras (com espaços nas pontas), para "ea" não
        # "aparecer" dentro de outras palavras
        if nome and (f" {nome} " in f" {alvo} " or f" {alvo} " in f" {nome} "):
            return True
    return False


# ---------------------------------------------------------------------------
# Busca na IGDB
# ---------------------------------------------------------------------------

# Para afunilar a busca por títulos mais semelhantes
# (não ter risco de o jogo certo ficar de fora caso haja muitos resultados)
def janela_de_anos(ano, margem=1):
    inicio = int(pd.Timestamp(year=int(ano) - margem, month=1, day=1).timestamp())
    fim = int(pd.Timestamp(year=int(ano) + margem, month=12, day=31).timestamp())
    return inicio, fim


def buscar_candidatos(titulo, ano, headers):
    titulo = titulo.replace('"', '')          # aspas dentro do título quebrariam a consulta
    campos = ('fields name, game_type, first_release_date, platforms.name, '
              'franchises.name, involved_companies.company.name, url; ')

    consulta = None
    if pd.notna(ano):
        inicio, fim = janela_de_anos(ano)
        consulta = (f'search "{titulo}"; {campos}'
                    f'where first_release_date >= {inicio} & first_release_date <= {fim}; '
                    'limit 20;')

    if consulta:
        resposta = requests.post(URL_IGDB, headers=headers, data=consulta, timeout=30)
        if not resposta.ok:
            print(resposta.status_code, resposta.text)   # mostra o motivo do erro
        candidatos = resposta.json() if resposta.ok else []
        if candidatos:
            return candidatos

    # Plano B: sem filtro de ano, mas com mais candidatos
    consulta = f'search "{titulo}"; {campos}limit 100;'
    resposta = requests.post(URL_IGDB, headers=headers, data=consulta, timeout=30)
    resposta.raise_for_status()
    return resposta.json()


# ---------------------------------------------------------------------------
# Pontuação dos candidatos
# ---------------------------------------------------------------------------

def pontuar_candidatos(titulo, ano, publicadoras, candidatos):
    """Devolve uma lista de pares (pontos, candidato), do melhor para o pior."""
    titulo_norm = normalizar(titulo)
    pontuados = []

    # Descarta o que não é jogo (DLC, expansão, bundle...) antes de pontuar
    candidatos = [c for c in candidatos if c.get("game_type") in TIPOS_ACEITOS]

    for c in candidatos:
        pontos = 0

        if normalizar(c["name"]) == titulo_norm:      # mesmo título
            pontos += 3

        data = c.get("first_release_date")
        if data is not None and pd.notna(ano):
            ano_candidato = pd.to_datetime(data, unit="s").year
            if abs(ano_candidato - ano) <= 1:         # ano igual ou vizinho
                pontos += 2.5

        if publicadora_confere(publicadoras, c):
            pontos += 2

        pontuados.append((pontos, c))

    pontuados.sort(key=lambda par: par[0], reverse=True)
    return pontuados


# ---------------------------------------------------------------------------
# Transformação dos dados da IGDB em texto
# ---------------------------------------------------------------------------

def nomes_de(itens):
    """Junta em um texto os nomes de uma lista (plataformas, franquias)."""
    return ", ".join(i["name"] for i in itens if "name" in i)


def nomes_empresas(candidato):
    """Junta os nomes das empresas envolvidas (desenvolvedoras e publicadoras)."""
    itens = candidato.get("involved_companies", [])
    return ", ".join(i["company"]["name"] for i in itens
                     if "company" in i and "name" in i["company"])


# ---------------------------------------------------------------------------
# Coleta sobre a lista inteira de jogos
# ---------------------------------------------------------------------------

def coletar_registros(df_jogos, headers, pausa=0.5):
    """Busca cada jogo da lista na IGDB e devolve uma lista de dicionários (um por jogo)."""
    registros = []

    for _, linha in df_jogos.iterrows():
        titulo = linha["titulo"]
        ano = linha["ano_lancamento"]
        publicadoras = linha["publicadora(s)"]

        try:
            candidatos = buscar_candidatos(titulo, ano, headers)
        except requests.RequestException as erro:
            candidatos = []
            print(f"Erro em {titulo}: {erro}")

        pontuados = pontuar_candidatos(titulo, ano, publicadoras, candidatos)

        if pontuados:
            pontos, melhor = pontuados[0]
            empates = [p for p, c in pontuados].count(pontos)
        else:
            pontos, melhor, empates = 0, None, 0

        data = melhor.get("first_release_date") if melhor else None

        registros.append({
            "titulo_lista": titulo,
            "ano_lista": ano,
            "universo": linha["universo"],
            "plataformas_lista": linha["plataformas"],
            "publicadoras_lista": publicadoras,
            "pontos": pontos,
            "empates": empates,
            "igdb_id": int(melhor["id"]) if melhor else None,
            "igdb_nome": melhor["name"] if melhor else None,
            "igdb_tipo": melhor.get("game_type") if melhor else None,
            "igdb_ano": pd.to_datetime(data, unit="s").year if data else None,
            "igdb_plataformas": nomes_de(melhor.get("platforms", [])) if melhor else None,
            "igdb_franquias": nomes_de(melhor.get("franchises", [])) if melhor else None,
            "igdb_empresas": nomes_empresas(melhor) if melhor else None,
            "igdb_url": melhor.get("url") if melhor else None,
            "alternativas": " | ".join(f"{c['id']}: {c['name']} ({p} pts)"
                                       for p, c in pontuados[1:4]),
            "status": "Aprovado" if pontos > 3 else "Revisar" if pontos > 0 else "Não encontrado"
        })

        time.sleep(pausa)

    return registros
