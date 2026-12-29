"""Galeria de sketches no README."""

from pathlib import Path
from sketches import ROOT_DIR
from sketches.info import SketchInfo

import re


README = ROOT_DIR.parent / "README.md"
PLACEHOLDER = "<!-- Next Item -->"


def _linha(info: SketchInfo, raiz: Path) -> str:
    """Linha da tabela para um sketch, com caminhos relativos ao README."""
    dia = f"{info.day:%Y-%m-%d}"
    path = info.path.relative_to(raiz)
    codigo = f"{path}/__main__.py"
    imagem = f"![{dia}]({path}/{info.filename})"
    return f"| [{dia}]({path}) | {info.description} | [{codigo}]({codigo}) | {imagem} |"


def update_readme(info: SketchInfo) -> Path:
    """Inclui o sketch na galeria ou atualiza a linha que ele já tem.

    :param info: Informações do sketch.
    :returns: Caminho do README.
    :raises ValueError: Se o README não tiver o marcador do próximo item.
    """
    text = README.read_text()
    linha = _linha(info, README.parent)
    existente = re.compile(rf"^\| \[{info.day:%Y-%m-%d}\]\(.*$", re.MULTILINE)
    if existente.search(text):
        text = existente.sub(lambda _: linha, text, count=1)
    elif PLACEHOLDER in text:
        text = text.replace(PLACEHOLDER, f"{linha}\n{PLACEHOLDER}", 1)
    else:
        raise ValueError(f"{README} has no {PLACEHOLDER!r} marker")
    README.write_text(text)
    return README
