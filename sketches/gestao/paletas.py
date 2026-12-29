"""Exibição das paletas de cores no terminal.

Lê o arquivo TOML diretamente, porque :mod:`sketches.arte` importa o py5.
"""

from rich.console import Console
from rich.style import Style
from rich.table import Table
from rich.text import Text
from sketches import ROOT_DIR

import tomllib


ARQUIVO = ROOT_DIR / "arte" / "cores" / "paletas.toml"

Cor = str | list[str]
"""Uma cor em ``#RRGGBB`` ou, nas paletas compostas, um par delas."""


def busca_paletas(filtro: str = "") -> dict[str, dict]:
    """Busca paletas, simples e compostas, por parte do nome.

    :param filtro: trecho do nome, sem diferenciar maiúsculas; vazio para todas.
    :returns: dados de cada paleta (``cores`` e ``ref``), em ordem alfabética.
    """
    dados = tomllib.loads(ARQUIVO.read_text())
    paletas = dados["simples"] | dados["compostas"]
    nomes = sorted(paletas, key=str.lower)
    return {nome: paletas[nome] for nome in nomes if filtro.lower() in nome.lower()}


def _amostra(cor: Cor) -> Text:
    """Bloco com a cor; nos pares, uma em cima da outra."""
    if isinstance(cor, str):
        return Text("   ", Style(bgcolor=cor))
    return Text("▀▀▀", Style(color=cor[0], bgcolor=cor[1]))


def _resumo(paletas: dict[str, dict]) -> Table:
    """Tabela com uma linha por paleta."""
    tabela = Table(box=None, pad_edge=False)
    tabela.add_column("Palette", no_wrap=True)
    tabela.add_column("Colors", justify="right")
    tabela.add_column("")
    for nome, item in paletas.items():
        cores = Text.assemble(*(_amostra(cor) for cor in item["cores"]))
        tabela.add_row(nome, str(len(item["cores"])), cores)
    return tabela


def _codigos(cores: list[Cor]) -> Table:
    """Tabela com uma linha por cor: posição, amostra e código."""
    tabela = Table(box=None, pad_edge=False, show_header=False)
    for idx, cor in enumerate(cores):
        codigo = cor if isinstance(cor, str) else " / ".join(cor)
        tabela.add_row(str(idx), _amostra(cor), codigo)
    return tabela


def exibe_paletas(filtro: str = "", console: Console | None = None) -> int:
    """Exibe as paletas no terminal.

    Sem filtro, mostra um resumo de todas. Com filtro, detalha cada
    paleta encontrada, com os códigos das cores e a origem.

    :param filtro: trecho do nome da paleta.
    :param console: destino da saída; ``None`` para o terminal.
    :returns: quantidade de paletas exibidas.
    """
    console = console or Console()
    paletas = busca_paletas(filtro)
    if not filtro:
        console.print(_resumo(paletas))
    else:
        for nome, item in paletas.items():
            console.print(Text(nome, Style(bold=True)))
            if ref := item.get("ref"):
                console.print(Text(ref, Style(dim=True)), soft_wrap=True)
            console.print(_codigos(item["cores"]))
            console.print()
    return len(paletas)
