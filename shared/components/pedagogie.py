"""Composants pédagogiques communs à toutes les matières. Aucune donnée de leçon : tout passe en paramètres.

- ``Encadre``         : encadré à étiquette (« Définition », « Méthode », « Exemple »…), façon cahier ;
- ``DefinitionBox``   : encadré de définition (couleur DEFINITION) ;
- ``WarningBox``      : encadré « Attention ! » pour un piège (couleur WARNING) ;
- ``ChallengeBanner`` : bandeau « À toi de jouer ! » avec icône pause ;
- ``countdown_group``: éléments du compte à rebours (joué par ``LeconScene.countdown``) ;
- ``RecapCard``       : carton final « À retenir » ;
- ``pause_icon``, ``check_mark``, ``cross_mark``, ``highlight`` : petits éléments graphiques.
"""
from __future__ import annotations

from manim import (DOWN, LEFT, ORIGIN, RIGHT, UL, UP, Circle, Line, Rectangle, RoundedRectangle, VGroup, VMobject,
                   config)

import theme as th
from textes import plain, t


def pause_icon(size: float = 0.5, color=th.CHALLENGE) -> VGroup:
    bar = lambda: RoundedRectangle(width=size * 0.32, height=size, corner_radius=size * 0.08,  # noqa: E731
                                   fill_color=color, fill_opacity=1, stroke_width=0)
    return VGroup(bar(), bar()).arrange(RIGHT, buff=size * 0.28)


def check_mark(size: float = 0.5, color=th.GOOD) -> VMobject:
    m = VMobject(stroke_color=color, stroke_width=10 * size / 0.5)
    m.set_points_as_corners([[-0.5, 0, 0], [-0.15, -0.38, 0], [0.55, 0.45, 0]])
    return m.scale(size)


def cross_mark(size: float = 0.5, color=th.BAD) -> VGroup:
    w = 10 * size / 0.5
    return VGroup(Line(UL * 0.5, -UL * 0.5, stroke_width=w, color=color),
                  Line(UL * 0.5 * [-1, 1, 0], -UL * 0.5 * [-1, 1, 0], stroke_width=w, color=color)).scale(size / 0.5 * 0.7)


def highlight(mob, color=th.HIGHLIGHT, opacity: float = 0.55, buff: float = 0.08) -> Rectangle:
    """Coup de surligneur derrière un texte (à ajouter sous le texte : ``self.add_foreground_mobject(texte)``)."""
    r = Rectangle(width=mob.width + 2 * buff, height=mob.height + buff, fill_color=color, fill_opacity=opacity,
                  stroke_width=0)
    return r.move_to(mob)


class Encadre(VGroup):
    """Encadré à étiquette. ``content`` : un mobject déjà construit, ou une chaîne (mise en forme ici)."""

    def __init__(self, label: str, content, color=th.DEFINITION, width: float | None = None, wrap: int = 44,
                 size: float = th.SIZE_BODY, **kw):
        super().__init__(**kw)
        if isinstance(content, str):
            content = th.body(th.wrap(plain(content), wrap), size=size, line_spacing=0.9)
        w = width or max(content.width + 1.0, 6.0)
        h = content.height + 0.9
        frame = RoundedRectangle(width=w, height=h, corner_radius=th.CORNER, stroke_color=color,
                                 stroke_width=th.STROKE, fill_color=th.SURFACE, fill_opacity=1)
        content.move_to(frame).shift(DOWN * 0.05)
        tag_text = th.body(label, size=th.SIZE_SMALL, color=th.SURFACE, bold=True)
        tag = RoundedRectangle(width=tag_text.width + 0.45, height=tag_text.height + 0.28, corner_radius=0.12,
                               fill_color=color, fill_opacity=1, stroke_width=0)
        tag_text.move_to(tag)
        badge = VGroup(tag, tag_text)
        badge.move_to(frame.get_corner(UL) + RIGHT * (badge.width / 2 + 0.35))
        self.frame, self.content, self.badge = frame, content, badge
        self.add(frame, content, badge)


class DefinitionBox(Encadre):
    def __init__(self, content, label: str | None = None, **kw):
        super().__init__(label or t("label.definition"), content, color=th.DEFINITION, **kw)


class WarningBox(Encadre):
    def __init__(self, content, label: str | None = None, **kw):
        super().__init__(label or t("label.attention"), content, color=th.WARNING, **kw)


class ChallengeBanner(VGroup):
    """Bandeau « À toi de jouer ! » (icône pause + texte), en haut de l'écran."""

    def __init__(self, text: str | None = None, **kw):
        super().__init__(**kw)
        label = th.title(text or t("label.a_toi"), size=th.SIZE_H2, color=th.CHALLENGE)
        icon = pause_icon(0.55)
        self.add(VGroup(icon, label).arrange(RIGHT, buff=0.35))
        self.to_edge(UP, buff=0.45)


def countdown_group(seconds: int = 5, position=ORIGIN, radius: float = 0.6) -> tuple[VGroup, list]:
    """Éléments du compte à rebours « Mets sur pause » : (anneau + consigne, chiffres). Joué par
    ``LeconScene.countdown`` : utiliser plutôt ``self.countdown(5, DOWN * 2.6)`` dans une scène."""
    hint = th.body(t("label.mets_pause"), size=th.SIZE_SMALL, color=th.MUTED)
    ring = Circle(radius=radius, stroke_color=th.CHALLENGE, stroke_width=6)
    hint.next_to(ring, RIGHT, buff=0.4)
    group = VGroup(ring, hint).move_to(position)
    digits = [th.title(str(n), size=th.SIZE_H2, color=th.CHALLENGE).move_to(ring) for n in range(seconds, 0, -1)]
    return group, digits


class RecapCard(VGroup):
    """Carton « À retenir » : titre et points clés numérotés, sur toute la largeur. Lisible d'un coup d'œil."""

    def __init__(self, points: list[str], title: str | None = None, color=th.RECAP, wrap: int = 52,
                 size: float = th.SIZE_BODY, render=None, **kw):
        """``render(point, wrap, size)`` : mise en forme d'un point (par défaut, texte simple) ; par exemple
        ``vec_text`` pour des points qui contiennent des vecteurs."""
        super().__init__(**kw)
        head = th.title(title or t("label.retenir"), size=th.SIZE_H2, color=color)
        rows = VGroup()
        for p in points:
            dot = Circle(radius=0.09, fill_color=color, fill_opacity=1, stroke_width=0)
            txt = render(p, wrap, size) if render else th.body(th.wrap(plain(p), wrap), size=size, line_spacing=0.9)
            dot.next_to(txt, LEFT, buff=0.3).align_to(txt, UP).shift(DOWN * 0.14)
            rows.add(VGroup(dot, txt))
        rows.arrange(DOWN, buff=0.38, aligned_edge=LEFT)
        frame = RoundedRectangle(width=config.frame_width - 1.2, height=min(rows.height + head.height + 1.4,
                                                                            config.frame_height - 0.6),
                                 corner_radius=th.CORNER, stroke_color=color, stroke_width=th.STROKE,
                                 fill_color=th.SURFACE, fill_opacity=1)
        head.move_to(frame.get_top() + DOWN * (head.height / 2 + 0.4))
        rule = Line(LEFT, RIGHT, color=color, stroke_width=4).set_width(head.width + 0.4).next_to(head, DOWN, buff=0.15)
        room = frame.height - (frame.get_top()[1] - rule.get_bottom()[1]) - 0.8
        if rows.height > room:
            rows.scale_to_fit_height(room)
        if rows.width > frame.width - 1.0:
            rows.scale_to_fit_width(frame.width - 1.0)
        rows.next_to(rule, DOWN, buff=0.4)
        rows.set_x(0)
        self.frame, self.head, self.rule, self.rows = frame, head, rule, rows
        self.add(frame, head, rule, rows)
