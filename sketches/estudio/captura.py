"""Salva o desenho em arquivo: imagem final e quadros de animação."""

from pathlib import Path
from PIL import Image
from sketches.estudio.painel import LARGURA_PAINEL
from sketches.info import DIMENSOES
from sketches.info import SketchInfo

import py5
import tempfile


def save_sketch_image(sketch: SketchInfo):
    img_path = sketch.path / f"{sketch.day}.{sketch.format}"
    img = py5.get_pixels()
    img.save(img_path)


def salva_desenho(sketch: SketchInfo):
    """Salva só o painel do desenho, sem o painel de teclas.

    O arquivo tem sempre ``DIMENSOES.external`` pixels. ``get_pixels`` lê
    pixels físicos: numa tela Retina, com densidade 2, o recorte tem o
    dobro do lado e é reduzido pela média antes de salvar.

    :param sketch: informações do sketch; definem caminho e formato.
    """
    largura, altura = DIMENSOES.external
    densidade = py5.pixel_width // py5.width
    recorte = py5.get_pixels(
        LARGURA_PAINEL * densidade, 0, largura * densidade, altura * densidade
    )
    recorte.load_np_pixels()
    # np_pixels é ARGB; o PNG leva só RGB.
    imagem = Image.fromarray(recorte.np_pixels[:, :, 1:]).reduce(densidade)
    imagem.save(sketch.path / f"{sketch.day}.{sketch.format}")


def tmp_path() -> Path:
    """Cria e retorna o caminho de um diretório temporário.

    :returns: Caminho do diretório temporário criado.
    """
    return Path(tempfile.mkdtemp())


def save_frame(tmp_path: Path, img_name: str, frame: int) -> Path:
    """Salva o frame atual do py5 como imagem PNG.

    :param tmp_path: Diretório temporário para salvar o frame.
    :param img_name: Nome base do arquivo de imagem.
    :param frame: Número do frame.
    :returns: Caminho do arquivo PNG salvo.
    """
    path = tmp_path / f"{img_name}_{frame:03d}.png"
    py5.save_frame(path)
    return path
