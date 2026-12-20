"""2026-12-20
Concentric 01
Retângulos Concentricos com imagem de fundo e tons de uma mesma cor
ericof.com
png
Sketch,py5,CreativeCoding
"""

from collections import deque
from dataclasses import dataclass
from sketches.utils.draw import canvas
from sketches.utils.draw.cores import extrai_rgb
from sketches.utils.draw.cores import rgb_to_hsb
from sketches.utils.draw.cores.paletas import gera_paleta
from sketches.utils.helpers import paineis as p
from sketches.utils.helpers import sketches as helpers
from sketches.utils.helpers import timing
from sketches.utils.helpers.recursos import carrega_imagem_recursos

import py5


sketch = helpers.info_for_sketch(__file__, __doc__)

LARGURA_RETANGULO = 100
"""Espessura inicial de cada moldura, em pixels."""


@dataclass
class Configuracoes:
    """Parâmetros do desenho, ajustáveis pelo :data:`teclado`."""

    cor_fundo: int
    """Cor de fundo do desenho."""
    paleta: deque[int]
    """Cores base dos retângulos; rotacionada a cada retângulo."""
    largura_retangulo: int
    """Espessura de cada moldura, em pixels."""
    retangulos: list[tuple[int, int, int, int, int]]
    """Lista de retângulos a serem desenhados."""
    traco: int
    """Espessura do traço."""
    cor_traco: int
    """Cor do traço."""
    transparencia_min_max: tuple[int, int]
    """Mínimo e máximo de transparência."""
    imagem_fundo: py5.Py5Image | None
    """Imagem de fundo."""


configuracoes: Configuracoes | None = None
teclado: p.Teclado | None = None

tecla_pendente: str | None = None
"""Última tecla tratada, até o próximo frame ser cronometrado."""


def resumo(configuracoes: Configuracoes) -> str:
    """Resume os parâmetros atuais para o rodapé e para o log.

    :param configuracoes: parâmetros atuais do desenho.
    :returns: texto com largura das molduras e espessura do traço.
    """
    cfg = configuracoes
    return f"L: {int(cfg.largura_retangulo)}, T: {int(cfg.traco)}"


def _teclado(configuracoes: Configuracoes) -> p.Teclado:
    """Monta as ações e controles do sketch.

    Alimenta :func:`key_pressed` e o painel. Os controles alteram
    ``configuracoes`` no lugar, por isso :func:`inicializa` nunca troca
    esse objeto.

    :param configuracoes: parâmetros que os controles ajustam.
    :returns: o teclado do sketch.
    """
    return p.Teclado(
        configuracoes,
        [
            p.Acao(" ", "salva e encerra", save_and_close),
            p.Acao("r", "reinicia", inicializa),
            p.Controle(
                "largura_retangulo",
                "largura da moldura",
                "+",
                "-",
                10,
                limites=(10, 400),
                ao_mudar=inicializa,
            ),
            p.Controle("traco", "espessura do traço", "t", "g", 1, limites=(1, 30)),
        ],
    )


def _calcula_cor(cor: int, transparencia_min_max: tuple[int, int]) -> int:
    """Calcula a cor com transparência aleatória dentro do intervalo."""
    h, s, b = rgb_to_hsb(*extrai_rgb(cor))
    transparencia = py5.random_int(*transparencia_min_max)
    return py5.color(h, s, b, transparencia)


def _calcula_retangulos(
    paleta: deque[int], transparencia_min_max: tuple[int, int], largura_retangulo: int
) -> list[tuple[int, int, int, int, int]]:
    """Calcula molduras concêntricas de retângulos na área interna.

    Cada moldura tem quatro retângulos de espessura
    ``largura_retangulo``, em catavento (topo, direita, base,
    esquerda), cobrindo toda a largura da área atual. O processo se
    repete na área que sobra no meio; se ela for menor que duas
    espessuras, vira um único retângulo central.

    Os vértices são opostos, para ``rect_mode(CORNERS)``, e as cores
    seguem a ``paleta``, que é rotacionada a cada retângulo.

    :param paleta: cores base; rotacionada no lugar.
    :param transparencia_min_max: faixa de transparência das cores.
    :param largura_retangulo: espessura de cada moldura, em pixels.
    :returns: tuplas ``(x0, y0, x1, y1, cor)``.
    """
    retorno = []
    retangulos = []
    w = largura_retangulo
    x, y = 0, 0
    largura, altura = helpers.DIMENSOES.internal
    while largura >= 2 * w and altura >= 2 * w:
        x1, y1 = x + largura, y + altura
        retangulos.extend([
            (x, y, x1 - w, y + w),
            (x1 - w, y, x1, y1 - w),
            (x1, y1 - w, x + w, y1),
            (x, y1, x + w, y + w),
        ])
        x, y = x + w, y + w
        largura, altura = largura - 2 * w, altura - 2 * w
    if largura > 0 and altura > 0:
        retangulos.append((x, y, x + largura, y + altura))
    for x0, y0, x1, y1 in retangulos:
        cor = _calcula_cor(paleta[0], transparencia_min_max)
        retorno.append((x0, y0, x1, y1, cor))
        paleta.rotate()
    return retorno


def inicializa() -> Configuracoes:
    """Cria as configurações, se preciso, e recalcula o desenho.

    Na primeira chamada cria as :class:`Configuracoes`. A tecla ``r`` e
    o controle de ``largura_retangulo`` chamam de novo: o mesmo objeto é
    preservado, com os valores ajustados, e os retângulos são
    recalculados (com novas transparências e a paleta seguindo do ponto
    onde parou).

    :returns: as configurações atuais.
    """
    global configuracoes
    if configuracoes is None:
        paleta = deque(gera_paleta("azul-02", como_deque=True))
        transparencia_min_max = (50, 80)
        retangulos = _calcula_retangulos(
            paleta, transparencia_min_max, LARGURA_RETANGULO
        )
        configuracoes = Configuracoes(
            cor_fundo=py5.color(0),
            paleta=paleta,
            largura_retangulo=LARGURA_RETANGULO,
            retangulos=retangulos,
            traco=10,
            cor_traco=paleta[0],
            transparencia_min_max=transparencia_min_max,
            imagem_fundo=carrega_imagem_recursos("cataratas.jpg"),
        )
    else:
        cfg = configuracoes
        cfg.retangulos = _calcula_retangulos(
            cfg.paleta, cfg.transparencia_min_max, int(cfg.largura_retangulo)
        )
    return configuracoes


def setup():
    """Inicializa o sketch.

    Define a janela com painel de teclas e desenho
    (:data:`~sketches.utils.helpers.paineis.JANELA`), ativa P3D e o
    modo de cor HSB e chama :func:`inicializa`.
    """
    global teclado
    py5.size(*p.JANELA, py5.P3D)
    py5.color_mode(py5.HSB, 360, 100, 100)
    py5.rect_mode(py5.CORNERS)
    configuracoes = inicializa()
    teclado = _teclado(configuracoes)


def desenha(configuracoes: Configuracoes):
    """Desenha o quadro atual.

    Ao final, renderiza a moldura de créditos e o painel de teclas à
    esquerda.

    :param configuracoes: parâmetros atuais do desenho.
    """
    cor_fundo = configuracoes.cor_fundo
    p.camera_desenho()
    py5.background(cor_fundo)
    with py5.push():
        pos_x, pos_y = helpers.DIMENSOES.pos_interno
        py5.translate(pos_x, pos_y, 0)
        if configuracoes.imagem_fundo is not None:
            py5.image(configuracoes.imagem_fundo, 0, 0)
        py5.stroke(configuracoes.cor_traco)
        py5.stroke_weight(configuracoes.traco)
        for x0, y0, x1, y1, cor in configuracoes.retangulos:
            py5.fill(cor)
            py5.rect(x0, y0, x1, y1)
    # Credits and go
    canvas.sketch_frame(
        sketch,
        cor_fundo,
        "large_transparent_white",
        "transparent_white",
        version=2,
        msg=resumo(configuracoes),
    )
    if teclado is not None:
        p.desenha_painel(teclado)


def draw():
    """Desenha o quadro; o primeiro depois de uma tecla é cronometrado."""
    global tecla_pendente
    if not configuracoes:
        return
    if tecla_pendente is None:
        desenha(configuracoes)
        return
    with timing.report_time(f"Frame após tecla {tecla_pendente!r}"):
        desenha(configuracoes)
    tecla_pendente = None


def key_pressed():
    """Trata atalhos de teclado, delegando ao :data:`teclado`.

    O tratamento de cada tecla é medido com
    :func:`~sketches.utils.helpers.timing.report_time`, seguido dos
    parâmetros atuais; :func:`draw` mede o frame seguinte. Teclas fora
    do :data:`teclado` são ignoradas.
    """
    global tecla_pendente
    if teclado is None:
        return
    key = py5.key
    with timing.report_time(f"Tecla {key!r}"):
        tratada = teclado.trata(key)
    if tratada:
        if configuracoes:
            print(resumo(configuracoes))
        tecla_pendente = key


def save_and_close():
    """Pausa o loop, salva o PNG do desenho (sem o painel) e encerra."""
    py5.no_loop()
    p.salva_desenho(sketch)
    py5.exit_sketch()


if __name__ == "__main__":
    py5.run_sketch()
