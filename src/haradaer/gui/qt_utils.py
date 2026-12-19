"""Conversões entre os tipos do núcleo (cores, fontes) e os do Qt, e pequenos ajudantes de Qt."""

from __future__ import annotations

from PySide6.QtCore import QEvent, QObject, Qt
from PySide6.QtGui import QColor, QFont, QFontMetricsF, QPalette
from PySide6.QtWidgets import QApplication, QLabel, QLineEdit

from haradaer.core.appearance import FontSpec
from haradaer.core.appearance.style import RGBA


def qcolor(rgba: RGBA) -> QColor:
    r, g, b, a = rgba
    return QColor(r, g, b, a)


def qfont(spec: FontSpec) -> QFont:
    """Fonte do Qt. `Dialog` e `Monospaced` são fontes lógicas do Java; no Qt viram a fonte sem
    serifa e a monoespaçada do sistema."""
    fonte = QFont()
    if spec.family == "Monospaced":
        fonte.setStyleHint(QFont.StyleHint.Monospace)
        fonte.setFamily("monospace")
    elif spec.family and spec.family != "Dialog":
        fonte.setFamily(spec.family)
    else:
        fonte.setStyleHint(QFont.StyleHint.SansSerif)
        fonte.setFamily("sans-serif")
    fonte.setPixelSize(max(1, round(spec.size)))  # o Java usa pontos a 72 dpi: 1 pt = 1 px
    fonte.setBold(spec.bold)
    fonte.setItalic(spec.italic)
    fonte.setUnderline(spec.underline)
    return fonte


class QtMeasurer:
    """Mede texto com as fontes do Qt (`TextMeasurer` do núcleo)."""

    def size(self, text: str, font: FontSpec) -> tuple[float, float]:
        metricas = QFontMetricsF(qfont(font))
        return (metricas.horizontalAdvance(text), metricas.height())


class ClearOnEscape(QObject):
    """Esc num campo de busca com texto apaga o texto; vazio, o Esc segue adiante (fecha a
    janela, por exemplo). Soma-se ao botão de limpar do campo."""

    def eventFilter(self, campo, evento) -> bool:  # noqa: N802 (nome do Qt)
        if (
            evento.type() == QEvent.Type.KeyPress
            and evento.key() == Qt.Key.Key_Escape
            and isinstance(campo, QLineEdit)
            and campo.text()
        ):
            campo.clear()
            return True
        return False


def clear_on_escape(campo: QLineEdit) -> None:
    filtro = ClearOnEscape(campo)
    campo.installEventFilter(filtro)


# ---------------------------------------------------------------- título inteiro (JAN-06)

TITLE_BAR_EXTRA_PX = 170  # botões de minimizar, maximizar e fechar, ícone e folgas da barra


def title_width(titulo: str) -> int:
    """Largura que a janela precisa para o título caber inteiro na barra de título. A fonte da
    barra é do gerenciador de janelas: vale a do programa em negrito, um pouco maior."""
    from PySide6.QtGui import QFontMetrics
    from PySide6.QtWidgets import QApplication

    fonte = QFont(QApplication.font())
    fonte.setBold(True)
    fonte.setPointSizeF(fonte.pointSizeF() * 1.1)
    return QFontMetrics(fonte).horizontalAdvance(titulo) + TITLE_BAR_EXTRA_PX


def fit_title(janela) -> None:
    """Alarga a janela de diálogo até o título caber inteiro (guia de interface, JAN-06).

    A caixa de mensagem do Qt calcula a largura só pelo texto de dentro e ignora a largura
    mínima: nela, o jeito é um espaçador invisível na grade dela."""
    from PySide6.QtWidgets import QMessageBox, QSizePolicy, QSpacerItem

    precisa = title_width(janela.windowTitle())
    if isinstance(janela, QMessageBox):
        grade = janela.layout()
        marca = "_haradaer_titulo"
        antigo = getattr(janela, marca, None)
        if antigo is not None:
            grade.removeItem(antigo)
        margens = grade.contentsMargins()
        espaco = QSpacerItem(
            max(0, precisa - margens.left() - margens.right()),
            0,
            QSizePolicy.Policy.Minimum,
            QSizePolicy.Policy.Minimum,
        )
        grade.addItem(espaco, grade.rowCount(), 0, 1, grade.columnCount())
        setattr(janela, marca, espaco)
    elif janela.width() < precisa:
        janela.setMinimumWidth(precisa)
        janela.resize(precisa, janela.height())


class _TitleFitter(QObject):
    def eventFilter(self, objeto, evento) -> bool:  # noqa: N802 (nome do Qt)
        from PySide6.QtWidgets import QDialog

        if (
            evento.type() == QEvent.Type.Show
            and isinstance(objeto, QDialog)
            and objeto.isWindow()
            and objeto.windowTitle()
        ):
            fit_title(objeto)
        return False


_fitter: _TitleFitter | None = None


def install_title_fitter() -> None:
    """Todo diálogo do programa, ao aparecer, fica largo o bastante para o título (JAN-06)."""
    global _fitter
    from PySide6.QtWidgets import QApplication

    app = QApplication.instance()
    if _fitter is None and app is not None:
        _fitter = _TitleFitter(app)
        app.installEventFilter(_fitter)


# --------------------------------------------------------------------------- texto de apoio

HINT_MIN_CONTRAST = 4.5  # texto comum (TXT-05, COR-01)


def hint_color(paleta) -> QColor:
    """Cinza do texto de apoio: mais apagado que o texto, mas com 4,5:1 sobre o fundo.

    O texto desabilitado do Qt fica em 1,6:1 no tema claro e não serve para ser lido."""
    from haradaer.gui.notice import contrast

    fundo = paleta.color(QPalette.ColorRole.Window)
    texto = paleta.color(QPalette.ColorRole.WindowText)
    quanto = 0.6  # parte do texto na mistura
    while True:
        cor = QColor(
            round(texto.red() * quanto + fundo.red() * (1 - quanto)),
            round(texto.green() * quanto + fundo.green() * (1 - quanto)),
            round(texto.blue() * quanto + fundo.blue() * (1 - quanto)),
        )
        if quanto >= 1.0 or contrast(cor, fundo) >= HINT_MIN_CONTRAST:
            return cor
        quanto = min(1.0, quanto + 0.05)


class HintLabel(QLabel):
    """Texto de apoio com quebra de linha, num cinza legível que segue o tema."""

    def __init__(self, texto: str = "", parent=None) -> None:
        super().__init__(texto, parent)
        self.setWordWrap(True)
        self._apply()

    def _apply(self) -> None:
        paleta = self.palette()
        paleta.setColor(QPalette.ColorRole.WindowText, hint_color(QApplication.palette()))
        self.setPalette(paleta)

    def event(self, evento) -> bool:
        if evento.type() == QEvent.Type.ApplicationPaletteChange:
            self._apply()
        return super().event(evento)


# --------------------------------------------------------------------------- tamanho dos diálogos


def fit_dialog(dialogo, largura: int, altura: int, *, conteudo: int = 0) -> None:
    """Tamanho inicial que cresce com a fonte (ACE-07): ao menos `largura` × `altura`, ou o
    que o conteúdo pede (`conteudo` é uma largura extra conhecida, como a de uma tabela),
    sem passar da tela."""
    layout = dialogo.layout()
    w = max(largura, dialogo.sizeHint().width(), conteudo)
    tela = dialogo.screen().availableGeometry() if dialogo.screen() else None
    if tela is not None:
        w = min(w, tela.width() - 40)
    h = altura
    if layout is not None and layout.hasHeightForWidth():
        h = max(h, layout.totalHeightForWidth(w))
    h = max(h, dialogo.minimumSizeHint().height())
    if tela is not None:
        h = min(h, tela.height() - 80)
    dialogo.resize(w, h)
