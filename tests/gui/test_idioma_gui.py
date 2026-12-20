"""Idioma da interface (RNF-06): a janela em inglês e em espanhol e a troca pelo menu
Exibir › Idioma."""

import pytest
from PySide6.QtCore import QLibraryInfo, QLocale, QTranslator
from PySide6.QtWidgets import QMessageBox

from haradaer.gui.app import choose_language, install_translator
from haradaer.gui.retranslate import QT_TRANSLATIONS
from haradaer.gui.settings import saved_language, set_saved_language
from haradaer.gui.window import DocumentWindow
from haradaer.i18n import language, set_language


@pytest.fixture
def avisos(monkeypatch):
    capturados: list[tuple[str, str]] = []
    monkeypatch.setattr(
        QMessageBox, "information", lambda pai, titulo, texto: capturados.append((titulo, texto))
    )
    return capturados


def _menus(janela: DocumentWindow) -> list[str]:
    return [acao.text() for acao in janela.menuBar().actions()]


def test_janela_em_portugues(qtbot):
    janela = DocumentWindow()
    qtbot.addWidget(janela)
    assert _menus(janela) == [
        "&Arquivo",
        "&Editar",
        "E&xibir",
        "&Organizar",
        "&Configurações",
        "Aj&uda",
    ]


def test_janela_em_ingles(qtbot):
    set_language("en")
    janela = DocumentWindow()
    qtbot.addWidget(janela)
    assert _menus(janela) == ["&File", "&Edit", "&View", "Arran&ge", "&Settings", "&Help"]
    assert janela.report_action.text() == "&Report a Problem…"
    assert janela.windowTitle() == "Untitled[*] — HaradaER"
    assert janela.action_save.text() == "&Save"
    assert janela.inspector_dock.windowTitle() == "Object Inspector"
    assert janela.messages.status.text() == "No problems in the model."
    curtos = [a.text() for a in janela._tool_actions.values()]
    assert "Select" in curtos and "Weak ent." in curtos


def test_elemento_criado_em_ingles_tem_nome_em_ingles(qtbot, monkeypatch):
    monkeypatch.setattr(QMessageBox, "question", lambda *a, **k: QMessageBox.StandardButton.Discard)
    set_language("en")
    janela = DocumentWindow()
    qtbot.addWidget(janela)
    no = janela.editor.create("ent", 0, 0)
    assert no.name == "Entity"
    assert janela.action_undo.text() == "&Undo Add element"


def test_menu_idioma_marca_o_atual(qtbot):
    janela = DocumentWindow()
    qtbot.addWidget(janela)
    assert {c: a.isChecked() for c, a in janela.language_actions.items()} == {
        "pt": True,
        "en": False,
        "es": False,
    }
    assert janela.language_actions["en"].text() == "English"  # cada idioma no próprio nome
    assert janela.language_actions["es"].text() == "Español"


def test_cfg01_trocar_idioma_vale_na_hora_sem_aviso(qtbot, avisos):
    """CFG-01: a troca vale na hora em todas as janelas abertas, sem pedir para reabrir."""
    janela = DocumentWindow()
    outra = DocumentWindow()
    qtbot.addWidget(janela)
    qtbot.addWidget(outra)
    janela.language_actions["en"].trigger()
    try:
        assert saved_language() == "en"
        assert avisos == []
        assert language() == "en"
        assert _menus(janela)[0] == "&File" and _menus(outra)[0] == "&File"
        assert janela.windowTitle().startswith("Untitled")
        assert janela.language_actions["en"].isChecked()
        assert outra.language_actions["en"].isChecked()
    finally:
        set_language("pt")


def _textos_da_janela(janela) -> list[str]:
    from PySide6.QtGui import QAction
    from PySide6.QtWidgets import QAbstractButton, QGroupBox, QLabel, QLineEdit, QWidget

    textos = []
    for acao in janela.findChildren(QAction):
        textos += [acao.text(), acao.toolTip(), acao.statusTip()]
    for widget in janela.findChildren(QWidget):
        textos += [widget.windowTitle(), widget.toolTip(), widget.accessibleName()]
        if isinstance(widget, (QLabel, QAbstractButton)):
            textos.append(widget.text())
        if isinstance(widget, QLineEdit):
            textos.append(widget.placeholderText())
        if isinstance(widget, QGroupBox):
            textos.append(widget.title())
    return sorted(t for t in textos if t)


@pytest.mark.parametrize("de, para", [("pt", "en"), ("pt", "es"), ("en", "es"), ("es", "pt")])
def test_cfg01_janela_trocada_igual_a_uma_aberta_no_idioma_novo(qtbot, avisos, de, para):
    """Depois da troca, nenhum texto fica no idioma anterior: a janela fica igual a uma aberta
    já no idioma novo."""
    set_language(de)
    try:
        trocada = DocumentWindow()
        qtbot.addWidget(trocada)
        trocada._language_chosen(para)
        nova = DocumentWindow()
        qtbot.addWidget(nova)
        assert _textos_da_janela(trocada) == _textos_da_janela(nova)
    finally:
        set_language("pt")


def test_escolher_o_mesmo_idioma_nao_avisa(qtbot, avisos):
    janela = DocumentWindow()
    qtbot.addWidget(janela)
    janela.language_actions["pt"].trigger()
    assert avisos == []


def test_ao_abrir_vale_o_idioma_gravado(monkeypatch):
    monkeypatch.setattr(QLocale, "system", lambda: QLocale("pt_BR"))
    set_saved_language("en")
    assert choose_language() == "en"


def test_na_primeira_vez_vale_o_idioma_do_sistema(monkeypatch):
    monkeypatch.setattr(QLocale, "system", lambda: QLocale("en_US"))
    assert saved_language() is None
    assert choose_language() == "en"
    monkeypatch.setattr(QLocale, "system", lambda: QLocale("de_DE"))
    assert choose_language() == "pt"


def test_tradutor_do_qt_so_em_portugues(qapp):
    set_language("en")
    assert not install_translator(qapp)


def test_tradutor_do_qt_em_espanhol_existe():
    pasta = QLibraryInfo.path(QLibraryInfo.LibraryPath.TranslationsPath)
    assert QTranslator().load(QT_TRANSLATIONS["es"], pasta)


def test_janela_em_espanhol(qtbot, monkeypatch):
    monkeypatch.setattr(QMessageBox, "question", lambda *a, **k: QMessageBox.StandardButton.Discard)
    set_language("es")
    janela = DocumentWindow()
    qtbot.addWidget(janela)
    assert _menus(janela) == [
        "&Archivo",
        "&Editar",
        "&Ver",
        "&Organizar",
        "&Configuración",
        "Ay&uda",
    ]
    no = janela.editor.create("ent", 0, 0)
    assert no.name == "Entidad"


def _letras_repetidas(menu) -> list[str]:
    vistas: dict[str, str] = {}
    repetidas = []
    for acao in menu.actions():
        if acao.menu() is not None:
            repetidas += _letras_repetidas(acao.menu())
        texto = acao.text()
        if "&" not in texto:
            continue
        letra = texto[texto.index("&") + 1].lower()
        if letra in vistas:
            repetidas.append(f"{vistas[letra]} / {texto}")
        vistas[letra] = texto
    return repetidas


@pytest.mark.parametrize("idioma", ["pt", "en", "es"])
def test_menus_sem_letra_de_atalho_repetida(qtbot, idioma):
    set_language(idioma)
    janela = DocumentWindow()
    qtbot.addWidget(janela)
    assert _letras_repetidas(janela.menuBar()) == []


def test_idioma_escolhido_vai_para_o_qt(monkeypatch):
    set_saved_language("es")
    assert choose_language() == "es"
    assert QLocale().name() == "es_ES"  # leitores de tela sabem a língua (WCAG2ICT 3.1.1)


def test_primeira_vez_usa_a_lista_de_idiomas_do_sistema(monkeypatch):
    class Sistema:
        def uiLanguages(self):  # noqa: N802 (nome do Qt)
            return ["es-MX", "en-US"]

        def name(self):
            return "pt_BR"  # formato regional brasileiro, interface em espanhol

    monkeypatch.setattr(QLocale, "system", lambda: Sistema())
    assert choose_language() == "es"
