"""Criação de células e grades de padrões."""

from . import base
from collections.abc import Iterable
from collections.abc import Iterator
from itertools import cycle
from random import choices


def cria_celulas(
    largura: float,
    altura: float,
    colunas: int,
    linhas: int,
    espacamentos: tuple[float, float],
    borda: base.Borda | None = None,
) -> list[base.Celula]:
    esp_x, esp_y = espacamentos
    celula_largura = (largura - (esp_x * (colunas - 1))) / colunas
    celula_altura = (altura - (esp_y * (linhas - 1))) / linhas
    celulas = []
    for idy in range(linhas):
        for idx in range(colunas):
            celula_x = (esp_x + celula_largura) * idx
            celula_y = (esp_y + celula_altura) * idy
            celula = base.Celula(
                celula_x, celula_y, celula_largura, celula_altura, idx, idy, borda
            )
            celulas.append(celula)
    return celulas


class GradeLinearPadroes:
    celulas: list[base.Celula]
    colecao: dict[str, base.Padrao]

    def __init__(
        self,
        largura: float,
        altura: float,
        colunas: int,
        linhas: int,
        espacamentos: tuple[float, float],
        colecao: Iterable[base.Padrao],
        padroes: Iterable[str] = (),
        borda: base.Borda | None = None,
    ):
        self.celulas = cria_celulas(
            largura, altura, colunas, linhas, espacamentos, borda
        )
        self.colecao = {p.nome: p for p in colecao}
        self._padroes = padroes

    @property
    def padroes(self) -> Iterator[base.Padrao]:
        padroes = self._padroes
        if not padroes:
            tamanho = len(self.celulas)
            padroes = choices(list(self.colecao), k=tamanho)  # noQA: S311
        lista_padroes = [self.colecao[p] for p in padroes]
        iterador = cycle(lista_padroes)
        return iterador
