"""2026-12-15
Vitral 03
Inspirado em vitrais, sketch com hexágonos e octágonos.
ericof.com|https://ericof.com/en/sketches/2023-06-01
png
Sketch,py5,CreativeCoding,Mosaico,Vitral
"""

from dataclasses import dataclass
from sketches.utils.draw import canvas
from sketches.utils.draw.formas import gera_hexagono
from sketches.utils.draw.formas import gera_octagono
from sketches.utils.draw.grade import cria_grade_ex
from sketches.utils.helpers import paineis as p
from sketches.utils.helpers import sketches as helpers
from sketches.utils.helpers import timing

import py5


sketch = helpers.info_for_sketch(__file__, __doc__)


@dataclass
class Configuracoes:
    cor_fundo: int
    tamanho: int
    h_base: int
    h_jitter: int
    banda: int
    celula_x: int
    celula_y: int
    celulas: int
    bloco: int
    fator_angulo: float
    s_min: int
    b_max: int
    t_base: int


configuracoes = Configuracoes(
    cor_fundo=py5.color(0),
    tamanho=30,
    h_base=60,
    h_jitter=30,
    banda=20,
    celula_x=0,
    celula_y=0,
    celulas=1,
    bloco=2,
    fator_angulo=0.2,
    s_min=60,
    b_max=100,
    t_base=70,
)

hexagono: py5.Py5Shape | None = None
octagono: py5.Py5Shape | None = None
grade: list[tuple[int, float, int, float]] | None = None
variacoes: dict[tuple[int, int], tuple[float, float]] = {}
tecla_pendente: str | None = None
"""Última tecla tratada, até o próximo frame ser cronometrado."""


def resumo() -> str:
    """Resume os parâmetros atuais para o rodapé e para o log."""
    cfg = configuracoes
    return (
        f"T: {cfg.tamanho}, H: {cfg.h_base}, Bloco: {cfg.bloco}, "
        f"Ang: {cfg.fator_angulo:.1f}, S: {cfg.s_min}, B: {cfg.b_max}, "
        f"A: {cfg.t_base}"
    )


def pos(pos: float) -> float:
    """Aplica jitter aleatório uniforme a uma coordenada.

    Soma um inteiro sorteado em ``[-banda, banda]`` à coordenada
    recebida, quebrando o alinhamento perfeito da grade e dando um ar
    artesanal — como peças de vitral cortadas à mão — ao mosaico.

    :param pos: coordenada original (``x`` ou ``y``) em pixels.
    :returns: coordenada deslocada em até ``±banda`` pixels.
    """
    banda = configuracoes.banda
    return pos + py5.random_int(-banda, banda)


def calcula_grade() -> list[tuple[int, float, int, float]]:
    """Calcula a grade escalonada de células para posicionar os elementos.

    Sorteia novas dimensões de célula (``celula_x`` e ``celula_y``) num
    intervalo entre ``1.2x`` e ``1.5x`` ``tamanho``, atualiza
    ``celulas`` (número aproximado de colunas, usado no cálculo do
    brilho radial em :func:`cores_elemento`) e gera a grade alternada
    via :func:`cria_grade_ex`. Em seguida aplica :func:`pos` a cada
    coordenada, introduzindo jitter de ``±banda`` pixels para suavizar
    o alinhamento. Cada item devolvido é a tupla ``(idx, x, idy, y)``
    com índices e coordenadas já deslocadas. Por fim, sorteia as
    variações de cor da nova grade com :func:`sorteia_variacoes`.

    :returns: lista de tuplas ``(idx, x, idy, y)``.
    """
    global grade
    tamanho = configuracoes.tamanho
    configuracoes.celula_x = int(tamanho * py5.random(0.8, 1.5))
    configuracoes.celula_y = int(tamanho * py5.random(1.2, 1.5))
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
    grade = [(idx, pos(x), idy, pos(y)) for idx, x, idy, y in grade]
    sorteia_variacoes()
    return grade


def sorteia_variacoes():
    """Sorteia a variação de matiz e de saturação de cada bloco da grade.

    Agrupa os elementos em blocos de ``bloco x bloco`` índices e
    sorteia, para cada bloco, um par ``(var_h, var_s)`` com
    ``var_h`` em ``[-1, 1]`` e ``var_s`` em ``[0, 1]``. Os elementos
    de um bloco compartilham o tom; blocos vizinhos são independentes,
    sem a progressão linear que formava diagonais.
    """
    global variacoes
    bloco = configuracoes.bloco
    variacoes = {}
    for idx, _, idy, _ in grade or []:
        chave = (idx // bloco, idy // bloco)
        if chave not in variacoes:
            variacoes[chave] = (py5.random(-1, 1), py5.random(0, 1))


def cores_elemento(idx: int, idy: int, angulo: float) -> tuple[int, int]:
    """Deriva as cores de traço e preenchimento de um elemento da grade.

    A paleta é **analógica em torno de** ``h_base``: cada bloco de
    ``bloco x bloco`` elementos recebe de :func:`sorteia_variacoes` um
    desvio de matiz em ``[-h_jitter, +h_jitter]``, mantendo todas as
    peças como variações de uma mesma cor. O ``angulo`` adiciona um
    deslocamento extra de matiz (``angulo · fator_angulo``) para
    diferenciar as camadas rotacionadas.

    A saturação vai de ``s_min`` a ``100``, também sorteada por bloco.
    O brilho mantém a vinheta em distância de Manhattan
    (``b_max - (|cx - idx| + |cy - idy|)``, com
    ``cx = cy = celulas // 2``), escurecendo os elementos longe do
    centro. A transparência é ``t = angulo / 6 + t_base`` e o traço
    permanece escuro (``saturação 30``, ``brilho 0``), reforçando o
    efeito de vitral.

    :param idx: índice da coluna na grade.
    :param idy: índice da linha na grade.
    :param angulo: ângulo, em graus, usado como offset adicional do
        matiz e para modular a transparência do preenchimento.
    :returns: par ``(traco, cor)`` com os valores ``py5.color`` para
        stroke e fill.
    """
    cfg = configuracoes
    centro = cfg.celulas // 2
    var_h, var_s = variacoes[(idx // cfg.bloco, idy // cfg.bloco)]
    h = (cfg.h_base + var_h * cfg.h_jitter + angulo * cfg.fator_angulo) % 360
    s = cfg.s_min + var_s * (100 - cfg.s_min)
    b = cfg.b_max - (abs(centro - idx) + abs(centro - idy))
    t = angulo / 6 + cfg.t_base
    traco = py5.color(h, 30, 0)
    cor = py5.color(h, s, b, t)
    return traco, cor


def setup():
    """Inicializa o sketch.

    Define a janela com painel de teclas e desenho
    (:data:`~sketches.utils.helpers.paineis.JANELA`), ativa P3D e o
    modo de cor HSB, cria os shapes-base (hexágono e octágono) e calcula
    a grade inicial.
    """
    global hexagono, octagono
    py5.size(*p.JANELA, py5.P3D)
    py5.shape_mode(py5.CENTER)
    py5.color_mode(py5.HSB, 360, 100, 100)
    hexagono = gera_hexagono()
    octagono = gera_octagono()
    calcula_grade()


def desenha():
    """Desenha o quadro atual com três camadas rotacionadas.

    A uma profundidade ``z=-20``, empilha **três** camadas rotacionadas
    em torno do eixo Y (``0°``, ``30°`` e ``60°``). Em cada camada,
    percorre toda a grade escolhendo a forma pela regra
    ``(idx + idy) % 4 == 0``: as células marcadas recebem **hexágono**
    em escala ``celula · 1.4`` com traço fino (``stroke weight 3``); as
    demais recebem **octágono** em escala ``celula · 1.2`` com traço
    espesso (``stroke weight 8``). O contraste entre traços — hexágonos
    delicados destacando o miolo, octágonos com "chumbo" grosso — é o
    que cria o efeito de vitral. As cores vêm de :func:`cores_elemento`
    recebendo o ``angulo`` da camada, deslocando matiz e transparência
    entre as três.

    Ao final, renderiza a moldura de créditos do sketch e o painel de
    teclas à esquerda.
    """
    cor_fundo = configuracoes.cor_fundo
    celula_x = configuracoes.celula_x
    celula_y = configuracoes.celula_y
    p.camera_desenho()
    py5.background(cor_fundo)
    if grade and hexagono and octagono:
        with py5.push():
            py5.translate(0, 0, -20)
            for angulo in range(0, 90, 30):
                with py5.push():
                    py5.rotate_y(py5.radians(angulo))
                    for idx, x, idy, y in grade:
                        traco, cor = cores_elemento(idx, idy, angulo)
                        if (idx + idy) % 4 == 0:
                            forma = hexagono
                            mult = 1.4
                            traco_peso = 1
                        else:
                            forma = octagono
                            mult = 1.2
                            traco_peso = 3
                        forma.set_stroke(traco)
                        forma.set_stroke_weight(traco_peso)
                        forma.set_fill(cor)
                        py5.shape(forma, x, y, celula_x * mult, celula_y * mult)
    msg = resumo()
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
    if tecla_pendente is None:
        desenha()
        return
    with timing.report_time(f"Frame após tecla {tecla_pendente!r}"):
        desenha()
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
        print(resumo())
        tecla_pendente = key


def save_and_close():
    """Pausa o loop, salva o PNG do desenho (sem o painel) e encerra."""
    py5.no_loop()
    p.salva_desenho(sketch)
    py5.exit_sketch()


teclado = p.Teclado(
    configuracoes,
    [
        p.Acao(" ", "salva e encerra", save_and_close),
        p.Acao("r", "sorteia nova grade", calcula_grade),
        # O piso de ``tamanho`` evita célula de largura zero no sorteio.
        p.Controle(
            "tamanho",
            "tamanho da célula",
            "+",
            "-",
            2,
            limites=(10, 40),
            ao_mudar=calcula_grade,
        ),
        p.Controle("h_base", "matiz base", ">", "<", 10, ciclo=360),
        p.Controle(
            "bloco",
            "bloco de cor",
            "]",
            "[",
            1,
            limites=(2, 4),
            ao_mudar=sorteia_variacoes,
        ),
        p.Controle("fator_angulo", "matiz por camada", "e", "q", 0.1, limites=(0, 1)),
        p.Controle("s_min", "saturação mínima", "w", "s", 5, limites=(75, 95)),
        # Piso de ``b_max``: com ``tamanho`` no mínimo, a distância de
        # Manhattan ao centro chega a ~72 e os cantos escurecem.
        p.Controle("b_max", "brilho máximo", "d", "a", 5, limites=(50, 80)),
        # O teto de ``t_base`` mantém ``t`` em até 100 na camada de 60°.
        p.Controle("t_base", "transparência", "t", "g", 5, limites=(20, 90)),
    ],
)
"""Ações e controles do sketch; alimenta :func:`key_pressed` e o painel."""


if __name__ == "__main__":
    py5.run_sketch()
