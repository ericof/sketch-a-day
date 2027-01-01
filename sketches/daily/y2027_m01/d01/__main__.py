"""2027-01-01
Flores 01
Série Flores: Formas geométricas criando flores.
ericof.com
png
Sketch,py5,CreativeCoding
"""

from collections import deque
from dataclasses import dataclass
from sketches import info
from sketches.arte.cores.paletas import gera_paleta
from sketches.arte.cores.paletas import lista_paletas
from sketches.estudio import captura
from sketches.estudio import moldura
from sketches.estudio import painel as p
from sketches.estudio import tempo

import py5


sketch = info.info_for_sketch(__file__, __doc__)

PALETA = "orange-blau"
"""Paleta inicial das pétalas."""

POSICOES = ((0.5, 0.5, 0.95),)
"""Flores do desenho: ``(x, y, escala)``, em frações da área interna.

Com escala 1, a ponta das pétalas fica a meia altura da área interna do
centro da flor.
"""


@dataclass
class Configuracoes:
    """Parâmetros do desenho, ajustáveis pelo :data:`teclado`."""

    cor_fundo: int
    """Cor de fundo do desenho."""
    nome_paleta: str
    """Nome da paleta das pétalas."""
    paleta: deque[int]
    """Cores das pétalas; a primeira é a da primeira pétala."""
    petalas: int = 24
    """Número de pétalas de cada flor."""
    abertura: float = 2
    """Largura do par externo de curvas, em relação ao interno."""
    curvatura: float = 3
    """Quanto as curvas se afastam do eixo da pétala; 0 é uma reta."""
    alongamento: float = 1
    """Quanto as curvas avançam na direção da ponta antes de fechar."""
    traco: float = 1.5
    """Espessura do traço, em pixels."""


configuracoes: Configuracoes | None = None
teclado: p.Teclado | None = None

tecla_pendente: str | None = None
"""Última tecla tratada, até o próximo frame ser cronometrado."""


def resumo(configuracoes: Configuracoes) -> str:
    """Resume os parâmetros atuais para o rodapé e para o log.

    :param configuracoes: parâmetros atuais do desenho.
    :returns: texto com a paleta, o número de pétalas, a abertura, a
        curvatura, o alongamento e a espessura do traço.
    """
    cfg = configuracoes
    return (
        f"{cfg.nome_paleta}, P: {int(cfg.petalas)}, A: {cfg.abertura:g}, "
        f"C: {cfg.curvatura:g}, L: {cfg.alongamento:g}, T: {cfg.traco:g}"
    )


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
            p.Acao("r", "valores iniciais", inicializa),
            p.Acao("p", "próxima paleta", lambda: _troca_paleta(1)),
            p.Acao("o", "paleta anterior", lambda: _troca_paleta(-1)),
            p.Acao("y", "rotaciona as cores", _rotaciona_paleta),
            p.Controle("petalas", "pétalas", "+", "-", 1, limites=(6, 36)),
            p.Controle("abertura", "abertura", "a", "d", 0.25, limites=(1, 4)),
            p.Controle("curvatura", "curvatura", "w", "s", 0.5, limites=(0, 12)),
            p.Controle("alongamento", "alongamento", "e", "q", 0.25, limites=(0, 6)),
            p.Controle("traco", "espessura do traço", "t", "g", 0.25, limites=(0.5, 6)),
        ],
    )


def _troca_paleta(passo: int) -> None:
    """Troca a paleta por outra da lista, em ordem alfabética.

    :param passo: deslocamento na lista, que é circular.
    """
    if configuracoes:
        nomes = lista_paletas()
        indice = nomes.index(configuracoes.nome_paleta) + passo
        configuracoes.nome_paleta = nomes[indice % len(nomes)]
        configuracoes.paleta = gera_paleta(configuracoes.nome_paleta, como_deque=True)


def _rotaciona_paleta() -> None:
    """Passa a cor de cada pétala para a pétala seguinte."""
    if configuracoes:
        configuracoes.paleta.rotate()


def inicializa() -> Configuracoes:
    """Cria as configurações ou volta aos valores iniciais.

    Na primeira chamada cria as :class:`Configuracoes`. A tecla ``r``
    chama de novo: o objeto é o mesmo, pois o :data:`teclado` aponta
    para ele, e só os valores voltam aos iniciais.

    :returns: as configurações atuais.
    """
    global configuracoes
    iniciais = Configuracoes(
        cor_fundo=py5.color("#FFFFF0"),
        nome_paleta=PALETA,
        paleta=gera_paleta(PALETA, como_deque=True),
    )
    if configuracoes is None:
        configuracoes = iniciais
    else:
        vars(configuracoes).update(vars(iniciais))
    return configuracoes


def setup():
    """Inicializa o sketch.

    Define a janela com painel de teclas e desenho
    (:data:`~sketches.estudio.painel.JANELA`), ativa P3D, aumenta o
    número de segmentos das curvas e chama :func:`inicializa`.
    """
    global teclado
    py5.size(*p.JANELA, py5.P3D)
    py5.curve_detail(60)
    configuracoes = inicializa()
    teclado = _teclado(configuracoes)


def _desenha_flor(
    x: float, y: float, escala: float, configuracoes: Configuracoes
) -> None:
    """Desenha uma flor, com as pétalas em volta do centro.

    Cada pétala tem quatro curvas do centro à ponta: um par espelhado e
    outro par, também espelhado, ``abertura`` vezes mais largo. As quatro
    têm a mesma cor, e cada pétala usa a cor seguinte da paleta.

    :param x: centro da flor, em pixels.
    :param y: centro da flor, em pixels.
    :param escala: tamanho da flor, como em :data:`POSICOES`.
    :param configuracoes: parâmetros atuais do desenho.
    """
    cfg = configuracoes
    petalas = int(cfg.petalas)
    altura = info.DIMENSOES.internal[1] * escala
    larguras = (1, -1, cfg.abertura, -cfg.abertura)
    with py5.push():
        py5.translate(x, y)
        py5.no_fill()
        py5.stroke_weight(cfg.traco)
        for idx in range(petalas):
            py5.stroke(cfg.paleta[idx % len(cfg.paleta)])
            with py5.push_matrix():
                py5.rotate(py5.PI + idx * py5.TAU / petalas)
                for largura in larguras:
                    controle = cfg.curvatura * altura * largura
                    py5.curve(
                        -controle / 6,
                        -altura * cfg.alongamento,
                        0,
                        altura / 48,
                        0,
                        altura / 2,
                        controle / 3,
                        altura * 1.5,
                    )


def desenha(configuracoes: Configuracoes):
    """Desenha o quadro atual.

    Desenha uma flor para cada item de :data:`POSICOES`. Ao final,
    renderiza a moldura de créditos e o painel de teclas à esquerda.

    :param configuracoes: parâmetros atuais do desenho.
    """
    cor_fundo = configuracoes.cor_fundo
    p.camera_desenho()
    py5.background(cor_fundo)
    x0, y0 = info.DIMENSOES.pos_interno
    largura, altura = info.DIMENSOES.internal
    for x, y, escala in POSICOES:
        _desenha_flor(x0 + x * largura, y0 + y * altura, escala, configuracoes)
    # Credits and go
    moldura.sketch_frame(
        sketch,
        cor_fundo,
        "large_transparent",
        "transparent",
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
    with tempo.report_time(f"Frame após tecla {tecla_pendente!r}"):
        desenha(configuracoes)
    tecla_pendente = None


def key_pressed():
    """Trata atalhos de teclado, delegando ao :data:`teclado`.

    O tratamento de cada tecla é medido com
    :func:`~sketches.estudio.tempo.report_time`, seguido dos
    parâmetros atuais; :func:`draw` mede o frame seguinte. Teclas fora
    do :data:`teclado` são ignoradas.
    """
    global tecla_pendente
    if teclado is None:
        return
    key = py5.key
    with tempo.report_time(f"Tecla {key!r}"):
        tratada = teclado.trata(key)
    if tratada:
        if configuracoes:
            print(resumo(configuracoes))
        tecla_pendente = key


def save_and_close():
    """Pausa o loop, salva o PNG do desenho (sem o painel) e encerra."""
    py5.no_loop()
    captura.salva_desenho(sketch)
    py5.exit_sketch()


if __name__ == "__main__":
    py5.run_sketch()
