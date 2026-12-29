from .. import base
from ._biblioteca import registra_padrao
from sketches.arte.formas.poligonos import gera_hexagono

import py5


@registra_padrao()
class HexagonoRaios(base.Padrao):
    categoria = "hexagonos"

    def padrao(self, pg: py5.Py5Graphics, cores: base.CoresPadrao) -> None:
        """Implementa padrão."""
        hexagono = gera_hexagono()
        hexagono.set_stroke_weight(self.traco)
        hexagono.set_stroke(cores.traco)
        hexagono.set_fill(False)
        passo = 0.75
        largura_max = self.largura * passo
        largura_min = 5
        largura = largura_max
        while largura > largura_min:
            y = -largura // 2
            pg.shape(hexagono, 0, y, largura, largura)
            largura *= passo


class HexagonoConcentricos(base.Padrao):
    categoria = "hexagonos"
    min_max: tuple[int, int] = (0, 1)

    def padrao(self, pg: py5.Py5Graphics, cores: base.CoresPadrao) -> None:
        """Implementa padrão."""
        hexagono = gera_hexagono()
        hexagono.set_stroke_weight(self.traco)
        hexagono.set_stroke(cores.traco)
        hexagono.set_fill(False)
        items = self.min_max[1] - self.min_max[0]
        largura_b = self.largura * 0.7
        passo = largura_b / items
        for idy in range(*self.min_max):
            largura = largura_b + (passo * idy)
            y = -largura // 2
            pg.shape(hexagono, 0, y, largura, largura)


@registra_padrao()
class HexagonoConcentricos3(HexagonoConcentricos):
    min_max: tuple[int, int] = (-1, 2)
