"""Installer : trois systèmes, ./lecon setup prépare tout, puis Claude Code."""
from manim import *

import theme as th
from components import LeconScene, check_mark
from illustration import TERM_FG, chip, prompt_line, terminal
from textes import t


class Installer(LeconScene):
    def construct(self):
        chips = VGroup(*[chip(f"installer.os_{i}", color=th.CONCEPTS[i - 1]) for i in (1, 2, 3)])
        chips.arrange(RIGHT, buff=0.5).to_edge(UP, buff=0.6)
        term = terminal(8.4, 4.6).move_to(DOWN * 0.8)
        setup = prompt_line("installer.setup").move_to(term.get_corner(UP + LEFT) + RIGHT * 0.4 + DOWN * 0.5, aligned_edge=LEFT)
        items = VGroup()
        for i in (1, 2, 3, 4):
            items.add(VGroup(check_mark(0.3, color=th.GOOD), th.mono(t(f"installer.item_{i}"), size=th.SIZE_BODY - 2,
                                                                       color=TERM_FG)).arrange(RIGHT, buff=0.3))
        items.arrange(DOWN, buff=0.28, aligned_edge=LEFT).next_to(setup, DOWN, buff=0.45, aligned_edge=LEFT).shift(RIGHT * 0.3)
        with self.voiceover(text=t("installer.vo_01")):
            self.wait_until_bookmark("os")
            self.play(LaggedStart(*[FadeIn(c, shift=DOWN * 0.2) for c in chips], lag_ratio=0.3), run_time=1.2)
            self.wait_until_bookmark("setup")
            self.play(FadeIn(term), AddTextLetterByLetter(setup), run_time=1.2)
            self.wait_until_bookmark("python")
            self.play(FadeIn(items[0], shift=RIGHT * 0.2), run_time=0.6)
            self.wait_until_bookmark("voix")
            self.play(FadeIn(items[1], shift=RIGHT * 0.2), run_time=0.6)
            self.wait_until_bookmark("polices")
            self.play(FadeIn(items[2], shift=RIGHT * 0.2), FadeIn(items[3], shift=RIGHT * 0.2), run_time=0.7)

        claude = prompt_line("installer.claude", size=th.SIZE_H2).move_to(term)
        with self.voiceover(text=t("installer.vo_02")):
            self.wait_until_bookmark("claude")
            self.play(FadeOut(setup), FadeOut(items), run_time=0.4)
            self.play(AddTextLetterByLetter(claude), run_time=0.8)
            self.wait_until_bookmark("travail")
            self.play(Circumscribe(claude, color=th.HIGHLIGHT), run_time=1.0)
        self.clear_all()
