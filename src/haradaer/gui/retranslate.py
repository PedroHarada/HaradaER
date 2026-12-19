"""Troca o idioma das janelas abertas sem fechar o programa (guia de interface, CFG-01).

Os textos da interface são criados com `_()`, e o português é a chave. Para trocar o idioma, cada
texto que está na tela volta à chave e é traduzido de novo (`i18n.retranslate`). O que não vem
do catálogo (nomes do modelo, números) fica igual. Os textos montados com números ou nomes, como
o desfazer nomeado e a contagem de erros, são refeitos pela própria janela depois disto.
"""

from __future__ import annotations

from PySide6.QtCore import QCoreApplication, QLibraryInfo, QTranslator
from PySide6.QtGui import QAction
from PySide6.QtWidgets import (
    QAbstractButton,
    QApplication,
    QComboBox,
    QGroupBox,
    QLabel,
    QLineEdit,
    QMenu,
    QTabWidget,
    QTreeWidget,
    QWidget,
)

from haradaer.i18n import retranslate

QT_TRANSLATIONS = {"pt": "qtbase_pt_BR", "es": "qtbase_es"}
_qt_translator: QTranslator | None = None


def install_qt_translator(app: QApplication, codigo: str) -> bool:
    """Traduz os textos do próprio Qt para `codigo`, tirando a tradução anterior. Em inglês o Qt
    já fala a língua dele."""
    global _qt_translator
    if _qt_translator is not None:
        app.removeTranslator(_qt_translator)
        _qt_translator = None
    arquivo = QT_TRANSLATIONS.get(codigo)
    if arquivo is None:
        return False
    tradutor = QTranslator(app)
    pasta = QLibraryInfo.path(QLibraryInfo.LibraryPath.TranslationsPath)
    if not tradutor.load(arquivo, pasta) or not app.installTranslator(tradutor):
        return False
    _qt_translator = tradutor
    return True


def retranslate_widgets(de: str, para: str) -> None:
    """Passa para `para` os textos de todas as janelas abertas, mostrados em `de`."""

    def r(texto: str) -> str:
        return retranslate(texto, de, para)

    acoes: set[QAction] = set()
    for topo in QApplication.topLevelWidgets():
        for widget in [topo, *topo.findChildren(QWidget)]:
            _widget(widget, r)
            acoes.update(widget.actions())
            if isinstance(widget, QMenu):
                acoes.add(widget.menuAction())
        acoes.update(topo.findChildren(QAction))
    for acao in acoes:
        _action(acao, r)


def _action(acao: QAction, r) -> None:
    if acao.isSeparator():
        return
    texto = acao.text()
    novo = r(texto)
    if novo != texto:
        acao.setText(novo)
    for ler, gravar in (
        (acao.toolTip, acao.setToolTip),
        (acao.statusTip, acao.setStatusTip),
        (acao.iconText, acao.setIconText),
    ):
        valor = ler()
        if valor and r(valor) != valor:
            gravar(r(valor))


def _widget(widget: QWidget, r) -> None:
    for ler, gravar in (
        (widget.windowTitle, widget.setWindowTitle),
        (widget.toolTip, widget.setToolTip),
        (widget.statusTip, widget.setStatusTip),
        (widget.accessibleName, widget.setAccessibleName),
        (widget.accessibleDescription, widget.setAccessibleDescription),
    ):
        valor = ler()
        if valor and r(valor) != valor:
            gravar(r(valor))
    if isinstance(widget, (QLabel, QAbstractButton)) and widget.text():
        widget.setText(r(widget.text()))
    if isinstance(widget, QGroupBox):
        widget.setTitle(r(widget.title()))
    if isinstance(widget, QMenu):
        widget.setTitle(r(widget.title()))
    if isinstance(widget, QLineEdit) and widget.placeholderText():
        widget.setPlaceholderText(r(widget.placeholderText()))
    if isinstance(widget, QComboBox):
        for i in range(widget.count()):
            widget.setItemText(i, r(widget.itemText(i)))
    if isinstance(widget, QTabWidget):
        for i in range(widget.count()):
            widget.setTabText(i, r(widget.tabText(i)))
            widget.setTabToolTip(i, r(widget.tabToolTip(i)))
    if isinstance(widget, QTreeWidget):
        cabecalho = widget.headerItem()
        for coluna in range(cabecalho.columnCount()):
            cabecalho.setText(coluna, r(cabecalho.text(coluna)))


# Nomes que o próprio Qt dá a botões que ele cria (as setas que rolam as abas dos painéis),
# traduzidos pelo `qtbase` quando o botão nasce
_QT_OWNED = [("QTabBar", "Scroll Left"), ("QTabBar", "Scroll Right")]


def qt_owned_names() -> list[str]:
    """Os nomes acima no idioma do Qt agora."""
    return [QCoreApplication.translate(contexto, texto) for contexto, texto in _QT_OWNED]


def retranslate_qt_owned(antes: list[str], depois: list[str]) -> None:
    """Troca nos botões do Qt os nomes de `antes` pelos de `depois` (mesma ordem)."""
    troca = dict(zip(antes, depois, strict=True))
    for topo in QApplication.topLevelWidgets():
        for widget in topo.findChildren(QWidget):
            novo = troca.get(widget.accessibleName())
            if novo is not None:
                widget.setAccessibleName(novo)
