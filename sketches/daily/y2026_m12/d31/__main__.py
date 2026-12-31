"""2026-12-31
Concentric 12
Retângulos Concentricos com imagem de fundo e tons de uma paleta de cores
ericof.com
png
Sketch,py5,CreativeCoding
"""

from collections import deque
from dataclasses import dataclass
from sketches.utils.draw import canvas
from sketches.utils.draw.cores import extrai_rgb
from sketches.utils.draw.cores.paletas import gera_paleta
from sketches.utils.helpers import paineis as p
from sketches.utils.helpers import sketches as helpers
from sketches.utils.helpers import timing
from sketches.utils.helpers.recursos import carrega_imagem_recursos

import py5


sketch = helpers.info_for_sketch(__file__, __doc__)

LARGURA_RETANGULO = 30
"""Espessura inicial de cada moldura, em pixels."""

TAMANHO_MINIMO = 6
"""Lado mínimo inicial de uma subdivisão, em pixels."""

PROFUNDIDADE = 4
"""Número máximo inicial de níveis de quadrados em cada retângulo."""

ROTACAO_INICIAL = 315
"""Rotação inicial dos retângulos, em graus."""


@dataclass
class Configuracoes:
    """Parâmetros do desenho, ajustáveis pelo :data:`teclado`."""

    cor_fundo: int
    """Cor de fundo do desenho."""
    paleta: deque[int]
    """Cores dos retângulos e subdivisões; rotacionada a cada um calculado."""
    paleta_traco: deque[int]
    """Cores do traço; a primeira é a cor atual."""
    largura_retangulo: int
    """Espessura de cada moldura, em pixels."""
    retangulos: list[tuple[int, int, int, int, int]]
    """Retângulos das molduras, com uma cor da paleta; só o contorno é desenhado."""
    tamanho_minimo: int
    """Lado mínimo de uma subdivisão, em pixels."""
    profundidade: int
    """Número máximo de níveis de quadrados em cada retângulo."""
    subdivisoes: list[tuple[int, int, int, int, int]]
    """Subdivisões dos retângulos, sem traço, cada uma com uma cor transparente."""
    traco: int
    """Espessura do traço."""
    cor_traco: int
    """Cor do traço."""
    transparencia_min_max: tuple[int, int]
    """Mínimo e máximo de transparência."""
    rotacao: float
    """Rotação dos retângulos em torno do centro do desenho, em graus."""
    imagem_fundo: py5.Py5Image | None
    """Imagem de fundo."""


configuracoes: Configuracoes | None = None
teclado: p.Teclado | None = None

tecla_pendente: str | None = None
"""Última tecla tratada, até o próximo frame ser cronometrado."""


def resumo(configuracoes: Configuracoes) -> str:
    """Resume os parâmetros atuais para o rodapé e para o log.

    :param configuracoes: parâmetros atuais do desenho.
    :returns: texto com largura das molduras, espessura do traço, lado
        mínimo e profundidade das subdivisões.
    """
    cfg = configuracoes
    return (
        f"L: {int(cfg.largura_retangulo)}, T: {int(cfg.traco)}, "
        f"M: {int(cfg.tamanho_minimo)}, P: {int(cfg.profundidade)}, "
        f"R: {int(cfg.rotacao)}"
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
            p.Acao("r", "reinicia", inicializa),
            p.Acao("y", "rotaciona paleta traço", _rotaciona_paleta_traco),
            p.Controle(
                "largura_retangulo",
                "largura da moldura",
                "+",
                "-",
                10,
                limites=(10, 400),
                ao_mudar=inicializa,
            ),
            p.Controle("traco", "espessura do traço", "t", "g", 1, limites=(0, 30)),
            p.Controle(
                "tamanho_minimo",
                "lado mínimo da subdivisão",
                "m",
                "n",
                1,
                limites=(2, 100),
                ao_mudar=inicializa,
            ),
            p.Controle(
                "profundidade",
                "níveis de quadrados",
                "p",
                "o",
                1,
                limites=(0, 10),
                ao_mudar=inicializa,
            ),
            p.Controle(
                "rotacao",
                "rotação do canvas",
                "a",
                "d",
                5,
                ciclo=360,
            ),
        ],
    )


def _calcula_cor(cor: int, transparencia_min_max: tuple[int, int]) -> int:
    """Calcula a cor com transparência aleatória dentro do intervalo."""
    r, g, b = extrai_rgb(cor)
    transparencia = py5.random_int(*transparencia_min_max)
    return py5.color(r, g, b, transparencia)


def _lados_possiveis(largura: int, altura: int, tamanho_minimo: int) -> list[int]:
    """Lista os lados de quadrado que cabem num retângulo.

    Um lado só serve se o espaço que sobra em cada eixo for zero ou pelo
    menos ``tamanho_minimo``.

    :param largura: largura do retângulo, em pixels.
    :param altura: altura do retângulo, em pixels.
    :param tamanho_minimo: menor lado aceito, em pixels.
    :returns: lados em ordem crescente; vazia se nenhum servir.
    """
    return [
        lado
        for lado in range(tamanho_minimo, min(largura, altura) + 1)
        if all(
            eixo == lado or eixo - lado >= tamanho_minimo for eixo in (largura, altura)
        )
    ]


def _subdivide(
    x0: int,
    y0: int,
    x1: int,
    y1: int,
    tamanho_minimo: int,
    profundidade: int,
    paleta: deque[int],
) -> list[tuple[int, int, int, int, int]]:
    """Preenche um retângulo com quadrados e, nas sobras, com outros menores.

    Os quadrados formam uma fileira ao longo do lado maior, cada um com
    um lado aleatório, encostado ao acaso em uma das duas bordas. O
    espaço entre o quadrado e a borda oposta, e o que sobra no fim da
    fileira, são preenchidos do mesmo modo, com um nível a menos.

    No último nível os quadrados são os maiores possíveis, para deixar
    menos sobras. Uma sobra só vira um pedaço retangular quando os
    níveis acabam ou quando nenhum quadrado cabe nela sem deixar um
    espaço menor que ``tamanho_minimo``. Os pedaços cobrem o retângulo
    inteiro, sem sobreposição.

    Cada pedaço recebe a cor atual da ``paleta``, que é rotacionada a
    cada pedaço.

    :param x0: canto esquerdo, com ``x0 <= x1``.
    :param y0: canto superior, com ``y0 <= y1``.
    :param x1: canto direito.
    :param y1: canto inferior.
    :param tamanho_minimo: lado mínimo de um pedaço, em pixels.
    :param profundidade: níveis de quadrados que ainda podem ser criados.
    :param paleta: cores dos pedaços; rotacionada no lugar.
    :returns: pedaços ``(x0, y0, x1, y1, cor)``, com a cor ainda opaca.
    """
    largura, altura = x1 - x0, y1 - y0
    menor = min(largura, altura)
    lados = _lados_possiveis(largura, altura, tamanho_minimo)
    if profundidade <= 0 or not lados:
        cor = paleta[0]
        paleta.rotate()
        return [(x0, y0, x1, y1, cor)]
    horizontal = largura >= altura
    pedacos = []
    sobras = []
    while lados:
        lado = lados[-1] if profundidade == 1 else py5.random_choice(lados)
        no_inicio = py5.random(1) < 0.5
        if horizontal:
            corte = y0 + lado if no_inicio else y1 - lado
            faixas = [(x0, y0, x0 + lado, corte), (x0, corte, x0 + lado, y1)]
            x0 += lado
        else:
            corte = x0 + lado if no_inicio else x1 - lado
            faixas = [(x0, y0, corte, y0 + lado), (corte, y0, x1, y0 + lado)]
            y0 += lado
        quadrado, sobra = faixas if no_inicio else reversed(faixas)
        pedacos.append((*quadrado, paleta[0]))
        paleta.rotate()
        if lado < menor:
            sobras.append(sobra)
        restante = x1 - x0 if horizontal else y1 - y0
        lados = (
            _lados_possiveis(restante, menor, tamanho_minimo)
            if restante >= menor
            else []
        )
    if x0 < x1 and y0 < y1:
        sobras.append((x0, y0, x1, y1))
    for sobra in sobras:
        pedacos.extend(_subdivide(*sobra, tamanho_minimo, profundidade - 1, paleta))
    return pedacos


def _rotaciona_paleta_traco() -> None:
    """Rotaciona a paleta do traço e adota a nova primeira cor."""
    if configuracoes:
        cor_atual = configuracoes.cor_traco
        configuracoes.paleta_traco.rotate()
        configuracoes.cor_traco = configuracoes.paleta_traco[0]
        cor_nova = configuracoes.cor_traco
        print(f"Traço rotacionado: {cor_atual} -> {cor_nova}")


def _calcula_subdivisoes(
    retangulos: list[tuple[int, int, int, int, int]],
    transparencia_min_max: tuple[int, int],
    tamanho_minimo: int,
    profundidade: int,
    paleta: deque[int],
) -> list[tuple[int, int, int, int, int]]:
    """Subdivide cada retângulo em pedaços de cores e transparências próprias.

    Os pedaços cobrem o retângulo inteiro (ver :func:`_subdivide`). Cada
    um leva a cor seguinte da ``paleta``, com uma transparência
    aleatória dentro de ``transparencia_min_max``; a cor do retângulo
    em ``retangulos`` é ignorada.

    :param retangulos: tuplas ``(x0, y0, x1, y1, cor)``, com os vértices
        em qualquer ordem.
    :param transparencia_min_max: faixa de transparência dos pedaços.
    :param tamanho_minimo: lado mínimo de um pedaço, em pixels.
    :param profundidade: número máximo de níveis de quadrados.
    :param paleta: cores dos pedaços; rotacionada no lugar, uma vez por
        pedaço.
    :returns: tuplas ``(x0, y0, x1, y1, cor)``, com a cor transparente.
    """
    retorno = []
    for x0, y0, x1, y1, _ in retangulos:
        pedacos = _subdivide(
            min(x0, x1),
            min(y0, y1),
            max(x0, x1),
            max(y0, y1),
            tamanho_minimo,
            profundidade,
            paleta,
        )
        for px0, py0, px1, py1, cor_pedaco in pedacos:
            cor = _calcula_cor(cor_pedaco, transparencia_min_max)
            retorno.append((px0, py0, px1, py1, cor))
    return retorno


def _calcula_retangulos(
    paleta: deque[int], largura_retangulo: int
) -> list[tuple[int, int, int, int, int]]:
    """Calcula molduras concêntricas de retângulos além da área externa.

    A área é ``helpers.DIMENSOES.external`` ampliada e centrada nela,
    para cobrir a área interna em qualquer rotação; por isso há
    coordenadas negativas.

    Cada moldura tem quatro retângulos de espessura
    ``largura_retangulo``, em catavento (topo, direita, base,
    esquerda), cobrindo toda a largura da área atual. O processo se
    repete na área que sobra no meio; se ela for menor que duas
    espessuras, vira um único retângulo central.

    Os vértices são opostos, para ``rect_mode(CORNERS)``, e as cores
    seguem a ``paleta``, que é rotacionada a cada retângulo. Só o
    contorno destes retângulos é desenhado; o preenchimento vem das
    subdivisões, em :func:`_calcula_subdivisoes`.

    :param paleta: cores dos retângulos; rotacionada no lugar.
    :param largura_retangulo: espessura de cada moldura, em pixels.
    :returns: tuplas ``(x0, y0, x1, y1, cor)``.
    """
    retorno = []
    retangulos = []
    w = largura_retangulo
    largura, altura = tuple(int(i * 1.2) for i in helpers.DIMENSOES.external)
    externa_x, externa_y = helpers.DIMENSOES.external
    x, y = (externa_x - largura) // 2, (externa_y - altura) // 2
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
        retorno.append((x0, y0, x1, y1, paleta[0]))
        paleta.rotate()

    return retorno


def inicializa() -> Configuracoes:
    """Cria as configurações, se preciso, e recalcula o desenho.

    Na primeira chamada cria as :class:`Configuracoes`. A tecla ``r`` e
    os controles de ``largura_retangulo``, ``tamanho_minimo`` e
    ``profundidade`` chamam de novo: o mesmo objeto é
    preservado, com os valores ajustados, e retângulos e subdivisões são
    recalculados, com novos quadrados e novas transparências.

    As paletas são criadas só na primeira chamada. A dos retângulos fica
    em ``paleta``, compartilhada com as subdivisões, e cada nova chamada
    segue do ponto onde a anterior parou. A do traço fica em
    ``paleta_traco``, e ``cor_traco`` começa na primeira cor dela.

    :returns: as configurações atuais.
    """
    global configuracoes
    if configuracoes is None:
        paleta = deque(gera_paleta("tons-azul-01", como_deque=True))
        paleta_traco = deque(gera_paleta("tons-azul-01", como_deque=True))
        transparencia_min_max = (60, 80)
        retangulos = _calcula_retangulos(paleta, LARGURA_RETANGULO)
        subdivisoes = _calcula_subdivisoes(
            retangulos, transparencia_min_max, TAMANHO_MINIMO, PROFUNDIDADE, paleta
        )
        configuracoes = Configuracoes(
            cor_fundo=py5.color(0),
            paleta=paleta,
            paleta_traco=paleta_traco,
            largura_retangulo=LARGURA_RETANGULO,
            retangulos=retangulos,
            tamanho_minimo=TAMANHO_MINIMO,
            profundidade=PROFUNDIDADE,
            subdivisoes=subdivisoes,
            traco=2,
            cor_traco=paleta_traco[0],
            transparencia_min_max=transparencia_min_max,
            rotacao=ROTACAO_INICIAL,
            imagem_fundo=carrega_imagem_recursos("selfie.jpg"),
        )
    else:
        cfg = configuracoes
        cfg.retangulos = _calcula_retangulos(cfg.paleta, int(cfg.largura_retangulo))
        cfg.subdivisoes = _calcula_subdivisoes(
            cfg.retangulos,
            cfg.transparencia_min_max,
            int(cfg.tamanho_minimo),
            int(cfg.profundidade),
            cfg.paleta,
        )
    return configuracoes


def setup():
    """Inicializa o sketch.

    Define a janela com painel de teclas e desenho
    (:data:`~sketches.utils.helpers.paineis.JANELA`), ativa P3D, o
    modo de cor RGB e ``rect_mode(CORNERS)`` e chama :func:`inicializa`.
    """
    global teclado
    py5.size(*p.JANELA, py5.P3D)
    py5.color_mode(py5.RGB)
    py5.rect_mode(py5.CORNERS)
    configuracoes = inicializa()
    teclado = _teclado(configuracoes)


def desenha(configuracoes: Configuracoes):
    """Desenha o quadro atual.

    Sobre a imagem de fundo, que fica fixa na área interna, pinta as
    subdivisões sem traço e, por cima, só o contorno de cada retângulo.
    Subdivisões e contornos giram ``rotacao`` graus em torno de
    ``helpers.DIMENSOES.centro``. Ao final, renderiza a moldura de
    créditos e o painel de teclas à esquerda.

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
    with py5.push():
        centro_x, centro_y = helpers.DIMENSOES.centro
        py5.translate(centro_x, centro_y, 0)
        py5.rotate_z(float(py5.radians(configuracoes.rotacao)))
        py5.stroke(configuracoes.cor_traco)
        traco_interno = configuracoes.traco * 0.5
        py5.stroke_weight(traco_interno)
        for x0, y0, x1, y1, cor in configuracoes.subdivisoes:
            py5.fill(cor)
            py5.rect(x0 - centro_x, y0 - centro_y, x1 - centro_x, y1 - centro_y)
        py5.no_fill()
        py5.stroke(configuracoes.cor_traco)
        py5.stroke_weight(configuracoes.traco)
        for x0, y0, x1, y1, _ in configuracoes.retangulos:
            py5.rect(x0 - centro_x, y0 - centro_y, x1 - centro_x, y1 - centro_y)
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
