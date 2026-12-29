"""Paletas de cores."""

from collections import deque
from dataclasses import dataclass
from typing import Literal
from typing import overload

import py5


@dataclass
class Paleta:
    nome: str
    cores: list[str] | list[tuple[int, int, int]]
    tipo: int = py5.HSB
    ref: str = ""


@dataclass
class PaletaComposta:
    nome: str
    cores: (
        list[tuple[str, str]] | list[tuple[tuple[int, int, int], tuple[int, int, int]]]
    )
    tipo: int = py5.HSB
    ref: str = ""


PALETAS = {
    "laranja": Paleta(
        "laranja",
        [
            "#D24E01",
            "#DC6601",
            "#E27602",
            "#E88504",
            "#EC9005",
            "#EE9F27",
            "#F1B04C",
            "#F5C77E",
            "#F9DDB1",
        ],
        py5.RGB,
        "https://www.pinterest.com/pin/orange-color-palette--70437486736390/",
    ),
    "mondrian": Paleta(
        "mondrian",
        [
            "#F7D744",
            "#D0341E",
            "#D0341E",
            "#120D2D",
            "#425AC6",
            "#CAC9D1",
        ],
        py5.RGB,
        "https://www.colourlovers.com/palette/3991914/Mondrians_Crayons",
    ),
    "azul": Paleta(
        "azul",
        [
            "#0077B6",
            "#0096C7",
            "#00B4D8",
            "#023E8A",
            "#03045E",
            "#48CAE4",
            "#90E0EF",
            "#ADE8F4",
            "#CAF0F8",
        ],
        py5.RGB,
        "https://www.pinterest.com/pin/5136987069455448/",
    ),
    "mandarin-redux": Paleta(
        "mandarin-redux",
        [
            "#F6724B",
            "#F87A4E",
            "#FA8251",
            "#FC8A55",
            "#D77653",
            "#B36252",
            "#8F4E51",
            "#6D454E",
            "#4C3C4B",
            "#2B3349",
            "#283651",
            "#25395A",
            "#223C63",
        ],
        py5.RGB,
        "Extrrapolation of mandarin",
    ),
    "sunset-ocean": Paleta(
        "sunset-ocean",
        [
            "#F89999",
            "#DC8F9D",
            "#C086A1",
            "#A57DA5",
            "#8973A9",
            "#6E6AAD",
            "#5261B1",
            "#3757B5",
            "#1B4EB9",
            "#0045BE",
        ],
        py5.RGB,
        "Gradient from #F89999 to #0045BE",
    ),
    "DJ1": Paleta(
        "DJ1",
        [
            "#A1C8D9",
            "#21617D",
            "#000405",
            "#2A784C",
            "#52C491",
            "#A1C8D9",
            "#21617D",
            "#000405",
        ],
        py5.RGB,
        "https://www.colourlovers.com/palette/4962911/DJ_1",
    ),
    "Navy-Orange": Paleta(
        "Navy-Orange",
        [
            "#FFB300",
            "#FFD700",
            "#00B2D0",
            "#00879E",
            "#003092",
            "#FFB300",
            "#FFD700",
            "#00B2D0",
        ],
        py5.RGB,
        "https://www.colourlovers.com/palette/4962954/navy_orange",
    ),
    "Colerful": Paleta(
        "Colerful",
        [
            "#7EC0E0",
            "#1C8EAF",
            "#032035",
            "#FDAA08",
            "#F87109",
        ],
        py5.RGB,
        "Reuso de paleta de sketches antigos",
    ),
    "Warhol": Paleta(
        "Warhol",
        [
            "#FF007F",  # Hot Pink (Background)
            "#007FFF",  # Electric Blue (Foreground)
            "#FFFF33",  # Bright Yellow (Background)
            "#00FFFF",  # Cyan (Foreground)
            "#40E0D0",  # Turquoise (Background)
            "#FF1744",  # Deep Red (Foreground)
            "#FF6F00",  # Vivid Orange (Background)
            "#008080",  # Teal (Foreground)
            "#32CD32",  # Lime Green (Background)
            "#FF00FF",  # Magenta (Foreground)
            "#800080",  # Deep Purple (Background)
            "#FFFF00",  # Neon Yellow (Foreground)
            "#FF0000",  # Bright Red (Background)
            "#87CEEB",  # Sky Blue (Foreground)
            "#39FF14",  # Neon Green (Background)
            "#FF69B4",  # Hot Pink (Foreground)
        ],
        py5.RGB,
        "Andy Warhol's Marilyn Monroe",
    ),
    "oliver-13": Paleta(
        "oliver-13",
        [
            "#FFFFFF",  # White
            "#FFFBEA",  # Soft Cream
            "#FFF6D5",  # Light Ivory
            "#FFF0BF",  # Warm Ivory
            "#FFEAA9",  # Pale Gold
            "#FFE493",  # Light Goldenrod
            "#FFDE7D",  # Golden Haze
            "#FFD866",  # Dandelion
            "#FFD250",  # Golden Yellow
            "#FFCC3A",  # Amber Glow
            "#FFC624",  # Amber
            "#FFB800",  # Honey Gold
            "#FF9600",  # Deep Gold
            "#FF7A00",  # Rich Gold
        ],
        py5.RGB,
        "Paleta de 13 tons de amarelo",
    ),
    "maria-12": Paleta(
        "maria-12",
        [
            "#FFFFFF",  # White
            "#EAF3FF",  # Very Pale Blue
            "#D4E7FF",  # Pale Sky Blue
            "#BFDBFF",  # Light Baby Blue
            "#A9CFFF",  # Soft Ice Blue
            "#94C3FF",  # Powder Blue
            "#7EB7FF",  # Sky Blue
            "#69AAFF",  # Light Azure
            "#539EFF",  # Dodger Blue
            "#3E92FF",  # Bright Cornflower
            "#2886FF",  # Vivid Blue
            "#137AFF",  # Royal Blue
            "#006EFF",  # Strong Blue
        ],
        py5.RGB,
        "Paleta de 13 tons de amarelo",
    ),
    "brasil-01": Paleta(
        "brasil-01",
        [
            "#009739",  # Green (Ordem e Progresso background)
            "#FFCC29",  # Yellow (diamond shape)
            "#002776",  # Blue (globe with stars)
            "#FFFFFF",  # White (stars and band)
        ],
        py5.RGB,
        "Paleta com as cores da bandeira do Brasil",
    ),
    "brasil-02": Paleta(
        "brasil-02",
        [
            "#FFCC29",  # Yellow (diamond shape)
            "#002776",  # Blue (globe with stars)
        ],
        py5.RGB,
        "Paleta com as cores da bandeira do Brasil",
    ),
    "brasil-03": Paleta(
        "brasil-03",
        [
            "#009739",  # Green (Ordem e Progresso background)
            "#FFCC29",  # Yellow (diamond shape)
            "#002776",  # Blue (globe with stars)
        ],
        py5.RGB,
        "Paleta com as cores da bandeira do Brasil",
    ),
    "franca-01": Paleta(
        "franca-01",
        [
            "#0055A4",  # Blue (left stripe)
            "#FFFFFF",  # White (middle stripe)
            "#EF4135",  # Red (right stripe)
        ],
        py5.RGB,
        "Paleta com as cores da bandeira da França",
    ),
    "italia-01": Paleta(
        "italia-01",
        [
            "#009246",  # Green (left stripe)
            "#FFFFFF",  # White (middle stripe)
            "#CE2B37",  # Red (right stripe)
        ],
        py5.RGB,
        "Paleta com as cores da bandeira da Itália",
    ),
    "basco-01": Paleta(
        "basco-01",
        [
            "#D52B1E",  # Red (background of the flag)
            "#007A33",  # Green (St. Andrew's cross)
            "#FFFFFF",  # White (cross)
        ],
        py5.RGB,
        "Paleta com as cores da bandeira do País Basco",
    ),
    "laranja-01": Paleta(
        "laranja-01",
        [
            "#FFD67B",  # Mellow Gold
            "#FFD068",  # Dandelion
            "#FFCA55",  # Mustard Yellow
            "#FFC342",  # Amber Glow
            "#FFBD2F",  # Amber
            "#FFB61C",  # Goldenrod
            "#FFA80A",  # Golden Honey
            "#FF9600",  # Deep Gold
            "#FF8300",  # Tangerine
            "#FF7000",  # Rich Orange
            "#FF5D00",  # Deep Orange
            "#FF4900",  # Vivid Orange
            "#FF3500",  # Burnt Orange
        ],
        py5.RGB,
        "Paleta com tonalidades de laranja",
    ),
    "laranja-02": Paleta(
        "laranja-02",
        [
            "#FF9600",  # Deep Gold
            "#FF8C00",  # Warm Gold
            "#FF8800",  # Golden Tangerine
            "#FF8400",  # Tangerine-leaning Gold
            "#FF8300",  # Tangerine
            "#FF7F00",  # Bright Tangerine
            "#FF7B00",  # Bold Orange
            "#FF7700",  # Mid Orange
            "#FF7300",  # Strong Orange
            "#FF7000",  # Rich Orange
        ],
        py5.RGB,
        "Paleta com tonalidades de laranja",
    ),
    "tons-azul-01": Paleta(
        "tons-azul-01",
        [
            "#3757B5",  # Soft Cobalt
            "#2F53B6",  # Slightly deeper cobalt
            "#2750B7",  # In-between cobalt
            "#214DB8",  # Nearly base blue
            "#1B4EB9",  # Primary Blue
            "#174ABA",  # Slightly richer blue
            "#1247BB",  # Bold royal blue
            "#0C45BC",  # Deeper
            "#0643BD",  # Even deeper blue
            "#0045BE",  # Deep Royal Blue
        ],
        py5.RGB,
        "Paleta com tonalidades de azul",
    ),
    "pycon-colombia-2025": Paleta(
        "pycon-colombia-2025",
        [
            "#FFA1D1",  # Pale Magenta
            "#FF8AC6",  # Light Hot Pink
            "#F773B8",  # Tinted Base
            "#F65CAD",  # Slightly lighter than base
            "#F445A2",  # Close to base
            "#F137A6",  # Base Color
            "#DB3296",  # Slightly darker
            "#C52D87",  # Rich Magenta
            "#AF2977",  # Plum-like shade
            "#9A2468",  # Deep Magenta
            "#851F58",  # Darker Mauve
        ],
        py5.RGB,
        "Paleta de cores para a PyCon Colombia 2025",
    ),
    "bright-colors": Paleta(
        "bright-colors",
        [
            "#FF4C4C",  # Bright Red
            "#00FFCC",  # Bright Turquoise
            "#FF9900",  # Vivid Orange
            "#3366FF",  # Bright Blue
            "#FFD700",  # Bright Yellow
            "#9933FF",  # Vivid Violet
            "#00CC66",  # Bright Green
            "#FF33CC",  # Neon Pink
            "#00CFFF",  # Electric Cyan
            "#FF66B2",  # Hot Pink
        ],
        py5.RGB,
    ),
    "pastel": Paleta(
        "pastel",
        [
            "#B85858",  # Muted Red
            "#C2854B",  # Earthy Orange
            "#D1B85A",  # Soft Gold
            "#7CA982",  # Dusty Green
            "#6AA8A2",  # Faded Teal
            "#5F84B4",  # Washed Blue
            "#8476B9",  # Muted Violet
            "#B06CA8",  # Dusty Purple-Pink
            "#C78096",  # Rose Mauve
            "#A9A88F",  # Olive Gray
        ],
        py5.RGB,
    ),
    "bege-01": Paleta(
        "bege-01",
        [
            "#F7D897",
            "#F9E1A7",
            "#FBE9B7",
            "#FDF1C7",
            "#FFF9D7",
        ],
        py5.RGB,
    ),
    "bege-02": Paleta(
        "bege-02",
        [
            "#A66A2C",
            "#B17534",
            "#BB803B",
            "#C58B43",
            "#CF964B",
            "#D9A153",
        ],
        py5.RGB,
    ),
    "azul-01": Paleta(
        "azul-01",
        [
            "#7EB7FF",
            "#94C3FF",
            "#A9CFFF",
            "#BFDBFF",
            "#D4E7FF",
        ],
        py5.RGB,
    ),
    "azul-02": Paleta(
        "azul-02",
        [
            "#137AFF",
            "#2886FF",
            "#3E92FF",
            "#539EFF",
            "#69AAFF",
        ],
        py5.RGB,
    ),
    "verde-01": Paleta(
        "verde-01",
        [
            "#7EFFB7",
            "#94FFC3",
            "#A9FFCF",
            "#BFFFDB",
            "#D4FFE7",
        ],
        py5.RGB,
    ),
    "verde-02": Paleta(
        "verde-02",
        [
            "#13FF7A",
            "#28FF86",
            "#3EFF92",
            "#53FF9E",
            "#69FFAA",
        ],
        py5.RGB,
    ),
    "Okazz-230905a": Paleta(
        "Okazz-230905a",
        [
            "#235789",
            "#c1292e",
            "#f1d302",
            "#ffffff",
            "#d67ab1",
            "#ff8c42",
            "#81c14b",
            "#2e933c",
            "#e4572e",
            "#17bebb",
        ],
    ),
    "south-africa": Paleta(
        "south-africa",
        [
            "#007749",  # Green
            "#FFB612",  # Gold / Yellow
            "#000000",  # Black
            "#DE3831",  # Red
            "#002395",  # Blue
            "#FFFFFF",  # White
        ],
    ),
    "op-2363803": Paleta(
        "op-2363803",
        ["#f71735", "#067bc2", "#FFC247", "#3BD89F", "#81cfe5", "#f654a9", "#2F0A30"],
    ),
    "op-1726494-01": Paleta(
        "op-1726494-01",
        ["#0e131f", "#38405f", "#59546c", "#8b939c", "#ff0035"],
    ),
    "op-1726494-02": Paleta(
        "op-1726494-01",
        ["#5aa9e6", "#7fc8f8", "#f9f9f9", "#ffe45e", "#ff6392"],
    ),
    "op-1726494-03": Paleta(
        "op-1726494-01",
        ["#171738", "#2e1760", "#3423a6", "#7180b9", "#dff3e4"],
    ),
    "op-1726494-04": Paleta(
        "op-1726494-01",
        ["#cae509", "#81cfe5", "#15b097", "#d1603d", "#f40076"],
    ),
    "op-1726494-05": Paleta(
        "op-1726494-01",
        ["#efefef", "#3454d1", "#34d1bf", "#070707", "#d1345b"],
    ),
    "op-1726494-06": Paleta(
        "op-1726494-01",
        ["#12355b", "#420039", "#d72638", "#ffffff", "#ff570a"],
    ),
    "op-1726494-07": Paleta(
        "op-1726494-01",
        ["#fcfcfc", "#f7567c", "#fffae3", "#99e1d9", "#5d576b"],
    ),
    "op-1726494-08": Paleta(
        "op-1726494-01",
        ["#f78e2c", "#fdd903", "#cae509", "#81cfe5", "#15b097"],
    ),
    "op-1307209": Paleta(
        "op-1307209",
        ["#F85A3E", "#29339B", "#B7990D", "#44001A", "#51A3A3"],
    ),
    "msx1": Paleta(
        "msx1",
        [
            "#000000",
            "#010101",
            "#3eb849",
            "#74d07d",
            "#5955e0",
            "#8076f1",
            "#b95e51",
            "#65dbef",
            "#db6559",
            "#ff897d",
            "#ccc35e",
            "#ded087",
            "#3aa241",
            "#b766b5",
            "#cccccc",
            "#ffffff",
        ],
    ),
    "orange-blau": Paleta(
        "orange-blau",
        ["#7ec0e0", "#1c8eaf", "#032035", "#fdaa08", "#f87109"],
    ),
}


def lista_paletas(tipo: str = "simples") -> list[str]:
    """Retorna lista de nomes de paletas."""
    if tipo == "composta":
        paletas = sorted(PALETAS_COMPOSTAS.keys())
    else:
        paletas = sorted(PALETAS.keys())
    return paletas


@overload
def gera_paleta(nome: str, como_deque: Literal[False] = False) -> list[int]: ...
@overload
def gera_paleta(nome: str, como_deque: Literal[True]) -> deque[int]: ...
def gera_paleta(nome, como_deque=False):
    """Retorna lista de cores a partir da paleta escolhida."""
    if (paleta := PALETAS.get(nome)) is None:
        raise ValueError("Paleta desconhecida")
    resultado = []
    for cor in paleta.cores:
        if isinstance(cor, str):
            resultado.append(py5.color(cor))
        else:
            resultado.append(py5.color(*cor))
    return deque(resultado) if como_deque else resultado


PALETAS_COMPOSTAS = {
    "ouro-azul": PaletaComposta(
        "ouro-azul",
        [
            ("#FFF6D5", "#006EFF"),
            ("#FFF0BF", "#137AFF"),
            ("#FFEAA9", "#2886FF"),
            ("#FFE493", "#3E92FF"),
            ("#FFDE7D", "#539EFF"),
            ("#FFD866", "#69AAFF"),
            ("#FFD250", "#7EB7FF"),
            ("#FFCC3A", "#94C3FF"),
            ("#FFC624", "#A9CFFF"),
            ("#FFB800", "#BFDBFF"),
            ("#FF9600", "#D4E7FF"),
            ("#FF7A00", "#EAF3FF"),
        ],
        py5.RGB,
        "Paleta de tons de amarelo e azul",
    ),
}


def gera_paleta_composta(
    nome: str, como_deque: bool = False
) -> list[tuple[py5.Py5Color, py5.Py5Color]] | deque[tuple[py5.Py5Color, py5.Py5Color]]:
    """Retorna cores a partir de paleta escolhida."""
    if (paleta := PALETAS_COMPOSTAS.get(nome)) is None:
        raise ValueError("Paleta desconhecida")
    resultado = []
    for cor1, cor2 in paleta.cores:
        if isinstance(cor1, str) and isinstance(cor2, str):
            resultado.append((py5.color(cor1), py5.color(cor2)))
        elif isinstance(cor1, tuple) and isinstance(cor2, tuple):
            resultado.append((py5.color(*cor1), py5.color(*cor2)))
        else:
            raise ValueError("Cores mal formadas na paleta composta")
    return deque(resultado) if como_deque else resultado


__all__ = ["gera_paleta", "gera_paleta_composta", "lista_paletas"]
