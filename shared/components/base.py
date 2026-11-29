"""Scène de base de toutes les leçons : fond clair, voix off (FR + passages en langue étrangère).

Chaque animation parlée s'écrit :

    # textes.yaml : vo_02: "Le nombre du bas, [#den]c'est le dénominateur. Celui du haut, [#num]le numérateur."
    with self.voiceover(text=t(<clé de cette réplique>)) as tr:
        self.wait_until_bookmark("den")          # attend que la voix arrive à « c'est le dénominateur »
        self.play(Indicate(den), run_time=0.6)
        self.wait_until_bookmark("num")
        self.play(Indicate(num), run_time=0.6)

**Chaque animation démarre sur le mot qui la concerne** : un repère ``[#nom]`` (minuscules ASCII) dans la
narration, ``self.wait_until_bookmark("nom")`` dans la scène. Les instants des mots viennent du service de voix
(``shared/voice.py``). ``self.part(tr, fraction)`` reste pour la durée d'une animation, jamais des secondes fixes
pour se caler sur la voix.

Après chaque réplique, un silence (``pauses.replique`` de ``shared/config.yaml``) laisse respirer l'enfant.
Chaque réplique est notée (début, fin, texte) dans ``<media_dir>/synchro_<Scène>.json`` : ``lecon controle`` en
tire une planche « synchro » (images de la réplique + texte lu) pour vérifier que l'écran montre ce que dit la voix.
"""
from __future__ import annotations

import json
import re
from contextlib import contextmanager
from pathlib import Path

from manim import UP, FadeOut, Group, ShowPassingFlash, SurroundingRectangle, config
from manim_voiceover import VoiceoverScene

import theme as th
from textes import plain
from voice import load_config, make_service


MARK = re.compile(r"\[#([a-z0-9_]+)\]")


class LeconScene(VoiceoverScene):
    def setup(self):
        super().setup()
        self.camera.background_color = th.BG
        self.set_speech_service(make_service(), create_subcaption=False)  # pas de sous-titres (choix validé)
        self.gap = float((load_config().get("pauses") or {}).get("replique", 0))
        self.synchro: list[dict] = []

    @contextmanager
    def voiceover(self, text=None, **kwargs):
        """Réplique : comme VoiceoverScene.voiceover, suivie d'un silence, et notée pour la planche synchro."""
        start = self.renderer.time
        spoken = MARK.sub(lambda m: f'<bookmark mark="{m.group(1)}"/>', text) if text else text
        with super().voiceover(text=spoken, **kwargs) as tracker:
            yield tracker
        marks = []
        for m in MARK.finditer(text or ""):
            when = getattr(tracker, "bookmark_times", {}).get(m.group(1))
            words = " ".join(plain(text[m.end():]).split()[:4])
            if when is not None:
                marks.append({"repere": m.group(1), "t": round(when, 2), "mots": words})
        self.synchro.append({"debut": round(start, 2), "fin": round(self.renderer.time, 2),
                             "texte": plain(text or ""), "reperes": marks})
        if self.gap:
            self.wait(self.gap)

    def tear_down(self):
        super().tear_down()
        try:
            out = Path(config.media_dir) / f"synchro_{type(self).__name__}.json"
            out.write_text(json.dumps(self.synchro, ensure_ascii=False, indent=1), encoding="utf-8")
        except OSError:
            pass

    # -- utilitaires ---------------------------------------------------------
    def until(self, mark: str, minimum: float = 0.3) -> float:
        """Durée d'ici au repère ``[#mark]`` : pour une animation qui doit se terminer sur ce mot."""
        return max(minimum, self.current_tracker.time_until_bookmark(mark))

    @staticmethod
    def part(tracker, fraction: float, minimum: float = 0.3) -> float:
        """Durée = fraction de la réplique en cours."""
        return max(minimum, tracker.duration * fraction)

    def clear_all(self, run_time: float = 0.6):
        mobs = list(self.mobjects)
        if mobs:
            self.play(FadeOut(Group(*mobs)), run_time=run_time)

    def countdown(self, seconds: int = 5, position=None):
        """Compte à rebours « Mets sur pause et essaie ! » (sans voix, ≈ ``seconds`` s), puis disparition.

        À jouer juste après la réplique qui invite à mettre sur pause, avant la correction."""
        from manim import DOWN, FadeIn

        from components.pedagogie import countdown_group

        group, digits = countdown_group(seconds, DOWN * 2.8 if position is None else position)
        self.play(FadeIn(group), FadeIn(digits[0]), run_time=0.3)
        for i, d in enumerate(digits):
            self.wait(0.7)
            if i + 1 < len(digits):
                self.play(FadeOut(d), FadeIn(digits[i + 1]), run_time=0.3)
            else:
                self.play(FadeOut(d), FadeOut(group), run_time=0.3)

    def section_title(self, text: str, color=th.INK):
        """Titre de partie en haut de l'écran (non animé : à faire apparaître par la scène)."""
        return th.title(text, size=th.SIZE_H2, color=color).to_edge(UP, buff=0.45)


def glow(mob, color=th.HIGHLIGHT, width: float = 8, buff: float = 0.08, time_width: float = 0.6):
    """Contour lumineux qui fait le tour d'un objet."""
    frame = SurroundingRectangle(mob, buff=buff, corner_radius=0.12, stroke_color=color, stroke_width=width)
    return ShowPassingFlash(frame, time_width=time_width)
