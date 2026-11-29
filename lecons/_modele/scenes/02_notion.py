"""La notion : définition (mots de la leçon), expliquée pas à pas. À remplacer."""
from manim import *

import theme as th
from components import DefinitionBox, LeconScene
from textes import t


class Notion(LeconScene):
    def construct(self):
        head = self.section_title(t("chapitre.02_notion"), color=th.DEFINITION)
        box = DefinitionBox(t("notion.definition"))
        with self.voiceover(text=t("notion.vo_01")) as tr:
            self.play(FadeIn(head), run_time=0.5)
            self.play(FadeIn(box, shift=UP * 0.2), run_time=self.part(tr, 0.5))
        self.clear_all()
