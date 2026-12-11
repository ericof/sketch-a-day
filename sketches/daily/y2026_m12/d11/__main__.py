"""2026-12-11
Ondas 11
Ondas fluídas e cores suaves.
ericof.com|https://openprocessing.org/sketch/2687965
png
Sketch,py5,CreativeCoding
"""

from dataclasses import dataclass
from sketches.utils.draw import canvas
from sketches.utils.draw.cores.paletas import gera_paleta
from sketches.utils.helpers import sketches as helpers

import numpy as np
import py5


sketch = helpers.info_for_sketch(__file__, __doc__)

cores_escuras = gera_paleta("azul-02")
cores_claras = gera_paleta("azul-01")
cores_fundo = gera_paleta("orange-blau")

SEP_MIN_MAX = (1.6, 2.25)
ESPALHAMENTO_MIN_MAX = (0.5, 3.0)
"""Com ``sep`` em SEP_MIN_MAX, mantém ``t`` abaixo de 5 (atenuação positiva)."""
ALTURA_MIN_MAX = (0.2, 3.0)
CAMADAS = (12, 40)
BUFFER_MIN_MAX = (100, 400)


LARGURA_ONDA = helpers.DIMENSOES.internal[0] + 200
"""Período horizontal: cada período de passos forma uma onda fechada."""

N_ONDAS = 7
"""Ondas sobrepostas em cada camada; cada uma começa um período depois."""

LOCAIS = np.arange(-100, LARGURA_ONDA + 40, dtype=float)
"""Passos de uma onda, além do período nos dois lados.

A animação move as extremidades da crista; sem essa folga, a onda termina
dentro do quadro e o fechamento vira um degrau horizontal.
"""


@dataclass
class Settings:
    frame_rate: int
    cores_escuras: list[int]
    cores_claras: list[int]
    cores_fundo: list[int]
    cor_fundo: int
    cor_borda: int
    sep: float
    camadas: int
    buffer: int
    espalhamento: float
    altura: float
    direcao: int
    largura_onda: int
    n_ondas: int
    locais: np.ndarray
    desenha_fundo: bool


settings = Settings(
    cores_escuras=cores_escuras,
    cores_claras=cores_claras,
    cores_fundo=cores_fundo,
    cor_fundo=py5.random_choice(cores_fundo),
    cor_borda=py5.color("#FFFFFF"),
    frame_rate=60,
    sep=py5.random(*SEP_MIN_MAX),
    camadas=py5.random_int(*CAMADAS),
    buffer=py5.random_int(*BUFFER_MIN_MAX),
    espalhamento=2.5,
    altura=1.0,
    direcao=-1,
    largura_onda=LARGURA_ONDA,
    n_ondas=N_ONDAS,
    locais=LOCAIS,
    desenha_fundo=True,
)


def inicializa():
    global settings
    settings.cor_fundo = py5.random_choice(settings.cores_fundo)
    settings.cor_borda = py5.color("#FFFFFF")
    settings.sep = py5.random(*SEP_MIN_MAX)
    settings.camadas = py5.random_int(*CAMADAS)
    settings.buffer = py5.random_int(*BUFFER_MIN_MAX)
    settings.espalhamento = 2.5
    settings.altura = 1.0


def setup():
    py5.size(*helpers.DIMENSOES.external, py5.P3D)
    inicializa()
    py5.frame_rate(settings.frame_rate)


def desenha_fundo(largura, altura):
    with py5.push():
        py5.fill(settings.cor_fundo)
        py5.no_stroke()
        py5.rect(0, 0, largura, altura)


def desenha_borda(largura, altura):
    with py5.push():
        py5.no_fill()
        py5.stroke(settings.cor_borda)
        py5.stroke_weight(10)
        py5.rect(0, 0, largura, altura)


def calcula_onda(
    onda: int, offset_t: float, frame: int, altura: int
) -> tuple[np.ndarray, np.ndarray]:
    """Deforma os pontos de uma onda com ondulações sobrepostas.

    Cada ponto passa por ondulações de tamanho crescente (fator 1/0,6) até o
    limite do seu instante ``t``; os pontos que já chegaram ao limite ficam
    parados enquanto os outros continuam. O instante cresce ao longo da
    camada, então a segunda onda começa onde a primeira terminou.

    :param onda: índice da onda dentro da camada.
    :param offset_t: deslocamento de tempo da camada.
    :param frame: frame atual, já multiplicado pela direção.
    :param altura: altura da área interna.
    :returns: coordenadas ``x`` e ``y`` de cada ponto.
    """
    largura_onda = settings.largura_onda
    passos = onda * largura_onda + settings.locais
    t = passos / LARGURA_ONDA / 3 / settings.sep + offset_t
    j = largura_onda / 4 + settings.locais
    x = j.copy()
    y = np.zeros_like(j)
    atenuacao = 1 - t / 5
    tamanho = 5 / atenuacao
    limite = largura_onda / 5 / atenuacao
    ativo = tamanho < limite
    while ativo.any():
        a = ((x / tamanho + t + frame * 0.05) % 1) * tamanho - tamanho / 2
        deforma = (1 - (a * a) / (tamanho * tamanho) * 4) * settings.direcao
        c = py5.cos(deforma)
        s = py5.sin(deforma)
        x = np.where(ativo, x + a * c + y * s - a - 20, x)
        y = np.where(ativo, y * c - a * s, y)
        tamanho = np.where(ativo, tamanho / 0.6, tamanho)
        ativo = tamanho < limite
    # A altura escala só o deslocamento vertical da crista, não a linha de base
    y = y * settings.altura
    return x - largura_onda / 7, y + tamanho + 5000 / j - altura / 4


def cor_da_onda(paleta: list, onda: int, k: int) -> int:
    """Escolhe, por ruído, a cor de uma onda dentro da paleta da camada.

    :param paleta: cores da camada.
    :param onda: índice da onda dentro da camada.
    :param k: índice da camada.
    :returns: cor da onda.
    """
    n = py5.noise(onda * 0.75, k * 0.75)
    indice = min(int(float(n) * len(paleta)), len(paleta) - 1)
    return py5.color(paleta[indice])


def desenha_camada(largura: int, altura: int, k: int, frame: int):
    """Desenha as ondas de uma camada, cada uma como forma fechada até a base.

    :param largura: largura da área interna.
    :param altura: altura da área interna.
    :param k: índice da camada; as de cima são mais opacas e mais grossas.
    :param frame: frame atual, já multiplicado pela direção.
    """
    offset_t = k * settings.espalhamento / max(settings.camadas - 1, 1)
    paleta = cores_escuras if k % 2 else cores_claras
    alfa = 50 + 205 * k / max(settings.camadas - 1, 1)
    buffer = settings.buffer
    py5.stroke_weight(0.5 + 0.1 * k)
    for onda in range(N_ONDAS):
        x, y = calcula_onda(onda, offset_t, frame, altura)
        cor = cor_da_onda(paleta, onda, k)
        pontos = np.column_stack((x, y))
        # Preenchimento fechado até a base, sem contorno nos lados de fechamento
        with py5.push_style():
            py5.no_stroke()
            py5.fill(cor, alfa)
            with py5.begin_closed_shape():
                py5.vertex(-buffer, float(y[0]))
                py5.vertices(pontos)
                py5.vertex(largura + buffer, float(y[-1]))
                py5.vertex(largura + buffer, altura + buffer)
                py5.vertex(-buffer, altura + buffer)
        # Contorno só na crista da onda
        with py5.push_style():
            py5.no_fill()
            py5.stroke(cor)
            with py5.begin_shape():
                py5.vertices(pontos)


def draw():
    msg = (
        f"Direcao: {settings.direcao}, "
        f"Camadas: {settings.camadas}, Sep: {settings.sep:.2f}, "
        f"Espalhamento: {settings.espalhamento:.2f}, "
        f"Altura: {settings.altura:.2f}, Buffer: {settings.buffer}"
    )
    py5.window_title(msg)
    largura, altura = helpers.DIMENSOES.internal
    frame = py5.frame_count * settings.direcao
    if settings.desenha_fundo:
        py5.background(settings.cor_fundo)
    with py5.push():
        py5.translate(*helpers.DIMENSOES.pos_interno)
        desenha_fundo(largura, altura)
        for k in range(settings.camadas):
            desenha_camada(largura, altura, k, frame)
        desenha_borda(largura, altura)
    # Credits and go
    canvas.sketch_frame(
        sketch, py5.color(0), "large_transparent_white", "transparent_white", msg=msg
    )


def key_pressed():
    global settings
    key = py5.key
    match key:
        case " ":
            save_and_close()
        case "r":
            inicializa()
        case "<" | ">":
            settings.direcao = 1 if key == ">" else -1
        case "w" | "s":
            esp_min, esp_max = ESPALHAMENTO_MIN_MAX
            passo = 0.25 if key == "w" else -0.25
            settings.espalhamento = min(
                max(settings.espalhamento + passo, esp_min), esp_max
            )
        case "e" | "q":
            alt_min, alt_max = ALTURA_MIN_MAX
            passo = 0.1 if key == "e" else -0.1
            settings.altura = min(max(settings.altura + passo, alt_min), alt_max)
        case "a" | "d":
            passo = 0.15 if key == "a" else -0.15
            sep_min, sep_max = SEP_MIN_MAX
            settings.sep = min(max(settings.sep + passo, sep_min), sep_max)


def save_and_close():
    py5.no_loop()
    canvas.save_sketch_image(sketch)
    py5.exit_sketch()


if __name__ == "__main__":
    py5.run_sketch()
