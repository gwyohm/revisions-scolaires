"""Composants de chimie (lycée). Aucune donnée de leçon : configurations et positions passées en paramètres.

- ``ElectronConfig`` : écriture « 1s² 2s² 2p⁶ … », chaque terme coloré selon sa sous-couche (s / p) ;
- ``SubshellLadder`` : sous-couches empilées (1s en bas), avec leurs places, à remplir d'électrons ;
- ``ElementGrid``    : tableau périodique simplifié (cases symbole + Z) placées par (ligne, colonne).
"""
from __future__ import annotations

from manim import DOWN, LEFT, RIGHT, UP, Circle, Dot, RoundedRectangle, Square, VGroup

import theme as th
from components.notation import with_sup

S_COLOR = th.CONCEPTS[0]   # sous-couche s : bleu
P_COLOR = th.CONCEPTS[1]   # sous-couche p : orange


def subshell_color(name: str):
    return S_COLOR if name.endswith("s") else P_COLOR


class ElectronConfig(VGroup):
    """``terms`` : [(« 1s », 2), (« 2s », 2), …]. ``prefix`` : texte placé devant (ex. « O : »).
    Attributs : ``prefix`` (ou None), ``terms`` (VGroup, un ``with_sup`` par sous-couche)."""

    def __init__(self, terms: list[tuple[str, int]], prefix: str | None = None, size: float = th.SIZE_BODY,
                 colored: bool = True, buff: float = 0.32, **kw):
        super().__init__(**kw)
        self.names = [sc for sc, _ in terms]
        self.terms = VGroup(*[with_sup(sc, str(n), size=size, color=subshell_color(sc) if colored else th.INK,
                                       bold=True) for sc, n in terms])
        self.terms.arrange(RIGHT, buff=buff * size / th.SIZE_BODY, aligned_edge=DOWN)
        self.prefix = None
        if prefix:
            self.prefix = th.body(prefix, size=size, bold=True)
            self.prefix.next_to(self.terms, LEFT, buff=0.25 * size / th.SIZE_BODY).align_to(self.terms, DOWN)
            self.add(self.prefix)
        self.add(self.terms)

    def term(self, name: str):
        """Le terme de la sous-couche ``name`` (« 3s »)."""
        return self.terms[self.names.index(name)]


class SubshellLadder(VGroup):
    """Sous-couches empilées de bas en haut, dans l'ordre de remplissage ``order`` = [(« 1s », 2), …].

    Attributs : ``rows`` (dict nom → VGroup(étiquette, places)), ``slots`` (positions, dans l'ordre de remplissage).
    ``electrons(n, start=0)`` : points d'électrons pour les places ``start`` à ``n - 1``."""

    def __init__(self, order: list[tuple[str, int]], slot: float = 0.34, gap: float = 0.62, couche_gap: float = 0.3,
                 label_size: float = th.SIZE_SMALL, **kw):
        super().__init__(**kw)
        self.slot = slot
        self.rows: dict[str, VGroup] = {}
        rows = []
        for name, cap in order:
            label = th.body(name, size=label_size, color=subshell_color(name), bold=True)
            boxes = VGroup(*[Square(side_length=slot, stroke_color=subshell_color(name), stroke_width=th.STROKE_THIN,
                                    fill_color=th.SURFACE, fill_opacity=1) for _ in range(cap)])
            boxes.arrange(RIGHT, buff=slot * 0.18)
            row = VGroup(label, boxes)
            boxes.next_to(label, RIGHT, buff=0.3)
            row.boxes, row.label = boxes, label
            self.rows[name] = row
            rows.append((name, row))
        y = 0.0
        prev = None
        for name, row in rows:
            if prev is not None:
                y += gap + (couche_gap if name[0] != prev[0] else 0)
            row.move_to([0, y, 0])
            row.align_to([0, 0, 0], LEFT)
            prev = name
        width = max(r.label.width for _, r in rows)
        for _, row in rows:  # étiquettes alignées à droite, places alignées à gauche
            row.label.move_to([width - row.label.width / 2, row.get_y(), 0])
            row.boxes.next_to(row.label, RIGHT, buff=0.3).align_to([width + 0.3, 0, 0], LEFT)
        self.add(*[r for _, r in rows])
        self.order = order

    @property
    def slots(self):
        return [box.get_center() for name, _ in self.order for box in self.rows[name].boxes]

    def electrons(self, n: int, start: int = 0, color=th.INK) -> list[Dot]:
        pts = self.slots
        return [Dot(pts[i], radius=self.slot * 0.26, color=color) for i in range(start, min(n, len(pts)))]


class ElementGrid(VGroup):
    """Tableau périodique simplifié. ``cells`` : [(symbole, Z, ligne, colonne), …] ; seules les colonnes de
    ``columns`` sont affichées, côte à côte (ex. [1, 2, 13, 14, 15, 16, 17, 18] pour les blocs s et p).

    ``cell(symbole)`` → VGroup(cadre, symbole, Z) ; ``column(c)`` → cases d'une colonne ;
    ``column_top(c)`` / ``column_bottom(c)`` / ``row_left(ligne)`` → points pour poser des étiquettes
    (valables après déplacement du tableau)."""

    def __init__(self, cells: list[tuple[str, int, int, int]], columns: list[int], size: float = 0.9, **kw):
        super().__init__(**kw)
        self.size, self.columns = size, columns
        self._cells: dict[str, VGroup] = {}
        self._col: dict[int, list[VGroup]] = {c: [] for c in columns}
        self._rows = sorted({r for _, _, r, _ in cells})
        self._by_row: dict[int, list[VGroup]] = {}
        for sym, z, row, col in cells:
            frame = RoundedRectangle(width=size, height=size, corner_radius=0.08, stroke_color=th.MUTED,
                                     stroke_width=th.STROKE_THIN, fill_color=th.SURFACE, fill_opacity=1)
            label = th.body(sym, size=th.SIZE_BODY * size / 0.9, bold=True)
            num = th.body(str(z), size=th.SIZE_TINY * 0.8 * size / 0.9, color=th.MUTED)
            cell = VGroup(frame, label, num)
            cell.move_to([self.columns.index(col) * size * 1.08, -(row - 1) * size * 1.08, 0])
            label.move_to(frame).shift(DOWN * size * 0.12)
            num.move_to(frame.get_corner(UP + LEFT) + RIGHT * (num.width / 2 + 0.07) + DOWN * (num.height / 2 + 0.06))
            cell.frame, cell.label, cell.num = frame, label, num
            self._cells[sym] = cell
            self._col[col].append(cell)
            self._by_row.setdefault(row, []).append(cell)
            self.add(cell)

    def cell(self, sym: str) -> VGroup:
        return self._cells[sym]

    def column(self, col: int) -> VGroup:
        return VGroup(*self._col[col])

    @property
    def rows(self) -> list[int]:
        return self._rows

    def _x(self, col: int) -> float:
        """Abscisse d'une colonne (même vide sur la ligne 1) : interpolée depuis la colonne 1."""
        ref = self._col[self.columns[0]][0]
        return ref.get_x() + self.columns.index(col) * self.size * 1.08

    def column_top(self, col: int):
        top = max(self.get_top()[1], *(c.get_top()[1] for c in self._col[col]))
        return [self._x(col), top, 0]

    def column_bottom(self, col: int):
        return [self._x(col), self.get_bottom()[1], 0]

    def row_left(self, row: int):
        return [self.get_left()[0], self._by_row[row][0].get_y(), 0]


def electron_dot(position, radius: float = 0.09, color=th.INK) -> Dot:
    return Dot(position, radius=radius, color=color)


def nucleus(radius: float = 0.5, color=th.MUTED) -> Circle:
    return Circle(radius=radius, fill_color=color, fill_opacity=0.35, stroke_color=color, stroke_width=th.STROKE)
