"""Diálogos de abrir e salvar arquivo (ICO-04, IDI-02).

Onde o sistema oferece diálogo próprio (portal do KDE, GNOME, Windows, macOS), é ele que aparece
e nada daqui muda. Onde não oferece (por exemplo, com `QT_QPA_PLATFORMTHEME=qt5ct`, que o Qt 6
não carrega), aparece o diálogo do próprio Qt. Esse recebe:

- os rótulos no idioma do programa, porque a tradução do Qt não traz "Look in" nem "Files of type";
- ícones desenhados pelo HaradaER, com as cores do tema (COR-02), no lugar dos genéricos do Qt:
  a pasta para pastas e unidades, o modelo para arquivos `.xml`; os outros arquivos ficam sem ícone.
"""

from __future__ import annotations

from PySide6.QtCore import QFileInfo, QPointF, QRectF, Qt
from PySide6.QtGui import QColor, QIcon, QPainter, QPalette, QPen, QPixmap
from PySide6.QtWidgets import QApplication, QFileDialog, QFileIconProvider, QWidget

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
