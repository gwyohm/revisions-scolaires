"""Notation scientifique sans LaTeX : exposants (1s², x³, Mg²⁺…).

La police de la charte n'a pas tous les caractères en exposant (⁵ ⁶ ⁺ ⁻ manquent) : l'exposant est un petit
texte surélevé. Le signe moins s'écrit « − » (U+2212).
"""
from __future__ import annotations

from manim import RIGHT, UP, VGroup

import theme as th


def with_sup(base: str, sup: str, size: float = th.SIZE_BODY, color=th.INK, sup_color=None, bold: bool = False) -> VGroup:
    """« base » suivi de « sup » en exposant. Attributs ``base`` et ``sup`` (pour animer l'un ou l'autre)."""
    b = th.body(base, size=size, color=color, bold=bold)
    s = th.body(sup, size=size * 0.62, color=color if sup_color is None else sup_color, bold=bold)
    s.next_to(b, RIGHT, buff=0.03 * size / th.SIZE_BODY).align_to(b, UP).shift(UP * 0.12 * size / th.SIZE_BODY)
    g = VGroup(b, s)
    g.base, g.sup = b, s
    return g


def charge(n: int) -> str:
    """Charge d'un ion en exposant : 1 → « + », 2 → « 2+ », −1 → « − », −2 → « 2− »."""
    sign = "+" if n > 0 else "−"
    return sign if abs(n) == 1 else f"{abs(n)}{sign}"
