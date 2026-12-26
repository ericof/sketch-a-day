"""Janela com dois painéis: teclas à esquerda, desenho à direita.

A janela tem :data:`JANELA` pixels: um painel de :data:`LARGURA_PAINEL` à
esquerda, com as teclas do sketch e seus valores atuais, e o desenho em
``DIMENSOES.external`` à direita. Só o desenho vai para o PNG.

Uso num sketch P3D::

    def setup():
        py5.size(*paineis.JANELA, py5.P3D)

    def draw():
        paineis.camera_desenho()
        py5.background(cor_fundo)
        ...  # desenho em 0..largura, como num sketch 1:1
        canvas.sketch_frame(sketch, ...)
        paineis.desenha_painel(teclado)

    def key_pressed():
        teclado.trata(py5.key)

    def save_and_close():
        py5.no_loop()
        paineis.salva_desenho(sketch)
        py5.exit_sketch()

    teclado = paineis.Teclado(configuracoes, [
        paineis.Acao(" ", "salva e encerra", save_and_close),
        paineis.Controle("tamanho", "tamanho", "+", "-", 2, limites=(10, 40)),
        paineis.Controle("h_base", "matiz", ">", "<", 10, ciclo=360),
    ])

``py5.mouse_x`` continua em coordenadas da janela: no desenho, use
``py5.mouse_x - LARGURA_PAINEL``.
"""

from collections.abc import Callable
from collections.abc import Sequence
from dataclasses import dataclass
from PIL import Image
from sketches.utils.data import SketchInfo
from sketches.utils.helpers.sketches import DIMENSOES

import py5


LARGURA_PAINEL = 200
"""Largura, em pixels, do painel de teclas."""

JANELA = (LARGURA_PAINEL + DIMENSOES.external[0], DIMENSOES.external[1])
"""Dimensões da janela: painel de teclas mais o desenho."""

MARGEM = 16
FONTE = "Menlo"


NOMES_TECLAS = {" ": "espaço"}
"""Rótulo no painel para teclas sem representação visível."""


def _rotulo(tecla: str) -> str:
    """Rótulo de uma tecla no painel.

    :param tecla: valor de ``py5.key``.
    :returns: o nome em :data:`NOMES_TECLAS`, ou a própria tecla.
    """
    return NOMES_TECLAS.get(tecla, tecla)


@dataclass(frozen=True)
class Acao:
    """Tecla que executa uma função, sem parâmetro associado.

    :param tecla: valor de ``py5.key`` que dispara a ação.
    :param descricao: texto do painel.
    :param executa: função chamada sem argumentos.
    """

    tecla: str
    descricao: str
    executa: Callable[[], object]


@dataclass(frozen=True)
class Controle:
    """Par de teclas que soma ou subtrai ``passo`` de um atributo.

    O atributo pertence ao objeto de configurações entregue ao
    :class:`Teclado`. O novo valor é arredondado a duas casas e, conforme
    o caso, limitado a ``limites`` ou dado módulo ``ciclo``.

    :param atributo: nome do atributo nas configurações.
    :param descricao: texto do painel.
    :param mais: tecla que soma ``passo``.
    :param menos: tecla que subtrai ``passo``.
    :param passo: incremento de cada toque.
    :param limites: faixa ``(minimo, maximo)``; ``None`` para não limitar.
    :param ciclo: módulo para valores circulares, como matiz em 360;
        ``None`` para não ciclar. Ignorado quando há ``limites``.
    :param ao_mudar: função chamada, sem argumentos, só quando o valor
        muda; ex. recalcular a grade.
    """

    atributo: str
    descricao: str
    mais: str
    menos: str
    passo: float
    limites: tuple[float, float] | None = None
    ciclo: float | None = None
    ao_mudar: Callable[[], object] | None = None

    def novo_valor(self, atual: float, sinal: int) -> float:
        """Calcula o valor depois de um toque.

        :param atual: valor atual do atributo.
        :param sinal: ``1`` para :attr:`mais`, ``-1`` para :attr:`menos`.
        :returns: o novo valor, limitado ou ciclado e arredondado.
        """
        novo = atual + sinal * self.passo
        if self.limites is not None:
            minimo, maximo = self.limites
            novo = min(max(novo, minimo), maximo)
        elif self.ciclo is not None:
            novo = novo % self.ciclo
        return round(novo, 2)


class Teclado:
    """Teclas de um sketch: despacho no ``key_pressed`` e linhas do painel.

    :param configuracoes: objeto cujos atributos os :class:`Controle`
        alteram, em geral o dataclass ``Configuracoes`` do sketch.
    :param itens: ações e controles, na ordem do painel.
    :raises ValueError: se duas entradas usam a mesma tecla.
    :raises AttributeError: se um controle aponta para um atributo que
        as configurações não têm.
    """

    def __init__(self, configuracoes: object, itens: Sequence[Acao | Controle]):
        self.configuracoes = configuracoes
        self.itens = list(itens)
        self._despacho: dict[str, tuple[Acao | Controle, int]] = {}
        for item in self.itens:
            if isinstance(item, Acao):
                self._registra(item.tecla, item, 0)
            else:
                getattr(configuracoes, item.atributo)
                self._registra(item.mais, item, 1)
                self._registra(item.menos, item, -1)

    def _registra(self, tecla: str, item: Acao | Controle, sinal: int):
        """Associa uma tecla a um item, recusando duplicatas.

        :param tecla: valor de ``py5.key``.
        :param item: ação ou controle disparado pela tecla.
        :param sinal: ``1`` / ``-1`` para controles, ``0`` para ações.
        :raises ValueError: se a tecla já está associada.
        """
        if tecla in self._despacho:
            raise ValueError(f"Tecla {tecla!r} usada duas vezes")
        self._despacho[tecla] = (item, sinal)

    def trata(self, tecla: str) -> bool:
        """Executa a ação ou ajusta o controle associado à tecla.

        :param tecla: valor de ``py5.key``.
        :returns: ``True`` se a tecla é do teclado; ``False`` se não é.
        """
        entrada = self._despacho.get(tecla)
        if entrada is None:
            return False
        item, sinal = entrada
        if isinstance(item, Acao):
            item.executa()
            return True
        atual = getattr(self.configuracoes, item.atributo)
        novo = item.novo_valor(atual, sinal)
        if novo != atual:
            setattr(self.configuracoes, item.atributo, novo)
            if item.ao_mudar is not None:
                item.ao_mudar()
        return True

    def linhas(self) -> list[tuple[str, str, object | None]]:
        """Linhas do painel, com os valores lidos agora.

        :returns: tuplas ``(teclas, descricao, valor)``; ``valor`` é
            ``None`` para ações.
        """
        resultado: list[tuple[str, str, object | None]] = []
        for item in self.itens:
            if isinstance(item, Acao):
                resultado.append((_rotulo(item.tecla), item.descricao, None))
            else:
                teclas = f"{_rotulo(item.mais)} / {_rotulo(item.menos)}"
                valor = getattr(self.configuracoes, item.atributo)
                resultado.append((teclas, item.descricao, valor))
        return resultado


_fontes: dict[tuple[str, int], py5.Py5Font] = {}


def _fonte(nome: str, tamanho: int) -> py5.Py5Font:
    """Cria a fonte na primeira chamada e a reaproveita nos frames seguintes.

    :param nome: nome da fonte.
    :param tamanho: tamanho em pixels.
    :returns: a fonte.
    """
    chave = (nome, tamanho)
    if chave not in _fontes:
        _fontes[chave] = py5.create_font(nome, tamanho, True)
    return _fontes[chave]


def _formata(valor: object) -> str:
    """Formata o valor de um parâmetro para o painel.

    :param valor: valor atual.
    :returns: texto curto; floats com até duas casas.
    """
    if isinstance(valor, float):
        return f"{valor:.2f}".rstrip("0").rstrip(".")
    return str(valor)


def camera_desenho():
    """Centra a câmera P3D no desenho, com o painel fora do eixo.

    Reproduz a câmera padrão de um sketch em ``DIMENSOES.external`` (campo
    de visão de 60°, olho no centro do desenho) e estende o ``frustum``
    :data:`LARGURA_PAINEL` pixels à esquerda. O desenho continua em
    coordenadas ``0..largura`` com a mesma perspectiva de uma janela 1:1;
    o painel ocupa ``x`` em ``-LARGURA_PAINEL..0``.

    Chamar no início de cada ``draw``, antes de desenhar. Só para P3D.
    """
    largura, altura = DIMENSOES.external
    cx, cy = largura / 2, altura / 2
    # 1 / tan(30°) = sqrt(3): distância da câmera padrão do Processing.
    z = cy * 3**0.5
    perto, longe = z / 10, z * 10
    escala = perto / z
    py5.camera(cx, cy, z, cx, cy, 0, 0, 1, 0)
    py5.frustum(
        (-cx - LARGURA_PAINEL) * escala,
        (largura - cx) * escala,
        -cy * escala,
        (altura - cy) * escala,
        perto,
        longe,
    )


def desenha_painel(
    teclado: Teclado,
    cor_fundo: str = "#111",
    cor_texto: str = "#FFF",
    cor_descricao: str = "#999",
    titulo: str = "Teclas",
):
    """Desenha o painel de teclas à esquerda do desenho.

    Cada item do :class:`Teclado` ocupa duas linhas: as teclas, com o
    valor atual alinhado à direita (só controles), e a descrição abaixo.
    O painel é desenhado sem teste de profundidade e sem luzes, por cima
    de qualquer forma do desenho que avance sobre ele; chamar por último
    no ``draw``, depois de :func:`camera_desenho`.

    :param teclado: teclas do sketch, na ordem de exibição.
    :param cor_fundo: cor do fundo do painel.
    :param cor_texto: cor das teclas e dos valores.
    :param cor_descricao: cor das descrições.
    :param titulo: título no topo do painel.
    """
    altura = JANELA[1]
    direita = LARGURA_PAINEL - MARGEM
    py5.hint(py5.DISABLE_DEPTH_TEST)
    try:
        with py5.push():
            py5.no_lights()
            py5.translate(-LARGURA_PAINEL, 0)
            py5.rect_mode(py5.CORNER)
            py5.no_stroke()
            py5.fill(py5.color(cor_fundo))
            py5.rect(0, 0, LARGURA_PAINEL, altura)

            py5.text_align(py5.LEFT, py5.TOP)
            py5.fill(py5.color(cor_texto))
            py5.text_font(_fonte(FONTE, 18))
            py5.text(titulo, MARGEM, MARGEM)

            y = MARGEM + 40
            for teclas, descricao, valor in teclado.linhas():
                py5.text_font(_fonte(FONTE, 14))
                py5.fill(py5.color(cor_texto))
                py5.text_align(py5.LEFT, py5.TOP)
                py5.text(teclas, MARGEM, y)
                if valor is not None:
                    py5.text_align(py5.RIGHT, py5.TOP)
                    py5.text(_formata(valor), direita, y)
                py5.text_font(_fonte(FONTE, 11))
                py5.fill(py5.color(cor_descricao))
                py5.text_align(py5.LEFT, py5.TOP)
                py5.text(descricao, MARGEM, y + 18)
                y += 42
    finally:
        py5.hint(py5.ENABLE_DEPTH_TEST)


def salva_desenho(sketch: SketchInfo):
    """Salva só o painel do desenho, sem o painel de teclas.

    O arquivo tem sempre ``DIMENSOES.external`` pixels. ``get_pixels`` lê
    pixels físicos: numa tela Retina, com densidade 2, o recorte tem o
    dobro do lado e é reduzido pela média antes de salvar.

    :param sketch: informações do sketch; definem caminho e formato.
    """
    largura, altura = DIMENSOES.external
    densidade = py5.pixel_width // py5.width
    recorte = py5.get_pixels(
        LARGURA_PAINEL * densidade, 0, largura * densidade, altura * densidade
    )
    recorte.load_np_pixels()
    # np_pixels é ARGB; o PNG leva só RGB.
    imagem = Image.fromarray(recorte.np_pixels[:, :, 1:]).reduce(densidade)
    imagem.save(sketch.path / f"{sketch.day}.{sketch.format}")
