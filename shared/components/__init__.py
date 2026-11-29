"""Composants partagés par toutes les leçons. Aucune donnée de leçon : tout passe en paramètres.

Catalogue et usage : .claude/skills/lecon-video/references/components.md. Aperçus : ``./lecon preview <Classe>``.
"""
from components.base import LeconScene, glow
from components.pedagogie import (ChallengeBanner, DefinitionBox, Encadre, RecapCard, WarningBox, check_mark,
                                  countdown_group, cross_mark, highlight, pause_icon)
from components.notation import charge, with_sup
from components.chimie import ElectronConfig, ElementGrid, SubshellLadder, electron_dot, nucleus, subshell_color
from components.maths import FractionMob, PartitionBar, PartitionDisk, PlaceValueTable
from components.vecteurs import VecExpr, VectorArrow, point, vec_name, vec_text
