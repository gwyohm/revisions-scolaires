"""Le script : chaque phrase de la voix ; sources marquées (leçon, programme, ajout) ; validé par le parent."""
from manim import *

import theme as th
from components import LeconScene
from illustration import lines, page
from textes import t


class Script(LeconScene):
    def construct(self):
        sheet = page(6.4, 5.6).move_to(LEFT * 1.6)
        title = th.title(t("script.titre"), size=th.SIZE_H2).move_to(sheet.get_top() + DOWN * 0.6)
        body = VGroup()
        for _ in range(3):
            body.add(lines(5.0, 2, gap=0.22, color=th.MUTED))
        body.arrange(DOWN, buff=0.55).next_to(title, DOWN, buff=0.5)
        with self.voiceover(text=t("script.vo_01")):
            self.wait_until_bookmark("script")
            self.play(FadeIn(sheet), Write(title), run_time=0.9)
            self.play(LaggedStart(*[Create(b) for b in body], lag_ratio=0.4), run_time=1.6)

        colors = (th.DEFINITION, th.GOOD, th.CHALLENGE)
        badges = VGroup()
        for i, (b, c) in enumerate(zip(body, colors), 1):
            dot = Circle(radius=0.16, fill_color=c, fill_opacity=1, stroke_width=0).next_to(b, LEFT, buff=0.15)
            label = th.body(t(f"script.source_{i}"), size=th.SIZE_BODY, color=c, bold=True)
            label.next_to(sheet, RIGHT, buff=0.5).match_y(b)
            badges.add(VGroup(dot, label))
        with self.voiceover(text=t("script.vo_02")):
            for badge, b, c, mark in zip(badges, body, colors, ("lecon", "programme", "ajout")):
                self.wait_until_bookmark(mark)
                self.play(FadeIn(badge, shift=LEFT * 0.2), b.animate.set_color(c), run_time=0.8)

        stamp_txt = th.title(t("script.tampon"), size=th.SIZE_H2, color=th.GOOD)
        frame = RoundedRectangle(width=stamp_txt.width + 0.6, height=stamp_txt.height + 0.5, corner_radius=0.15,
                                 stroke_color=th.GOOD, stroke_width=6)
        stamp = VGroup(frame, stamp_txt.move_to(frame)).rotate(0.18).move_to(sheet.get_center() + DOWN * 1.4 + RIGHT * 1.0)
        with self.voiceover(text=t("script.vo_03")):
            self.wait_until_bookmark("relire")
            self.play(Indicate(sheet, color=th.INK, scale_factor=1.02), run_time=0.9)
            self.wait_until_bookmark("valide")
            self.play(FadeIn(stamp, scale=1.4), run_time=0.6)
        self.clear_all()
