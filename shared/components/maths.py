"""Composants de maths (collège). Aucune donnée de leçon : tout passe en paramètres.

- ``FractionMob``     : fraction écrite verticalement (numérateur, barre, dénominateur), sans LaTeX ;
- ``PartitionBar``    : unité rectangulaire partagée en parts égales, dont certaines sont coloriées ;
- ``PartitionDisk``   : unité en disque (pizza, gâteau) partagée en parts égales ;
- ``PlaceValueTable`` : tableau de numération (colonnes nommées, virgule après une colonne), à remplir de chiffres.
"""
from __future__ import annotations

from manim import (DOWN, LEFT, ORIGIN, RIGHT, UP, AnnularSector, Circle, Line, Rectangle, RoundedRectangle, Sector,
                   VGroup)
import numpy as np

import theme as th


class FractionMob(VGroup):
    """Fraction ``num/den`` empilée. Attributs ``num``, ``bar``, ``den``."""

    def __init__(self, num, den, size: float = th.SIZE_H2, num_color=th.INK, den_color=th.INK, bar_color=th.INK,
                 bold: bool = True, **kw):
        super().__init__(**kw)
        self.num = th.body(str(num), size=size, color=num_color, bold=bold)
        self.den = th.body(str(den), size=size, color=den_color, bold=bold)
        w = max(self.num.width, self.den.width) + 0.18 * size / th.SIZE_H2
        self.bar = Line(LEFT * w / 2, RIGHT * w / 2, color=bar_color, stroke_width=4 * size / th.SIZE_H2)
        self.num.next_to(self.bar, UP, buff=0.1 * size / th.SIZE_H2)
        self.den.next_to(self.bar, DOWN, buff=0.1 * size / th.SIZE_H2)
        self.add(self.num, self.bar, self.den)


class PartitionBar(VGroup):
    """Rectangle (une unité) partagé en ``n`` parts égales ; les ``filled`` premières sont coloriées.
    Attribut ``parts`` (VGroup des rectangles, de gauche à droite) ; ``fill(k, color)`` renvoie les animations
    (``part.animate.set_fill``) pour colorier les k premières."""

    def __init__(self, n: int, width: float = 6.0, height: float = 1.0, filled: int = 0, color=th.CONCEPTS[0],
                 empty_color=th.SURFACE_2, stroke=th.INK, widths: list[float] | None = None, **kw):
        super().__init__(**kw)
        ws = widths or [width / n] * n
        x = -sum(ws) / 2
        self.parts = VGroup()
        for i, w in enumerate(ws):
            r = Rectangle(width=w, height=height, stroke_color=stroke, stroke_width=th.STROKE_THIN,
                          fill_color=color if i < filled else empty_color, fill_opacity=1)
            r.move_to([x + w / 2, 0, 0])
            self.parts.add(r)
            x += w
        self.color = color
        self.add(self.parts)

    def fill(self, k: int, color=None):
        return [p.animate.set_fill(color or self.color, opacity=1) for p in self.parts[:k]]


class PartitionDisk(VGroup):
    """Disque partagé en ``n`` parts égales (en partant du haut, sens horaire) ; les ``filled`` premières coloriées."""

    def __init__(self, n: int, radius: float = 1.6, filled: int = 0, color=th.CONCEPTS[0], empty_color=th.SURFACE_2,
                 stroke=th.INK, **kw):
        super().__init__(**kw)
        self.parts = VGroup()
        step = 2 * np.pi / n
        for i in range(n):
            s = Sector(radius=radius, angle=-step, start_angle=np.pi / 2 - i * step, stroke_color=stroke,
                       stroke_width=th.STROKE_THIN, fill_color=color if i < filled else empty_color, fill_opacity=1)
            self.parts.add(s)
        self.add(self.parts)


class PlaceValueTable(VGroup):
    """Tableau de numération. ``headers`` : noms des colonnes (de gauche à droite) ; ``colors`` : une couleur par
    colonne ; ``comma_after`` : index de la colonne suivie de la virgule (les unités).

    ``digit(col, chiffre)`` → Text du chiffre placé au centre de la case ; ``column(col)`` → (en-tête, case)."""

    def __init__(self, headers: list[str], colors: list, comma_after: int, cell_w: float = 2.3, cell_h: float = 1.0,
                 header_size: float = th.SIZE_SMALL, **kw):
        super().__init__(**kw)
        self.cell_w, self.cell_h, self.colors = cell_w, cell_h, colors
        self.heads, self.cells = VGroup(), VGroup()
        n = len(headers)
        for i, (h, c) in enumerate(zip(headers, colors)):
            x = (i - (n - 1) / 2) * cell_w
            head = RoundedRectangle(width=cell_w - 0.08, height=0.62, corner_radius=0.08, stroke_width=0,
                                    fill_color=c, fill_opacity=0.18).move_to([x, cell_h / 2 + 0.36, 0])
            label = th.body(h, size=header_size, color=c, bold=True).move_to(head)
            if label.width > cell_w - 0.2:
                label.scale_to_fit_width(cell_w - 0.2)
            cell = Rectangle(width=cell_w, height=cell_h, stroke_color=th.INK, stroke_width=th.STROKE_THIN,
                             fill_color=th.SURFACE, fill_opacity=1).move_to([x, 0, 0])
            self.heads.add(VGroup(head, label))
            self.cells.add(cell)
        self.comma = th.title(",", size=th.SIZE_H1, color=th.INK)
        right = self.cells[comma_after].get_right()
        self.comma.move_to(right + DOWN * cell_h * 0.32)
        self.add(self.heads, self.cells, self.comma)

    def digit(self, col: int, value, size: float = th.SIZE_H2):
        return th.body(str(value), size=size, color=self.colors[col], bold=True).move_to(self.cells[col])

    def column(self, col: int) -> VGroup:
        return VGroup(self.heads[col], self.cells[col])
