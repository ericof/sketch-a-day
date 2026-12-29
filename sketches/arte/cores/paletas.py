"""Paletas de cores, lidas de ``paletas.toml``.

Para criar uma paleta, basta acrescentar uma tabela ao arquivo TOML.
"""

from collections import deque
from dataclasses import dataclass
from difflib import get_close_matches
from functools import cache
from pathlib import Path
from typing import Literal
from typing import overload

import py5
import re
import tomllib


ARQUIVO = Path(__file__).with_name("paletas.toml")

HEXADECIMAL = re.compile(r"#[0-9A-Fa-f]{6}")


def _valida(nome: str, cor: str) -> None:
    """Confere se uma cor está em ``#RRGGBB``.

    :param nome: nome da paleta, para a mensagem de erro.
    :param cor: cor a conferir.
    :raises ValueError: se o formato for outro.
    """
    if not HEXADECIMAL.fullmatch(cor):
        raise ValueError(f"Paleta {nome!r}: {cor!r} não está no formato #RRGGBB")


@dataclass(frozen=True)
class Paleta:
    """Sequência de cores com nome.

    :param nome: nome da paleta.
    :param cores: cores em ``#RRGGBB``.
    :param ref: origem da paleta.
    """

    nome: str
    cores: tuple[str, ...]
    ref: str = ""

    def __post_init__(self):
        for cor in self.cores:
            _valida(self.nome, cor)

    def lista(self) -> list[int]:
        """Cores do py5, na ordem da paleta."""
        return [py5.color(cor) for cor in self.cores]

    def deque(self) -> deque[int]:
        """Cores do py5 em um ``deque``, para usar com ``rotate``."""
        return deque(self.lista())


@dataclass(frozen=True)
class PaletaComposta:
    """Sequência de pares de cores com nome.

    :param nome: nome da paleta.
    :param cores: pares de cores em ``#RRGGBB``.
    :param ref: origem da paleta.
    """

    nome: str
    cores: tuple[tuple[str, str], ...]
    ref: str = ""

    def __post_init__(self):
        for par in self.cores:
            for cor in par:
                _valida(self.nome, cor)

    def lista(self) -> list[tuple[int, int]]:
        """Pares de cores do py5, na ordem da paleta."""
        return [(py5.color(cor_1), py5.color(cor_2)) for cor_1, cor_2 in self.cores]


@cache
def _simples() -> dict[str, Paleta]:
    """Paletas simples do arquivo, por nome."""
    dados = tomllib.loads(ARQUIVO.read_text())["simples"]
    return {
        nome: Paleta(nome, tuple(item["cores"]), item.get("ref", ""))
        for nome, item in dados.items()
    }


@cache
def _compostas() -> dict[str, PaletaComposta]:
    """Paletas compostas do arquivo, por nome."""
    dados = tomllib.loads(ARQUIVO.read_text())["compostas"]
    return {
        nome: PaletaComposta(
            nome, tuple((a, b) for a, b in item["cores"]), item.get("ref", "")
        )
        for nome, item in dados.items()
    }


def _busca[T](paletas: dict[str, T], nome: str) -> T:
    """Busca uma paleta pelo nome.

    :param paletas: paletas disponíveis.
    :param nome: nome procurado.
    :returns: a paleta.
    :raises ValueError: se o nome não existir; a mensagem sugere parecidos.
    """
    if nome in paletas:
        return paletas[nome]
    parecidas = get_close_matches(nome, paletas, n=3)
    dica = f" Parecidas: {', '.join(parecidas)}." if parecidas else ""
    raise ValueError(f"Paleta desconhecida: {nome!r}.{dica}")


def obtem_paleta(nome: str) -> Paleta:
    """Retorna uma paleta simples pelo nome.

    :param nome: nome da paleta.
    :returns: a paleta, com as cores em hexadecimal.
    :raises ValueError: se a paleta não existir.
    """
    return _busca(_simples(), nome)


def lista_paletas(tipo: Literal["simples", "composta"] = "simples") -> list[str]:
    """Retorna os nomes das paletas, em ordem alfabética.

    :param tipo: ``"simples"`` ou ``"composta"``.
    :returns: nomes das paletas.
    """
    return sorted(_compostas() if tipo == "composta" else _simples())


@overload
def gera_paleta(nome: str, como_deque: Literal[False] = False) -> list[int]: ...
@overload
def gera_paleta(nome: str, como_deque: Literal[True]) -> deque[int]: ...
def gera_paleta(nome: str, como_deque: bool = False) -> list[int] | deque[int]:
    """Retorna as cores do py5 de uma paleta simples.

    :param nome: nome da paleta.
    :param como_deque: se ``True``, retorna um ``deque``.
    :returns: cores da paleta; cada chamada cria uma coleção nova.
    :raises ValueError: se a paleta não existir.
    """
    paleta = obtem_paleta(nome)
    return paleta.deque() if como_deque else paleta.lista()


def gera_paleta_composta(nome: str) -> list[tuple[int, int]]:
    """Retorna os pares de cores do py5 de uma paleta composta.

    :param nome: nome da paleta.
    :returns: pares de cores da paleta.
    :raises ValueError: se a paleta não existir.
    """
    return _busca(_compostas(), nome).lista()


def tons(cor: str, passos: int = 10) -> tuple[str, ...]:
    """Calcula tons de uma cor, dela mesma até perto do branco.

    O branco puro não entra. É a receita das paletas ``azul`` e ``verde``:
    com 10 passos, os 5 primeiros tons formam a ``-02`` e os 5 últimos, a
    ``-01``.

    :param cor: cor inicial, em ``#RRGGBB``.
    :param passos: quantidade de tons.
    :returns: tons em ``#RRGGBB``, do mais saturado ao mais claro.
    :raises ValueError: se a cor não estiver em ``#RRGGBB``.
    """
    _valida("tons", cor)
    base = [int(cor[i : i + 2], 16) for i in (1, 3, 5)]
    resultado = []
    for passo in range(passos):
        t = passo / (passos + 1)
        canais = (round(canal + (255 - canal) * t) for canal in base)
        resultado.append("#" + "".join(f"{canal:02X}" for canal in canais))
    return tuple(resultado)
