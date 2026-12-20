"""##DAY##
Description
Alt
ericof.com
png
Sketch,py5,CreativeCoding
"""

from dataclasses import dataclass
from sketches.utils.draw import canvas
from sketches.utils.helpers import paineis as p
from sketches.utils.helpers import sketches as helpers
from sketches.utils.helpers import timing

import py5


sketch = helpers.info_for_sketch(__file__, __doc__)


@dataclass
class Configuracoes:
    """Parâmetros do desenho, ajustáveis pelo :data:`teclado`."""

    cor_fundo: int
    """Cor de fundo do desenho."""


configuracoes: Configuracoes | None = None
teclado: p.Teclado | None = None

tecla_pendente: str | None = None
"""Última tecla tratada, até o próximo frame ser cronometrado."""


def resumo(configuracoes: Configuracoes) -> str:
    """Resume os parâmetros atuais para o rodapé e para o log.

    :param configuracoes: parâmetros atuais do desenho.
    :returns: texto com os parâmetros ajustáveis.
    """
    return ""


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
        ],
    )


def inicializa() -> Configuracoes:
    """Cria as configurações, se preciso, e recalcula o desenho.

    Na primeira chamada cria as :class:`Configuracoes`. A tecla ``r`` e
    os controles do :data:`teclado` chamam de novo: o mesmo objeto é
    preservado, com os valores ajustados.

    :returns: as configurações atuais.
    """
    global configuracoes
    if configuracoes is None:
        configuracoes = Configuracoes(
            cor_fundo=py5.color(0),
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
