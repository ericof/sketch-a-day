"""Informações de um sketch: dimensões, título, tags e arquivos.

Não importa o py5 nem outro módulo do projeto.
"""

from dataclasses import dataclass
from datetime import date
from pathlib import Path

import ast


@dataclass
class SketchSize:
    """Dimensions of the sketch."""

    external: tuple[int, int]
    internal: tuple[int, int]

    @property
    def pos_interno(self) -> tuple[int, int]:
        """Posição interna do sketch."""
        x, y = self.internal
        x = (self.external[0] - x) // 2
        y = (self.external[1] - y) // 2
        return x, y

    @property
    def centro(self) -> tuple[int, int]:
        """Ponto central do sketch."""
        x, y = self.external
        x //= 2
        y //= 2
        return x, y

    @property
    def vertices_interno(
        self,
    ) -> tuple[
        tuple[int, int],
        tuple[int, int],
        tuple[int, int],
        tuple[int, int],
    ]:
        """Vértices da área interna."""
        x, y = self.internal
        x = (self.external[0] - x) // 2
        y = (self.external[1] - y) // 2
        vertices = (
            (x, y),
            (x + self.internal[0], y),
            (x + self.internal[0], y + self.internal[1]),
            (x, y + self.internal[1]),
        )
        return vertices


@dataclass
class SketchInfo:
    """Basic information about a sketch."""

    path: Path
    title: str
    description: str
    other_credits: str
    alt: str
    format: str
    tags: list[str]
    size: SketchSize

    @property
    def day(self) -> date:
        """Dia do Sketch."""
        parts = self.path.parent.name.split("_")
        parts.append(self.path.name)
        parts = [int("".join([char for char in i if char.isdigit()])) for i in parts]
        return date(*parts)

    @property
    def filename(self) -> str:
        """Nome do arquivo de imagem / vídeo."""
        return f"{self.day}.{self.format}"

    @property
    def filepath(self) -> Path:
        """Path para o arquivo."""
        path = self.path
        filename = self.filename
        return path / filename

    @property
    def exists(self) -> bool:
        """Confirma se arquivo existe."""
        return self.filepath.exists()


DIMENSOES = SketchSize(
    external=(1000, 1000),
    internal=(800, 800),
)


def info_for_sketch(__file: str, __doc: str | None) -> SketchInfo:
    """Extrai informações de um sketch a partir do seu __file__ e __doc__.

    :param __file: Caminho do arquivo do sketch (__file__).
    :param __doc: Docstring do módulo do sketch (__doc__).
    :returns: Informações do sketch.
    :raises ValueError: se o sketch não tiver docstring.
    """
    if __doc is None:
        raise ValueError(f"Sketch sem docstring: {__file}")
    doc_parts = __doc.split("\n")
    title, description, alt, other_credits, format_, tags = doc_parts[:6]
    other_credits = other_credits.replace("|", "\n")
    tags = tags.split(",")
    parent_folder = Path(__file).parent
    return SketchInfo(
        path=parent_folder,
        title=title,
        description=description,
        other_credits=other_credits,
        alt=alt,
        format=format_,
        tags=tags,
        size=DIMENSOES,
    )


def info_do_arquivo(arquivo: Path) -> SketchInfo:
    """Lê as informações de um sketch sem executar o arquivo.

    :param arquivo: caminho do ``__main__.py`` do sketch.
    :returns: informações do sketch.
    :raises ValueError: se o arquivo não tiver docstring.
    """
    doc = ast.get_docstring(ast.parse(arquivo.read_text()), clean=False)
    return info_for_sketch(str(arquivo), doc)
