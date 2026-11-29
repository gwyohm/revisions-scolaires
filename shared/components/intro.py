"""Carton d'ouverture commun à toutes les leçons : matière, niveau et titre, 3 secondes, sans voix.

Ajouté automatiquement en tête de chaque rendu complet par ``lecon render`` (ne pas le refaire dans la
première scène). Les informations viennent de ``lecon.yaml`` de la leçon (``titre``, ``niveau``, ``matiere``).
"""
from __future__ import annotations

import wave
from pathlib import Path

from manim import DOWN, LEFT, RIGHT, UP, FadeIn, FadeOut, Group, GrowFromCenter, Line, RoundedRectangle, VGroup, config

import theme as th
from components.base import LeconScene
from textes import lecon, referentiel, t

DURATION = 3.0


def title_card(titre: str, matiere: str, niveau: str) -> VGroup:
    ref = referentiel()
    color = th.matiere_color(matiere)
    m_label = (ref.get("matieres") or {}).get(matiere, {}).get("libelle", matiere)
    n_label = (ref.get("niveaux") or {}).get(niveau, niveau)
    chip_text = th.body(m_label, size=th.SIZE_SMALL, color=th.SURFACE, bold=True)
    chip = RoundedRectangle(width=chip_text.width + 0.6, height=chip_text.height + 0.35, corner_radius=0.2,
                            fill_color=color, fill_opacity=1, stroke_width=0)
    chip_text.move_to(chip)
    level = th.body(n_label, size=th.SIZE_SMALL, color=th.MUTED, bold=True)
    head = VGroup(VGroup(chip, chip_text), level).arrange(RIGHT, buff=0.35)
    big = th.centered(titre, 26, size=th.SIZE_H1 * 1.1)
    if big.width > config.frame_width - 1.5:
        big.scale_to_fit_width(config.frame_width - 1.5)
    rule = Line(LEFT * 1.6, RIGHT * 1.6, color=color, stroke_width=6)
    return VGroup(head, big, rule).arrange(DOWN, buff=0.5)


class TitleCard(LeconScene):
    def construct(self):
        info = lecon()
        card = title_card(info.get("titre", t("label.lecon")), info.get("matiere", ""), info.get("niveau", ""))
        card.move_to([0, 0, 0])
        head, big, rule = card
        self.add_sound(str(_silence(DURATION)))  # piste son présente : concaténation sans réencodage
        self.play(FadeIn(head, shift=DOWN * 0.15), FadeIn(big, shift=UP * 0.15), GrowFromCenter(rule), run_time=0.8)
        self.wait(DURATION - 0.8 - 0.5)
        self.play(FadeOut(Group(card)), run_time=0.5)


def _silence(seconds: float) -> Path:
    path = Path(config.media_dir) / "silence_title_card.wav"
    if not path.exists():
        path.parent.mkdir(parents=True, exist_ok=True)
        with wave.open(str(path), "wb") as w:
            w.setnchannels(1)
            w.setsampwidth(2)
            w.setframerate(24000)
            w.writeframes(b"\x00\x00" * int(24000 * seconds))
    return path
