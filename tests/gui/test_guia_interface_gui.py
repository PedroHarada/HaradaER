"""Regras do guia de interface (`~/Projetos/guias-de-interface/GUIA.md`) conferidas na janela.

O código da regra fica no nome de cada teste, como o guia pede.
"""

import pytest
from PySide6.QtGui import QAction
from PySide6.QtWidgets import QAbstractButton, QMenu

from haradaer.gui.window import DocumentWindow
from haradaer.i18n import set_language


@pytest.fixture
def janela(qtbot, monkeypatch):
    from PySide6.QtWidgets import QMessageBox

    # o modelo fica alterado: ao fechar no fim do teste, descarta sem perguntar
    monkeypatch.setattr(QMessageBox, "question", lambda *a, **k: QMessageBox.StandardButton.Discard)
    janela = DocumentWindow()
    qtbot.addWidget(janela)
    return janela


def _acoes(menu: QMenu) -> list[QAction]:
    acoes = []
    for acao in menu.actions():
        if acao.isSeparator():
            continue
        acoes.append(acao)
        if acao.menu() is not None:
            acoes += _acoes(acao.menu())
    return acoes


def _todas(janela) -> list[QAction]:
    return [a for m in janela.menuBar().actions() for a in [m, *_acoes(m.menu())]]


def test_men01_sem_selecao_o_que_pede_selecao_fica_cinza_no_menu(janela):
    janela._editor.create("ent", 0, 0)
    janela.diagram_scene.clearSelection()
    for acao in (
        janela.action_cut,
        janela.action_copy,
        janela.action_duplicate,
        janela.action_delete,
        janela.action_front,
        janela.action_back,
        janela.action_group,
        janela.action_ungroup,
    ):
        assert not acao.isEnabled(), acao.text()
    assert not janela.align_menu.isEnabled()
    assert janela.action_select_all.isEnabled()


def test_men01_itens_continuam_no_mesmo_lugar(janela):
    """Cinza, mas nunca escondidos nem fora de ordem."""
    no = janela._editor.create("ent", 0, 0)
    janela.diagram_scene.clearSelection()
    antes = [a.text() for a in _acoes(janela.edit_menu)]
    janela.diagram_scene.select_only(no)
    assert [a.text() for a in _acoes(janela.edit_menu)] == antes
    assert all(a.isVisible() for a in _acoes(janela.edit_menu))


def test_men01_com_selecao_o_menu_liga(janela):
    um = janela._editor.create("ent", 0, 0)
    outro = janela._editor.create("ent", 200, 0)
    janela.diagram_scene.select_only(um)
    assert janela.action_copy.isEnabled() and janela.action_delete.isEnabled()
    assert not janela.action_group.isEnabled() and not janela.align_menu.isEnabled()
    janela.diagram_scene.select_where(lambda f: f in (um, outro))
    assert janela.action_group.isEnabled() and janela.align_menu.isEnabled()


def test_men01_colar_so_com_figuras_copiadas(janela, request):
    from PySide6.QtWidgets import QApplication

    # Sem tela, o Qt quebra ao sair com dados próprios na área de transferência
    request.addfinalizer(QApplication.clipboard().clear)
    QApplication.clipboard().setText("só texto")
    assert not janela.action_paste.isEnabled()
    janela.diagram_scene.select_only(janela._editor.create("ent", 0, 0))
    janela.copy()
    assert janela.action_paste.isEnabled()


def test_men01_desenho_vazio_sem_selecionar_tudo(janela):
    assert not janela.action_select_all.isEnabled()


@pytest.mark.parametrize("idioma", ["pt", "en", "es"])
def test_tec03_todo_item_de_menu_tem_letra_de_acesso(qtbot, idioma):
    set_language(idioma)
    try:
        janela = DocumentWindow()
        qtbot.addWidget(janela)
        sem = [a.text() for a in _todas(janela) if "&" not in a.text().replace("&&", "")]
        assert sem == []
    finally:
        set_language("pt")


@pytest.mark.parametrize("idioma", ["pt", "en", "es"])
def test_txt02_reticencias_so_com_o_caractere_unico(qtbot, idioma):
    set_language(idioma)
    try:
        janela = DocumentWindow()
        qtbot.addWidget(janela)
        assert [a.text() for a in _todas(janela) if "..." in a.text()] == []
    finally:
        set_language("pt")


def test_txt02_sem_reticencias_em_consulta_nem_em_campo_de_busca(janela):
    from haradaer.gui.shortcuts_dialog import ShortcutsDialog

    assert "…" not in janela.shortcuts_action.text()
    assert "…" not in janela.inspector.search.placeholderText()
    dialogo = janela.show_shortcuts()
    assert isinstance(dialogo, ShortcutsDialog)
    assert "…" not in dialogo.search.placeholderText()
    dialogo.close()


def test_ace02_ico03_botoes_so_com_desenho_tem_nome_e_dica(janela):
    janela.show()
    sem_nome = [
        b.objectName() or type(b.parent()).__name__
        for b in janela.findChildren(QAbstractButton)
        if b.isVisible() and not b.text().strip() and not b.accessibleName()
    ]
    assert sem_nome == []
    for seta in (janela.tool_strip.left, janela.tool_strip.right):
        assert seta.accessibleName() and seta.toolTip()


def test_ace02_botoes_dos_paineis_com_nome_traduzido(janela):
    nomes = {
        b.accessibleName()
        for b in janela.inspector_dock.findChildren(QAbstractButton)
        if b.objectName().startswith("qt_dockwidget_")
    }
    assert nomes == {"Soltar o painel Inspetor de objetos", "Fechar o painel Inspetor de objetos"}


def test_ace02_ferramenta_lida_pelo_nome_completo(janela):
    botoes = janela.tool_strip._botoes
    nomes = {b.text(): b.accessibleName() for b in botoes.values()}
    assert nomes["Ent. fraca"] == "Entidade fraca"


def test_ace02_campos_com_nome(janela):
    assert janela._zoom_field.accessibleName()
    assert janela.inspector.search.accessibleName()


def test_txt05_busca_do_inspetor_com_rotulo_visivel(janela):
    janela.show()
    rotulo = janela.inspector.search_label
    assert rotulo.isVisible() and rotulo.buddy() is janela.inspector.search


def test_tec06_dica_da_ferramenta_mostra_a_tecla_com_a_edicao_rapida(janela):
    acao = janela._tool_actions[next(t for t in janela._tool_actions if t.tag == "ent")]
    janela.action_quick_edit.setChecked(True)
    assert acao.toolTip() == "Entidade (E)"
    janela._language_chosen("en")
    try:
        assert acao.toolTip() == "Entity (E)"  # continua depois de trocar o idioma
    finally:
        janela._language_chosen("pt")
        janela.action_quick_edit.setChecked(False)


def test_tec04_setas_movem_a_selecao(janela, qtbot):
    from PySide6.QtCore import Qt

    no = janela._editor.create("ent", 0, 0)
    janela.diagram_scene.select_only(no)
    from haradaer.core.geometry import node_rect

    x, y, _w, _h = node_rect(no)
    qtbot.keyClick(janela.view, Qt.Key.Key_Right)
    qtbot.keyClick(janela.view, Qt.Key.Key_Down, Qt.KeyboardModifier.ShiftModifier)
    assert node_rect(no)[:2] == (x + 1, y + 10)
    janela._editor.history.undo()
    assert node_rect(no)[:2] == (x + 1, y)


def test_pri05_exportar_cinza_com_o_desenho_vazio(janela):
    assert not janela.action_export.isEnabled() and not janela.action_copy_image.isEnabled()
    janela._editor.create("ent", 0, 0)
    assert janela.action_export.isEnabled() and janela.action_copy_image.isEnabled()


def test_jan02_janela_fora_da_tela_volta_para_a_tela(qtbot):
    """Monitor desligado: a posição gravada fica fora da tela, e a janela volta para dentro."""
    from PySide6.QtCore import QRect

    from haradaer.gui.settings import save_window_layout

    longe = DocumentWindow()
    qtbot.addWidget(longe)
    longe.setGeometry(QRect(5000, 4000, 600, 400))
    save_window_layout(longe.saveGeometry(), longe.saveState())
    janela = DocumentWindow()
    qtbot.addWidget(janela)
    tela = janela.screen().availableGeometry()
    assert tela.intersects(janela.frameGeometry())


def test_jan01_titulo_com_travessao(janela):
    assert janela.windowTitle() == "Sem título[*] — HaradaER"
