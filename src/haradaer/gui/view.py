"""Vista do diagrama: zoom, rolagem, gestos de trackpad (RF-15) e as ferramentas de edição.

Gestos verificados em Linux/Wayland com Qt 6.12 (`docs/INVESTIGACOES.md`):
- pinça chega como `QNativeGestureEvent` do tipo `ZoomNativeGesture`, com o fator no `value()`;
- rolagem com dois dedos chega como `QWheelEvent` com `pixelDelta`;
- `QPinchGesture` não é usado: não dispara no Wayland.

Ferramentas: selecionar (clicar, arrastar, laço), criar elemento (um clique), criar Texto (um
clique, ou arrastar para dar o tamanho) e conectar (arrastar de um elemento a outro). A vista só
traduz o mouse em pedidos ao `Editor`.
"""

from __future__ import annotations

import math
import sys
from typing import NamedTuple

import shiboken6
from PySide6.QtCore import QEvent, QPointF, QRect, QRectF, Qt, QUrl, Signal
from PySide6.QtGui import (
    QActionGroup,
    QColor,
    QContextMenuEvent,
    QCursor,
    QDesktopServices,
    QKeyEvent,
    QMouseEvent,
    QNativeGestureEvent,
    QPainter,
    QPainterPath,
    QPen,
    QWheelEvent,
)
from PySide6.QtWidgets import (
    QGraphicsLineItem,
    QGraphicsPathItem,
    QGraphicsRectItem,
    QGraphicsScene,
    QGraphicsView,
    QMenu,
    QMessageBox,
)

from haradaer.core.appearance import FontSpec, ShapeOp, TextOp
from haradaer.core.appearance.describe import TEXT_AREA_INSET, font_of
from haradaer.core.commands import (
    can_move,
    connection_path,
    is_text_area,
    lost_on_type_change,
    nested_nodes,
    node_type_family,
    text_area_rect,
    text_of,
)
from haradaer.core.figures.factory import KINDS, TEXT_AREA, TEXT_AREA_SIZE, create_text_area
from haradaer.core.figures.types import ConnectionFigure, NodeFigure
from haradaer.core.geometry import Rect, nearest_segment, node_rect
from haradaer.core.model.element import Element
from haradaer.core.rules import is_valid_connection
from haradaer.gui.editor import Editor
from haradaer.gui.inline_edit import InlineEdit, InlineTextEdit
from haradaer.gui.qt_utils import qfont
from haradaer.gui.scene.items import FigureItem, op_bounds
from haradaer.gui.theme import current_theme
from haradaer.i18n import N_, _

MIN_ZOOM = 0.05
MAX_ZOOM = 20.0
WHEEL_ZOOM_PER_NOTCH = 1.0015  # por unidade de angleDelta (120 por "clique" da roda)
# Ctrl++ e Ctrl+- param nestes níveis, como no LibreOffice e no Okular; a roda do mouse e o
# zoom digitado na barra de status continuam livres
ZOOM_LEVELS = (
    0.05,
    0.1,
    0.25,
    0.33,
    0.5,
    0.67,
    0.75,
    1.0,
    1.25,
    1.5,
    2.0,
    3.0,
    4.0,
    6.0,
    8.0,
    12.0,
    16.0,
    20.0,
)
DRAG_THRESHOLD = 3.0  # pixels da tela antes de um clique virar arrasto

GENERALIZATION_LABEL_FONT = FontSpec(size=12.0, italic=True)
VALID_COLOR = QColor(0, 150, 60)
INVALID_COLOR = QColor(220, 0, 0)
# Alvo mínimo de clique das alças, em pixels da tela (guia de interface, EDI-02 e ACE-06)
HANDLE_TARGET_PX = 24.0


def preview_colors() -> tuple[QColor, QColor, QColor]:
    """Neutra, válida e inválida das prévias ao arrastar, com 3:1 contra o fundo do tema
    (COR-04): no escuro, tons mais claros. O verde serve nos dois."""
    if current_theme().is_dark:
        return QColor(170, 170, 170), VALID_COLOR, QColor(255, 107, 107)
    return QColor(80, 80, 80), VALID_COLOR, INVALID_COLOR


GRID_SIZE = 10.0  # unidades do desenho
GRID_MIN_PX = 6.0  # abaixo disso a grade é desenhada com passo maior (só a vista)
HANDLE_PX = 7.0  # lado das alças de redimensionar, em pixels da tela
MID_HANDLE_PX = 5.0  # alça do meio de um trecho da linha (arrastar cria um vértice)
LINE_HIT_PX = 6.0  # distância, em pixels, para o duplo clique acertar a linha

# Alças: nome -> (lado horizontal, lado vertical) que ela mexe; -1 esquerda/cima, 1 direita/baixo.
HANDLES: dict[str, tuple[int, int]] = {
    "nw": (-1, -1),
    "n": (0, -1),
    "ne": (1, -1),
    "e": (1, 0),
    "se": (1, 1),
    "s": (0, 1),
    "sw": (-1, 1),
    "w": (-1, 0),
}
_HANDLE_CURSORS = {
    "nw": Qt.CursorShape.SizeFDiagCursor,
    "se": Qt.CursorShape.SizeFDiagCursor,
    "ne": Qt.CursorShape.SizeBDiagCursor,
    "sw": Qt.CursorShape.SizeBDiagCursor,
    "n": Qt.CursorShape.SizeVerCursor,
    "s": Qt.CursorShape.SizeVerCursor,
    "e": Qt.CursorShape.SizeHorCursor,
    "w": Qt.CursorShape.SizeHorCursor,
}


def resized_rect(
    original: tuple[float, float, float, float],
    alca: str,
    x: float,
    y: float,
    minimo: tuple[float, float],
) -> tuple[float, float, float, float]:
    """Caixa nova ao arrastar a alça até (x, y). O lado oposto fica parado; respeita o mínimo."""
    esquerda, topo, w, h = original
    direita, base = esquerda + w, topo + h
    lado_x, lado_y = HANDLES[alca]
    if lado_x < 0:
        esquerda = min(x, direita - minimo[0])
    elif lado_x > 0:
        direita = max(x, esquerda + minimo[0])
    if lado_y < 0:
        topo = min(y, base - minimo[1])
    elif lado_y > 0:
        base = max(y, topo + minimo[1])
    return (esquerda, topo, direita - esquerda, base - topo)


def figure_box(figura: Element | None) -> Rect | None:
    """A caixa de um elemento ER ou de um Texto; `None` para o resto."""
    if is_text_area(figura):
        return text_area_rect(figura)  # type: ignore[arg-type]
    return node_rect(figura) if isinstance(figura, NodeFigure) else None


# Links de um Texto que o Ctrl+clique abre (RF-28): só os da web e de e-mail.
LINK_SCHEMES = ("http", "https", "mailto")


class Tool(NamedTuple):
    kind: str  # "select", "create" ou "connect"
    tag: str | None = None


SELECT = Tool("select")


class DiagramView(QGraphicsView):
    zoom_changed = Signal(float)
    tool_changed = Signal(object)
    message = Signal(str)
    shortcut_key = Signal(str, bool)  # letra da Edição rápida e se o Shift estava apertado

    def __init__(self, scene: QGraphicsScene) -> None:
        super().__init__(scene)
        self._scene = scene  # o Qt não é dono da cena; sem isto ela pode ser coletada
        self.editor: Editor | None = None
        self.tool = SELECT
        self.quick_edit = False  # Edição rápida: atalhos de uma tecla e a ferramenta fica
        self._attached_owner: NodeFigure | None = None  # volta a ser selecionado depois do nome
        self._inline: InlineEdit | InlineTextEdit | None = None
        self.context_filler = None  # a janela põe aqui as ações do botão direito
        self._text_drag: tuple[QPointF, bool] | None = None  # Texto: canto inicial e se fica
        self._text_preview: QGraphicsRectItem | None = None
        self._hover_link: str | None = None
        self._drag_from: QPointF | None = None  # cena: onde o arrasto de elementos começou
        self._drag_origin_px: QPointF | None = None
        self._dragging = False
        self._creating = False
        self._pan_last: QPointF | None = None
        self._connect_from: NodeFigure | None = None
        self._preview: QGraphicsLineItem | None = None
        self.grid: float | None = None
        self._drag_start: QPointF | None = None  # cena: onde o arrasto começou (para a grade)
        self._drag_anchor: tuple[Element, float, float] | None = None
        self._drag_moved = (0.0, 0.0)
        self._resizing: tuple[Element, str, tuple[float, float, float, float]] | None = None
        self._bend_drag: tuple[ConnectionFigure, int] | None = None
        self._reconnecting: tuple[ConnectionFigure, str] | None = None
        self._reconnect_preview: QGraphicsPathItem | None = None
        scene.selectionChanged.connect(self._repaint_handles)
        scene.changed.connect(self._repaint_handles)
        self.setRenderHints(QPainter.RenderHint.Antialiasing | QPainter.RenderHint.TextAntialiasing)
        self.setTransformationAnchor(QGraphicsView.ViewportAnchor.AnchorUnderMouse)
        self.setResizeAnchor(QGraphicsView.ViewportAnchor.AnchorViewCenter)
        self.setAlignment(Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignTop)
        self.setDragMode(QGraphicsView.DragMode.RubberBandDrag)
        self.setViewportUpdateMode(QGraphicsView.ViewportUpdateMode.SmartViewportUpdate)

    # --- zoom --------------------------------------------------------------------------------

    @property
    def zoom(self) -> float:
        return self.transform().m11()

    def set_zoom(self, valor: float) -> None:
        valor = min(max(valor, MIN_ZOOM), MAX_ZOOM)
        self.resetTransform()
        self.scale(valor, valor)
        self.zoom_changed.emit(self.zoom)

    def zoom_by(self, fator: float) -> None:
        self.set_zoom(self.zoom * fator)

    def zoom_in(self) -> None:
        """O próximo nível acima do zoom atual, mesmo depois de um zoom livre (137% -> 150%)."""
        self.set_zoom(next((n for n in ZOOM_LEVELS if n > self.zoom * 1.001), MAX_ZOOM))

    def zoom_out(self) -> None:
        self.set_zoom(next((n for n in reversed(ZOOM_LEVELS) if n < self.zoom / 1.001), MIN_ZOOM))

    def zoom_actual(self) -> None:
        self.set_zoom(1.0)

    def zoom_fit(self) -> None:
        area: QRectF = self.scene().itemsBoundingRect()
        if area.isEmpty():
            return
        self.fitInView(area.adjusted(-20, -20, 20, 20), Qt.AspectRatioMode.KeepAspectRatio)
        self.set_zoom(self.zoom)  # aplica os limites e avisa quem acompanha o zoom

    def viewportEvent(self, event: QEvent) -> bool:
        if event.type() == QEvent.Type.NativeGesture and isinstance(event, QNativeGestureEvent):
            if event.gestureType() == Qt.NativeGestureType.ZoomNativeGesture:
                self.zoom_by(1.0 + event.value())
                event.accept()
                return True
        return super().viewportEvent(event)

    def wheelEvent(self, event: QWheelEvent) -> None:
        if event.modifiers() & Qt.KeyboardModifier.ControlModifier:
            self.zoom_by(WHEEL_ZOOM_PER_NOTCH ** event.angleDelta().y())
            event.accept()
            return
        pixels = event.pixelDelta()
        if not pixels.isNull():  # rolagem com dois dedos no trackpad
            horizontal, vertical = self.horizontalScrollBar(), self.verticalScrollBar()
            horizontal.setValue(horizontal.value() - pixels.x())
            vertical.setValue(vertical.value() - pixels.y())
            event.accept()
            return
        super().wheelEvent(event)

    # --- grade -------------------------------------------------------------------------------

    def set_grid(self, ligada: bool) -> None:
        """Mostra a grade e faz criar, mover e redimensionar encaixarem nela."""
        self.grid = GRID_SIZE if ligada else None
        self.resetCachedContent()
        self.viewport().update()

    def snap(self, valor: float) -> float:
        return valor if self.grid is None else round(valor / self.grid) * self.grid

    def drawBackground(self, painter: QPainter, rect: QRectF) -> None:
        super().drawBackground(painter, rect)
        if self.grid is None:
            return
        passo = self.grid
        while passo * self.zoom < GRID_MIN_PX:
            passo *= 5
        pen = QPen(current_theme().grid, 1)
        pen.setCosmetic(True)
        painter.setPen(pen)
        x = math.floor(rect.left() / passo) * passo
        while x <= rect.right():
            painter.drawLine(QPointF(x, rect.top()), QPointF(x, rect.bottom()))
            x += passo
        y = math.floor(rect.top() / passo) * passo
        while y <= rect.bottom():
            painter.drawLine(QPointF(rect.left(), y), QPointF(rect.right(), y))
            y += passo

    # --- alças de redimensionar --------------------------------------------------------------

    def _repaint_handles(self, *_args) -> None:
        if shiboken6.isValid(self):
            self.viewport().update()

    def resizable(self) -> Element | None:
        """O elemento (ou Texto) que mostra alças: só quando ele é o único selecionado."""
        if self.tool.kind != "select" or not shiboken6.isValid(self._scene):
            return None
        figuras = self._scene.selected_figures()
        if len(figuras) == 1 and figure_box(figuras[0]) is not None:
            return figuras[0]
        return None

    def handle_rects(self) -> dict[str, QRectF]:
        """Alças do elemento selecionado, em coordenadas da cena (tamanho fixo na tela)."""
        no = self.resizable()
        if no is None:
            return {}
        x, y, w, h = figure_box(no)  # type: ignore[misc]
        lado = HANDLE_PX / self.zoom
        alcas = {}
        for nome, (lado_x, lado_y) in HANDLES.items():
            cx = x + w * (lado_x + 1) / 2
            cy = y + h * (lado_y + 1) / 2
            alcas[nome] = QRectF(cx - lado / 2, cy - lado / 2, lado, lado)
        return alcas

    def _handle_at(self, pos: QPointF) -> str | None:
        """A alça de redimensionar sob o cursor, com área de clique de 24 px na tela (EDI-02);
        em elementos pequenos, onde as áreas se cruzam, vale a mais perto."""
        folga = max(2.0, (HANDLE_TARGET_PX - HANDLE_PX) / 2) / self.zoom
        perto = [
            ((q.center().x() - pos.x()) ** 2 + (q.center().y() - pos.y()) ** 2, nome)
            for nome, q in self.handle_rects().items()
            if q.adjusted(-folga, -folga, folga, folga).contains(pos)
        ]
        return min(perto)[1] if perto else None

    def drawForeground(self, painter: QPainter, rect: QRectF) -> None:
        super().drawForeground(painter, rect)
        pen = QPen(current_theme().accent, 1)
        pen.setCosmetic(True)
        painter.setPen(pen)
        painter.setBrush(QColor("white"))
        for quadro in self.handle_rects().values():
            painter.drawRect(quadro)
        for tipo, _indice, quadro in self.connection_handles():
            if tipo == "mid":
                painter.setBrush(current_theme().accent)
                painter.drawEllipse(quadro)
            else:
                painter.setBrush(
                    current_theme().accent if tipo in ("start", "end") else QColor("white")
                )
                painter.drawRect(quadro)

    # --- alças da linha de uma conexão --------------------------------------------------------

    def editable_connection(self) -> ConnectionFigure | None:
        """A conexão que mostra alças de vértice: só quando ela é a única selecionada."""
        if self.tool.kind != "select" or not shiboken6.isValid(self._scene):
            return None
        figuras = self._scene.selected_figures()
        if len(figuras) == 1 and isinstance(figuras[0], ConnectionFigure):
            if len(figuras[0].points) >= 2:
                return figuras[0]
        return None

    def connection_handles(self) -> list[tuple[str, int, QRectF]]:
        """Alças da conexão selecionada: pontas ("start", "end"), vértices ("bend", índice) e
        meio de cada trecho ("mid", índice do trecho), em coordenadas da cena."""
        conexao = self.editable_connection()
        if conexao is None:
            return []
        caminho = connection_path(conexao)
        lado, meio = HANDLE_PX / self.zoom, MID_HANDLE_PX / self.zoom

        def quadro(x: float, y: float, tamanho: float) -> QRectF:
            return QRectF(x - tamanho / 2, y - tamanho / 2, tamanho, tamanho)

        alcas = [("start", 0, quadro(*caminho[0], lado)), ("end", 0, quadro(*caminho[-1], lado))]
        alcas += [("bend", i, quadro(x, y, lado)) for i, (x, y) in enumerate(caminho[1:-1])]
        for i, ((x1, y1), (x2, y2)) in enumerate(zip(caminho, caminho[1:], strict=False)):
            alcas.append(("mid", i, quadro((x1 + x2) / 2, (y1 + y2) / 2, meio)))
        return alcas

    def _connection_handle_at(self, pos: QPointF) -> tuple[str, int] | None:
        """A alça sob o cursor, com área de clique de 24 px na tela (EDI-02). Onde duas áreas se
        cruzam (trechos curtos), vale a alça mais perto do cursor."""
        melhor: tuple[float, tuple[str, int]] | None = None
        for tipo, indice, quadro in self.connection_handles():
            folga = max(2.0 / self.zoom, (HANDLE_TARGET_PX / self.zoom - quadro.width()) / 2)
            if quadro.adjusted(-folga, -folga, folga, folga).contains(pos):
                centro = quadro.center()
                distancia = (centro.x() - pos.x()) ** 2 + (centro.y() - pos.y()) ** 2
                if tipo == "mid":
                    distancia += 1e-6  # empate: vértice e pontas antes do meio do trecho
                if melhor is None or distancia < melhor[0]:
                    melhor = (distancia, (tipo, indice))
        return melhor[1] if melhor else None

    def _begin_line_edit(self, alca: tuple[str, int], pos: QPointF) -> None:
        conexao = self.editable_connection()
        assert conexao is not None and self.editor is not None
        tipo, indice = alca
        if tipo in ("start", "end"):
            self._reconnecting = (conexao, tipo)
            self._reconnect_preview = QGraphicsPathItem()
            self._reconnect_preview.setZValue(1e9)
            self._scene.addItem(self._reconnect_preview)
            self._update_reconnect(pos)
            return
        self._scene.hold_extent(True)
        if tipo == "mid":
            self.editor.history.begin_macro(N_("Adicionar vértice"))
            self.editor.add_bend(conexao, indice, (self.snap(pos.x()), self.snap(pos.y())))
        else:
            self.editor.history.begin_macro(N_("Mover vértice"))
        self._bend_drag = (conexao, indice)

    def _drag_bend(self, pos: QPointF) -> None:
        assert self._bend_drag is not None and self.editor is not None
        conexao, indice = self._bend_drag
        ponto = (self.snap(pos.x()), self.snap(pos.y()))
        if connection_path(conexao)[indice + 1] != ponto:
            self.editor.move_bend(conexao, indice, ponto)

    def _end_bend_drag(self) -> None:
        if self._bend_drag is not None and self.editor is not None:
            self._bend_drag = None
            self.editor.history.end_macro()
            self._scene.hold_extent(False)

    def _update_reconnect(self, pos: QPointF) -> None:
        assert self._reconnecting is not None and self._reconnect_preview is not None
        conexao, ponta = self._reconnecting
        caminho = connection_path(conexao)
        if ponta == "start":
            caminho[0] = (pos.x(), pos.y())
        else:
            caminho[-1] = (pos.x(), pos.y())
        linha = QPainterPath(QPointF(*caminho[0]))
        for ponto in caminho[1:]:
            linha.lineTo(QPointF(*ponto))
        alvo = self._reconnect_target(pos)
        neutra, valida_cor, invalida_cor = preview_colors()
        cor = neutra
        if alvo is not None:
            inicio = alvo if ponta == "start" else conexao.start
            fim = conexao.end if ponta == "start" else alvo
            if inicio is not None and fim is not None:
                valida = is_valid_connection(conexao.tag, inicio.tag, fim.tag)
                cor = valida_cor if valida else invalida_cor
        pen = QPen(cor, 2, Qt.PenStyle.DashLine)
        pen.setCosmetic(True)
        self._reconnect_preview.setPen(pen)
        self._reconnect_preview.setPath(linha)

    def _reconnect_target(self, pos: QPointF) -> NodeFigure | None:
        assert self._reconnecting is not None
        conexao, ponta = self._reconnecting
        outro = conexao.end if ponta == "start" else conexao.start
        no = self._node_at(pos)
        return None if no is None or no is outro else no

    def _finish_reconnect(self, pos: QPointF | None) -> None:
        if self._reconnecting is None:
            return
        alvo = self._reconnect_target(pos) if pos is not None else None
        conexao, ponta = self._reconnecting
        self._reconnecting = None
        if self._reconnect_preview is not None:
            self._scene.removeItem(self._reconnect_preview)
            self._reconnect_preview = None
        if alvo is not None and self.editor is not None:
            self.editor.reconnect(conexao, ponta, alvo)
            self._scene.select_only(conexao)

    def _on_line(self, conexao: ConnectionFigure, pos: QPointF) -> tuple[int, float]:
        return nearest_segment(connection_path(conexao), (pos.x(), pos.y()))

    def _label_hit(self, item: FigureItem, pos: QPointF) -> bool:
        """O clique caiu no rótulo de texto da conexão (o da generalização é editável)."""
        return any(isinstance(op, TextOp) and op_bounds(op).contains(pos) for op in item.ops)

    def connection_menu(self, conexao: ConnectionFigure, pos: QPointF) -> QMenu:
        """Menu do botão direito sobre uma conexão."""
        assert self.editor is not None
        editor = self.editor
        menu = QMenu(self)
        alca = self._connection_handle_at(pos)
        if alca is not None and alca[0] == "bend":
            menu.addAction(_("&Remover vértice"), lambda: editor.remove_bend(conexao, alca[1]))
        else:
            trecho, _ponto = self._on_line(conexao, pos)
            ponto = (self.snap(pos.x()), self.snap(pos.y()))
            menu.addAction(
                _("&Adicionar vértice aqui"), lambda: editor.add_bend(conexao, trecho, ponto)
            )
        endireitar = menu.addAction(_("&Endireitar linha"), lambda: editor.straighten(conexao))
        endireitar.setEnabled(len(conexao.points) > 2)
        return menu

    def node_menu(self, no: NodeFigure) -> QMenu | None:
        """Menu do botão direito sobre um elemento: trocar o tipo dentro da família."""
        from haradaer.gui.shortcuts import key_of  # o módulo dos atalhos importa este

        familia = node_type_family(no.tag)
        if self.editor is None or len(familia) < 2:
            return None
        menu = QMenu(self)
        trocar = menu.addMenu(_("Trocar &tipo"))
        grupo = QActionGroup(trocar)
        for tag in familia:
            texto = _(KINDS[tag].label)
            tecla = key_of(Tool("create", tag))
            if self.quick_edit and tecla:
                texto += f"\t{tecla}"  # depois do tab, o Qt mostra na coluna dos atalhos
            acao = trocar.addAction(texto)
            acao.setCheckable(True)
            acao.setChecked(tag == no.tag)
            grupo.addAction(acao)
            acao.triggered.connect(lambda _x=False, t=tag: self.change_type(no, t))
        return menu

    def change_type(self, no: NodeFigure, tag: str) -> None:
        """Troca o tipo; pergunta antes se o tipo novo perde a instrução SQL ou o tipo SQL."""
        assert self.editor is not None
        perdas = lost_on_type_change(no, tag)
        if perdas:
            textos = {
                "sql": _("a instrução SQL do atributo derivado"),
                "tipo": _("o tipo SQL e a anulabilidade do atributo"),
            }
            resposta = QMessageBox.question(
                self,
                _("Trocar tipo"),
                _("Ao virar {tipo}, o elemento perde {perdas}. Trocar mesmo assim?").format(
                    tipo=_(KINDS[tag].label).lower(),
                    perdas=_(" e ").join(textos[p] for p in perdas),
                ),
            )
            if resposta != QMessageBox.StandardButton.Yes:
                return
        self.editor.change_node_type(no, tag)
        self._scene.select_only(no)

    def contextMenuEvent(self, event: QContextMenuEvent) -> None:
        """Botão direito: o menu do que está embaixo (trocar o tipo de um elemento, os vértices
        de uma conexão) e, depois, as ações sobre a seleção que a janela põe (`context_filler`).
        Clicar num elemento que já está na seleção mantém a seleção inteira."""
        if self.editor is None or self._inline is not None:
            super().contextMenuEvent(event)
            return
        pos = self.mapToScene(event.pos())
        selecao = self._scene.selected_figures()
        menu: QMenu | None = None
        no = self._node_at(pos)
        if no is not None:
            self._cancel_interaction()
            if not any(f is no for f in selecao):
                self._scene.select_only(no)
            menu = self.node_menu(no)
        elif self.tool.kind == "select":
            item = self._item_at(pos)
            conexao = self.editable_connection()
            if conexao is None or self._connection_handle_at(pos) is None:
                conexao = None
                if item is not None and item.is_connection:
                    assert isinstance(item.figure, ConnectionFigure)
                    conexao = item.figure
            if conexao is not None:
                if not any(f is conexao for f in selecao):
                    self._scene.select_only(conexao)
                menu = self.connection_menu(conexao, pos)
        elif self.tool.kind != "select":
            super().contextMenuEvent(event)
            return
        if menu is None:
            menu = QMenu(self)
        if self.context_filler is not None:
            self.context_filler(menu)
        if menu.isEmpty():
            menu.deleteLater()
            super().contextMenuEvent(event)
            return
        self.show_menu(menu, event.globalPos())
        menu.deleteLater()

    def show_menu(self, menu: QMenu, onde) -> None:
        menu.exec(onde)

    def _begin_resize(self, alca: str) -> None:
        no = self.resizable()
        assert no is not None and self.editor is not None
        rect = figure_box(no)
        assert rect is not None
        self._resizing = (no, alca, rect)
        self._scene.hold_extent(True)
        self.editor.history.begin_macro(N_("Redimensionar"))

    def _resize_to(self, pos: QPointF) -> None:
        assert self._resizing is not None and self.editor is not None
        no, alca, original = self._resizing
        rect = resized_rect(
            original, alca, self.snap(pos.x()), self.snap(pos.y()), self.editor.min_size(no)
        )
        if rect != figure_box(no):
            self.editor.resize(no, rect)

    def _end_resize(self) -> None:
        if self._resizing is not None and self.editor is not None:
            self._resizing = None
            self.editor.history.end_macro()
            self._scene.hold_extent(False)

    # --- ferramentas -------------------------------------------------------------------------

    def set_editor(self, editor: Editor) -> None:
        self._cancel_interaction()
        self.editor = editor

    def set_tool(self, tool: Tool) -> None:
        self._cancel_interaction()
        self.tool = tool
        self.viewport().setCursor(
            Qt.CursorShape.ArrowCursor if tool.kind == "select" else Qt.CursorShape.CrossCursor
        )
        self.tool_changed.emit(tool)

    def _cancel_interaction(self) -> None:
        self._end_text_drag()
        self._end_connection()
        self._end_resize()
        self._end_bend_drag()
        self._finish_reconnect(None)
        if self._inline is not None:
            self._inline.cancel()

    def _scene_pos(self, event: QMouseEvent) -> QPointF:
        return self.mapToScene(event.position().toPoint())

    def _node_at(self, pos: QPointF) -> NodeFigure | None:
        """O elemento sob o mouse, inclusive um que esteja dentro de um grupo."""
        item = self._item_at(pos, nodes_only=True)
        if item is None:
            return None
        if isinstance(item.figure, NodeFigure):
            return item.figure
        for no in reversed(nested_nodes(item.figure)):  # o de cima primeiro
            rect = node_rect(no)
            if rect is not None and QRectF(*rect).contains(pos):
                return no
        return None

    def _item_at(self, pos: QPointF, *, nodes_only: bool = False) -> FigureItem | None:
        for item in self._scene.items(pos):
            if isinstance(item, FigureItem) and not (nodes_only and item.is_connection):
                return item
        return None

    def mousePressEvent(self, event: QMouseEvent) -> None:
        if event.button() == Qt.MouseButton.MiddleButton:
            self._pan_last = event.position()
            self.viewport().setCursor(Qt.CursorShape.ClosedHandCursor)
            return
        if event.button() == Qt.MouseButton.LeftButton and self.editor is not None:
            pos = self._scene_pos(event)
            ctrl = event.modifiers() & Qt.KeyboardModifier.ControlModifier
            link = self.link_at(pos) if ctrl and self.tool.kind == "select" else None
            if link is not None:
                self.open_link(link)
                return
            tarefa = self.task_at(pos) if ctrl and self.tool.kind == "select" else None
            if tarefa is not None:
                self.editor.toggle_task(*tarefa)
                return
            alca = self._handle_at(pos)
            if alca is not None:
                self._begin_resize(alca)
                return
            alca_linha = self._connection_handle_at(pos)
            if alca_linha is not None:
                self._begin_line_edit(alca_linha, pos)
                return
            if self.tool.kind == "create" and self.tool.tag == TEXT_AREA:
                self._begin_text_drag(pos, keep_tool=self._keep_tool(event))
                return
            if self.tool.kind == "create":
                self._create(pos, keep_tool=self._keep_tool(event))
                return
            if self.tool.kind == "connect":
                self._begin_connection(pos)
                return
        super().mousePressEvent(event)
        if event.button() == Qt.MouseButton.LeftButton and self.tool.kind == "select":
            pos = self._scene_pos(event)
            item = self._item_at(pos)
            if item is not None and item.isSelected():
                self._drag_from, self._drag_origin_px = pos, event.position()
                self._dragging = False
                self._drag_start, self._drag_moved = pos, (0.0, 0.0)
                self._drag_anchor = None
                ancora = item.figure if figure_box(item.figure) is not None else None
                rect = figure_box(ancora)
                if ancora is not None and rect is not None:
                    self._drag_anchor = (ancora, rect[0], rect[1])

    def mouseMoveEvent(self, event: QMouseEvent) -> None:
        if self._pan_last is not None:
            delta = event.position() - self._pan_last
            self._pan_last = event.position()
            self.horizontalScrollBar().setValue(
                self.horizontalScrollBar().value() - round(delta.x())
            )
            self.verticalScrollBar().setValue(self.verticalScrollBar().value() - round(delta.y()))
            return
        if self._connect_from is not None:
            self._update_connection(self._scene_pos(event))
            return
        if self._text_drag is not None:
            self._update_text_drag(self._scene_pos(event))
            return
        if self._resizing is not None:
            self._resize_to(self._scene_pos(event))
            return
        if self._bend_drag is not None:
            self._drag_bend(self._scene_pos(event))
            return
        if self._reconnecting is not None:
            self._update_reconnect(self._scene_pos(event))
            return
        if self._drag_from is not None and self.editor is not None:
            self._drag_to(event)
            return
        if self.tool.kind == "select" and event.buttons() == Qt.MouseButton.NoButton:
            pos = self._scene_pos(event)
            alca = self._handle_at(pos)
            alca_linha = self._connection_handle_at(pos)
            link = self.link_at(pos)
            tarefa = self.task_at(pos) if link is None else None
            if alca is not None:
                cursor = _HANDLE_CURSORS[alca]
            elif alca_linha is not None:
                pontas = alca_linha[0] in ("start", "end")
                cursor = Qt.CursorShape.CrossCursor if pontas else Qt.CursorShape.SizeAllCursor
            elif link is not None or tarefa is not None:
                cursor = Qt.CursorShape.PointingHandCursor
            else:
                cursor = Qt.CursorShape.ArrowCursor
            self.viewport().setCursor(cursor)
            sob_o_mouse = link if link is not None else ("tarefa" if tarefa else None)
            if sob_o_mouse != self._hover_link:
                self._hover_link = sob_o_mouse
                tecla = "Cmd" if sys.platform == "darwin" else "Ctrl"
                if link is not None:
                    dica = _("{link} ({tecla}+clique abre)").format(link=link, tecla=tecla)
                elif tarefa is not None:
                    dica = _("{tecla}+clique marca ou desmarca a tarefa").format(tecla=tecla)
                else:
                    dica = ""
                self.message.emit(dica)
        super().mouseMoveEvent(event)

    def mouseReleaseEvent(self, event: QMouseEvent) -> None:
        if event.button() == Qt.MouseButton.MiddleButton and self._pan_last is not None:
            self._pan_last = None
            self.viewport().setCursor(
                Qt.CursorShape.ArrowCursor
                if self.tool.kind == "select"
                else Qt.CursorShape.CrossCursor
            )
            return
        if self._connect_from is not None and event.button() == Qt.MouseButton.LeftButton:
            self._finish_connection(
                self._scene_pos(event),
                keep_tool=self._keep_tool(event),
            )
            return
        if self._text_drag is not None and event.button() == Qt.MouseButton.LeftButton:
            self._finish_text_drag(self._scene_pos(event))
            return
        if self._resizing is not None and event.button() == Qt.MouseButton.LeftButton:
            self._end_resize()
            return
        if self._bend_drag is not None and event.button() == Qt.MouseButton.LeftButton:
            self._end_bend_drag()
            return
        if self._reconnecting is not None and event.button() == Qt.MouseButton.LeftButton:
            self._finish_reconnect(self._scene_pos(event))
            return
        if self._drag_from is not None:
            if self._dragging and self.editor is not None:
                self.editor.end_move()
                self._scene.hold_extent(False)
            self._drag_from = self._drag_origin_px = None
            self._dragging = False
        super().mouseReleaseEvent(event)

    def mouseDoubleClickEvent(self, event: QMouseEvent) -> None:
        if self.tool.kind == "select" and self.editor is not None:
            pos = self._scene_pos(event)
            alca = self._connection_handle_at(pos)
            conexao = self.editable_connection()
            if alca is not None and alca[0] == "bend" and conexao is not None:
                self.editor.remove_bend(conexao, alca[1])  # como o TerraER
                return
            item = self._item_at(pos)
            if item is not None and item.is_connection and not self._label_hit(item, pos):
                assert isinstance(item.figure, ConnectionFigure)
                trecho, distancia = self._on_line(item.figure, pos)
                if distancia * self.zoom <= LINE_HIT_PX:  # duplo clique na linha: novo vértice
                    ponto = (self.snap(pos.x()), self.snap(pos.y()))
                    self.editor.add_bend(item.figure, trecho, ponto)
                    self._scene.select_only(item.figure)
                    return
            if item is not None and is_text_area(item.figure):
                self._edit_text_area(item.figure)
                return
            if item is not None:
                no = self._node_at(pos) if item.figure.tag == "g" else None
                self._edit_text(no if no is not None else item.figure)
                return
        super().mouseDoubleClickEvent(event)

    def _keep_tool(self, event: QMouseEvent) -> bool:
        """Fica na ferramenta depois de criar: com a Edição rápida ligada, ou com o Shift; com
        as duas coisas, o Shift inverte e volta para a seleção."""
        shift = bool(event.modifiers() & Qt.KeyboardModifier.ShiftModifier)
        return shift != self.quick_edit

    def keyPressEvent(self, event: QKeyEvent) -> None:
        if event.key() in (Qt.Key.Key_Delete, Qt.Key.Key_Backspace) and self.editor is not None:
            self.editor.delete(self._scene.selected_figures())
            return
        if event.key() == Qt.Key.Key_Escape:
            self.set_tool(SELECT)
            return
        if self._move_by_arrow(event):
            return
        if self.quick_edit and self._quick_key(event):
            return
        super().keyPressEvent(event)

    _ARROWS = {
        Qt.Key.Key_Left: (-1, 0),
        Qt.Key.Key_Right: (1, 0),
        Qt.Key.Key_Up: (0, -1),
        Qt.Key.Key_Down: (0, 1),
    }

    def _move_by_arrow(self, event: QKeyEvent) -> bool:
        """Setas movem a seleção (TEC-04: posicionar sem o mouse): 1 unidade, ou 10 com Shift
        ou com a grade ligada. Sem seleção, as setas rolam o desenho, como antes."""
        direcao = self._ARROWS.get(Qt.Key(event.key()))
        if direcao is None or self.editor is None:
            return False
        modificadores = event.modifiers() & ~Qt.KeyboardModifier.KeypadModifier
        if modificadores & ~Qt.KeyboardModifier.ShiftModifier:
            return False
        figuras = self._scene.selected_figures()
        if not figuras:
            return False
        passo = 10 if (modificadores or self.grid) else 1
        self.editor.move(figuras, direcao[0] * passo, direcao[1] * passo)
        return True

    def _quick_key(self, event: QKeyEvent) -> bool:
        """Os atalhos de uma tecla. Só com Shift ou sem modificador: Ctrl e Alt ficam para os
        menus."""
        modificadores = event.modifiers() & ~Qt.KeyboardModifier.KeypadModifier
        shift = bool(modificadores & Qt.KeyboardModifier.ShiftModifier)
        if modificadores & ~Qt.KeyboardModifier.ShiftModifier:
            return False
        if event.key() == Qt.Key.Key_Space:
            self.create_at_cursor()
            return True
        tecla = event.key()
        if tecla == Qt.Key.Key_Exclam:  # Shift+1 no teclado americano e no ABNT
            tecla = Qt.Key.Key_1
        if Qt.Key.Key_A <= tecla <= Qt.Key.Key_Z or Qt.Key.Key_0 <= tecla <= Qt.Key.Key_9:
            self.shortcut_key.emit(chr(tecla), shift)
            return True
        return False

    def create_at_cursor(self) -> None:
        """Espaço: cria a ferramenta ativa onde está o mouse."""
        if self.editor is None or self.tool.kind != "create":
            self.message.emit(_("Espaço cria um elemento: escolha antes um elemento."))
            return
        ponto = self.viewport().mapFromGlobal(QCursor.pos())
        if not self.viewport().rect().contains(ponto):
            self.message.emit(_("Ponha o mouse sobre o desenho."))
            return
        if self.tool.tag == TEXT_AREA:
            self._new_text(self._default_text_box(self.mapToScene(ponto)), keep_tool=True)
            return
        self._create(self.mapToScene(ponto), keep_tool=True)

    def create_attached(self, tag: str, dono: NodeFigure) -> None:
        """Cria um atributo ao lado do dono, já ligado a ele, com o nome em edição."""
        assert self.editor is not None
        rect = node_rect(dono)
        if rect is None:
            return
        x, y = self._free_spot(rect)
        self.editor.history.begin_macro(N_("Criar"))
        self._creating = True
        no = self.editor.create(tag, self.snap(x), self.snap(y))
        self.editor.connect("lcaf", no, dono)
        self._scene.select_only(no)
        self._attached_owner = dono
        self._edit_text(no)
        if self._inline is None:
            self._inline_closed()

    def _free_spot(self, rect) -> tuple[float, float]:
        """Um lugar em volta do dono sem outro elemento por cima: acima primeiro, depois em
        volta, no sentido horário."""
        cx, cy = rect[0] + rect[2] / 2, rect[1] + rect[3] / 2
        raio_x, raio_y = rect[2] / 2 + 80, rect[3] / 2 + 50
        for volta in range(3):
            for angulo in range(-90, 270, 30):
                rad = math.radians(angulo + volta * 15)
                x = cx + math.cos(rad) * raio_x * (1 + volta * 0.6)
                y = cy + math.sin(rad) * raio_y * (1 + volta * 0.6)
                area = QRectF(x - 50, y - 20, 100, 40)
                if not any(isinstance(i, FigureItem) for i in self._scene.items(area)):
                    return x, y
        return cx, cy - raio_y

    # --- criar -------------------------------------------------------------------------------

    def _create(self, pos: QPointF, *, keep_tool: bool) -> None:
        assert self.editor is not None and self.tool.tag is not None
        self.editor.history.begin_macro(N_("Criar"))  # criar e dar nome é um passo só
        self._creating = True
        no = self.editor.create(self.tool.tag, self.snap(pos.x()), self.snap(pos.y()))
        self._scene.select_only(no)
        if not keep_tool:
            self.set_tool(SELECT)
        self._edit_text(no)
        if self._inline is None:
            self._finish_creation()

    def _finish_creation(self) -> None:
        if self._creating and self.editor is not None:
            self._creating = False
            self.editor.history.end_macro()

    # --- criar e editar Texto (RF-26) ---------------------------------------------------------

    def link_at(self, pos: QPointF) -> str | None:
        """O destino do link de um Texto sob o mouse, se houver (RF-28)."""
        for item in self._scene.items(pos):
            if isinstance(item, FigureItem) and is_text_area(item.figure):
                for op in item.ops:
                    if isinstance(op, TextOp) and op.link and op_bounds(op).contains(pos):
                        return op.link
                return None
        return None

    def task_at(self, pos: QPointF) -> tuple[Element, int] | None:
        """O Texto e a linha da tarefa cuja caixinha está sob o mouse (RF-28)."""
        for item in self._scene.items(pos):
            if isinstance(item, FigureItem) and is_text_area(item.figure):
                for op in item.ops:
                    if isinstance(op, ShapeOp) and op.task is not None:
                        folga = 2 / self.zoom
                        caixa = QRectF(op.x, op.y, op.w, op.h).adjusted(
                            -folga, -folga, folga, folga
                        )
                        if caixa.contains(pos):
                            return item.figure, op.task
                return None
        return None

    def open_link(self, link: str) -> None:
        """Abre no navegador (ou no e-mail); outros tipos de endereço não abrem."""
        url = QUrl(link)
        if url.scheme().lower() in LINK_SCHEMES:
            QDesktopServices.openUrl(url)
        else:
            self.message.emit(
                _("Só links da web (http, https) e de e-mail abrem: {link}").format(link=link)
            )

    def _default_text_box(self, centro: QPointF) -> Rect:
        """A caixa padrão do Texto, com o centro no ponto (o canto cai na grade)."""
        w, h = TEXT_AREA_SIZE
        return (self.snap(centro.x() - w / 2), self.snap(centro.y() - h / 2), w, h)

    def _begin_text_drag(self, pos: QPointF, *, keep_tool: bool) -> None:
        inicio = QPointF(self.snap(pos.x()), self.snap(pos.y()))
        self._text_drag = (inicio, keep_tool)
        self._text_preview = QGraphicsRectItem()
        self._text_preview.setZValue(1e9)
        pen = QPen(preview_colors()[0], 1, Qt.PenStyle.DashLine)
        pen.setCosmetic(True)
        self._text_preview.setPen(pen)
        self._scene.addItem(self._text_preview)
        self._update_text_drag(pos)

    def _text_drag_box(self, pos: QPointF) -> Rect | None:
        """A caixa arrastada, ou `None` se o arrasto foi curto (aí vale o tamanho padrão)."""
        assert self._text_drag is not None
        inicio = self._text_drag[0]
        fim = QPointF(self.snap(pos.x()), self.snap(pos.y()))
        if (self.mapFromScene(fim) - self.mapFromScene(inicio)).manhattanLength() < DRAG_THRESHOLD:
            return None
        caixa = QRectF(inicio, fim).normalized()
        return (caixa.x(), caixa.y(), caixa.width(), caixa.height())

    def _update_text_drag(self, pos: QPointF) -> None:
        if self._text_drag is None or self._text_preview is None:
            return
        caixa = self._text_drag_box(pos)
        self._text_preview.setRect(QRectF(*caixa) if caixa is not None else QRectF())

    def _end_text_drag(self) -> None:
        if self._text_preview is not None:
            self._scene.removeItem(self._text_preview)
        self._text_preview = None
        self._text_drag = None

    def _finish_text_drag(self, pos: QPointF) -> None:
        assert self._text_drag is not None
        inicio, fica = self._text_drag
        caixa = self._text_drag_box(pos)
        self._end_text_drag()
        if caixa is None:
            w, h = TEXT_AREA_SIZE
            caixa = (inicio.x() - w / 2, inicio.y() - h / 2, w, h)  # um clique: centro no clique
            caixa = (self.snap(caixa[0]), self.snap(caixa[1]), w, h)
        self._new_text(caixa, keep_tool=fica)

    def _new_text(self, caixa: Rect, *, keep_tool: bool) -> None:
        """Abre o editor na caixa; o Texto só é criado se, ao confirmar, houver texto."""
        editor = self.editor
        assert editor is not None
        if not keep_tool:
            self.set_tool(SELECT)

        def ao_confirmar(conteudo: str) -> None:
            if conteudo.strip():
                texto = editor.add_text(caixa, conteudo)
                self._scene.select_only(texto)

        self._open_text_editor(create_text_area(*caixa, ""), caixa, "", ao_confirmar)

    def _edit_text_area(self, texto: Element) -> None:
        editor = self.editor
        assert editor is not None

        def ao_confirmar(conteudo: str) -> None:
            editor.set_text(texto, conteudo)

        caixa = text_area_rect(texto)
        self._open_text_editor(texto, caixa, text_of(texto), ao_confirmar)

    def _open_text_editor(self, modelo: Element, caixa: Rect, texto: str, ao_confirmar) -> None:
        if self._inline is not None:
            return
        fonte = qfont(font_of(modelo))
        fonte.setPixelSize(max(6, round(fonte.pixelSize() * self.zoom)))
        quadro: QRect = self.mapFromScene(QRectF(*caixa)).boundingRect()
        self._inline = InlineTextEdit(
            self.viewport(),
            quadro,
            texto,
            fonte,
            TEXT_AREA_INSET * self.zoom,
            ao_confirmar,
            self._inline_closed,
        )

    # --- mover -------------------------------------------------------------------------------

    def _drag_to(self, event: QMouseEvent) -> None:
        assert self.editor is not None and self._drag_from is not None
        if not self._dragging:
            origem = self._drag_origin_px
            assert origem is not None
            if (event.position() - origem).manhattanLength() < DRAG_THRESHOLD:
                return
            movediveis = [f for f in self._scene.selected_figures() if can_move(f)]
            if not movediveis:
                self._drag_from = None
                return
            self._dragging = True
            self._scene.hold_extent(True)
            self.editor.begin_move()
        pos = self._scene_pos(event)
        assert self._drag_start is not None
        total_x, total_y = pos.x() - self._drag_start.x(), pos.y() - self._drag_start.y()
        if self.grid is not None and self._drag_anchor is not None:
            # O canto do elemento sob o mouse cai na grade; os outros vão junto.
            _, x0, y0 = self._drag_anchor
            total_x, total_y = self.snap(x0 + total_x) - x0, self.snap(y0 + total_y) - y0
        dx, dy = total_x - self._drag_moved[0], total_y - self._drag_moved[1]
        self._drag_from = pos
        if dx or dy:
            self._drag_moved = (total_x, total_y)
            selecionadas = self._scene.selected_figures()
            # As conexões selecionadas vão junto: as dobras delas acompanham o arraste.
            self.editor.move(
                [f for f in selecionadas if can_move(f) or isinstance(f, ConnectionFigure)], dx, dy
            )

    # --- conectar ----------------------------------------------------------------------------

    def _begin_connection(self, pos: QPointF) -> None:
        no = self._node_at(pos)
        if no is None:
            return
        self._connect_from = no
        self._preview = QGraphicsLineItem()
        self._preview.setZValue(1e9)
        self._scene.addItem(self._preview)
        self._update_connection(pos)

    def _target_at(self, pos: QPointF) -> NodeFigure | None:
        no = self._node_at(pos)
        return None if no is self._connect_from else no

    def _update_connection(self, pos: QPointF) -> None:
        origem, previa = self._connect_from, self._preview
        if origem is None or previa is None or self.tool.tag is None:
            return
        rect = node_rect(origem)
        if rect is None:
            return
        alvo = self._target_at(pos)
        neutra, valida_cor, invalida_cor = preview_colors()
        cor = neutra
        if alvo is not None:
            valida = is_valid_connection(self.tool.tag, origem.tag, alvo.tag)
            cor = valida_cor if valida else invalida_cor
            self.message.emit(
                ""
                if valida
                else _("Esta conexão não é aceita entre estes elementos (será marcada).")
            )
        pen = QPen(cor, 2, Qt.PenStyle.DashLine)
        pen.setCosmetic(True)
        previa.setPen(pen)
        previa.setLine(rect[0] + rect[2] / 2, rect[1] + rect[3] / 2, pos.x(), pos.y())

    def _end_connection(self) -> None:
        if self._preview is not None:
            self._scene.removeItem(self._preview)
        self._preview = None
        self._connect_from = None

    def _finish_connection(self, pos: QPointF, *, keep_tool: bool) -> None:
        assert self.editor is not None and self.tool.tag is not None
        origem, alvo = self._connect_from, self._target_at(pos)
        self._end_connection()
        if origem is not None and alvo is not None:
            conexao = self.editor.connect(self.tool.tag, origem, alvo)
            self._scene.select_only(conexao)
            if not keep_tool:
                self.set_tool(SELECT)

    # --- editar texto ------------------------------------------------------------------------

    def _edit_text(self, figura) -> None:
        editor = self.editor
        if editor is None or self._inline is not None:
            return
        if isinstance(figura, NodeFigure):
            rect = node_rect(figura)
            parte = next((p for p in figura.parts if p.tag in ("t", "tn", "ti")), None)
            if rect is None or parte is None:
                return
            fonte = qfont(font_of(parte))
            area = QRectF(*rect)
            texto = figura.name or ""

            def ao_confirmar(novo: str) -> None:
                editor.rename(figura, novo)

        elif isinstance(figura, ConnectionFigure) and figura.generalization_label is not None:
            pontos = figura.points
            if len(pontos) < 2:
                return
            xs = [float(p.attrs["x"]) for p in pontos]
            ys = [float(p.attrs["y"]) for p in pontos]
            centro = QPointF(sum(xs) / len(xs), sum(ys) / len(ys))
            area = QRectF(centro.x() - 60, centro.y() - 12, 120, 24)
            fonte = qfont(GENERALIZATION_LABEL_FONT)
            texto = figura.generalization_label

            def ao_confirmar(novo: str) -> None:
                editor.set_generalization_label(figura, novo)

        else:
            return
        fonte.setPixelSize(max(6, round(fonte.pixelSize() * self.zoom)))
        quadro: QRect = self.mapFromScene(area).boundingRect()
        quadro.setWidth(max(quadro.width(), 60))
        self._inline = InlineEdit(
            self.viewport(), quadro, texto, fonte, ao_confirmar, self._inline_closed
        )

    def _inline_closed(self) -> None:
        self._inline = None
        self._finish_creation()
        if self._attached_owner is not None:  # o próximo A cria outro atributo do mesmo dono
            self._scene.select_only(self._attached_owner)
            self._attached_owner = None
        self.setFocus()
