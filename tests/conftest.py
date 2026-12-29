"""Fixtures: um projeto temporário, para não tocar nos sketches de verdade."""

from git import Repo
from pathlib import Path
from sketches.gestao import datas
from sketches.gestao import galeria
from sketches.gestao import repositorio

import pytest


@pytest.fixture
def projeto(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Path:
    """Repositório git vazio com README e as pastas do projeto."""
    pacote = tmp_path / "sketches"
    recursos = pacote / "_resources"
    recursos.mkdir(parents=True)
    readme = tmp_path / "README.md"
    readme.write_text(f"| Day |\n| -- |\n{galeria.PLACEHOLDER}\n\n### 2026\n")
    monkeypatch.setattr(datas, "DAILY_DIR", pacote / "daily")
    monkeypatch.setattr(galeria, "README", readme)
    monkeypatch.setattr(repositorio, "README", readme)
    monkeypatch.setattr(repositorio, "ROOT_DIR", pacote)
    monkeypatch.setattr(repositorio, "RESOURCES_DIR", recursos)
    monkeypatch.setattr(repositorio, "_run_linter", lambda: True)
    Repo.init(tmp_path)
    return tmp_path
