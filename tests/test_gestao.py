from pathlib import Path
from sketches.gestao.cli import app
from sketches.gestao.criacao import create_new_sketch
from sketches.gestao.datas import sketch_info_for_day
from sketches.gestao.galeria import update_readme
from sketches.gestao.repositorio import commit_changes
from sketches.gestao.repositorio import last_commit_for_day
from typer.testing import CliRunner

import pytest


DIA_1 = "2027-01-01"
DIA_2 = "2027-01-02"


def test_cria_na_pasta_do_dia(projeto: Path):
    arquivo = create_new_sketch(DIA_1)
    assert arquivo == projeto / "sketches/daily/y2027_m01/d01/__main__.py"
    assert arquivo.read_text().startswith(f'"""{DIA_1}\n')


def test_cria_nao_sobrescreve(projeto: Path):
    arquivo = create_new_sketch(DIA_1)
    arquivo.write_text("trabalho do dia")
    with pytest.raises(FileExistsError):
        create_new_sketch(DIA_1)
    assert arquivo.read_text() == "trabalho do dia"


def test_cli_avisa_quando_o_dia_existe(projeto: Path):
    create_new_sketch(DIA_1)
    resultado = CliRunner().invoke(app, ["create", DIA_1])
    assert resultado.exit_code == 1
    assert "already exists" in resultado.output


def test_info_e_lida_sem_executar_o_sketch(projeto: Path):
    arquivo = create_new_sketch(DIA_1)
    arquivo.write_text(arquivo.read_text() + "\nraise RuntimeError\n")
    info = sketch_info_for_day(DIA_1)
    assert info.title == DIA_1
    assert info.tags == ["Sketch", "py5", "CreativeCoding"]
    assert info.filename == f"{DIA_1}.png"


def test_readme_nao_duplica_ao_republicar(projeto: Path):
    for dia in (DIA_1, DIA_2):
        create_new_sketch(dia)
        update_readme(sketch_info_for_day(dia))
    info = sketch_info_for_day(DIA_1)
    info.description = "Descrição nova"
    texto = update_readme(info).read_text()
    linhas = [linha for linha in texto.splitlines() if linha.startswith("| [2027")]
    assert len(linhas) == 2
    assert "Descrição nova" in linhas[0]
    assert DIA_2 in linhas[1]


def test_commit_inclui_o_recurso_usado(projeto: Path):
    for nome in ("fundo.jpg", "outra.jpg"):
        (projeto / "sketches/_resources" / nome).write_bytes(b"imagem")
    arquivo = create_new_sketch(DIA_1)
    arquivo.write_text(arquivo.read_text() + '\nFUNDO = "fundo.jpg"\n')
    commit = commit_changes(sketch_info_for_day(DIA_1))
    assert set(commit.stats.files) == {
        "README.md",
        "sketches/_resources/fundo.jpg",
        "sketches/daily/y2027_m01/d01/__main__.py",
    }


def test_ultimo_commit_e_o_do_proprio_dia(projeto: Path):
    commits = {}
    for dia in (DIA_1, DIA_2):
        create_new_sketch(dia)
        commits[dia] = commit_changes(sketch_info_for_day(dia))
    for dia, commit in commits.items():
        assert last_commit_for_day(dia) == commit
    assert last_commit_for_day("2027-01-03") is None
