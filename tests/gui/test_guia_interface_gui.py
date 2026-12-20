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


# --- segunda revisão (1.7.1) -------------------------------------------------------------------


def test_txt01_menus_em_ingles_em_title_case(qtbot):
    """Em inglês, cada palavra principal começa com maiúscula; artigos, preposições e
    conjunções curtas no meio ficam em minúscula."""
    menores = {"a", "an", "the", "and", "or", "to", "as", "in", "of", "for", "on", "at", "by"}
    set_language("en")
    try:
        janela = DocumentWindow()
        qtbot.addWidget(janela)
        for acao in _todas(janela):
            palavras = acao.text().split("\t")[0].replace("&", "").replace("…", "").split()
            for i, palavra in enumerate(palavras):
                if palavra[0].isalpha() and (i == 0 or palavra.lower() not in menores):
                    assert palavra[0].isupper(), acao.text()
    finally:
        set_language("pt")


def test_men04_o_menu_do_botao_direito_tambem_esta_na_barra(janela):
    """Trocar tipo e as ações de vértice ficam em Organizar, para quem usa o teclado."""
    a = janela._editor.create("ent", 0, 0)
    b = janela._editor.create("rel", 300, 0)
    conexao = janela._editor.connect("llabelUm", a, b)
    janela.diagram_scene.select_only(a)
    assert janela.type_menu.isEnabled()
    assert not janela.action_add_bend.isEnabled()
    janela.type_menu.aboutToShow.emit()
    assert len(janela.type_menu.actions()) > 1

    janela.diagram_scene.select_only(conexao)
    assert janela.action_add_bend.isEnabled() and not janela.action_remove_bend.isEnabled()
    janela.action_add_bend.trigger()
    assert len(conexao.points) == 3
    assert janela.action_remove_bend.isEnabled() and janela.action_straighten.isEnabled()
    janela.action_remove_bend.trigger()
    assert len(conexao.points) == 2
    janela.action_add_bend.trigger()
    janela.action_straighten.trigger()
    assert len(conexao.points) == 2


def test_dia04_erro_ao_abrir_explica_sem_texto_tecnico(janela, monkeypatch, tmp_path):
    from PySide6.QtWidgets import QMessageBox

    caixas = []
    monkeypatch.setattr(QMessageBox, "critical", lambda pai, t, texto: caixas.append(texto))
    assert not janela.load(tmp_path / "nao-existe.xml")
    assert "Errno" not in caixas[0] and "Arquivo › Abrir" in caixas[0]
    ruim = tmp_path / "ruim.xml"
    ruim.write_text("isto não é XML", encoding="utf-8")
    assert not janela.load(ruim)
    assert "formato do TerraER" in caixas[1]


def test_ace03_cores_de_erro_e_aviso_com_contraste(qtbot):
    from PySide6.QtGui import QColor

    from haradaer.gui.scene.items import WARNING_COLOR, issue_text_color, problem_color
    from haradaer.gui.theme import DARK, LIGHT

    def luz(cor: QColor) -> float:
        def canal(c: float) -> float:
            return c / 12.92 if c <= 0.03928 else ((c + 0.055) / 1.055) ** 2.4

        r, g, b = canal(cor.redF()), canal(cor.greenF()), canal(cor.blueF())
        return 0.2126 * r + 0.7152 * g + 0.0722 * b

    def contraste(a: QColor, b: QColor) -> float:
        claro, escuro = sorted((luz(a), luz(b)), reverse=True)
        return (claro + 0.05) / (escuro + 0.05)

    for tema in (LIGHT, DARK):
        # gráficos (contorno, linha): 3:1; texto: 4,5:1
        assert contraste(WARNING_COLOR, tema.canvas) >= 3, tema.name
        assert contraste(problem_color(tema), tema.canvas) >= 3, tema.name
        for aviso in (True, False):
            assert contraste(issue_text_color(tema, aviso), tema.canvas) >= 4.5, tema.name


def test_ace04_conexao_com_erro_nao_fica_so_na_cor(janela):
    """Além do vermelho, a conexão com erro ganha um "!" desenhado no meio."""
    from PySide6.QtGui import QImage, QPainter

    a = janela._editor.create("ent", 0, 0)
    b = janela._editor.create("ent", 300, 0)
    conexao = janela._editor.connect("llabelUm", a, b)  # entidade com entidade: erro
    item = janela.diagram_scene.item_for(conexao)
    assert item.problem
    marcas = []
    original = item._paint_problem_mark
    item._paint_problem_mark = lambda p, t: (marcas.append(1), original(p, t))
    imagem = QImage(400, 200, QImage.Format.Format_ARGB32)
    pintor = QPainter(imagem)
    item.paint(pintor, None)
    pintor.end()
    assert marcas


def test_dia05_avisos_de_abertura_na_faixa_e_nao_em_caixa(janela, monkeypatch):
    from PySide6.QtWidgets import QMessageBox

    caixas = []
    for nome in ("information", "warning"):
        monkeypatch.setattr(QMessageBox, nome, lambda *a, **k: caixas.append(a))
    janela._report_converted_texts([("t", "um texto")])
    assert caixas == [] and not janela.notice.isHidden()
    assert janela.notice.items[0][0] == "Textos convertidos"
    janela.notice.close_button.click()
    assert janela.notice.isHidden() and janela.notice.items == []


def test_ace06_botoes_dos_paineis_com_24_pixels(janela, qtbot):
    janela.show()
    qtbot.waitExposed(janela)
    botoes = [
        b
        for b in janela.inspector_dock.findChildren(QAbstractButton)
        if b.objectName().startswith("qt_dockwidget_")
    ]
    assert botoes
    for botao in botoes:
        assert botao.width() >= 24 and botao.height() >= 24


def test_bus03_busca_do_inspetor_com_anterior_e_proximo(janela):
    nomes = []
    for i, nome in enumerate(("Aluno", "Curso", "Turma")):
        no = janela._editor.create("ent", i * 200, 0)
        janela._editor.rename(no, nome)
        nomes.append(no)
    vistos = []
    janela.inspector.locate_requested.connect(vistos.append)
    janela.inspector.search.setText("u")  # as três têm "u"
    assert janela.inspector.next_button.isEnabled()
    janela.inspector.find_next()
    janela.inspector.find_next()
    janela.inspector.find_previous()
    assert vistos == [nomes[0], nomes[1], nomes[0]]
    assert janela.inspector.status.text() == "1 de 3"
    janela.inspector.find_previous()  # do primeiro, volta ao último
    assert vistos[-1] is nomes[2]


def test_jan04_inspetor_vazio_explica_o_que_fazer(janela):
    assert not janela.inspector.empty_label.isHidden()
    assert janela.inspector.tree.isHidden()
    janela._editor.create("ent", 0, 0)
    assert janela.inspector.empty_label.isHidden()
    assert not janela.inspector.tree.isHidden()


def test_ace07_fonte_da_faixa_segue_a_do_sistema(janela):
    from haradaer.gui.tool_strip import BUTTON_STYLE, button_style

    assert "8pt" not in BUTTON_STYLE
    from PySide6.QtWidgets import QApplication

    tamanho = QApplication.font().pointSizeF() * 0.85
    assert f"font-size: {tamanho:.1f}pt" in button_style()


def test_ace02_arvores_e_campos_de_propriedades_com_nome(janela):
    assert janela.inspector.tree.accessibleName()
    assert janela.messages.tree.accessibleName()
    propriedades = janela.properties
    for campo in (propriedades.attribute_type, propriedades.connection_type, propriedades.name):
        assert campo.accessibleName()
    assert janela.tool_strip.accessibleName()


def test_tec04_faixa_de_ferramentas_e_uma_parada_so_no_tab(janela, qtbot):
    """Só um botão da faixa fica no Tab; setas, Home e End levam a parada entre eles. (Sob o
    pytest a janela não recebe foco de verdade: o teste confere onde fica a parada.)"""
    from PySide6.QtCore import Qt

    botoes = list(janela.tool_strip._botoes.values())

    def paradas():
        return [b for b in botoes if b.focusPolicy() & Qt.FocusPolicy.TabFocus]

    assert paradas() == [botoes[0]]
    assert not janela.tool_strip.scroll.focusPolicy() & Qt.FocusPolicy.TabFocus
    janela._editor.create("ent", 0, 0)  # com seleção, End também é Enviar para trás
    qtbot.keyClick(botoes[0], Qt.Key.Key_End)
    assert paradas() == [botoes[-1]]
    qtbot.keyClick(botoes[-1], Qt.Key.Key_Left)
    assert paradas() == [botoes[-2]]
    qtbot.keyClick(botoes[-2], Qt.Key.Key_Home)
    assert paradas() == [botoes[0]]


def test_ace01_faixa_de_aviso_segue_a_paleta_do_tema(janela):
    """As cores da faixa saem da paleta em uso; o texto continua legível sobre o fundo."""
    from PySide6.QtGui import QColor, QPalette

    from haradaer.gui.notice import contrast, notice_colors

    for janela_cor, texto, destaque in (
        ("#efefef", "#000000", "#2864dc"),
        ("#2b2d30", "#dcdcdc", "#5b9bff"),
        ("#000000", "#ffffff", "#ffff00"),  # alto contraste
    ):
        paleta = QPalette()
        paleta.setColor(QPalette.ColorRole.Window, QColor(janela_cor))
        paleta.setColor(QPalette.ColorRole.WindowText, QColor(texto))
        paleta.setColor(QPalette.ColorRole.Highlight, QColor(destaque))
        cores = notice_colors(paleta)
        fundo = QColor(cores["fundo"])
        assert cores["texto"] == texto
        assert cores["fundo"] != janela_cor  # misturado com o destaque, diferente da janela
        assert contrast(QColor(texto), fundo) >= 4.5
        borda = QColor(cores["destaque"])
        assert contrast(borda, fundo) >= 3 and contrast(borda, QColor(janela_cor)) >= 3


def test_ace02_faixa_de_aviso_anuncia_ao_leitor_de_tela(janela, monkeypatch):
    from PySide6.QtGui import QAccessible

    eventos = []
    monkeypatch.setattr(QAccessible, "updateAccessibility", lambda e: eventos.append(e.type()))
    janela.notice.add("Título", "texto")
    assert QAccessible.Event.Alert in eventos


# --- guia v1.1 (1.7.2) -------------------------------------------------------------------------


def test_ace02_todo_controle_que_recebe_foco_tem_nome(janela):
    """Janela, Preferências, Atalhos e Manual: nenhum controle do Tab fica sem nome."""
    from PySide6.QtCore import Qt
    from PySide6.QtWidgets import QWidget

    janela.show()
    dialogos = [janela, janela.show_preferences(), janela.show_shortcuts(), janela.open_manual()]
    for dialogo in [d for d in dialogos if d is not None]:
        for controle in dialogo.findChildren(QWidget):
            if not controle.focusPolicy() & Qt.FocusPolicy.TabFocus:
                continue
            if not controle.isVisibleTo(dialogo) or controle.objectName() == "qt_spinbox_lineedit":
                continue  # o campo de dentro da caixa de número é lido pela própria caixa
            nome = controle.accessibleName()
            if not nome and isinstance(controle, QAbstractButton):
                nome = controle.text()
            assert nome.replace("&", ""), (type(dialogo).__name__, type(controle).__name__)
        if dialogo is not janela:
            dialogo.close()


@pytest.mark.parametrize("idioma", ["pt", "en", "es"])
def test_tec03_letra_de_acesso_sem_repetir_no_mesmo_menu(qtbot, idioma):
    import re

    set_language(idioma)
    try:
        janela = DocumentWindow()
        qtbot.addWidget(janela)

        def conferir(nome: str, acoes: list[QAction]) -> None:
            letras: dict[str, str] = {}
            for acao in acoes:
                if acao.isSeparator():
                    continue
                texto = acao.text().split("\t")[0]
                achada = re.search(r"&(\w)", texto)
                assert achada, (idioma, nome, texto)
                letra = achada.group(1).lower()
                assert letra not in letras, (idioma, nome, letras[letra], texto)
                letras[letra] = texto
                if acao.menu() is not None:
                    conferir(texto, acao.menu().actions())

        conferir("barra", janela.menuBar().actions())
    finally:
        set_language("pt")


def test_edi02_alcas_com_area_de_clique_de_24_pixels(janela):
    from PySide6.QtCore import QPointF

    no = janela._editor.create("ent", 0, 0)
    janela.diagram_scene.select_only(no)
    for zoom in (0.5, 1.0, 2.0):
        janela.view.set_zoom(zoom)
        alcas = janela.view.handle_rects()
        nome = next(iter(alcas))
        centro = alcas[nome].center()
        # 11 px na tela, para fora do elemento (à esquerda e acima do canto, ou do centro)
        caixa = janela.diagram_scene.item_for(no).content_rect()
        dx = -1 if centro.x() <= caixa.center().x() else 1
        dy = -1 if centro.y() <= caixa.center().y() else 1
        passo = 11 / janela.view.zoom / 1.5
        afastado = QPointF(centro.x() + dx * passo, centro.y() + dy * passo)
        assert janela.view._handle_at(afastado) == nome, (zoom, nome)


def test_edi03_grade_lembrada_entre_sessoes(qtbot, janela):
    janela.action_grid.setChecked(True)
    outra = DocumentWindow()
    qtbot.addWidget(outra)
    assert outra.action_grid.isChecked() and outra.view.grid
    janela.action_grid.setChecked(False)


def test_cor04_previas_com_contraste_nos_dois_temas(janela):
    from PySide6.QtGui import QColor

    from haradaer.gui.notice import contrast
    from haradaer.gui.theme import DARK, LIGHT, apply_theme, current_theme
    from haradaer.gui.view import preview_colors

    antes = current_theme()
    try:
        for tema in (LIGHT, DARK):
            apply_theme(tema, save=False)
            for cor in preview_colors():
                assert contrast(QColor(cor), tema.canvas) >= 3, (tema.name, cor.name())
    finally:
        apply_theme(antes, save=False)


def _titulos_de_caixas() -> list[str]:
    """Títulos de diálogo escritos no código (`setWindowTitle(_("…"))` e caixas de mensagem)."""
    import re
    from pathlib import Path

    import haradaer

    titulos = set()
    for arquivo in Path(haradaer.__file__).parent.rglob("*.py"):
        texto = arquivo.read_text(encoding="utf-8")
        titulos.update(re.findall(r'setWindowTitle\(\s*_\("([^"]+)"\)', texto))
        titulos.update(re.findall(r'QMessageBox\.\w+\(\s*\w+,\s*_\("([^"]+)"\)', texto, flags=re.S))
    return sorted(titulos)


@pytest.mark.parametrize("idioma", ["pt", "en", "es"])
def test_jan06_titulo_das_caixas_cabe_inteiro(qtbot, idioma):
    """Caixa com texto curto e título longo: a caixa se alarga para o título não ser cortado."""
    from PySide6.QtWidgets import QMessageBox

    from haradaer.gui.qt_utils import install_title_fitter, title_width
    from haradaer.i18n import _

    install_title_fitter()
    set_language(idioma)
    try:
        titulos = _titulos_de_caixas()
        assert len(titulos) > 10
        for chave in titulos:
            caixa = QMessageBox()
            qtbot.addWidget(caixa)
            caixa.setWindowTitle(_(chave))
            caixa.setText("OK")
            caixa.show()
            if caixa.windowTitle():  # no macOS a caixa de mensagem não tem título: nada a cortar
                assert caixa.width() >= title_width(caixa.windowTitle()), caixa.windowTitle()
            caixa.close()
    finally:
        set_language("pt")


def test_jan06_dialogos_do_programa_com_titulo_inteiro(janela):
    from haradaer.gui.qt_utils import title_width

    janela.show()
    for dialogo in (janela.show_about(), janela.show_preferences(), janela.show_shortcuts()):
        dialogo.show()
        if dialogo.windowTitle():  # no macOS a caixa Sobre não tem título
            assert dialogo.width() >= title_width(dialogo.windowTitle()), dialogo.windowTitle()
        dialogo.close()


def test_dia05_mensagem_passageira_fica_5_segundos_e_e_anunciada(janela, monkeypatch):
    from PySide6.QtGui import QAccessible

    from haradaer.gui.status_bar import message_time

    assert message_time("Salvo", 3000) == 5000
    assert message_time("x" * 200, 4000) > 5000  # texto longo fica mais
    assert message_time("Liga: entidade", 0) == 0  # dica fixa continua fixa
    eventos = []
    monkeypatch.setattr(QAccessible, "updateAccessibility", lambda e: eventos.append(e.type()))
    janela.statusBar().showMessage("Desenho copiado como imagem.", 4000)
    assert eventos == [QAccessible.Event.Alert]
    janela.statusBar().showMessage("Liga: Entidade ↔ Relacionamento")  # dica fixa: sem anúncio
    assert eventos == [QAccessible.Event.Alert]


@pytest.mark.parametrize("nome", ["claro", "escuro"])
def test_cor01_texto_de_apoio_das_preferencias_legivel(janela, nome):
    """O texto de apoio não usa o cinza de desabilitado (1,6:1 no tema claro): fica em 4,5:1."""
    from PySide6.QtGui import QPalette
    from PySide6.QtWidgets import QApplication

    from haradaer.gui import theme
    from haradaer.gui.notice import contrast
    from haradaer.gui.qt_utils import HintLabel

    theme.apply_theme(theme.theme_named(nome), save=False)
    try:
        dialogo = janela.show_preferences()
        dicas = dialogo.findChildren(HintLabel)
        assert len(dicas) == 3
        fundo = QApplication.palette().color(QPalette.ColorRole.Window)
        for dica in dicas:
            assert dica.isEnabled()
            cor = dica.palette().color(QPalette.ColorRole.WindowText)
            assert contrast(cor, fundo) >= 4.5, dica.text()
        dialogo.close()
    finally:
        theme.apply_theme(theme.LIGHT, save=False)


def test_ace07_dialogos_crescem_com_a_fonte_em_200(janela):
    """Com a fonte dobrada, Preferências e Atalhos abrem maiores e sem cortar o conteúdo."""
    from PySide6.QtGui import QFont
    from PySide6.QtWidgets import QApplication

    app = QApplication.instance()
    normal = app.font()
    try:
        tamanhos = {}
        for escala in (1, 2):
            fonte = QFont(normal)
            fonte.setPointSizeF(normal.pointSizeF() * escala)
            app.setFont(fonte)
            preferencias = janela.show_preferences()
            atalhos = janela.show_shortcuts()
            for d in (preferencias, atalhos):
                assert d.height() >= d.layout().totalHeightForWidth(d.width()) or (
                    d.height() >= d.minimumSizeHint().height()
                )
            assert atalhos.width() >= atalhos._table_width() or atalhos.width() >= (
                atalhos.screen().availableGeometry().width() - 40
            )
            limite = atalhos.screen().availableGeometry().width() - 40
            tamanhos[escala] = (preferencias.width(), atalhos.width())
            preferencias.close()
            atalhos.close()
        assert tamanhos[2][0] > tamanhos[1][0]
        assert tamanhos[2][1] > tamanhos[1][1] or tamanhos[2][1] == limite  # não passa da tela
    finally:
        app.setFont(normal)


def test_men02_exibir_antes_do_menu_do_dominio(janela):
    nomes = [a.text().replace("&", "") for a in janela.menuBar().actions()]
    assert nomes == ["Arquivo", "Editar", "Exibir", "Organizar", "Configurações", "Ajuda"]


@pytest.mark.parametrize("idioma", ["pt", "en", "es"])
def test_ico04_dialogo_de_arquivo_do_qt_com_icones_e_idioma_do_programa(qtbot, idioma, tmp_path):
    """Onde o sistema não tem diálogo próprio, o do Qt recebe os rótulos traduzidos e os ícones
    desenhados pelo HaradaER (pasta e modelo), sem os genéricos do Qt para arquivos."""
    from PySide6.QtCore import QFileInfo
    from PySide6.QtWidgets import QFileDialog, QLabel

    from haradaer.gui.file_dialog import IconProvider, _dialog
    from haradaer.i18n import _

    (tmp_path / "modelo.xml").write_text("<x/>")
    (tmp_path / "notas.txt").write_text("")
    set_language(idioma)
    try:
        dialogo = _dialog(None, "Abrir", str(tmp_path), "*", salvar=False)
        qtbot.addWidget(dialogo)
        dialogo.setOption(QFileDialog.Option.DontUseNativeDialog, True)
        rotulos = QFileDialog.DialogLabel
        assert dialogo.labelText(rotulos.LookIn) == _("Procurar em:")
        assert dialogo.labelText(rotulos.FileType) == _("Tipo:")
        textos = {r.text() for r in dialogo.findChildren(QLabel)}
        if idioma != "en":
            assert "Look in:" not in textos and "Files of type:" not in textos
        provedor = dialogo.iconProvider()
        assert isinstance(provedor, IconProvider)
        assert not provedor.icon(QFileInfo(str(tmp_path))).isNull()
        assert not provedor.icon(QFileInfo(str(tmp_path / "modelo.xml"))).isNull()
        assert provedor.icon(QFileInfo(str(tmp_path / "notas.txt"))).isNull()
    finally:
        set_language("pt")


def test_ico04_barra_do_dialogo_de_arquivo_com_icones_do_programa(qtbot, tmp_path):
    """As setas e os botões da barra do diálogo do Qt ganham os ícones do HaradaER."""
    from PySide6.QtWidgets import QFileDialog, QToolButton

    from haradaer.gui.file_dialog import TOOL_GLYPHS, _dialog

    dialogo = _dialog(None, "Abrir", str(tmp_path), "*", salvar=False)
    qtbot.addWidget(dialogo)
    dialogo.setOption(QFileDialog.Option.DontUseNativeDialog, True)
    dialogo.show()
    padrao = QFileDialog()
    qtbot.addWidget(padrao)
    padrao.setOption(QFileDialog.Option.DontUseNativeDialog, True)
    padrao.show()
    for nome in TOOL_GLYPHS:
        botao = dialogo.findChild(QToolButton, nome)
        assert botao is not None, nome
        assert not botao.icon().isNull(), nome
        original = padrao.findChild(QToolButton, nome)
        assert botao.icon().cacheKey() != original.icon().cacheKey(), nome
    dialogo.close()
    padrao.close()
