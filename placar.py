"""Placar: guarda as 5 melhores pontuações em JSON.
Arquivo ausente ou corrompido nunca impede o jogo de abrir."""

import json  # lê e grava o arquivo do placar

MAXIMO = 5   # quantidade de pontuações guardadas


def carregar(caminho):
    """Lê o placar do arquivo. Se estiver ausente ou corrompido, devolve lista vazia."""
    try:
        with open(caminho, "r", encoding="utf-8") as arquivo:
            dados = json.load(arquivo)            # converte o texto JSON em listas e dicionários
    except (OSError, ValueError):                 # OSError: sem arquivo; ValueError: JSON inválido
        return []
    if not isinstance(dados, list):               # o formato esperado é uma lista
        return []
    limpos = []                                   # registros válidos
    for item in dados:
        pontos = item.get("pontos") if isinstance(item, dict) else None
        # aceita só registros com nome (texto) e pontos (inteiro, sem ser booleano)
        if (isinstance(item, dict) and isinstance(item.get("nome"), str)
                and isinstance(pontos, int) and not isinstance(pontos, bool)):
            limpos.append({"nome": item["nome"][:12], "pontos": pontos})
    return sorted(limpos, key=lambda r: r["pontos"], reverse=True)[:MAXIMO]


def salvar(lista, caminho):
    """Grava a lista no arquivo. Devolve False se não conseguir gravar."""
    try:
        with open(caminho, "w", encoding="utf-8") as arquivo:
            json.dump(lista, arquivo, ensure_ascii=False, indent=2)  # grava em JSON legível
        return True
    except OSError:                               # disco cheio, sem permissão etc.
        return False


def qualifica(lista, pontos):
    """True se a pontuação entra no top 5 (ainda há vaga ou supera a última)."""
    return len(lista) < MAXIMO or pontos > lista[-1]["pontos"]


def inserir(lista, nome, pontos):
    """Devolve uma nova lista com o registro incluído, ordenada e limitada a 5 itens."""
    nova = lista + [{"nome": nome, "pontos": pontos}]   # cria a lista com o novo registro
    return sorted(nova, key=lambda r: r["pontos"], reverse=True)[:MAXIMO]
