"""Vecteurs (lycée) : notation avec flèche, expressions vectorielles, flèches de figure. Sans LaTeX.

- ``vec_name``    : nom de vecteur surmonté d'une flèche (AB⃗, u⃗, 0⃗) ;
- ``vec_text``    : texte sur plusieurs lignes contenant des vecteurs (définitions, carton « À retenir ») ;
- ``VecExpr``     : expression écrite à plat, à partir d'une chaîne : ``">AB + >BC = >AC"``,
                    ``"‖>AB‖"``, ``"-3>EG"``, ``"1/2>AB"``, ``"k(>u + >v) = k>u + k>v"`` ;
- ``VectorArrow`` : flèche de figure (origine → extrémité), avec étiquette facultative ;
- ``point``       : point marqué d'une croix et nommé.

Syntaxe de ``VecExpr`` : les termes sont séparés par des espaces ; dans un terme, ``>NOM`` est un vecteur
(lettres, chiffres, prime), ``a/b`` une fraction empilée, le reste du texte tel quel.
Les noms passés à ``colors`` et à ``vec()`` ne tiennent pas compte de la casse (``"ab"`` désigne AB⃗) : dans une
scène, on écrit les noms en minuscules (``./lecon check`` refuse les chaînes en majuscules, prises pour du texte).
"""
from __future__ import annotations

import re

import numpy as np
from manim import DOWN, LEFT, RIGHT, UP, Arrow, Line, Polygon, VGroup

import theme as th
from components.maths import FractionMob

VEC = re.compile(r">([A-Za-z0-9']+)")
FRAC = re.compile(r"(\d+)/(\d+)")


def vec_name(name: str, size: float = th.SIZE_H2, color=th.INK, bold: bool = False) -> VGroup:
    """Lettres surmontées d'une flèche. Attributs ``letters`` et ``arrow``."""
    s = size / th.SIZE_H2
    letters = th.body(name, size=size, color=color, bold=bold)
    y = letters.get_top()[1] + 0.09 * s
    left, right = letters.get_left()[0] - 0.02 * s, letters.get_right()[0] + 0.06 * s
    shaft = Line([left, y, 0], [right - 0.06 * s, y, 0], color=color, stroke_width=3 * s)
    tip = Polygon([right, y, 0], [right - 0.14 * s, y + 0.065 * s, 0], [right - 0.14 * s, y - 0.065 * s, 0],
                  color=color, fill_color=color, fill_opacity=1, stroke_width=1)
    arrow = VGroup(shaft, tip)
    group = VGroup(letters, arrow)
    group.letters, group.arrow = letters, arrow
    return group


DESCENDERS = set("gjpqyQ,;()[]{}|‖")
OPERATORS = set("+−-=⟺⇔×()[]‖/≠<>")


def _baseline(mob, text: str):
    """Ligne d'écriture d'un Text : bas des glyphes sans jambage (None s'il n'y en a pas)."""
    glyphs = [c for c in text if not c.isspace()]
    bottoms = [g.get_bottom()[1] for c, g in zip(glyphs, mob.submobjects) if c not in DESCENDERS and c not in OPERATORS]
    return min(bottoms) if bottoms else None


class VecExpr(VGroup):
    """Expression vectorielle à plat. Attribut ``terms`` (un VGroup par terme séparé par un espace) ;
    ``vec(nom, n=0)`` renvoie le n-ième vecteur de ce nom (pour l'entourer ou le colorer).

    Les lettres sont posées sur une même ligne d'écriture ; signes (+, =, ⟺…) et fractions sont centrés à
    mi-hauteur des majuscules."""

    def __init__(self, spec: str, size: float = th.SIZE_H2, colors: dict | None = None, color=th.INK,
                 bold: bool = False, gap: float = 0.22, **kw):
        super().__init__(**kw)
        colors = {str(k).lower(): v for k, v in (colors or {}).items()}  # clés insensibles à la casse : "ab" = AB⃗
        s = size / th.SIZE_H2
        self._vecs: list[tuple[str, VGroup]] = []
        self.terms = VGroup()
        placed = []  # (mob, ligne d'écriture ou None)
        for word in re.sub(r"(?<![A-Za-zÀ-ÿ])-", "−", spec).split():
            parts = VGroup()
            for piece in re.split(r"(>[A-Za-z0-9']+|\d+/\d+)", word):
                if not piece:
                    continue
                m, f = VEC.fullmatch(piece), FRAC.fullmatch(piece)
                if m:
                    v = vec_name(m.group(1), size, colors.get(m.group(1).lower(), color), bold)
                    self._vecs.append((m.group(1), v))
                    parts.add(v)
                    placed.append((v, lambda v=v, n=m.group(1): _baseline(v.letters, n)))
                elif f:
                    fr = FractionMob(f.group(1), f.group(2), size=size * 0.62, num_color=color, den_color=color,
                                     bar_color=color, bold=bold)
                    parts.add(fr)
                    placed.append((fr, None))
                else:
                    t = th.body(piece, size=size, color=color, bold=bold)
                    parts.add(t)
                    placed.append((t, lambda t=t, p=piece: _baseline(t, p)))
            parts.arrange(RIGHT, buff=0.05 * s)
            self.terms.add(parts)
        self.terms.arrange(RIGHT, buff=gap * s)
        ref = th.body("A", size=size, bold=bold)
        cap = ref.height
        base = next((b for b in (fn() for _, fn in placed if fn) if b is not None), None)
        if base is not None:
            for mob, fn in placed:
                b = fn() if fn else None
                if b is not None:
                    mob.shift(UP * (base - b))
                else:
                    mob.set_y(base + 0.5 * cap)
        self.add(self.terms)

    def vec(self, name: str, n: int = 0) -> VGroup:
        found = [v for k, v in self._vecs if k.lower() == name.lower()]
        if len(found) <= n:
            raise KeyError(f"vecteur {name!r} (n° {n}) absent de l'expression")
        return found[n]


class VectorArrow(VGroup):
    """Flèche de figure de ``start`` à ``end``. Attributs ``arrow`` et ``label`` (VecExpr ou None).

    ``label`` : chaîne VecExpr (ex. ``">u"``) placée au milieu, du côté ``side`` (+1 à gauche du sens de la
    flèche, -1 à droite)."""

    def __init__(self, start, end, color=th.INK, label: str | None = None, side: int = 1,
                 label_size: float = th.SIZE_BODY, stroke_width: float = 6, label_buff: float = 0.35, **kw):
        super().__init__(**kw)
        start, end = np.array(start, dtype=float), np.array(end, dtype=float)
        self.arrow = Arrow(start, end, buff=0, color=color, stroke_width=stroke_width,
                           max_tip_length_to_length_ratio=0.18, tip_length=0.28)
        self.add(self.arrow)
        self.label = None
        if label:
            d = end - start
            n = np.array([-d[1], d[0], 0.0]) / (np.linalg.norm(d) or 1)
            self.label = VecExpr(label, size=label_size, color=color).move_to((start + end) / 2 + side * n * label_buff)
            self.add(self.label)


def point(pos, name: str = "", direction=DOWN, color=th.INK, size: float = th.SIZE_BODY) -> VGroup:
    """Point marqué d'une petite croix, nommé. Attributs ``mark`` et ``name``."""
    pos = np.array(pos, dtype=float)
    r = 0.09
    mark = VGroup(Line(pos + [-r, -r, 0], pos + [r, r, 0], color=color, stroke_width=3),
                  Line(pos + [-r, r, 0], pos + [r, -r, 0], color=color, stroke_width=3))
    group = VGroup(mark)
    group.mark = mark
    group.name = None
    if name:
        group.name = th.body(name, size=size, color=color).next_to(pos, direction, buff=0.15)
        group.add(group.name)
    return group


def vec_text(spec: str, width: int = 40, size: float = th.SIZE_BODY, colors: dict | None = None, color=th.INK,
             line_buff: float = 0.22) -> VGroup:
    """Texte coupé en lignes d'au plus ``width`` caractères visibles (les « > » ne comptent pas), chaque ligne
    étant une ``VecExpr``. Attributs ``lines`` et ``vec(nom, n)`` (sur l'ensemble des lignes)."""
    lines, cur = [], []
    for w in spec.split():
        if cur and len(" ".join(cur + [w]).replace(">", "")) > width:
            carry = []
            while len(cur) > 1 and set(cur[-1]) <= OPERATORS | set(":⟹"):  # un signe passe à la ligne avec la suite
                carry.insert(0, cur.pop())
            lines.append(cur)
            cur = carry
        cur.append(w)
    if cur:
        lines.append(cur)
    group = VGroup(*[VecExpr(" ".join(ws), size=size, colors=colors, color=color, gap=0.16) for ws in lines])
    group.arrange(DOWN, buff=line_buff * size / th.SIZE_BODY, aligned_edge=LEFT)
    group.lines = group

    def vec(name: str, n: int = 0):
        found = [v for line in group for k, v in line._vecs if k.lower() == name.lower()]
        return found[n]

    group.vec = vec
    return group
