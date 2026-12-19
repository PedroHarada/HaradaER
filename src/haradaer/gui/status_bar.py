"""Barra de status com mensagens passageiras acessíveis (guia de interface, DIA-05 e ACE-02).

Mensagem que some sozinha fica pelo menos 5 segundos (mais, se o texto for longo) e é anunciada
ao leitor de tela, sem tirar o foco de onde está. Dicas fixas (sem tempo, como "Liga: …" de uma
ferramenta) não são anunciadas: mudam a cada movimento e virariam ruído.
"""

from __future__ import annotations

from PySide6.QtGui import QAccessible, QAccessibleEvent
from PySide6.QtWidgets import QStatusBar

MIN_MS = 5000  # tempo mínimo na tela de uma mensagem passageira
MS_PER_CHAR = 60  # textos longos ficam mais, para dar tempo de ler


def message_time(texto: str, pedido: int) -> int:
    """O tempo que a mensagem fica: 0 (fixa) continua 0; o resto, no mínimo 5 s."""
    if pedido <= 0:
        return 0
    return max(pedido, MIN_MS, MS_PER_CHAR * len(texto))


class StatusBar(QStatusBar):
    def showMessage(self, texto: str, timeout: int = 0) -> None:  # noqa: N802 (nome do Qt)
        tempo = message_time(texto, timeout)
        super().showMessage(texto, tempo)
        if texto and tempo:
            evento = QAccessibleEvent(self, QAccessible.Event.Alert)
            QAccessible.updateAccessibility(evento)
