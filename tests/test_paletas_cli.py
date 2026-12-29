from sketches.arte.cores import paletas
from sketches.gestao.cli import app
from sketches.gestao.paletas import busca_paletas
from typer.testing import CliRunner

import pytest


def test_lista_as_mesmas_paletas_dos_sketches():
    esperado = {*paletas.lista_paletas(), *paletas.lista_paletas("composta")}
    assert set(busca_paletas()) == esperado


def test_resumo_mostra_todas():
    resultado = CliRunner().invoke(app, ["palettes"])
    assert resultado.exit_code == 0
    assert all(nome in resultado.output for nome in busca_paletas())


@pytest.mark.parametrize(
    "filtro, esperado", [("AZUL-01", "#7EB7FF"), ("ouro", "#FFF6D5 / #006EFF")]
)
def test_filtro_mostra_os_codigos(filtro: str, esperado: str):
    resultado = CliRunner().invoke(app, ["palettes", filtro])
    assert resultado.exit_code == 0
    assert esperado in resultado.output


def test_filtro_sem_resultado_falha():
    resultado = CliRunner().invoke(app, ["palettes", "inexistente"])
    assert resultado.exit_code == 1
    assert "No palette matches" in resultado.output
