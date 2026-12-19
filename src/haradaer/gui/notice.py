"""Faixa de avisos no alto do desenho (guia de interface, DIA-05).

Avisos que só informam, sem pedir decisão (conexões livres apagadas ao abrir, textos
convertidos, tipos de atributo trocados), aparecem aqui, dentro da janela, em vez de uma caixa
com OK por cima. A faixa some ao clicar em Fechar ou ao abrir outro arquivo nesta janela.
"""

from __future__ import annotations

from PySide6.QtCore import Qt
from PySide6.QtGui import QAccessible, QAccessibleEvent, QColor, QPalette
from PySide6.QtWidgets import QApplication, QFrame, QHBoxLayout, QLabel, QPushButton, QVBoxLayout

from haradaer.i18n import _

# As cores saem da paleta em uso (claro, escuro, a do sistema, alto contraste), para a faixa
# seguir o tema que a pessoa escolheu (ACE-01): a borda é a cor de destaque, o texto é o texto
# normal e o fundo é o da janela com um pouco do destaque misturado. A borda forte à esquerda e
# embaixo é o que separa a faixa do desenho.
ESTILO = (
    "#faixaDeAvisos {{ background: {fundo}; border-left: 5px solid {destaque};"
    " border-bottom: 2px solid {destaque}; }}"
    "#faixaDeAvisos QLabel {{ color: {texto}; background: transparent; }}"
)
MISTURA = 0.18  # quanto do destaque entra no fundo


def _luminance(cor: QColor) -> float:
    def canal(c: float) -> float:
        return c / 12.92 if c <= 0.03928 else ((c + 0.055) / 1.055) ** 2.4

    return 0.2126 * canal(cor.redF()) + 0.7152 * canal(cor.greenF()) + 0.0722 * canal(cor.blueF())


def contrast(a: QColor, b: QColor) -> float:
    """Razão de contraste do WCAG entre duas cores."""
    claro, escuro = sorted((_luminance(a), _luminance(b)), reverse=True)
    return (claro + 0.05) / (escuro + 0.05)


def notice_colors(paleta: QPalette) -> dict[str, str]:
    janela = paleta.color(QPalette.ColorRole.Window)
    destaque = paleta.color(QPalette.ColorRole.Highlight)

    def mistura(a: float, b: float) -> int:
        return round(a * (1 - MISTURA) + b * MISTURA)

    fundo = QColor(
        mistura(janela.red(), destaque.red()),
        mistura(janela.green(), destaque.green()),
        mistura(janela.blue(), destaque.blue()),
    )
    # A borda precisa de 3:1 com o fundo e com a janela (ACE-03): se o destaque do tema não
    # chega lá, vai ganhando um pouco da cor do texto até chegar.
    texto = paleta.color(QPalette.ColorRole.WindowText)
    borda = QColor(destaque)
    for passo in range(1, 11):
        if min(contrast(borda, fundo), contrast(borda, janela)) >= 3:
            break
        t = passo / 10
        borda = QColor(
            round(destaque.red() * (1 - t) + texto.red() * t),
            round(destaque.green() * (1 - t) + texto.green() * t),
            round(destaque.blue() * (1 - t) + texto.blue() * t),
        )
    return {
        "fundo": fundo.name(),
        "destaque": borda.name(),
        "texto": paleta.color(QPalette.ColorRole.WindowText).name(),
    }


class NoticeBar(QFrame):
    def __init__(self) -> None:
        super().__init__()
        self.setObjectName("faixaDeAvisos")
        self.setAttribute(Qt.WidgetAttribute.WA_StyledBackground, True)
        self.refresh_style()
        self.items: list[tuple[str, str]] = []  # (título, texto), na ordem em que chegaram
        self.text = QLabel()
        self.text.setWordWrap(True)
        self.text.setTextFormat(Qt.TextFormat.RichText)
        self.text.setTextInteractionFlags(Qt.TextInteractionFlag.TextSelectableByMouse)
        self.close_button = QPushButton(_("&Fechar aviso"))
        self.close_button.clicked.connect(self.clear)
        coluna = QVBoxLayout()
        coluna.addWidget(self.close_button)
        coluna.addStretch(1)
        linha = QHBoxLayout(self)
        linha.setContentsMargins(10, 8, 10, 8)
        linha.addWidget(self.text, 1)
        linha.addLayout(coluna)
        self.hide()

    def refresh_style(self, _escuro: bool = False) -> None:
        """Aplica as cores da paleta em uso (chamado também quando o tema muda)."""
        self.setStyleSheet(ESTILO.format(**notice_colors(QApplication.palette())))

    def add(self, titulo: str, texto: str) -> None:
        """Mais um aviso na faixa (os anteriores continuam)."""
        self.items.append((titulo, texto))
        self._render()
        self.show()
        # Anuncia o aviso ao leitor de tela, sem tirar o foco de onde está (ACE-02)
        QAccessible.updateAccessibility(QAccessibleEvent(self.text, QAccessible.Event.Alert))

    def clear(self) -> None:
        self.items.clear()
        self.text.clear()
        self.hide()

    def _render(self) -> None:
        def html(texto: str) -> str:
            return (
                texto.replace("&", "&amp;")
                .replace("<", "&lt;")
                .replace(">", "&gt;")
                .replace("\n", "<br>")
            )

        partes = [f"<b>{html(titulo)}</b><br>{html(texto)}" for titulo, texto in self.items]
        self.text.setText("<br><br>".join(partes))
        self.setAccessibleName(" — ".join(titulo for titulo, _texto in self.items))
