"""Demander : un thème en une phrase, ou des photos dans inbox ; fiche de cadrage validée."""
from manim import *

import theme as th
from components import LeconScene, check_mark
from illustration import folder, lines, page, photo
from textes import t


class Demander(LeconScene):
    def construct(self):
        sep = DashedLine(UP * 3.2, DOWN * 3.2, color=th.GRID)
        txt = th.body(th.wrap(t("demander.bulle"), 18), size=th.SIZE_H2 - 6)
        bubble = RoundedRectangle(width=txt.width + 0.8, height=txt.height + 0.7, corner_radius=0.3,
                                  fill_color=th.SURFACE, fill_opacity=1, stroke_color=th.DEFINITION, stroke_width=4)
        tail = Polygon([-0.4, 0, 0], [0.1, 0, 0], [-0.5, -0.5, 0], fill_color=th.SURFACE, fill_opacity=1,
                       stroke_color=th.DEFINITION, stroke_width=4)
        tail.next_to(bubble, DOWN, buff=-0.05).shift(LEFT * 0.8)
        speech = VGroup(tail, bubble, txt.move_to(bubble)).move_to(LEFT * 3.6)
        box = folder("demander.inbox").move_to(RIGHT * 3.6 + DOWN * 1.6)
        photos = VGroup(photo(0.15), photo(-0.1), photo(0.05)).arrange(RIGHT, buff=0.3).move_to(RIGHT * 3.6 + UP * 1.6)
        with self.voiceover(text=t("demander.vo_01")):
            self.wait_until_bookmark("deux")
            self.play(Create(sep), run_time=0.6)
            self.wait_until_bookmark("theme")
            self.play(FadeIn(speech, shift=UP * 0.2), run_time=1.0)
            self.wait_until_bookmark("photos")
            self.play(FadeIn(photos), FadeIn(box), run_time=0.7)
            self.play(LaggedStart(*[p.animate.move_to(box.get_center() + UP * 0.1).scale(0.3).set_opacity(0)
                                    for p in photos], lag_ratio=0.25), run_time=1.6)

        card = page(5.4, 3.6).move_to(ORIGIN)
        rows = VGroup(*[th.body(t(f"demander.ligne_{i}"), size=th.SIZE_H2 - 6) for i in (1, 2, 3)])
        rows.arrange(DOWN, buff=0.35, aligned_edge=LEFT).move_to(card).shift(LEFT * 0.4)
        stamp = VGroup(check_mark(0.5), th.body(t("demander.valide"), size=th.SIZE_H2, color=th.GOOD, bold=True))
        stamp.arrange(RIGHT, buff=0.25).next_to(card, DOWN, buff=0.35)
        with self.voiceover(text=t("demander.vo_02")):
            self.wait_until_bookmark("deduit")
            self.play(FadeOut(VGroup(sep, speech, box)), FadeIn(card), LaggedStart(*[FadeIn(r, shift=RIGHT * 0.2) for r in rows], lag_ratio=0.5), run_time=2.0)
            self.wait_until_bookmark("fiche")
            self.play(Indicate(card, color=th.DEFINITION, scale_factor=1.03), run_time=0.9)
            self.wait_until_bookmark("valide")
            self.play(FadeIn(stamp, scale=1.3), run_time=0.7)
        self.clear_all()
