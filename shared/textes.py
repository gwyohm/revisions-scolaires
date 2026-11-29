"""Textes : t(clé) fusionne les textes partagés et ceux de la leçon en cours (français uniquement).

Fichiers fusionnés (dans cet ordre) :

1. ``shared/textes.yaml``      — libellés des composants communs (« À retenir », « À toi de jouer »…) ;
2. ``$LECON_DIR/textes.yaml``  — narration et textes à l'écran de la leçon (recopie du script validé).

Une clé définie dans les deux fichiers est une erreur (KeyError) : pas de surcharge silencieuse.

Un texte qui s'adresse à quelqu'un peut avoir deux formes, ``{tu: "…", vous: "…"}`` : ``t()`` rend celle du champ
``adresse`` de ``lecon.yaml`` (``tu`` par défaut, pour l'enfant ; ``vous`` pour les parents).

``LECON_DIR`` (posée par ``lecon render``) désigne le dossier de la leçon (``lecons/<niveau>/<matiere>/<slug>``).
Sans elle, seuls les textes partagés sont chargés (aperçus des composants).

Dans la narration, un passage dans une autre langue s'écrit ``[en]…[/en]`` : il est lu par la voix native
(``shared/voice.py``). ``plain()`` retire ces balises pour un affichage à l'écran.
"""
from __future__ import annotations

import os
import re
from functools import lru_cache
from pathlib import Path

import yaml

SHARED = Path(__file__).resolve().parent
ROOT = SHARED.parent
ADRESSES = {"tu", "vous"}
LANG_TAG = re.compile(r"\[(/?)([a-z]{2})\]|\[pause(?:\s+[\d.,]+)?\]\s*|\[#[a-z0-9_]+\]")


def lecon_dir() -> Path | None:
    """Dossier de la leçon en cours (variable LECON_DIR), ou None."""
    raw = os.environ.get("LECON_DIR")
    return Path(raw).resolve() if raw else None


def _flatten(d: dict, prefix: str = "") -> dict[str, object]:
    out: dict[str, object] = {}
    for k, v in d.items():
        key = f"{prefix}.{k}" if prefix else str(k)
        if isinstance(v, dict) and v and set(v) <= ADRESSES:  # { tu: …, vous: … } : un seul texte, deux formes
            out[key] = v
        elif isinstance(v, dict):
            out.update(_flatten(v, key))
        else:
            out[key] = v
    return out


def _read(path: Path) -> dict[str, object]:
    with open(path, encoding="utf-8") as f:
        return _flatten(yaml.safe_load(f) or {})


def sources(include_lecon: bool = True) -> list[Path]:
    files = [SHARED / "textes.yaml"]
    ld = lecon_dir()
    if include_lecon and ld is not None:
        files.append(ld / "textes.yaml")
    return files


@lru_cache(maxsize=None)
def load(include_lecon: bool = True) -> dict[str, object]:
    data: dict[str, object] = {}
    origin: dict[str, Path] = {}
    for i, path in enumerate(sources(include_lecon)):
        if not path.exists():
            if i == 0:
                raise FileNotFoundError(f"Textes partagés introuvables : {path}")
            continue
        for k, v in _read(path).items():
            if k in data:
                raise KeyError(f"Clé {k!r} définie deux fois : {origin[k]} et {path}")
            data[k] = v
            origin[k] = path
    return data


def has(key: str) -> bool:
    return key in load()


def t(key: str, **fmt):
    """Retourne le texte de ``key`` (une liste reste une liste). Paramètres nommés injectés via str.format."""
    table = load()
    if key not in table:
        raise KeyError(f"Clé de texte manquante : {key!r}")
    value = table[key]
    if isinstance(value, dict):
        value = value.get(adresse(), value.get("tu"))
    if isinstance(value, list):
        return value
    value = str(value)
    return value.format(**fmt) if fmt else value


def plain(text: str) -> str:
    """Texte sans les balises de langue [en]…[/en] ni [pause], ni repères [#nom] (pour l'afficher à l'écran)."""
    return LANG_TAG.sub("", text)


@lru_cache(maxsize=1)
def referentiel() -> dict:
    with open(SHARED / "referentiel.yaml", encoding="utf-8") as f:
        return yaml.safe_load(f) or {}


def adresse() -> str:
    """« tu » (l'enfant, par défaut) ou « vous » (parents) : champ ``adresse`` de lecon.yaml."""
    return str(lecon().get("adresse") or "tu")


@lru_cache(maxsize=1)
def lecon() -> dict:
    """Contenu de lecon.yaml de la leçon en cours (vide hors rendu)."""
    ld = lecon_dir()
    if ld is None or not (ld / "lecon.yaml").exists():
        return {}
    with open(ld / "lecon.yaml", encoding="utf-8") as f:
        return yaml.safe_load(f) or {}
