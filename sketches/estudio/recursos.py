"""Leitura dos arquivos de ``_resources`` e do cache de imagens."""

from pathlib import Path
from PIL import Image
from sketches import CACHE_DIR
from sketches import RESOURCES_DIR

import numpy as np
import py5


def caminho_arquivo(filename: str) -> Path:
    """Retorna caminho de arquivo de recurso.

    Levanta exceção se arquivo não existir.
    """
    path = RESOURCES_DIR / filename
    if not path.exists():
        raise FileNotFoundError()
    return path


def carrega_arquivo_texto(filename: str) -> str:
    """Carrega arquivo texto e retorna seu conteúdo."""
    path = caminho_arquivo(filename)
    return path.read_text()


def carrega_svg_forma(filename: str) -> py5.Py5Shape:
    """Carrega arquivo SVG e retorna como Py5Shape."""
    path = caminho_arquivo(filename)
    return py5.load_shape(str(path))


def carrega_imagem_cache(filename: str) -> py5.Py5Image | None:
    """Carrega imagem do cache e retorna caminho do arquivo."""
    path = CACHE_DIR / filename
    if not path.exists():
        return None
    return py5.load_image(path)


def carrega_imagem_recursos(filename: str) -> py5.Py5Image | None:
    """Carrega imagem dos recursos e retorna caminho do arquivo."""
    path = RESOURCES_DIR / filename
    if not path.exists():
        return None
    return py5.load_image(path)


def salva_imagem_cache(pg: py5.Py5Graphics, filename: str) -> Path:
    """Salva imagem em cache e retorna caminho do arquivo."""
    if not CACHE_DIR.exists():
        CACHE_DIR.mkdir()
    path = CACHE_DIR / filename
    img = pg.get_pixels()
    img.save(str(path))
    return path


def image_as_array(path: Path) -> np.ndarray:
    """Abre um arquivo de imagem e retorna como array NumPy.

    :param path: Caminho do arquivo de imagem.
    :returns: Array NumPy com os dados da imagem.
    """
    image = Image.open(path)
    return np.array(image)


def resource_image_as_array(filename: str) -> np.ndarray:
    """Abre uma imagem da pasta de recursos e retorna como array NumPy.

    :param filename: Nome do arquivo na pasta de recursos.
    :returns: Array NumPy com os dados da imagem.
    """
    path = RESOURCES_DIR / filename
    return image_as_array(path)
