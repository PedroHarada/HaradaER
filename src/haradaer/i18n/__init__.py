"""Idioma da interface (RNF-06): português, o padrão, inglês ou espanhol.

O texto em português é a própria chave, como no gettext: `_("Salvar")` devolve "Salvar" em
português, "Save" em inglês e "Guardar" em espanhol. As traduções ficam em `en.py` e
`es.py`. Um texto sem tradução sai em português; o teste `test_idioma.py` confere que todos
os `_("...")` do código têm uma.

O idioma é escolhido ao abrir o programa (`set_language`), antes de criar as janelas. Desde a
1.6.1 a troca vale na hora (guia de interface, CFG-01): `retranslate` passa um texto já
traduzido para o idioma novo. Não importa nada de Qt: o núcleo também usa (RNF-08).
"""

from __future__ import annotations

import re

from haradaer.i18n.en import EN
from haradaer.i18n.es import ES

DEFAULT = "pt"
LANGUAGES = {"pt": "Português", "en": "English", "es": "Español"}
LOCALES = {"pt": "pt_BR", "en": "en_US", "es": "es_ES"}  # o idioma, para o Qt (QLocale)
_CATALOGS = {"en": EN, "es": ES}

_language = DEFAULT


def language_for_locale(nome: str) -> str:
    """O idioma para um local do sistema ("en_US" -> "en"); o padrão para os outros."""
    codigo = nome.split("_")[0].split("-")[0].lower()
    return codigo if codigo in LANGUAGES else DEFAULT


def language_for_locales(nomes: list[str]) -> str:
    """O primeiro idioma conhecido de uma lista em ordem de preferência ("de-DE", "es-MX" ->
    "es"); o padrão se nenhum for conhecido."""
    for nome in nomes:
        codigo = nome.split("_")[0].split("-")[0].lower()
        if codigo in LANGUAGES:
            return codigo
    return DEFAULT


def set_language(codigo: str) -> None:
    """Escolhe o idioma; um código desconhecido vira o padrão."""
    global _language
    _language = codigo if codigo in LANGUAGES else DEFAULT


def language() -> str:
    return _language


def translate(texto: str, codigo: str) -> str:
    """O texto num idioma dado, que pode não ser o escolhido (o aviso ao trocar de idioma)."""
    return _CATALOGS.get(codigo, {}).get(texto, texto)


def _(texto: str) -> str:
    """O texto no idioma escolhido."""
    return translate(texto, _language)


def N_(texto: str) -> str:
    """Marca um texto para tradução sem traduzir agora (tabelas criadas ao importar)."""
    return texto


def _key_of(texto: str, codigo: str) -> str | None:
    """O texto em português (a chave) de um texto mostrado no idioma `codigo`; `None` se ele
    não vier do catálogo (um nome digitado pelo usuário, um número)."""
    if codigo == DEFAULT:
        return texto if any(texto in catalogo for catalogo in _CATALOGS.values()) else None
    reverso = _REVERSE.get(codigo)
    if reverso is None:
        reverso = _REVERSE[codigo] = {v: k for k, v in _CATALOGS[codigo].items()}
    return reverso.get(texto)


_REVERSE: dict[str, dict[str, str]] = {}


_TEMPLATES: dict[str, list[tuple[re.Pattern[str], str]]] = {}


def _templates(codigo: str) -> list[tuple[re.Pattern[str], str]]:
    """Os textos com lacunas (`"Você tem a {atual}."`) do idioma `codigo`, como expressões que
    reconhecem o texto já preenchido, com a chave de cada um."""
    if codigo not in _TEMPLATES:
        chaves = {k for catalogo in _CATALOGS.values() for k in catalogo if "{" in k}
        lista = []
        for chave in sorted(chaves, key=len, reverse=True):
            partes = re.split(r"(\{\w+\})", translate(chave, codigo))
            padrao = "".join(
                f"(?P<{p[1:-1]}>.+?)" if re.fullmatch(r"\{\w+\}", p) else re.escape(p)
                for p in partes
            )
            try:
                lista.append((re.compile(padrao + r"\Z", re.DOTALL), chave))
            except re.error:  # a mesma lacuna duas vezes
                continue
        _TEMPLATES[codigo] = lista
    return _TEMPLATES[codigo]


def retranslate(texto: str, de: str, para: str) -> str:
    """Um texto mostrado no idioma `de`, agora no idioma `para`, inclusive com lacunas já
    preenchidas. O que não vem do catálogo volta igual."""
    if not texto or de == para:
        return texto
    chave = _key_of(texto, de)
    if chave is not None:
        return translate(chave, para)
    for padrao, chave in _templates(de):
        achado = padrao.match(texto)
        if achado:
            return translate(chave, para).format(**achado.groupdict())
    return texto
