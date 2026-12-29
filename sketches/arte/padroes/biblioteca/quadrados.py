from .. import base
from ._biblioteca import registra_padrao

import py5


@registra_padrao()
class QuadradoCentro(base.Padrao):
    categoria = "quadrados"

    def padrao(self, pg: py5.Py5Graphics, cores: base.CoresPadrao) -> None:
        """Implementa padrão."""
        pg.stroke_weight(self.traco)
        pg.rect_mode(py5.CENTER)
        largura = self.largura // 2
        pg.rect(0, 0, largura, largura)


@registra_padrao()
class QuadradoCanto(base.Padrao):
    categoria = "quadrados"

    def padrao(self, pg: py5.Py5Graphics, cores: base.CoresPadrao) -> None:
        """Implementa padrão."""
        pg.stroke_weight(self.traco)
        pg.rect_mode(py5.CORNER)
        largura = self.largura // 2
        pg.rect(-largura, -largura, largura, largura)


@registra_padrao()
class QuadradoCantos(base.Padrao):
    categoria = "quadrados"

    def padrao(self, pg: py5.Py5Graphics, cores: base.CoresPadrao) -> None:
        """Implementa padrão."""
        pg.stroke_weight(self.traco)
        pg.rect_mode(py5.CORNER)
        largura = self.largura // 2
        pg.rect(-largura, -largura, largura, largura)
        pg.rect(largura, largura, -largura, -largura)


@registra_padrao()
class QuadradoMetade(base.Padrao):
    categoria = "quadrados"

    def padrao(self, pg: py5.Py5Graphics, cores: base.CoresPadrao) -> None:
        """Implementa padrão."""
        pg.stroke_weight(self.traco)
        pg.rect_mode(py5.CORNER)
        largura = self.largura // 2
        pg.rect(-largura, -largura, largura, self.largura)


@registra_padrao()
class QuadradoTotal(base.Padrao):
    categoria = "quadrados"

    def padrao(self, pg: py5.Py5Graphics, cores: base.CoresPadrao) -> None:
        """Implementa padrão."""
        largura = self.largura // 2
        pg.rect_mode(py5.CORNER)
        with py5.push():
            pg.stroke_weight(self.traco)
            pg.rect(-largura, -largura, self.largura, self.largura)


@registra_padrao()
class QuadradoVazio(base.Padrao):
    categoria = "quadrados"

    def padrao(self, pg: py5.Py5Graphics, cores: base.CoresPadrao) -> None:
        """Implementa padrão."""
        pass


@registra_padrao()
class QuadradoRaios(base.Padrao):
    categoria = "quadrados"

    def padrao(self, pg: py5.Py5Graphics, cores: base.CoresPadrao) -> None:
        """Implementa padrão."""
        pg.stroke_weight(self.traco)
        pg.rect_mode(py5.CENTER)
        passo = 0.75
        largura_max = self.largura * passo
        largura_min = 5
        largura = largura_max
        with py5.push():
            pg.no_fill()
            while largura > largura_min:
                pg.rect(0, 0, largura, largura)
                largura *= passo


@registra_padrao()
class Quadrado3Raios(base.Padrao):
    categoria = "quadrados"

    def padrao(self, pg: py5.Py5Graphics, cores: base.CoresPadrao) -> None:
        """Implementa padrão."""
        pg.stroke_weight(self.traco)
        pg.rect_mode(py5.CENTER)
        limite = 0.75
        largura_max = self.largura * limite
        largura_min = 5
        meio = (largura_max - largura_min) / 2 + largura_min
        larguras = [largura_max, meio, largura_min]
        with py5.push():
            pg.no_fill()
            for largura in larguras:
                pg.rect(0, 0, largura, largura)
