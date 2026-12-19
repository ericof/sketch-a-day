"""2026-12-19
18628 days later
Círculo da vida, 18628 dias depois
ericof.com
png
Sketch,py5,CreativeCoding
"""

from dataclasses import dataclass
from datetime import datetime
from datetime import timedelta
from sketches.utils.draw import canvas
from sketches.utils.helpers import paineis as p
from sketches.utils.helpers import sketches as helpers
from sketches.utils.helpers import timing
from zoneinfo import ZoneInfo

import py5


sketch = helpers.info_for_sketch(__file__, __doc__)

cor_fundo = py5.color(0)
tzone = ZoneInfo("America/Sao_Paulo")
nasc = datetime(1975, 12, 19, 14, 0, 0, tzinfo=tzone)
hoje = datetime(2026, 12, 19, 14, 0, 0, tzinfo=tzone)
dias_vividos = (hoje - nasc).days

raio_max: int = 400
offset: float = 37
modos = ("dia", "ano")
"""Como o matiz avança: a cada dia, ou em degraus a cada aniversário."""


@dataclass
class Configuracoes:
    """Parâmetros da espiral, todos ajustáveis pelo :data:`teclado`."""

    espacamento: float
    """Distância, em pixels, entre duas voltas da espiral."""
    h_base: float
    """Matiz do primeiro dia."""
    h_faixa: float
    """Quanto o matiz avança do primeiro ao último dia; passa de 360 em
    mais de uma volta do círculo de cores, e negativo inverte o sentido."""
    modo: int
    """Índice em :data:`modos`."""


configuracoes: Configuracoes | None = None
teclado: p.Teclado | None = None

espiral: list[tuple[float, float, int, float, bool]] = []
tecla_pendente: str | None = None
"""Última tecla tratada, até o próximo frame ser cronometrado."""


def resumo(configuracoes: Configuracoes) -> str:
    """Resume os parâmetros atuais para o rodapé e para o log.

    :param configuracoes: parâmetros atuais do desenho.
    :returns: texto com espaçamento, matiz base, faixa e modo.
    """
    cfg = configuracoes
    return (
        f"E: {cfg.espacamento}, H: {cfg.h_base}, "
        f"Faixa: {cfg.h_faixa}, Modo: {modos[int(cfg.modo)]}"
    )


def idade(data: datetime) -> int:
    """Anos completos em ``data``.

    :param data: data a partir do nascimento.
    :returns: número de aniversários já passados.
    """
    anos = data.year - nasc.year
    if (data.month, data.day) < (nasc.month, nasc.day):
        anos -= 1
    return anos


def calcula_cores(configuracoes: Configuracoes) -> dict[int, tuple[int, bool]]:
    """Calcula a cor de cada dia vivido e marca os aniversários.

    O matiz parte de ``h_base`` e avança ``h_faixa`` graus até o último
    dia, módulo 360. No modo ``dia`` o avanço é contínuo, proporcional ao
    dia; no modo ``ano`` é proporcional à idade, e a cor só muda nos
    aniversários. Saturação e brilho ficam em 100.

    Os dias vão do nascimento (dia ``0``) até ``hoje``, inclusive. O dia
    do nascimento não conta como aniversário; ``hoje`` conta.

    :param configuracoes: parâmetros atuais; usa ``h_base``, ``h_faixa``
        e ``modo``.
    :returns: dicionário ``dia -> (cor, aniversario)``.
    """
    cfg = configuracoes
    cores = {}
    ultimo_dia = dias_vividos
    ultima_idade = idade(nasc + timedelta(days=ultimo_dia))
    por_ano = modos[int(cfg.modo)] == "ano"
    for dia in range(ultimo_dia + 1):
        data = nasc + timedelta(days=dia)
        progresso = idade(data) / ultima_idade if por_ano else dia / ultimo_dia
        h = (cfg.h_base + progresso * cfg.h_faixa) % 360
        aniversario = dia > 0 and (data.month, data.day) == (nasc.month, nasc.day)
        cores[dia] = (py5.color(h, 100, 100), aniversario)
    return cores


def pontos_espiral(
    configuracoes: Configuracoes, x0: float, y0: float
) -> list[tuple[float, float, int, float, bool]]:
    """Calcula os pontos da espiral de Arquimedes, um por dia vivido.

    O raio cresce linearmente até :data:`raio_max` no último dia. O passo
    angular por dia sai de ``espacamento``: cada volta completa soma
    ``espacamento`` pixels ao raio. A cada aniversário o traço engrossa
    ``0.05`` e o ponto é marcado.

    :param configuracoes: parâmetros atuais; usa ``espacamento`` e, via
        :func:`calcula_cores`, as cores.
    :param x0: centro da espiral, em ``x``.
    :param y0: centro da espiral, em ``y``.
    :returns: tuplas ``(x, y, cor, peso, aniversario)``.
    """
    pontos = []
    cores = calcula_cores(configuracoes)
    peso = 1
    ultimo_dia = len(cores) - 1
    passo = 360 * raio_max / (ultimo_dia * configuracoes.espacamento)
    for dia, (cor, aniversario) in cores.items():
        ponto = False
        if aniversario:
            peso += 0.05
            ponto = True
        angulo = py5.radians(dia * passo + offset)
        r = dia * raio_max / ultimo_dia
        x = x0 + r * py5.cos(angulo)
        y = y0 + r * py5.sin(angulo)
        pontos.append((x, y, cor, peso, ponto))
    return pontos


def adiciona_aniversario(x, y, z, cor, peso):
    with py5.push():
        py5.translate(0, 0, z + 2)
        py5.stroke(py5.color("#FFF"))
        py5.stroke_weight(2)
        py5.fill(cor_fundo)
        py5.circle(x, y, peso + 6)


def _teclado(configuracoes: Configuracoes) -> p.Teclado:
    """Monta as ações e controles do sketch.

    Alimenta :func:`key_pressed` e o painel. Os controles alteram
    ``configuracoes`` no lugar e recalculam a espiral via
    :func:`inicializa`.

    :param configuracoes: parâmetros que os controles ajustam.
    :returns: o teclado do sketch.
    """
    return p.Teclado(
        configuracoes,
        [
            p.Acao(" ", "salva e encerra", save_and_close),
            p.Controle(
                "espacamento",
                "espaço entre voltas",
                "+",
                "-",
                0.2,
                limites=(1, 12),
                ao_mudar=inicializa,
            ),
            p.Controle(
                "h_base", "matiz base", ">", "<", 10, ciclo=360, ao_mudar=inicializa
            ),
            p.Controle(
                "h_faixa",
                "avanço do matiz",
                "f",
                "v",
                20,
                limites=(-720, 720),
                ao_mudar=inicializa,
            ),
            p.Controle(
                "modo",
                "0 dia, 1 ano",
                "m",
                "n",
                1,
                limites=(0, len(modos) - 1),
                ao_mudar=inicializa,
            ),
        ],
    )


def inicializa() -> Configuracoes:
    """Cria as configurações, se preciso, e recalcula a espiral.

    Na primeira chamada cria as :class:`Configuracoes`; os controles do
    :data:`teclado` chamam de novo, e o mesmo objeto é preservado.

    :returns: as configurações atuais.
    """
    global configuracoes, espiral
    if configuracoes is None:
        configuracoes = Configuracoes(
            espacamento=2.6,
            h_base=0,
            h_faixa=340,
            modo=0,
        )
    espiral = pontos_espiral(configuracoes, 0, 0)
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
    print(dias_vividos)


def desenha(configuracoes: Configuracoes):
    """Desenha a espiral, subindo ``12`` em ``z`` a cada aniversário.

    Ao final, renderiza a moldura de créditos e o painel de teclas à
    esquerda.

    :param configuracoes: parâmetros atuais do desenho.
    """
    p.camera_desenho()
    py5.background(cor_fundo)
    if espiral:
        with py5.push():
            py5.translate(*helpers.DIMENSOES.centro, -1000)
            x0, y0 = 0, 0
            z = 0
            for x, y, cor, peso, ponto in espiral:
                py5.stroke(cor)
                py5.stroke_weight(peso)
                py5.line(x0, y0, z, x, y, z)
                if ponto:
                    z += 19
                    adiciona_aniversario(x, y, z, cor, peso)
                x0, y0 = x, y
    # Credits and go
    canvas.sketch_frame(
        sketch,
        cor_fundo,
        "large_transparent_white",
        "transparent_white",
        version=2,
        msg=resumo(configuracoes),
    )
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
