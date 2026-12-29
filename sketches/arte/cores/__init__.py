"""Conversão e interpolação de cores.

As funções leem os componentes direto do inteiro da cor (``0xAARRGGBB``).
Por isso não dependem do ``color_mode`` ativo nem de um sketch rodando.
"""

from functools import lru_cache

import colorsys
import py5


def rgb_hex_to_hsb(cor: str) -> tuple[float, float, float]:
    """Converte uma cor RGB hexadecimal em HSB.

    :param cor: Cor no formato hexadecimal ``rrggbb`` (com ou sem ``#`` inicial).
    :returns: Tupla ``(H, S, B)`` com matiz em [0, 360) e saturação/brilho em
        [0, 100].
    :raises ValueError: Se a string não tiver 6 dígitos hexadecimais.
    """
    cor = cor.removeprefix("#")
    if len(cor) != 6:
        raise ValueError("A cor deve estar no formato RGB (6 caracteres).")
    return rgb_to_hsb(int(cor[0:2], 16), int(cor[2:4], 16), int(cor[4:6], 16))


def rgb_to_hsb(r: float, g: float, b: float) -> tuple[float, float, float]:
    """Converte componentes RGB em HSB.

    :param r: Componente vermelho em [0, 255].
    :param g: Componente verde em [0, 255].
    :param b: Componente azul em [0, 255].
    :returns: Tupla ``(H, S, B)`` com matiz em [0, 360), saturação e brilho
        em [0, 100].
    """
    h, s, v = colorsys.rgb_to_hsv(r / 255, g / 255, b / 255)
    return h * 360, s * 100, v * 100


def extrai_rgb(cor: int) -> tuple[int, int, int]:
    """Extrai os componentes R, G e B de uma cor.

    :param cor: Cor do py5.
    :returns: Componentes em [0, 255], em qualquer ``color_mode``.
    """
    return (cor >> 16) & 0xFF, (cor >> 8) & 0xFF, cor & 0xFF


def extrai_rgba(cor: int) -> tuple[int, int, int, int]:
    """Extrai os componentes R, G, B e A de uma cor.

    :param cor: Cor do py5.
    :returns: Componentes em [0, 255], em qualquer ``color_mode``.
    """
    return *extrai_rgb(cor), (cor >> 24) & 0xFF


@lru_cache(maxsize=65_536)
def lerp_color_rgba(
    cor_1: int, cor_2: int, t: float, t_min_max: tuple[float, float] = (0, 1)
) -> int:
    """Calcula uma cor intermediária entre duas cores, interpolando RGBA.

    :param cor_1: Cor inicial, usada quando ``t`` está no mínimo.
    :param cor_2: Cor final, usada quando ``t`` está no máximo.
    :param t: Fator de interpolação, restringido a ``t_min_max``.
    :param t_min_max: Faixa ``(min, max)`` usada para limitar ``t``.
    :returns: Cor interpolada; a mesma em qualquer ``color_mode``.
    """
    minimo, maximo = t_min_max
    t = min(max(t, minimo), maximo)
    pares = zip(extrai_rgba(cor_1), extrai_rgba(cor_2), strict=True)
    # Faixas além de [0, 1] extrapolam; cada canal continua em [0, 255].
    canais = (min(max(round(a + (b - a) * t), 0), 255) for a, b in pares)
    # Em hexadecimal, py5.color ignora o color_mode.
    return py5.color("#" + "".join(f"{canal:02X}" for canal in canais))
