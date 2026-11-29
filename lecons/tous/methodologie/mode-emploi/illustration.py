"""Pictogrammes du mode d'emploi (dessinés) : cahier, vidéo, fiche, terminal, photos, dossier, page, cadenas, crayon."""
from __future__ import annotations

from manim import (DOWN, LEFT, ORIGIN, RIGHT, UP, Arc, Circle, Line, Polygon, Rectangle, RoundedRectangle, Triangle,
                   VGroup)

import theme as th
from components import FractionMob, PartitionBar
from textes import t

TERM_BG = "#1F2430"
TERM_FG = "#E9F5E1"


def lines(width: float, n: int, gap: float = 0.28, color=th.GRID, stroke: float = 3) -> VGroup:
    g = VGroup(*[Line(LEFT * width / 2, RIGHT * width / 2, color=color, stroke_width=stroke) for _ in range(n)])
    return g.arrange(DOWN, buff=gap)


def notebook(title_key: str) -> VGroup:
    page = RoundedRectangle(width=3.6, height=4.4, corner_radius=0.15, fill_color=th.SURFACE, fill_opacity=1,
                            stroke_color=th.INK, stroke_width=3)
    margin = Line(page.get_corner(UP + LEFT) + RIGHT * 0.5, page.get_corner(DOWN + LEFT) + RIGHT * 0.5,
                  color=th.BAD, stroke_width=2)
    title = th.body(t(title_key), size=th.SIZE_BODY, color=th.DEFINITION, bold=True).move_to(page.get_top() + DOWN * 0.6)
    body = lines(2.6, 8).next_to(title, DOWN, buff=0.35).shift(RIGHT * 0.15)
    return VGroup(page, margin, title, body)


def video_icon(width: float = 4.2) -> VGroup:
    screen = RoundedRectangle(width=width, height=width * 9 / 16, corner_radius=0.12, fill_color=th.BG,
                              fill_opacity=1, stroke_color=th.INK, stroke_width=4)
    bar = PartitionBar(4, width=width * 0.38, height=width * 0.18, filled=3).move_to(screen).shift(LEFT * width * 0.18)
    frac = FractionMob(3, 4, size=th.SIZE_BODY, num_color=th.CONCEPTS[0], den_color=th.CONCEPTS[1])
    frac.move_to(screen).shift(RIGHT * width * 0.22)
    play = Triangle(fill_color=th.BAD, fill_opacity=1, stroke_width=0).rotate(-1.5708).scale(0.16)
    play.move_to(screen.get_corner(DOWN + LEFT) + RIGHT * 0.35 + UP * 0.3)
    timeline = Line(play.get_right() + RIGHT * 0.2, screen.get_corner(DOWN + RIGHT) + LEFT * 0.3 + UP * 0.3,
                    color=th.MUTED, stroke_width=4)
    return VGroup(screen, bar, frac, play, timeline)


def fiche_icon(scale: float = 1.0) -> VGroup:
    pages = VGroup()
    for i, color in enumerate((th.CONCEPTS[0], th.CONCEPTS[2])):
        p = Rectangle(width=2.0, height=1.42, fill_color=th.SURFACE, fill_opacity=1, stroke_color=th.INK, stroke_width=3)
        head = Rectangle(width=0.8, height=0.14, fill_color=color, fill_opacity=1, stroke_width=0)
        head.move_to(p.get_corner(UP + LEFT) + RIGHT * 0.55 + DOWN * 0.22)
        pages.add(VGroup(p, head, lines(1.5, 3, gap=0.18, stroke=2).move_to(p).shift(DOWN * 0.12)))
    pages[1].shift(RIGHT * 0.35 + DOWN * 0.35)
    return pages.scale(scale)


def terminal(width: float = 6.0, height: float = 3.4) -> RoundedRectangle:
    return RoundedRectangle(width=width, height=height, corner_radius=0.15, fill_color=TERM_BG, fill_opacity=1,
                            stroke_width=0)


def prompt_line(key: str, size: float = th.SIZE_BODY):
    return th.mono("$ " + t(key), size=size, color=TERM_FG)


def chip(key: str, color=th.DEFINITION, size: float = th.SIZE_BODY) -> VGroup:
    txt = th.body(t(key), size=size, color=th.SURFACE, bold=True)
    bg = RoundedRectangle(width=txt.width + 0.6, height=txt.height + 0.35, corner_radius=0.25, fill_color=color,
                          fill_opacity=1, stroke_width=0)
    return VGroup(bg, txt.move_to(bg))


def photo(angle: float = 0.0) -> VGroup:
    frame = Rectangle(width=1.3, height=1.7, fill_color=th.SURFACE, fill_opacity=1, stroke_color=th.INK, stroke_width=3)
    return VGroup(frame, lines(0.9, 5, gap=0.17, color=th.DEFINITION, stroke=2).move_to(frame)).rotate(angle)


def folder(key: str) -> VGroup:
    tab = Polygon([-1.4, 0.75, 0], [-0.5, 0.75, 0], [-0.3, 0.55, 0], [-1.4, 0.55, 0], fill_color=th.CONCEPTS[1],
                  fill_opacity=1, stroke_width=0)
    body = RoundedRectangle(width=2.8, height=1.7, corner_radius=0.12, fill_color=th.CONCEPTS[1], fill_opacity=0.85,
                            stroke_width=0).shift(DOWN * 0.3)
    label = th.mono(t(key), size=th.SIZE_BODY, color=th.SURFACE).move_to(body)
    return VGroup(tab, body, label)


def page(width: float = 4.6, height: float = 4.8) -> RoundedRectangle:
    return RoundedRectangle(width=width, height=height, corner_radius=0.15, fill_color=th.SURFACE, fill_opacity=1,
                            stroke_color=th.INK, stroke_width=3)


def padlock(scale: float = 1.0, color=th.INK) -> VGroup:
    body = RoundedRectangle(width=1.0, height=0.8, corner_radius=0.1, fill_color=color, fill_opacity=1, stroke_width=0)
    shackle = Arc(radius=0.32, start_angle=0, angle=3.1416, color=color, stroke_width=10).next_to(body, UP, buff=-0.02)
    hole = Circle(radius=0.08, fill_color=th.SURFACE, fill_opacity=1, stroke_width=0).move_to(body)
    return VGroup(shackle, body, hole).scale(scale)


def pencil(scale: float = 1.0) -> VGroup:
    shaft = Rectangle(width=1.6, height=0.32, fill_color=th.HIGHLIGHT, fill_opacity=1, stroke_color=th.INK, stroke_width=2)
    tip = Polygon([0.8, 0.16, 0], [1.15, 0, 0], [0.8, -0.16, 0], fill_color="#E8C9A0", fill_opacity=1,
                  stroke_color=th.INK, stroke_width=2)
    lead = Polygon([1.03, 0.055, 0], [1.15, 0, 0], [1.03, -0.055, 0], fill_color=th.INK, fill_opacity=1, stroke_width=0)
    return VGroup(shaft, tip, lead).rotate(0.6).scale(scale)


def book(scale: float = 1.0) -> VGroup:
    left = Polygon([-1.0, 0.6, 0], [0, 0.45, 0], [0, -0.65, 0], [-1.0, -0.5, 0], fill_color=th.SURFACE, fill_opacity=1,
                   stroke_color=th.DEFINITION, stroke_width=4)
    right = left.copy().flip(UP, about_point=ORIGIN)
    return VGroup(left, right).scale(scale)
