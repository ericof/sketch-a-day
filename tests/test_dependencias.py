"""As regras de importação entre os pacotes do projeto."""

from sketches import ROOT_DIR

import ast
import pytest
import subprocess
import sys


PERMITIDOS = {
    "gestao": {"info", "gestao"},
    "estudio": {"info", "estudio"},
    "arte": {"arte"},
}


def _importados(codigo: str) -> set[str]:
    """Módulos do projeto importados: ``sketches.arte.cores`` vira ``arte``."""
    nomes = set()
    for no in ast.walk(ast.parse(codigo)):
        if isinstance(no, ast.ImportFrom) and no.level == 0:
            modulo = no.module or ""
            if modulo == "sketches":
                nomes |= {a.name for a in no.names if a.name.islower()}
            elif modulo.startswith("sketches."):
                nomes.add(modulo.split(".")[1])
        elif isinstance(no, ast.Import):
            nomes |= {a.name.split(".")[1] for a in no.names if "sketches." in a.name}
    return nomes


@pytest.mark.parametrize("pacote", PERMITIDOS)
def test_pacote_respeita_as_camadas(pacote: str):
    arquivos = list((ROOT_DIR / pacote).rglob("*.py"))
    assert arquivos
    for arquivo in arquivos:
        proibidos = _importados(arquivo.read_text()) - PERMITIDOS[pacote]
        assert not proibidos, f"{arquivo.name} importa {proibidos}"


def test_cli_nao_carrega_o_py5():
    codigo = "import sys, sketches.gestao.cli; sys.exit('py5' in sys.modules)"
    assert subprocess.run([sys.executable, "-c", codigo]).returncode == 0  # noqa: S603
