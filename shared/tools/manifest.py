"""Lecture et contrôle d'une leçon : ``lecon.yaml`` (fiche) et ``video.yaml`` (ordre des scènes).

lecon.yaml :

    titre: "Additionner des fractions"     # affiché sur le carton d'ouverture
    niveau: 5e                              # shared/referentiel.yaml → niveaux
    matiere: maths                          # shared/referentiel.yaml → matieres
    statut: cadrage                         # cadrage | transcription | script | script-valide | rendu
    objectif: revision                      # revision | controle | difficulte
    adresse: tu                             # tu (l'enfant, par défaut) | vous (parents)
    precision: ""                           # détail de l'objectif (difficulté ciblée, date du contrôle…)
    perimetre: { inclus: [...], exclus: [...] }
    duree_visee: "4 min"
    cree_le: 2026-11-29
    sources: [photo-1.jpg]                  # fichiers de sources/ (hors git)

video.yaml :

    scenes:                                 # « fichier:Classe » dans l'ordre ; fichier = scenes/<fichier>.py
      - 01_accroche:Accroche                # chapitre = texte de la clé chapitre.<fichier> (textes.yaml)
"""
from __future__ import annotations

import re
import sys
from pathlib import Path

import yaml

SHARED = Path(__file__).resolve().parents[1]
ROOT = SHARED.parent
LECONS = ROOT / "lecons"
ENTRY = re.compile(r"^[A-Za-z0-9_]+:[A-Za-z_][A-Za-z0-9_]*$")
SLUG = re.compile(r"^[a-z0-9][a-z0-9-]*$")


class ManifestError(Exception):
    pass


def referentiel() -> dict:
    with open(SHARED / "referentiel.yaml", encoding="utf-8") as f:
        return yaml.safe_load(f) or {}


def resolve(arg: str) -> Path:
    """« 5e/maths/fractions » ou « lecons/5e/maths/fractions » (ou chemin absolu) → dossier de la leçon."""
    p = Path(arg)
    if not p.is_absolute():
        parts = p.parts[1:] if p.parts and p.parts[0] == "lecons" else p.parts
        p = LECONS.joinpath(*parts)
    return p.resolve()


def split_path(arg: str) -> tuple[str, str, str]:
    """Contrôle « <niveau>/<matiere>/<slug> » contre le référentiel et retourne les trois morceaux."""
    try:
        rel = resolve(arg).relative_to(LECONS)
    except ValueError:
        raise ManifestError(f"{arg} : la leçon doit être sous lecons/<niveau>/<matiere>/<slug>") from None
    if len(rel.parts) != 3:
        raise ManifestError(f"{arg} : chemin attendu <niveau>/<matiere>/<slug> (ex. 5e/maths/fractions-addition)")
    niveau, matiere, slug = rel.parts
    ref = referentiel()
    if niveau not in (ref.get("niveaux") or {}):
        raise ManifestError(f"niveau inconnu {niveau!r} (valeurs : {', '.join(ref['niveaux'])})")
    if matiere not in (ref.get("matieres") or {}):
        raise ManifestError(f"matière inconnue {matiere!r} (valeurs : {', '.join(ref['matieres'])}) ; "
                            "en ajouter une dans shared/referentiel.yaml si besoin")
    if not SLUG.match(slug):
        raise ManifestError(f"slug invalide {slug!r} (minuscules, chiffres et tirets)")
    return niveau, matiere, slug


def all_lecons() -> list[Path]:
    return sorted(p.parent for p in LECONS.glob("*/*/*/lecon.yaml"))


def load_lecon(ld: Path) -> dict:
    path = ld / "lecon.yaml"
    if not path.exists():
        raise ManifestError(f"{path} introuvable")
    with open(path, encoding="utf-8") as f:
        data = yaml.safe_load(f) or {}
    ref = referentiel()
    niveau, matiere, _ = split_path(str(ld))
    for field in ("titre", "niveau", "matiere", "statut"):
        if not data.get(field):
            raise ManifestError(f"{path} : champ « {field} » manquant")
    if data["niveau"] != niveau or data["matiere"] != matiere:
        raise ManifestError(f"{path} : niveau/matière ({data['niveau']}/{data['matiere']}) différents du chemin "
                            f"({niveau}/{matiere})")
    if data["statut"] not in ref["statuts"]:
        raise ManifestError(f"{path} : statut {data['statut']!r} inconnu ({', '.join(ref['statuts'])})")
    if data.get("adresse") and data["adresse"] not in (ref.get("adresses") or ["tu", "vous"]):
        raise ManifestError(f"{path} : adresse {data['adresse']!r} inconnue (tu | vous)")
    if data.get("objectif") and data["objectif"] not in ref["objectifs"]:
        raise ManifestError(f"{path} : objectif {data['objectif']!r} inconnu ({', '.join(ref['objectifs'])})")
    return data


def load_video(ld: Path) -> list[str]:
    path = ld / "video.yaml"
    if not path.exists():
        raise ManifestError(f"{path} introuvable")
    with open(path, encoding="utf-8") as f:
        data = yaml.safe_load(f) or {}
    entries = data.get("scenes")
    if not entries:
        raise ManifestError(f"{path} : liste « scenes » absente ou vide")
    for e in entries:
        if not ENTRY.match(str(e)):
            raise ManifestError(f"{path} : entrée invalide {e!r} (attendu « fichier:Classe »)")
        if not (ld / "scenes" / f"{str(e).split(':')[0]}.py").exists():
            raise ManifestError(f"{path} : scenes/{str(e).split(':')[0]}.py introuvable")
    return [str(e) for e in entries]


def main(argv: list[str]) -> int:
    if len(argv) < 2:
        print(__doc__, file=sys.stderr)
        return 2
    try:
        ld = resolve(argv[1])
        print(load_lecon(ld))
        print("\n".join(load_video(ld)))
    except ManifestError as exc:
        print(exc, file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
