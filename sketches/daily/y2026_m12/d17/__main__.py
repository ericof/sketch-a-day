"""2026-12-17
Vitral 05
Inspirado em vitrais, sketch com polígonos regulares de 4 a 8 lados.
ericof.com|https://ericof.com/en/sketches/2023-06-01
png
Sketch,py5,CreativeCoding,Mosaico,Vitral
"""

from collections import deque
from dataclasses import dataclass
from random import shuffle
from sketches.padroes.poligonos import gera_poligono_regular
from sketches.utils.draw import canvas
from sketches.utils.draw.cores import extrai_rgb
from sketches.utils.draw.cores import rgb_to_hsb
from sketches.utils.draw.cores.paletas import gera_paleta
from sketches.utils.draw.grade import cria_grade_ex
from sketches.utils.helpers import paineis as p
from sketches.utils.helpers import sketches as helpers
from sketches.utils.helpers import timing

import py5


sketch = helpers.info_for_sketch(__file__, __doc__)

paleta = gera_paleta("laranja-01")

angulos = list(range(0, 105, 15))
limites_lados: tuple[int, int] = (4, 12)
limites_tamanhos: tuple[int, int] = (10, 40)
total_formas: int = 8


@dataclass
class Configuracoes:
    """Parâmetros do desenho; ``tamanho`` e ``t_base`` são ajustáveis pelo
    :data:`teclado`."""

    cor_fundo: int
    formas_lados: list[int]
    formas: deque[py5.Py5Shape]
    paleta: list[int]
    tamanho: int
    banda: int
    celula_x: int
    celula_y: int
    celulas: int
    fator_angulo: float
    t_base: int


configuracoes: Configuracoes | None = None
teclado: p.Teclado | None = None

grade: list[tuple[int, float, int, float]] | None = None
tecla_pendente: str | None = None
"""Última tecla tratada, até o próximo frame ser cronometrado."""


def resumo(configuracoes: Configuracoes) -> str:
    """Resume os parâmetros atuais para o rodapé e para o log.

    :param configuracoes: parâmetros atuais do desenho.
    :returns: texto com tamanho, transparência e lados das formas.
    """
    cfg = configuracoes
    return f"T: {cfg.tamanho}, A: {cfg.t_base}, Formas: {cfg.formas_lados}"


def pos(pos: float, banda: int) -> float:
    """Aplica jitter aleatório uniforme a uma coordenada.

    Soma um inteiro sorteado em ``[-banda, banda]`` à coordenada
    recebida, quebrando o alinhamento perfeito da grade e dando ao
    mosaico um ar artesanal, como peças de vitral cortadas à mão.

    :param pos: coordenada original (``x`` ou ``y``) em pixels.
    :param banda: deslocamento máximo, em pixels, para cada lado.
    :returns: coordenada deslocada em até ``±banda`` pixels.
    """
    return pos + py5.random_int(-banda, banda)


def calcula_grade(configuracoes: Configuracoes) -> list[tuple[int, float, int, float]]:
    """Calcula a grade escalonada de células para posicionar os elementos.

    Usa células quadradas de lado ``tamanho`` (``celula_x`` e
    ``celula_y``), atualiza ``celulas`` (número aproximado de colunas) e
    gera a grade alternada via :func:`cria_grade_ex`. Em seguida aplica
    :func:`pos` a cada coordenada, introduzindo jitter de ``±banda``
    pixels e guarda o resultado na global ``grade``.

    :param configuracoes: parâmetros atuais; ``celula_x``, ``celula_y``
        e ``celulas`` são atualizados no lugar.
    :returns: lista de tuplas ``(idx, x, idy, y)``, com índices e
        coordenadas já deslocadas.
    """
    global grade
    tamanho = configuracoes.tamanho
    configuracoes.celula_x = tamanho
    configuracoes.celula_y = tamanho
    configuracoes.celulas = helpers.DIMENSOES.external[0] // configuracoes.celula_x + 1
    grade = cria_grade_ex(
        largura=helpers.DIMENSOES.external[0],
        altura=helpers.DIMENSOES.external[1],
        margem_x=0,
        margem_y=0,
        celula_x=configuracoes.celula_x,
        celula_y=configuracoes.celula_y,
        alternada=True,
    )
    banda = configuracoes.banda
    grade = [(idx, pos(x, banda), idy, pos(y, banda)) for idx, x, idy, y in grade]
    return grade


def cores_elemento(
    configuracoes: Configuracoes, idx: int, idy: int, angulo: float
) -> tuple[int, int]:
    """Deriva as cores de traço e preenchimento de um elemento da grade.

    A cor vem da paleta, escolhida por ``(idx + idy) % len(paleta)``, e
    é convertida para HSB. O matiz é deslocado em
    ``angulo * fator_angulo`` para diferenciar as camadas. O traço usa o
    mesmo matiz com brilho zero; o preenchimento tem transparência
    ``angulo / 6 + t_base``.

    :param configuracoes: parâmetros atuais; usa ``paleta``,
        ``fator_angulo`` e ``t_base``.
    :param idx: índice da coluna na grade.
    :param idy: índice da linha na grade.
    :param angulo: ângulo da camada, em graus, que desloca o matiz e
        modula a transparência do preenchimento.
    :returns: par ``(traco, cor)`` com os valores ``py5.color`` para
        stroke e fill.
    """
    cfg = configuracoes
    paleta = configuracoes.paleta
    cor = paleta[(idx + idy) % len(paleta)]
    h, s, b = rgb_to_hsb(*extrai_rgb(cor))
    h = (h + angulo * cfg.fator_angulo) % 360
    t = angulo / 6 + cfg.t_base
    traco = py5.color(h, 30, 0)
    cor = py5.color(h, s, b, t)
    return traco, cor


def _formas(total_formas: int, tamanho: float) -> tuple[deque[py5.Py5Shape], list[int]]:
    """Sorteia polígonos regulares para compor o mosaico.

    Cada forma tem de 4 a 8 lados e rotação sorteada em :data:`angulos`.

    :param total_formas: quantidade de formas a gerar.
    :param tamanho: largura e altura de cada polígono.
    :returns: par ``(formas, formas_lados)``: a fila de shapes gerados
        por :func:`gera_poligono_regular` e o número de lados de cada um.
    """
    formas_lados = [int(py5.random_int(*limites_lados)) for _ in range(total_formas)]
    formas = []
    for lados in formas_lados:
        rotacao = py5.random_choice(angulos)
        formas.append(gera_poligono_regular(lados, tamanho, tamanho, rotacao))
    return deque(formas), formas_lados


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
            p.Acao("r", "sorteia nova grade", inicializa),
            # O piso de ``tamanho`` evita células pequenas demais.
            p.Controle(
                "tamanho",
                "tamanho da célula",
                "+",
                "-",
                2,
                limites=limites_tamanhos,
                ao_mudar=inicializa,
            ),
            # O teto de ``t_base`` mantém ``t`` em até 100 na camada de 60°.
            p.Controle("t_base", "transparência", "t", "g", 5, limites=(20, 90)),
        ],
    )


def inicializa():
    """Sorteia paleta, formas e grade.

    Na primeira chamada cria as :class:`Configuracoes`. A tecla ``r`` e
    a mudança de ``tamanho`` chamam de novo: o mesmo objeto é atualizado
    no lugar, preservando os valores ajustados pelo :data:`teclado`.

    :returns: as configurações atuais.
    """
    global configuracoes
    if configuracoes is None:
        configuracoes = Configuracoes(
            cor_fundo=py5.color(0),
            formas_lados=[],
            formas=deque(),
            paleta=paleta,
            tamanho=30,
            banda=0,
            celula_x=0,
            celula_y=0,
            celulas=1,
            fator_angulo=0.2,
            t_base=70,
        )
    shuffle(configuracoes.paleta)
    configuracoes.formas, configuracoes.formas_lados = _formas(
        total_formas, configuracoes.tamanho
    )
    calcula_grade(configuracoes)
    return configuracoes


def setup():
    """Inicializa o sketch.

    Define a janela com painel de teclas e desenho
    (:data:`~sketches.utils.helpers.paineis.JANELA`), ativa P3D e o
    modo de cor HSB e chama :func:`inicializa`, que sorteia as formas e
    calcula a grade inicial.
    """
    global teclado
    py5.size(*p.JANELA, py5.P3D)
    py5.shape_mode(py5.CENTER)
    py5.color_mode(py5.HSB, 360, 100, 100)
    configuracoes = inicializa()
    teclado = _teclado(configuracoes)


def desenha(configuracoes: Configuracoes):
    """Desenha o quadro atual com três camadas rotacionadas.

    A uma profundidade ``z=-20``, empilha **três** camadas rotacionadas
    em torno do eixo Y (``0°``, ``30°`` e ``60°``). Em cada camada,
    percorre toda a grade alternando as ``formas`` sorteadas por
    ``(idx + idy) % len(formas)``. As células com
    ``(idx + idy) % 4 == 0`` são desenhadas em escala ``celula * 1.4``
    com traço fino (``stroke weight 1``); as demais em escala
    ``celula * 1.2`` com traço mais espesso (``stroke weight 3``). O
    contraste entre os traços cria o efeito de "chumbo" do vitral. As
    cores vêm de :func:`cores_elemento` recebendo o ``angulo`` da
    camada, que desloca matiz e transparência entre as três.

    Ao final, renderiza a moldura de créditos do sketch e o painel de
    teclas à esquerda.

    :param configuracoes: parâmetros atuais do desenho.
    """
    cor_fundo = configuracoes.cor_fundo
    celula_x = configuracoes.celula_x
    celula_y = configuracoes.celula_y
    p.camera_desenho()
    py5.background(cor_fundo)
    if grade and configuracoes.formas:
        with py5.push():
            py5.translate(0, 0, -20)
            for angulo in range(0, 90, 30):
                with py5.push():
                    angulo_rad = float(py5.radians(angulo))
                    py5.rotate_y(angulo_rad)
                    for idx, x, idy, y in grade:
                        traco, cor = cores_elemento(configuracoes, idx, idy, angulo)
                        forma_idx = (idx + idy) % len(configuracoes.formas)
                        forma = configuracoes.formas[forma_idx]
                        if (idx + idy) % 4 == 0:
                            mult = 1.4
                            traco_peso = 1
                        else:
                            mult = 1.2
                            traco_peso = 3
                        forma.set_stroke(traco)
                        forma.set_stroke_weight(traco_peso)
                        forma.set_fill(cor)
                        py5.shape(forma, x, y, celula_x * mult, celula_y * mult)
    msg = resumo(configuracoes)
    # Credits and go
    canvas.sketch_frame(
        sketch,
        cor_fundo,
        "large_transparent_white",
        "transparent_white",
        version=2,
        msg=msg,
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
