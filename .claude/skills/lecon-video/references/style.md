# Style visuel

## Charte « tableau clair » (`shared/theme.py`)

- Fond crème (`th.BG`), encre sombre (`th.INK`), police **Lexend** (fluidité de lecture ; zéro sans barre,
  indispensable en maths). Repli : Atkinson Hyperlegible, dont le zéro barré gêne avec les décimaux.
- Tailles généreuses : `SIZE_BODY` 34 au minimum pour un texte à lire ; `SIZE_SMALL` pour les légendes
  seulement. Une vidéo se regarde souvent sur tablette ou téléphone.
- **Couleur de la matière** (`th.matiere_color(code)`, `shared/referentiel.yaml`) : carton d'ouverture,
  éventuellement titres de partie. Pas ailleurs.
- **Rôles pédagogiques** (identiques dans toutes les leçons) : `DEFINITION` bleu, `EXAMPLE` sarcelle,
  `WARNING` orange (pièges), `GOOD` vert / `BAD` rouge (juste / faux), `CHALLENGE` violet (à toi de jouer),
  `HIGHLIGHT` jaune (surligneur, en transparence derrière un mot).
- **Une couleur = un concept** pendant toute la vidéo (numérateur toujours bleu, dénominateur toujours orange…) :
  prendre dans `th.CONCEPTS` et déclarer l'attribution dans le PROMPT.

## Grammaire visuelle

- Peu d'éléments à l'écran, une idée par plan. Effacer (`self.clear_all()`) entre deux idées.
- Transformations plutôt que coupes (`TransformMatchingShapes`, `ReplacementTransform`) : l'enfant voit d'où
  vient chaque élément. `Write` pour un texte court, `FadeIn` pour un bloc.
- Attirer l'attention : `Circumscribe`, `Indicate`, `glow`, `highlight` (surligneur).
- Une erreur : la montrer, la barrer (`cross_mark`, rouge), puis montrer la bonne démarche (`check_mark`, vert).
- Calculs posés : `th.mono` (chiffres alignés). Pas de LaTeX : fractions, puissances, racines se construisent
  avec des `Text` et des `Line` (composant partagé à créer au premier besoin).
- Pas de capture, pas de photo, pas d'image du web. Tout est dessiné.
- Marges : rien à moins de `th.MARGIN` du bord ; un texte long passe par `th.wrap(texte, largeur)`.

## Rythme

- **Chaque animation démarre sur le mot qui la nomme** (repères `[#nom]` + `self.wait_until_bookmark`) : c'est
  ce qui fait une bonne vidéo. Durée d'une animation : courte (0,5 à 1,4 s) ou `self.part(tr, fraction)`.
- **Respirer** : une idée par phrase, silences entre phrases et entre répliques (automatiques), `[pause]` pour
  laisser regarder. Mieux vaut un peu plus long et compris.
- Pas de silence de plus de 2 s, sauf : compte à rebours des exercices (voulu) et 3 s sur le carton
  « À retenir » (2 s, le temps de lire).
- Le texte affiché reste assez longtemps pour être lu (≈ 3 mots/s pour un collégien).
