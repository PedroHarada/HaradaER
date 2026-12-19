"""Conversões entre os tipos do núcleo (cores, fontes) e os do Qt, e pequenos ajudantes de Qt."""

from __future__ import annotations

from PySide6.QtCore import QEvent, QObject, Qt
from PySide6.QtGui import QColor, QFont, QFontMetricsF
from PySide6.QtWidgets import QLineEdit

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
