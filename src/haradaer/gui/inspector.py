"""Inspetor de objetos (RF-16) com a busca por nome (RF-08).

Mostra os elementos do modelo em árvore: entidades, relacionamentos e generalizações, com os
atributos pendurados no dono, as conexões e os Textos (procurados pelo conteúdo). Escolher um
item seleciona a figura no desenho; o campo de busca filtra a árvore e Enter leva ao primeiro
encontrado.
"""

from __future__ import annotations

from PySide6.QtCore import Qt, Signal
from PySide6.QtGui import QKeySequence, QShortcut
from PySide6.QtWidgets import (
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QToolButton,
    QTreeWidget,
    QTreeWidgetItem,
    QVBoxLayout,
    QWidget,
)

from haradaer.core.appearance.markdown import plain_text
from haradaer.core.commands import all_nodes, all_text_areas, is_text_area, text_of
from haradaer.core.erview import ATTRIBUTE_TAGS, attribute_owners, normalize
from haradaer.core.figures.types import ConnectionFigure, NodeFigure
from haradaer.core.model.document import Document
from haradaer.core.model.element import Element
from haradaer.gui.qt_utils import clear_on_escape
from haradaer.gui.verification import name_of
from haradaer.i18n import N_, _

CATEGORIES = [
    (N_("Entidades"), ("ent", "entfraca", "entrel")),
    (N_("Relacionamentos"), ("rel", "relfraco")),
    (N_("Generalizações"), ("uniao", "disjuncao", "sobreposicao")),
    (N_("Atributos sem dono"), tuple(sorted(ATTRIBUTE_TAGS))),
]
NO_NAME = N_("(sem nome)")


TEXT_PREVIEW = 40  # caracteres do Texto que aparecem como nome


def display_name(figura: Element) -> str:
    if is_text_area(figura):
        linha = " ".join(plain_text(text_of(figura)).split())  # sem Markdown, numa linha só
        if len(linha) > TEXT_PREVIEW:
            linha = linha[: TEXT_PREVIEW - 1] + "…"
        return f"“{linha}”" if linha else _(NO_NAME)
    if isinstance(figura, NodeFigure):
        return figura.name or _(NO_NAME)
    if isinstance(figura, ConnectionFigure):
        inicio = display_name(figura.start) if figura.start is not None else "?"
        fim = display_name(figura.end) if figura.end is not None else "?"
        return f"{inicio} — {fim}"
    return figura.tag


class ObjectInspector(QWidget):
    selection_requested = Signal(list)  # figuras escolhidas na árvore
    locate_requested = Signal(object)  # figura a mostrar no desenho

    def __init__(self) -> None:
        super().__init__()
        self.search = QLineEdit()
        self.search.setPlaceholderText(_("Nome de um elemento ou texto"))
        self.search.setAccessibleName(_("Localizar no modelo"))  # ACE-02
        self.search.setClearButtonEnabled(True)
        clear_on_escape(self.search)
        self.search.textChanged.connect(self._search_changed)
        self.search.returnPressed.connect(self.find_next)
        # Anterior e Próximo entre os achados, com F3 e Shift+F3 (BUS-03)
        self.previous_button = QToolButton()
        self.previous_button.setArrowType(Qt.ArrowType.UpArrow)
        self.next_button = QToolButton()
        self.next_button.setArrowType(Qt.ArrowType.DownArrow)
        for botao, texto, tecla, passo in (
            (self.previous_button, N_("Achado anterior"), "Shift+F3", -1),
            (self.next_button, N_("Próximo achado"), "F3", 1),
        ):
            botao.setProperty("texto", texto)
            botao.setProperty("tecla", tecla)
            botao.setEnabled(False)
            botao.clicked.connect(lambda _x=False, p=passo: self._step(p))
            atalho = QShortcut(QKeySequence(tecla), self)
            atalho.setContext(Qt.ShortcutContext.WidgetWithChildrenShortcut)
            atalho.activated.connect(lambda p=passo: self._step(p))
        self._current = -1  # posição do achado mostrado, na lista de `matches()`
        self.refresh_texts()
        self.tree = QTreeWidget()
        self.tree.setAccessibleName(_("Elementos do modelo"))  # ACE-02
        self.tree.setHeaderLabels([_("Nome"), _("Tipo")])
        self.tree.setSelectionMode(QTreeWidget.SelectionMode.ExtendedSelection)
        self.tree.itemSelectionChanged.connect(self._tree_selection_changed)
        self.tree.itemActivated.connect(self._item_activated)
        self.status = QLabel()
        layout = QVBoxLayout(self)
        layout.setContentsMargins(4, 4, 4, 4)
        # Rótulo que fica à vista: o texto de exemplo some ao digitar (TXT-05)
        self.search_label = QLabel(_("Localizar no modelo"))
        self.search_label.setBuddy(self.search)
        layout.addWidget(self.search_label)
        linha = QHBoxLayout()
        linha.setSpacing(2)
        linha.addWidget(self.search, 1)
        linha.addWidget(self.previous_button)
        linha.addWidget(self.next_button)
        layout.addLayout(linha)
        layout.addWidget(self.tree, 1)
        # Modelo vazio: uma frase no lugar da árvore em branco (JAN-04)
        self.empty_label = QLabel(
            _(
                "O modelo está vazio. Escolha um elemento na faixa de ferramentas"
                " e clique no desenho."
            )
        )
        self.empty_label.setWordWrap(True)
        self.empty_label.setAlignment(Qt.AlignmentFlag.AlignHCenter | Qt.AlignmentFlag.AlignTop)
        self.empty_label.setContentsMargins(8, 16, 8, 0)
        layout.addWidget(self.empty_label, 1)  # ocupa o lugar da árvore escondida
        layout.addWidget(self.status)
        self._items: dict[int, QTreeWidgetItem] = {}
        self._figures: dict[int, Element] = {}
        self._syncing = False

    # --- montagem ----------------------------------------------------------------------------

    def refresh(self, documento: Document) -> None:
        """Remonta a árvore (os diagramas de ER são pequenos)."""
        selecionadas = [self._figures[k] for k in self._selected_keys()]
        self._syncing = True
        self.tree.clear()
        self._items.clear()
        self._figures.clear()
        donos = attribute_owners(documento)
        filhos: dict[int, list[NodeFigure]] = {}
        nos = all_nodes(documento)
        for figura in nos:
            if id(figura) in donos:
                filhos.setdefault(id(donos[id(figura)]), []).append(figura)

        for titulo, tags in CATEGORIES:
            grupo = [f for f in nos if f.tag in tags and id(f) not in donos]
            if titulo == "Atributos sem dono":
                grupo = [f for f in grupo if f.tag in ATTRIBUTE_TAGS]
            self._add_category(titulo, grupo, filhos)
        # Atributos que só pendem uns dos outros (ciclo) não teriam onde aparecer.
        soltos = [f for f in nos if id(f) not in self._items]
        self._add_category(N_("Outros"), soltos, {})
        conexoes = [f for f in documento.figures if isinstance(f, ConnectionFigure)]
        self._add_category(N_("Conexões"), conexoes, {})
        self._add_category(N_("Textos"), all_text_areas(documento), {})
        self.tree.expandAll()
        self.tree.resizeColumnToContents(0)
        self._syncing = False
        self._apply_filter(self.search.text())
        self.select_figures(selecionadas)

    def _add_category(
        self, titulo: str, figuras: list, filhos: dict[int, list[NodeFigure]]
    ) -> None:
        if not figuras:
            return
        categoria = QTreeWidgetItem([_(titulo)])
        categoria.setFlags(Qt.ItemFlag.ItemIsEnabled)
        fonte = categoria.font(0)
        fonte.setBold(True)
        categoria.setFont(0, fonte)
        self.tree.addTopLevelItem(categoria)
        for figura in figuras:
            self._add_figure(categoria, figura, filhos, set())

    def _add_figure(
        self, pai: QTreeWidgetItem, figura: Element, filhos: dict, caminho: set[int]
    ) -> None:
        item = QTreeWidgetItem([display_name(figura), name_of(figura.tag)])
        item.setData(0, Qt.ItemDataRole.UserRole, id(figura))
        pai.addChild(item)
        self._items[id(figura)] = item
        self._figures[id(figura)] = figura
        caminho = caminho | {id(figura)}
        for filho in filhos.get(id(figura), []):
            if id(filho) not in caminho:  # atributos em ciclo não penduram para sempre
                self._add_figure(item, filho, filhos, caminho)

    # --- seleção -----------------------------------------------------------------------------

    def _selected_keys(self) -> list[int]:
        chaves = (i.data(0, Qt.ItemDataRole.UserRole) for i in self.tree.selectedItems())
        return [c for c in chaves if c is not None and c in self._figures]

    def select_figures(self, figuras: list[Element]) -> None:
        """Acompanha a seleção do desenho, sem devolvê-la ao desenho."""
        self._syncing = True
        self.tree.clearSelection()
        for figura in figuras:
            item = self._items.get(id(figura))
            if item is not None:
                item.setSelected(True)
                self.tree.scrollToItem(item)
        self._syncing = False

    def _tree_selection_changed(self) -> None:
        if not self._syncing:
            self.selection_requested.emit([self._figures[k] for k in self._selected_keys()])

    def _item_activated(self, item: QTreeWidgetItem) -> None:
        chave = item.data(0, Qt.ItemDataRole.UserRole)
        if chave in self._figures:
            self.locate_requested.emit(self._figures[chave])

    # --- busca -------------------------------------------------------------------------------

    def _search_changed(self, texto: str) -> None:
        self._current = -1  # busca nova: o Próximo começa do primeiro achado
        self._apply_filter(texto)

    def _apply_filter(self, texto: str) -> None:
        procurado = normalize(texto.strip())
        achados = 0
        for i in range(self.tree.topLevelItemCount()):
            achados += self._filter(self.tree.topLevelItem(i), procurado, categoria=True)
        self.previous_button.setEnabled(achados > 0)
        self.next_button.setEnabled(achados > 0)
        vazio = not self._items
        self.empty_label.setVisible(vazio)
        self.tree.setVisible(not vazio)
        if procurado:
            self.status.setText(
                _("Nada encontrado") if achados == 0 else _("{n} encontrado(s)").format(n=achados)
            )
        else:
            self.status.setText("")

    def _filter(self, item: QTreeWidgetItem, procurado: str, *, categoria: bool = False) -> int:
        achados = sum(self._filter(item.child(i), procurado) for i in range(item.childCount()))
        proprio = not categoria and self._is_match(item, procurado)
        visivel = not procurado or proprio or achados > 0
        item.setHidden(not visivel)
        return achados + (1 if proprio and procurado else 0)

    def matches(self) -> list[Element]:
        """Figuras visíveis que casam com a busca, na ordem da árvore."""
        procurado = normalize(self.search.text().strip())
        if not procurado:
            return []
        saida = []
        for chave, item in self._items.items():
            if not item.isHidden() and self._is_match(item, procurado):
                saida.append(self._figures[chave])
        return saida

    def _is_match(self, item: QTreeWidgetItem, procurado: str) -> bool:
        """A busca acha elementos pelo nome e Textos pelo conteúdo todo; conexões não entram
        (RF-08, RF-26)."""
        figura = self._figures.get(item.data(0, Qt.ItemDataRole.UserRole))
        if is_text_area(figura):
            return procurado in normalize(plain_text(text_of(figura)))  # type: ignore[arg-type]
        return isinstance(figura, NodeFigure) and procurado in normalize(item.text(0))

    def refresh_texts(self) -> None:
        """Dica e nome dos botões de Anterior e Próximo no idioma atual (a dica leva a tecla,
        que a troca de idioma não sabe refazer sozinha)."""
        for botao in (self.previous_button, self.next_button):
            texto = _(botao.property("texto"))
            botao.setToolTip(f"{texto} ({botao.property('tecla')})")
            botao.setAccessibleName(texto)

    def find_next(self) -> None:
        self._step(1)

    def find_previous(self) -> None:
        self._step(-1)

    def _step(self, passo: int) -> None:
        """Vai ao achado seguinte (ou anterior), dando a volta no fim da lista."""
        achados = self.matches()
        if not achados:
            return
        self._current = (self._current + passo) % len(achados)
        self._show_count(len(achados))
        self.locate_requested.emit(achados[self._current])

    def _show_count(self, total: int) -> None:
        self.status.setText(_("{atual} de {total}").format(atual=self._current + 1, total=total))

    def focus_search(self) -> None:
        self.search.setFocus()
        self.search.selectAll()
