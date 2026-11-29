"""Images fixes des composants partagés, avec des données de démonstration neutres (textes ``preview.*``).

    ./lecon preview PreviewDefinition        → build/_previews/images/…png

Scènes : PreviewTitleCard, PreviewDefinition, PreviewWarning, PreviewChallenge, PreviewCountdown, PreviewRecap,
PreviewMarks, PreviewChimie, PreviewMaths.
"""
from __future__ import annotations

from manim import DOWN, LEFT, RIGHT, UP, Scene, VGroup

import theme as th
from components.intro import title_card
from components.pedagogie import (ChallengeBanner, DefinitionBox, RecapCard, WarningBox, check_mark, countdown_group,
                                  cross_mark, highlight, pause_icon)
from textes import t


class _Preview(Scene):
    def setup(self):
        self.camera.background_color = th.BG


class PreviewTitleCard(_Preview):
    def construct(self):
        self.add(title_card(t("preview.enonce"), "maths", "6e"))


class PreviewDefinition(_Preview):
    def construct(self):
        self.add(DefinitionBox(t("preview.definition")))


class PreviewWarning(_Preview):
    def construct(self):
        self.add(WarningBox(t("preview.warning")))


class PreviewChallenge(_Preview):
    def construct(self):
        banner = ChallengeBanner()
        q = th.body(t("preview.enonce")).next_to(banner, DOWN, buff=1.2)
        group, digits = countdown_group(5, DOWN * 2.8)
        self.add(banner, q, group, digits[0])


class PreviewCountdown(_Preview):
    def construct(self):
        group, digits = countdown_group(5)
        self.add(group, digits[2])


class PreviewRecap(_Preview):
    def construct(self):
        self.add(RecapCard([t("preview.point_1"), t("preview.point_2"), t("preview.point_3")]))


class PreviewMarks(_Preview):
    def construct(self):
        word = th.body(t("label.retenir"), size=th.SIZE_H2)
        hl = highlight(word)
        row = VGroup(pause_icon(), check_mark(), cross_mark()).arrange(RIGHT, buff=1.0)
        VGroup(VGroup(hl, word), row).arrange(DOWN, buff=1.0)
        hl.move_to(word)
        self.add(hl, word, row)


# ── chimie (données de démonstration : 18 premiers éléments) ───────────────────
_DEMO_ORDER = [("1s", 2), ("2s", 2), ("2p", 6), ("3s", 2), ("3p", 6)]
_DEMO_CELLS = [("H", 1, 1, 1), ("He", 2, 1, 18), ("Li", 3, 2, 1), ("Be", 4, 2, 2), ("B", 5, 2, 13), ("C", 6, 2, 14),
               ("N", 7, 2, 15), ("O", 8, 2, 16), ("F", 9, 2, 17), ("Ne", 10, 2, 18), ("Na", 11, 3, 1),
               ("Mg", 12, 3, 2), ("Al", 13, 3, 13), ("Si", 14, 3, 14), ("P", 15, 3, 15), ("S", 16, 3, 16),
               ("Cl", 17, 3, 17), ("Ar", 18, 3, 18)]


class PreviewChimie(_Preview):
    def construct(self):
        from components.chimie import ElectronConfig, ElementGrid, SubshellLadder
        from components.notation import charge, with_sup

        ladder = SubshellLadder(_DEMO_ORDER).to_edge(LEFT, buff=0.8)
        dots = ladder.electrons(11)
        conf = ElectronConfig([("1s", 2), ("2s", 2), ("2p", 6), ("3s", 1)], prefix="Na :").to_corner(UP + RIGHT, buff=0.6)
        ion = with_sup("Mg", charge(2), size=th.SIZE_H2).next_to(conf, DOWN, buff=0.4)
        grid = ElementGrid(_DEMO_CELLS, [1, 2, 13, 14, 15, 16, 17, 18], size=0.62).to_corner(DOWN + RIGHT, buff=0.6)
        self.add(ladder, *dots, conf, ion, grid)


class PreviewMaths(_Preview):
    def construct(self):
        from components.maths import FractionMob, PartitionBar, PartitionDisk, PlaceValueTable

        bar = PartitionBar(4, width=4, height=1.4, filled=3).to_corner(UP + LEFT, buff=0.8)
        frac = FractionMob(3, 4, num_color=th.CONCEPTS[0], den_color=th.CONCEPTS[1]).next_to(bar, RIGHT, buff=0.6)
        disk = PartitionDisk(8, radius=1.2, filled=5).to_corner(UP + RIGHT, buff=0.8)
        table = PlaceValueTable(["unités", "dixièmes", "centièmes", "millièmes"], th.CONCEPTS[2:6], comma_after=0)
        table.to_edge(DOWN, buff=0.8)
        digits = [table.digit(i, d) for i, d in enumerate((3, 4, 5))]
        self.add(bar, frac, disk, table, *digits)


class PreviewVecteurs(_Preview):
    def construct(self):
        from components.vecteurs import VecExpr, VectorArrow, point

        u, v, g = th.CONCEPTS[0], th.CONCEPTS[1], th.CONCEPTS[2]
        lines = VGroup(
            VecExpr(">AB + >BC = >AC", colors={"AB": u, "BC": v, "AC": g}),
            VecExpr("‖>AB‖   -3>EG   1/2>AB   >0"),
            VecExpr("k(>u + >v) = k>u + k>v", colors={"u": u, "v": v}),
            VecExpr(">AB = >CD ⟺ ABDC parallélogramme", size=th.SIZE_BODY),
        ).arrange(DOWN, buff=0.45, aligned_edge=LEFT).to_edge(LEFT, buff=0.8)
        a, b = [3.0, -2.2, 0], [5.8, 0.4, 0]
        fig = VGroup(VectorArrow(a, b, color=u, label=">u"), point(a, "A"), point(b, "B", UP))
        self.add(lines, fig)
