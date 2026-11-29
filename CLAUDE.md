# Leçons en vidéo

Projet perso : vidéos de révision Manim (voix off française, charte « tableau clair ») qui expliquent à un
enfant ce qu'il doit savoir d'une leçon, et leur fiche PDF (« À retenir » + carte mentale). Pour créer ou modifier une vidéo, utilise la skill **`lecon-video`**
(`.claude/skills/lecon-video/`). Sans lien avec les projets Wedia (moteur repris de `lyvio-features-videos`).

## Poste (Linux, macOS, Windows)

- Toutes les commandes passent par `lecon.py`, via `./lecon` (Linux, macOS, Git Bash) ou `lecon` (`lecon.cmd`,
  Windows). `./lecon setup` prépare le poste ; `./lecon setup --check` vérifie sans rien modifier.
- N'écris aucune commande ni aucun code propre à un système : pas de `VAR=… commande`, pas de `sed -i`, pas de
  `mv` (`./lecon ranger` déplace les sources) ; `pathlib` et `encoding="utf-8"` en Python.

## Structure

- `shared/` : bibliothèque commune (`theme.py` charte, `textes.py` + `textes.yaml`, `voice.py`, `config.yaml`
  voix, `pronunciation.yaml`, `referentiel.yaml` niveaux / matières / statuts, `components/`, `tools/`).
  Aucune donnée propre à une leçon.
- `lecons/<niveau>/<matiere>/<slug>/` : une leçon = `lecon.yaml` (fiche), `sources/` (photos, hors git),
  `TRANSCRIPTION.md`, `PROMPT.md` (script sourcé, fait foi), `textes.yaml`, `video.yaml`, `scenes/`,
  `donnees.py` (facultatif, résultats vérifiés par `assert`), `fiche.yaml` + `fiche_figures.py` (fiche PDF), `NOTES.md`.
- `lecons/_modele/` : squelette copié par `./lecon new`. `inbox/` : photos déposées par le parent (hors git).
- `./lecon list` · `new` · `ranger` · `check` · `controle` (rendu muet + planches pour le contrôle visuel) ·
  `render` (1080p30 → `output/<niveau>/<matiere>/<slug>.mp4`) · `fiche` (PDF A4 → `.pdf` à côté) · `progress`
  (tableau de bord des rendus, à laisser ouvert dans un autre terminal) · `preview` · `say`.

## Règles permanentes

- **Données personnelles** : jamais le prénom, le nom de l'enfant, son établissement ou ses professeurs dans un
  fichier versionné ni dans une vidéo (mots surveillés : `PRIVE` dans `local.env`, contrôlés par `./lecon check`).
  Photos dans `sources/` et `inbox/`, hors git. Usage perso uniquement.
- **La leçon de l'enfant fait foi** (📘), le programme officiel cadre le périmètre (📋), les ajouts de Claude
  sont marqués (💡). Un désaccord avec la leçon se signale, ne se corrige pas en silence.
- Le script (`PROMPT.md`) est validé par le parent **avant** toute ligne de scène, dans tous les modes.
- Tout est dessiné en Manim : pas de photo, pas d'image du web, pas de LaTeX. Une couleur = un concept.
- Chaque animation démarre sur le mot qui la nomme (repères `[#nom]`), la voix respire (pauses) ; ce que dit
  la voix est ce que montre l'écran (planches `synchro-*` de `./lecon controle`).
- Narration en français, tutoiement par défaut (`adresse: vous` dans `lecon.yaml` pour les parents) ; passages en langue étrangère `[en]…[/en]` (anglais britannique) lus par
  une voix native. Pas de sous-titres.
- Un composant réutilisable va dans `shared/components/` avec ses données en paramètres (et un aperçu) ;
  toute modification de `shared/` est vérifiée en relançant `./lecon controle` sur une leçon existante.
- Commit uniquement à la demande.
