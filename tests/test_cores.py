from collections import deque
from sketches.arte import cores
from sketches.arte.cores import paletas

import pytest


PRETO, BRANCO = "#000000", "#FFFFFF"


@pytest.mark.parametrize("nome", paletas.lista_paletas())
def test_paleta_gera_uma_cor_por_item(nome: str):
    assert len(paletas.gera_paleta(nome)) == len(paletas.obtem_paleta(nome).cores) > 0


@pytest.mark.parametrize("nome", paletas.lista_paletas("composta"))
def test_paleta_composta_gera_pares(nome: str):
    assert all(len(par) == 2 for par in paletas.gera_paleta_composta(nome))


def test_como_deque_nao_compartilha_estado():
    primeira = paletas.gera_paleta("brasil-01", como_deque=True)
    assert isinstance(primeira, deque)
    primeira.rotate()
    assert paletas.gera_paleta("brasil-01", como_deque=True) != primeira


def test_nome_errado_sugere_parecidos():
    with pytest.raises(ValueError, match="azul-01"):
        paletas.gera_paleta("azul-1")


def test_cor_invalida_e_recusada():
    with pytest.raises(ValueError, match="#12345"):
        paletas.Paleta("teste", ("#12345",))


@pytest.mark.parametrize("familia", ["azul", "verde"])
def test_tons_segue_a_receita_das_paletas(familia: str):
    esperado = [
        cor for n in ("02", "01") for cor in paletas.gera_paleta(f"{familia}-{n}")
    ]
    base = paletas.obtem_paleta(f"{familia}-02").cores[0]
    calculado = paletas.Paleta("teste", paletas.tons(base)).lista()
    assert len(calculado) == len(esperado)
    for cor_1, cor_2 in zip(calculado, esperado, strict=True):
        # As paletas foram anotadas à mão, com desvio de até 1 por canal.
        assert cores.extrai_rgb(cor_1) == pytest.approx(cores.extrai_rgb(cor_2), abs=1)


@pytest.mark.parametrize(
    "cor, hsb",
    [("#FF0000", (0, 100, 100)), ("00FF00", (120, 100, 100)), (PRETO, (0, 0, 0))],
)
def test_rgb_hex_to_hsb(cor: str, hsb: tuple[float, float, float]):
    assert cores.rgb_hex_to_hsb(cor) == pytest.approx(hsb)


def test_extrai_rgba():
    assert cores.extrai_rgba(0x80102030 - 2**32) == (16, 32, 48, 128)


@pytest.mark.parametrize(
    "t, esperado", [(-1, (0, 0, 0)), (0.5, (128, 128, 128)), (2, (255, 255, 255))]
)
def test_lerp_limita_e_interpola(t: float, esperado: tuple[int, int, int]):
    preto, branco = paletas.Paleta("teste", (PRETO, BRANCO)).lista()
    assert cores.extrai_rgb(cores.lerp_color_rgba(preto, branco, t)) == esperado
