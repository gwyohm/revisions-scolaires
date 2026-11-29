"""Charte « tableau clair », commune à toutes les leçons.

Seul fichier à modifier pour les couleurs, les polices et les constantes visuelles partagées.
Les couleurs des matières sont dans ``shared/referentiel.yaml`` (``matiere_color``).
Les couleurs propres à une leçon (un concept = une couleur) se déclarent en tête de ses scènes ou dans
``lecons/…/<slug>/illustration.py``, en partant des rôles ci-dessous.
"""
from __future__ import annotations

from functools import lru_cache

from manim import BOLD, DOWN, ITALIC, NORMAL, ManimColor, MarkupText, Text, VGroup

# ---------------------------------------------------------------------------
# Palette (fond clair, contraste élevé : lisible sur tablette comme sur TV)
# ---------------------------------------------------------------------------
BG = ManimColor("#FBF8F1")          # fond crème, proche du papier
SURFACE = ManimColor("#FFFFFF")     # cartes, encadrés
SURFACE_2 = ManimColor("#F1ECE0")   # surface teintée (bandeaux, cases)
INK = ManimColor("#1F2430")         # texte courant (encre)
MUTED = ManimColor("#6B7080")       # texte secondaire, contours neutres
GRID = ManimColor("#DDD6C6")        # traits discrets (quadrillage, séparateurs)

# Rôles pédagogiques (mêmes rôles dans toutes les leçons)
DEFINITION = ManimColor("#2563B8")  # encadré de définition, notion clé
EXAMPLE = ManimColor("#0F8B8D")     # exemples résolus
WARNING = ManimColor("#D9480F")     # pièges, erreurs fréquentes
GOOD = ManimColor("#2F9E44")        # bonne réponse, validation
BAD = ManimColor("#E03131")         # mauvaise réponse, rature
HIGHLIGHT = ManimColor("#FFD43B")   # surligneur (fond de mot), à utiliser en transparence
CHALLENGE = ManimColor("#7048E8")   # « À toi de jouer »
RECAP = ManimColor("#1F2430")       # « À retenir »

# Couleurs de concept libres pour une leçon (une couleur = un concept pendant toute la vidéo)
CONCEPTS = [ManimColor(c) for c in ("#2563B8", "#E8590C", "#2F9E44", "#AE3EC9", "#0C8599", "#C2255C")]


def matiere_color(code: str) -> ManimColor:
    from textes import referentiel

    m = (referentiel().get("matieres") or {}).get(code) or {}
    return ManimColor(m.get("couleur", "#1F2430"))


# ---------------------------------------------------------------------------
# Typographie : Lexend (libre, OFL, conçue pour la fluidité de lecture ; zéro sans barre, indispensable en maths),
# repli Atkinson Hyperlegible (zéro barré). Installées par « lecon setup ».
# ---------------------------------------------------------------------------


@lru_cache(maxsize=1)
def _installed_fonts() -> set[str]:
    try:
        import manimpango

        return set(manimpango.list_fonts())
    except Exception:  # pragma: no cover - dépend du poste
        return set()


def _pick(*candidates: str) -> str:
    fonts = _installed_fonts()
    for name in candidates:
        if name in fonts:
            return name
    return candidates[-1]


# Replis par système : Linux (DejaVu), macOS (Helvetica Neue, Menlo), Windows (Segoe UI, Consolas).
FONT = _pick("Lexend", "Atkinson Hyperlegible", "Verdana", "DejaVu Sans", "Helvetica Neue", "Segoe UI")
FONT_MONO = _pick("DejaVu Sans Mono", "Menlo", "Consolas")
CHARTE_FONTS = FONT == "Lexend"

# Tailles (unités Manim font_size) : plus grandes que d'habitude, pour des enfants et des petits écrans
SIZE_H1 = 66
SIZE_H2 = 46
SIZE_BODY = 34
SIZE_SMALL = 26
SIZE_TINY = 20

# ---------------------------------------------------------------------------
# Constantes de mise en page
# ---------------------------------------------------------------------------
CORNER = 0.18
STROKE = 3
STROKE_THIN = 1.8
MARGIN = 0.6                       # marge minimale au bord du cadre (contrôle visuel)


# ---------------------------------------------------------------------------
# Fabriques de texte (aucun texte n'est écrit ici : on reçoit des chaînes de t()).
# ---------------------------------------------------------------------------

def body(s: str, size: float = SIZE_BODY, color=INK, bold: bool = False, italic: bool = False, **kw) -> Text:
    return Text(s, font=FONT, font_size=size, color=color, weight=BOLD if bold else NORMAL,
                slant=ITALIC if italic else "NORMAL", **kw)


def title(s: str, size: float = SIZE_H1, color=INK, **kw) -> Text:
    return Text(s, font=FONT, font_size=size, color=color, weight=BOLD, **kw)


def mono(s: str, size: float = SIZE_BODY, color=INK, **kw) -> Text:
    """Calculs posés, code : police à chasse fixe (les chiffres s'alignent)."""
    return Text(s, font=FONT_MONO, font_size=size, color=color, **kw)


def markup(s: str, size: float = SIZE_BODY, color=INK, **kw) -> MarkupText:
    """Texte avec balises Pango : <b>, <i>, <span foreground="#…">, <u>."""
    return MarkupText(s, font=FONT, font_size=size, color=color, **kw)


def wrap(s: str, width: int = 34) -> str:
    """Retour à la ligne simple (par mots). Les retours à la ligne déjà présents sont conservés."""
    for a, b in ((" ?", "\u00a0?"), (" !", "\u00a0!"), (" :", "\u00a0:"), (" ;", "\u00a0;"),
                 (" »", "\u00a0»"), ("« ", "«\u00a0")):
        s = s.replace(a, b)  # ponctuation française : jamais seule en début de ligne
    out = []
    for para in s.split("\n"):
        words, lines, cur = [w for w in para.split(" ") if w], [], ""
        for w in words:
            if cur and len(cur) + 1 + len(w) > width:
                lines.append(cur)
                cur = w
            else:
                cur = f"{cur} {w}" if cur else w
        lines.append(cur)
        out.append("\n".join(lines))
    return "\n".join(out)


def centered(s: str, width: int = 28, size: float = SIZE_H1, color=INK, bold: bool = True, buff: float = 0.18) -> VGroup:
    """Texte sur plusieurs lignes, chaque ligne centrée (titres, questions d'accroche)."""
    lines = [Text(line, font=FONT, font_size=size, color=color, weight=BOLD if bold else NORMAL)
             for line in wrap(s, width).split("\n")]
    return VGroup(*lines).arrange(DOWN, buff=buff)
