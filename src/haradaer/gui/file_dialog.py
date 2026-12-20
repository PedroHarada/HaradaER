"""Diálogos de abrir e salvar arquivo (ICO-04, IDI-02).

Onde o sistema oferece diálogo próprio (portal do KDE, GNOME, Windows, macOS), é ele que aparece
e nada daqui muda. Onde não oferece (por exemplo, com `QT_QPA_PLATFORMTHEME=qt5ct`, que o Qt 6
não carrega), aparece o diálogo do próprio Qt. Esse recebe:

- os rótulos no idioma do programa, porque a tradução do Qt não traz "Look in" nem "Files of type";
- ícones desenhados pelo HaradaER, também nos botões da barra do diálogo (voltar, subir, nova
  pasta, modos de lista),, com as cores do tema (COR-02), no lugar dos genéricos do Qt:
  a pasta para pastas e unidades, o modelo para arquivos `.xml`; os outros arquivos ficam sem ícone.
"""

from __future__ import annotations

from PySide6.QtCore import QEvent, QFileInfo, QObject, QPointF, QRectF, Qt
from PySide6.QtGui import QColor, QIcon, QPainter, QPalette, QPen, QPixmap
from PySide6.QtWidgets import (
    QApplication,
    QFileDialog,
    QFileIconProvider,
    QToolButton,
    QWidget,
)

from haradaer.i18n import _

ICON_PX = 32


def _mix(a: QColor, b: QColor, quanto: float) -> QColor:
    return QColor(
        round(a.red() * quanto + b.red() * (1 - quanto)),
        round(a.green() * quanto + b.green() * (1 - quanto)),
        round(a.blue() * quanto + b.blue() * (1 - quanto)),
    )


def _cores() -> tuple[QColor, QColor]:
    """Contorno (cor do texto) e preenchimento (destaque clareado) tirados da paleta."""
    paleta = QApplication.palette()
    texto = paleta.color(QPalette.ColorRole.Text)
    base = paleta.color(QPalette.ColorRole.Base)
    destaque = paleta.color(QPalette.ColorRole.Highlight)
    return texto, _mix(destaque, base, 0.45)


def folder_icon() -> QIcon:
    contorno, fundo = _cores()
    pix = QPixmap(ICON_PX, ICON_PX)
    pix.fill(Qt.GlobalColor.transparent)
    p = QPainter(pix)
    p.setRenderHint(QPainter.RenderHint.Antialiasing)
    p.setPen(QPen(contorno, 1.6))
    p.setBrush(fundo)
    p.drawPolygon(
        [
            QPointF(3, 8),
            QPointF(12, 8),
            QPointF(15, 11),
            QPointF(29, 11),
            QPointF(29, 26),
            QPointF(3, 26),
        ]
    )
    p.end()
    return QIcon(pix)


def model_icon() -> QIcon:
    """Uma entidade (retângulo) ligada a um relacionamento (losango), como na faixa."""
    contorno, fundo = _cores()
    pix = QPixmap(ICON_PX, ICON_PX)
    pix.fill(Qt.GlobalColor.transparent)
    p = QPainter(pix)
    p.setRenderHint(QPainter.RenderHint.Antialiasing)
    p.setPen(QPen(contorno, 1.4))
    p.setBrush(fundo)
    p.drawRect(QRectF(2, 11, 12, 10))
    p.drawLine(QPointF(14, 16), QPointF(18, 16))
    p.drawPolygon([QPointF(18, 16), QPointF(24, 10), QPointF(30, 16), QPointF(24, 22)])
    p.end()
    return QIcon(pix)


class IconProvider(QFileIconProvider):
    """Ícones do HaradaER para o diálogo de arquivo do Qt (ICO-04)."""

    def __init__(self) -> None:
        super().__init__()
        self._pasta = folder_icon()
        self._modelo = model_icon()

    def icon(self, tipo_ou_info) -> QIcon:  # noqa: D401 (assinatura do Qt)
        if isinstance(tipo_ou_info, QFileInfo):
            if tipo_ou_info.isDir():
                return self._pasta
            if tipo_ou_info.suffix().lower() == "xml":
                return self._modelo
            return QIcon()
        tipos = QFileIconProvider.IconType
        if tipo_ou_info in (tipos.Folder, tipos.Drive, tipos.Desktop):
            return self._pasta
        return QIcon()


def _glyph(desenho) -> QIcon:
    """Ícone pequeno de traço, na cor do texto do tema, para os botões da barra do diálogo."""
    contorno, fundo = _cores()
    pix = QPixmap(ICON_PX, ICON_PX)
    pix.fill(Qt.GlobalColor.transparent)
    p = QPainter(pix)
    p.setRenderHint(QPainter.RenderHint.Antialiasing)
    caneta = QPen(contorno, 2.6)
    caneta.setCapStyle(Qt.PenCapStyle.RoundCap)
    caneta.setJoinStyle(Qt.PenJoinStyle.RoundJoin)
    p.setPen(caneta)
    desenho(p, fundo)
    p.end()
    return QIcon(pix)


def _seta(pontos):
    def desenho(p: QPainter, _fundo) -> None:
        (a, b, c), haste = pontos
        p.drawPolyline([QPointF(*a), QPointF(*b), QPointF(*c)])
        p.drawLine(QPointF(*haste[0]), QPointF(*haste[1]))

    return desenho


def _nova_pasta(p: QPainter, fundo) -> None:
    p.setBrush(fundo)
    p.drawPolygon(
        [
            QPointF(3, 9),
            QPointF(11, 9),
            QPointF(14, 12),
            QPointF(25, 12),
            QPointF(25, 26),
            QPointF(3, 26),
        ]
    )
    p.drawLine(QPointF(24, 2), QPointF(24, 12))
    p.drawLine(QPointF(19, 7), QPointF(29, 7))


def _lista(p: QPainter, _fundo) -> None:
    for y in (8, 16, 24):
        p.drawLine(QPointF(5, y), QPointF(27, y))


def _detalhes(p: QPainter, _fundo) -> None:
    for y in (8, 16, 24):
        p.drawLine(QPointF(4, y), QPointF(15, y))
        p.drawLine(QPointF(19, y), QPointF(28, y))


# Os botões da barra do diálogo do Qt, pelo nome que o Qt dá a eles (ICO-04)
TOOL_GLYPHS = {
    "backButton": _seta((((15, 7), (6, 16), (15, 25)), ((6, 16), (27, 16)))),
    "forwardButton": _seta((((17, 7), (26, 16), (17, 25)), ((26, 16), (5, 16)))),
    "toParentButton": _seta((((7, 15), (16, 6), (25, 15)), ((16, 6), (16, 27)))),
    "newFolderButton": _nova_pasta,
    "listModeButton": _lista,
    "detailModeButton": _detalhes,
}


class _ToolIcons(QObject):
    """O Qt só cria os botões da barra quando o diálogo dele aparece: troca os ícones nessa hora."""

    def eventFilter(self, objeto, evento) -> bool:  # noqa: N802 (nome do Qt)
        if evento.type() == QEvent.Type.Show and isinstance(objeto, QFileDialog):
            apply_tool_icons(objeto)
        return False


def apply_tool_icons(dialogo: QFileDialog) -> None:
    for nome, desenho in TOOL_GLYPHS.items():
        botao = dialogo.findChild(QToolButton, nome)
        if botao is not None:
            botao.setIcon(_glyph(desenho))


def _dialog(
    pai: QWidget | None, titulo: str, pasta: str, filtros: str, salvar: bool
) -> QFileDialog:
    dialogo = QFileDialog(pai, titulo, pasta, filtros)
    if salvar:
        dialogo.setAcceptMode(QFileDialog.AcceptMode.AcceptSave)
        dialogo.setFileMode(QFileDialog.FileMode.AnyFile)
    else:
        dialogo.setFileMode(QFileDialog.FileMode.ExistingFiles)
    provedor = IconProvider()
    dialogo.setIconProvider(provedor)
    dialogo._haradaer_icones = provedor  # o diálogo não fica dono do provedor
    rotulos = QFileDialog.DialogLabel
    dialogo.setLabelText(rotulos.LookIn, _("Procurar em:"))
    dialogo.setLabelText(rotulos.FileName, _("Nome do arquivo:"))
    dialogo.setLabelText(rotulos.FileType, _("Tipo:"))
    dialogo.setLabelText(rotulos.Accept, _("Salvar") if salvar else _("Abrir"))
    dialogo.setLabelText(rotulos.Reject, _("Cancelar"))
    filtro = _ToolIcons(dialogo)
    dialogo.installEventFilter(filtro)
    return dialogo


def open_file_names(pai: QWidget | None, titulo: str, pasta: str, filtros: str) -> list[str]:
    dialogo = _dialog(pai, titulo, pasta, filtros, salvar=False)
    if dialogo.exec() != QFileDialog.DialogCode.Accepted:
        return []
    return dialogo.selectedFiles()


def save_file_name(pai: QWidget | None, titulo: str, caminho: str, filtros: str) -> tuple[str, str]:
    """Devolve o nome escolhido (vazio se cancelou) e o filtro escolhido."""
    dialogo = _dialog(pai, titulo, caminho, filtros, salvar=True)
    if dialogo.exec() != QFileDialog.DialogCode.Accepted or not dialogo.selectedFiles():
        return "", ""
    return dialogo.selectedFiles()[0], dialogo.selectedNameFilter()
