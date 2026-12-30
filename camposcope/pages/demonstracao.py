"""``/demonstracao`` — o passo a passo em rolagem de um imóvel de verdade.

O artigo é ``reportagem/camposcope.{html,js}`` sobre o kit compartilhado; os
números vêm de ``/_demonstracao/camposcope.json`` (services/demonstracao.py).
``?car=`` troca o imóvel, como na página principal.
"""

from __future__ import annotations

import reflex as rx

from ..components.accessible import mark_language
from ..reportagem.kit import pagina


def _article(name: str, lingua: str = "pt") -> rx.Component:
    return rx.el.main(mark_language("en" if lingua == "en" else "pt-BR"), pagina(name, lingua=lingua))


def demonstracao() -> rx.Component:
    return _article("camposcope")


def walkthrough() -> rx.Component:
    """``/walkthrough`` — the English walkthrough, on a Kelowna parcel
    (camposcope_ca.{en.html,js}, numbers from canada/services/demonstracao.py)."""
    return _article("camposcope_ca", lingua="en")


def walkthrough_brasil() -> rx.Component:
    """``/walkthrough/brazil`` — the Brazil article in English (camposcope.en.html)."""
    return _article("camposcope", lingua="en")
