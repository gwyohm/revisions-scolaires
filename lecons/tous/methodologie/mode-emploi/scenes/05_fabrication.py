"""Fabrication : démonstration de synchro (tablette 3/4), contrôle image par image, render et fiche."""
from manim import *

import theme as th
from components import FractionMob, LeconScene, PartitionBar, check_mark, cross_mark
from illustration import TERM_FG, fiche_icon, prompt_line, terminal, video_icon
from textes import t


class Fabrication(LeconScene):
    def construct(self):
        bar = PartitionBar(4, width=6.0, height=2.6, color=th.CONCEPTS[0]).move_to(LEFT * 2.6)
        whole = Rectangle(width=6.0, height=2.6, fill_color=th.SURFACE_2, fill_opacity=1, stroke_color=th.INK,
                          stroke_width=th.STROKE_THIN).move_to(bar)
        frac = FractionMob(3, 4, size=130, num_color=th.CONCEPTS[0], den_color=th.CONCEPTS[1]).move_to(RIGHT * 3.6)
        with self.voiceover(text=t("fabrication.vo_01")):
            self.play(FadeIn(whole), run_time=0.6)
            self.wait_until_bookmark("partage")
            self.play(FadeIn(bar), FadeOut(whole), run_time=0.8)
            self.wait_until_bookmark("prend")
            self.play(LaggedStart(*bar.fill(3), lag_ratio=0.4), run_time=1.3)
            self.wait_until_bookmark("ecrit")
            self.play(Write(frac), run_time=1.0)
        self.clear_all()

        grid = VGroup(*[RoundedRectangle(width=1.6, height=0.9, corner_radius=0.06, fill_color=th.SURFACE,
                                         fill_opacity=1, stroke_color=th.MUTED, stroke_width=2) for _ in range(12)])
        grid.arrange_in_grid(rows=3, cols=4, buff=0.15).move_to(LEFT * 2.8)
        lens = VGroup(Circle(radius=0.75, stroke_color=th.INK, stroke_width=8),
                      Line(ORIGIN, DR * 0.9, color=th.INK, stroke_width=12).shift(DR * 0.53))
        lens.move_to(grid[0])
        p1 = VGroup(cross_mark(0.35), th.body(t("fabrication.deborde"), size=th.SIZE_BODY)).arrange(RIGHT, buff=0.3)
        p2 = VGroup(cross_mark(0.35), th.body(t("fabrication.voix"), size=th.SIZE_BODY)).arrange(RIGHT, buff=0.3)
        probs = VGroup(p1, p2).arrange(DOWN, buff=0.5, aligned_edge=LEFT).move_to(RIGHT * 3.6)
        with self.voiceover(text=t("fabrication.vo_02")):
            self.wait_until_bookmark("verifie")
            self.play(LaggedStart(*[FadeIn(g) for g in grid], lag_ratio=0.08), FadeIn(lens), run_time=1.2)
            self.play(lens.animate.move_to(grid[5]), run_time=0.8)
            self.wait_until_bookmark("deborde")
            self.play(FadeIn(p1, shift=LEFT * 0.2), grid[5].animate.set_stroke(th.BAD, 4), run_time=0.7)
            self.wait_until_bookmark("voix")
            self.play(lens.animate.move_to(grid[10]), FadeIn(p2, shift=LEFT * 0.2), run_time=0.8)
            self.wait_until_bookmark("corrige")
            self.play(*[Transform(p[0], check_mark(0.35).move_to(p[0])) for p in (p1, p2)],
                      grid[5].animate.set_stroke(th.GOOD, 4), run_time=0.8)
        self.clear_all()

        term = terminal(5.6, 2.0).move_to(LEFT * 3.6 + UP * 0.2)
        cmds = VGroup(prompt_line("fabrication.render"), prompt_line("fabrication.fiche_cmd"))
        cmds.arrange(DOWN, buff=0.35, aligned_edge=LEFT).move_to(term)
        vid = video_icon(3.8).move_to(RIGHT * 3.4 + UP * 1.5)
        ticks = VGroup(*[Line(UP * 0.1, DOWN * 0.1, color=th.CHALLENGE, stroke_width=5) for _ in range(5)])
        ticks.arrange(RIGHT, buff=0.55).move_to(vid[4]).shift(UP * 0.0)
        chap = th.body(t("fabrication.chapitres"), size=th.SIZE_SMALL, color=th.CHALLENGE).next_to(vid, DOWN, buff=0.15)
        fic = fiche_icon(0.9).move_to(RIGHT * 3.2 + DOWN * 2.0)
        pdf = th.body(t("fabrication.pdf"), size=th.SIZE_BODY, color=th.MUTED, bold=True).next_to(fic, RIGHT, buff=0.3)
        with self.voiceover(text=t("fabrication.vo_03")):
            self.wait_until_bookmark("commandes")
            self.play(FadeIn(term), AddTextLetterByLetter(cmds[0]), run_time=0.9)
            self.play(AddTextLetterByLetter(cmds[1]), run_time=0.7)
            self.wait_until_bookmark("video")
            self.play(FadeIn(vid, shift=RIGHT * 0.2), run_time=0.7)
            self.play(LaggedStart(*[FadeIn(k) for k in ticks], lag_ratio=0.2), FadeIn(chap), run_time=0.9)
            self.wait_until_bookmark("fiche")
            self.play(FadeIn(fic, shift=RIGHT * 0.2), FadeIn(pdf), run_time=0.8)
        self.clear_all()
