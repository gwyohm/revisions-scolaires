# Pièges connus (généraux)

Ajoute ici tout piège général rencontré sur une leçon (le détail va dans son `NOTES.md`).

## Environnement (Linux, macOS, Windows)

- Tout passe par `lecon.py` (lanceurs `./lecon` et `lecon.cmd`) : aucune commande propre à un système dans
  la doc ni dans la skill (pas de `VAR=x cmd`, pas de `mv`, pas de `sed -i`).
- Venv Python 3.12 créé par uv (`lecon setup`). cairo / pango à installer sous Linux (`-devel`) et macOS
  (`brew install cairo pango pkg-config`) ; rien sous Windows.
- ffmpeg vient d'`imageio-ffmpeg`, **copié** dans `.venv/ffmpeg/` ; `lecon` l'ajoute au `PATH`.
- Déplacer le dossier casse les shebangs du venv : toujours `python -m manim` (c'est ce que fait `lecon`).
- Fichiers texte en `encoding="utf-8"` ; chemins via `pathlib` ; `.gitattributes` force LF (CRLF pour `lecon.cmd`).
- « SoX could not be found » : avertissement sans effet, masqué par `lecon`.
- Les scènes sont rendues **en parallèle** (un processus Manim par scène, `--jobs N` pour limiter) : chaque
  scène a son propre dossier de travail `build/…/<muet|voix>/<scène>/` (caches de voix et de textes séparés,
  aucune écriture concurrente). Ordre de grandeur pour 6 min de vidéo : `controle` ≈ 30 s, `render` ≈ 2 min.
- Une scène qui dépend d'une autre (état partagé, fichier produit par une scène précédente) casserait le
  parallélisme : chaque scène doit rester autonome.

## Fiche PDF

- Un élément `inline-block` (vecteur, fraction) ouvre une possibilité de coupure de ligne, même entouré d'espaces
  insécables : l'expression entière va dans un `<span class="nw">` (fait par `fmt()` pour les vecteurs). Passer
  le vecteur en `inline` décale la flèche dessinée en `::before`.
- Une figure SVG haute fait déborder la colonne de droite sur le pied de page : `max-height` (≈ 42 mm) sur le SVG.

- Chromium de Playwright (installé par `lecon setup`) imprime le HTML ; les polices installées pour
  l'utilisateur sont vues par leur nom (`Lexend`).
- Fractions empilées dans `fiche.yaml` : `{345/100}` ; « 3,50 = 3,5 » ne se coupe pas au « = ».
- La police n'a pas tous les exposants Unicode (⁵ ⁶ ⁺ ⁻) : dans `fiche.yaml`, écrire `^6`, `^2+`, `^−` ; dans
  Manim, `with_sup()` (`shared/components/notation.py`).

## Polices

- Atkinson Hyperlegible barre le zéro (aucune variante, même dans « Next ») : illisible pour « 0,07 » ou
  « 100 » en 6e. Police principale : Lexend (variable, gras géré par Pango). Les vidéos rendues avant le
  2026-11-29 (leçon de 2nde) sont en Atkinson tant qu'elles ne sont pas re-rendues.
- Identifiants internes (clés de dictionnaire, rangs) en ASCII : `check` refuse une chaîne accentuée dans une
  scène (« dixièmes ») ; le texte affiché vient de `textes.yaml`.

## Photos

- iPhone : photos en HEIC, illisibles par l'outil Read → `./lecon ranger` les convertit en JPEG.
- Photos de l'inbox : les lire **avant** de les ranger (le chemin change après `ranger`).

## Voix

- Edge TTS est un service en ligne : `--silent` (et `lecon controle`) pour itérer sans réseau.
- Le cache audio est indexé par texte et voix (`build/…/voix/voiceovers/`) : rien à vider après une correction.
- Passages en langue étrangère : `[en]…[/en]` ; chaque segment est synthétisé à part puis concaténé.
  Une ponctuation isolée entre deux balises est ignorée.
- Edge lit « 3/4 » ou « x² » de façon imprévisible : écrire la narration en toutes lettres.
- **Voix uniquement française** (Denise) : une voix « Multilingual » (Vivienne) devine la langue phrase par phrase
  et a lu en russe « k plus k prime, facteur de u ». Le service Edge refuse la balise `<lang>` ; edge-tts déclarait
  `en-US` (corrigé dans `voice.py`, sans effet suffisant). Ne pas revenir à une voix multilingue.
- « plus » d'une addition se lit « plu » : règle `plusse` dans la leçon (`(?<!fois )\bplus\b`), pas globale
  (« plus long », « ne… plus »). « si et seulement si » : règle globale (d'une traite, puis une pause).
- Symboles chimiques et sigles : « Cl » est lu « centilitre », « Na » « na ». Règle dans
  `<leçon>/prononciation.yaml` (`Cl: "C L"`), pas dans `shared/pronunciation.yaml` si le mot a un autre sens
  ailleurs (« 25 cl »). `patterns` pour un cas qui dépend du contexte. `./lecon check` signale les candidats.
- Les instants des mots viennent d'Edge (`WordBoundary`) ; en `--silent` ils sont estimés (longueur des mots) :
  la synchro des planches de `controle` est approchée, celle du rendu final exacte.
- Les repères `[#nom]` ne sont jamais lus : `plain()` et la synthèse les retirent. Un repère attendu mais absent
  de la réplique : `./lecon check` échoue.

## Mise en page (Manim)

- Attributs posés sur un VGroup sous forme de `lambda` (ex. `boat.bow()`) : une copie (`copy()`) garde les
  lambdas de l'original, qui pointent vers l'objet déplacé. Calculer les positions avant de bouger l'objet.
- Écran vide pendant le début d'une réplique (« Un : on met une flèche… ») : afficher le titre de la carte dès le
  début de la réplique, et réserver les repères aux éléments nommés ensuite.

- Un objet construit à partir des coordonnées d'un autre (rature, coche, flèche) **avant** un `arrange()` du
  parent reste à l'ancienne position : le créer après l'`arrange()`.
- `Indicate(mob, color=…)` remplit aussi les formes pleines : préférer `Circumscribe` pour un cadre.
- **Tailles** : à 1080p comme sur les planches, `SIZE_BODY` paraît petit pour un élément central. Écritures
  principales (configurations, formules, résultats) en `SIZE_H2` ou plus ; `SIZE_SMALL` réservé aux légendes.
- Un objet aligné avec `next_to(..., DOWN)` s'aligne par le haut : des signes de hauteurs différentes (« − » et
  « 2+ ») ne sont plus sur la même ligne. Placer par le centre (`move_to` puis `shift`).
- Une étiquette posée à droite d'un objet large sort du cadre : vérifier sur la planche, sinon la mettre dessous.
- `th.wrap` / `th.centered` gardent « ? », « ! », « : » attachés au mot précédent (espace insécable) ; un texte
  composé à la main doit faire de même.
- `MarkupText` : échapper `&`, `<`, `>` dans les textes (`&amp;`, `&lt;`, `&gt;`).
- `check` refuse toute chaîne avec des lettres dans une scène, même une unité (« cm ») : la mettre dans
  `textes.yaml`. Les chaînes sans lettre (« + », « = », « 12 ») sont permises.
