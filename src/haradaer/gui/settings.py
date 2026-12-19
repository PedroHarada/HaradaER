"""O que o programa lembra entre sessões: arquivos recentes, a disposição da janela e os avisos.

Fica nas configurações do usuário (`QSettings`; no Linux, em `~/.config/HaradaER/`).
"""

from __future__ import annotations

from pathlib import Path

from PySide6.QtCore import QByteArray, QSettings

MAX_RECENT = 10
RECENT_KEY = "arquivos/recentes"
STATE_KEY = "janela/estado"
GEOMETRY_KEY = "janela/geometria"
STRUCTURE_KEY = "verificacao/avisos-de-estrutura"
QUICK_EDIT_KEY = "edicao/edicao-rapida"
LANGUAGE_KEY = "aparencia/idioma"
UPDATES_KEY = "atualizacoes/verificar"
LAST_CHECK_KEY = "atualizacoes/ultima-verificacao"
STATUS_BAR_KEY = "janela/barra-de-status"
GRID_KEY = "desenho/grade"
RECOVERY_KEY = "recuperacao/intervalo-minutos"
RECOVERY_DEFAULT = 1
RECOVERY_MAX = 30


def settings() -> QSettings:
    return QSettings("HaradaER", "HaradaER")


def _as_list(valor) -> list[str]:
    if valor is None:
        return []
    if isinstance(valor, str):  # o QSettings devolve um texto só quando a lista tem um item
        return [valor] if valor else []
    return [str(v) for v in valor]


class RecentFiles:
    """Lista de arquivos abertos ou salvos por último, compartilhada entre as janelas (RF-01)."""

    def paths(self) -> list[Path]:
        """Os recentes que ainda existem, do mais novo ao mais antigo."""
        return [Path(p) for p in _as_list(settings().value(RECENT_KEY)) if Path(p).is_file()]

    def add(self, caminho: Path) -> None:
        texto = str(caminho.resolve())
        lista = [p for p in _as_list(settings().value(RECENT_KEY)) if p != texto]
        self._store([texto, *lista][:MAX_RECENT])

    def remove(self, caminho: Path) -> None:
        texto = str(caminho)
        self._store([p for p in _as_list(settings().value(RECENT_KEY)) if p != texto])

    def clear(self) -> None:
        self._store([])

    @staticmethod
    def _store(lista: list[str]) -> None:
        config = settings()
        config.setValue(RECENT_KEY, lista)
        config.sync()


def save_window_layout(geometria: QByteArray, estado: QByteArray) -> None:
    config = settings()
    config.setValue(GEOMETRY_KEY, geometria)
    config.setValue(STATE_KEY, estado)
    config.sync()


def window_layout() -> tuple[QByteArray | None, QByteArray | None]:
    config = settings()
    return config.value(GEOMETRY_KEY), config.value(STATE_KEY)


def structure_warnings_enabled() -> bool:
    """Os avisos de estrutura (Configurações › Avisos de estrutura) começam ligados."""
    return str(settings().value(STRUCTURE_KEY, "true")).lower() == "true"


def set_structure_warnings_enabled(ligado: bool) -> None:
    config = settings()
    config.setValue(STRUCTURE_KEY, "true" if ligado else "false")
    config.sync()


def quick_edit_enabled() -> bool:
    """A Edição rápida (Configurações › Edição rápida, Ctrl+Shift+E) começa desligada."""
    return str(settings().value(QUICK_EDIT_KEY, "false")).lower() == "true"


def set_quick_edit_enabled(ligado: bool) -> None:
    config = settings()
    config.setValue(QUICK_EDIT_KEY, "true" if ligado else "false")
    config.sync()


def saved_language() -> str | None:
    """O idioma escolhido em Configurações › Preferências (RNF-06); `None` se nunca foi
    escolhido."""
    valor = settings().value(LANGUAGE_KEY)
    return str(valor) if valor else None


def set_saved_language(codigo: str) -> None:
    config = settings()
    config.setValue(LANGUAGE_KEY, codigo)
    config.sync()


def update_check_enabled() -> bool:
    """Verificar ao abrir se há versão nova (RF-22); ligado se nunca foi mudado."""
    return str(settings().value(UPDATES_KEY, "true")).lower() == "true"


def set_update_check_enabled(ligado: bool) -> None:
    config = settings()
    config.setValue(UPDATES_KEY, "true" if ligado else "false")
    config.sync()


def last_update_check() -> str | None:
    valor = settings().value(LAST_CHECK_KEY)
    return str(valor) if valor else None


def set_last_update_check(dia: str) -> None:
    config = settings()
    config.setValue(LAST_CHECK_KEY, dia)
    config.sync()


def status_bar_enabled() -> bool:
    """Configurações › Mostrar barra de status: ligada por padrão."""
    return settings().value(STATUS_BAR_KEY, True, type=bool)


def set_status_bar_enabled(ligado: bool) -> None:
    config = settings()
    config.setValue(STATUS_BAR_KEY, ligado)
    config.sync()


def grid_enabled() -> bool:
    """Exibir › Grade: desligada por padrão, lembrada entre sessões (EDI-03)."""
    return settings().value(GRID_KEY, False, type=bool)


def set_grid_enabled(ligada: bool) -> None:
    config = settings()
    config.setValue(GRID_KEY, ligada)
    config.sync()


def recovery_interval() -> int:
    """Minutos entre as cópias de recuperação (Preferências); 0 desliga. Padrão: 1 minuto."""
    try:
        minutos = int(settings().value(RECOVERY_KEY, RECOVERY_DEFAULT))
    except TypeError, ValueError:
        return RECOVERY_DEFAULT
    return min(max(minutos, 0), RECOVERY_MAX)


def set_recovery_interval(minutos: int) -> None:
    config = settings()
    config.setValue(RECOVERY_KEY, int(minutos))
    config.sync()
