---
name: lecon-video
description: Produit une vidéo de révision Manim et sa fiche PDF (À retenir + carte mentale) (voix off française, charte « tableau clair ») qui explique à un enfant ce qu'il doit savoir d'une leçon scolaire, à partir d'un thème (« les fractions en 5e », « le prétérit ») ou de photos de leçons déposées dans inbox/. Gère le cadrage (matière, niveau, périmètre, objectif), la transcription des photos, l'écriture du script sourcé, les scènes, le contrôle visuel et le rendu. À utiliser pour toute nouvelle leçon ou toute modification d'une vidéo dans lecons/.
---

# Vidéo de leçon

Tu produis une vidéo de révision dans `lecons/<niveau>/<matiere>/<slug>/` en réutilisant `shared/`.
Public : **l'enfant, qui révise seul**. On le tutoie (champ `adresse: tu` de `lecon.yaml`, par défaut ;
`vous` pour une vidéo destinée aux parents, comme le mode d'emploi : narration et textes au vouvoiement, et les
libellés communs « À vous de jouer », « Mettez sur pause » suivent). 3 à 6 minutes. La vidéo colle à la leçon de son
professeur : mêmes définitions, mêmes notations, même vocabulaire.

## Étape 0 — Poste prêt ?

Toutes les commandes passent par `lecon.py` via `./lecon` (Linux, macOS, Git Bash) ou `lecon` (cmd /
PowerShell). N'écris jamais de commande propre à un système (pas de `VAR=… commande`, pas de `sed -i`, pas de
`mv` : pour déplacer des sources, `./lecon ranger`).

`./lecon setup --check` : si un point bloque, propose `./lecon setup` (venv, ffmpeg, polices Lexend et
Atkinson Hyperlegible téléchargées depuis Google Fonts, Chromium pour les fiches PDF). Si `PRIVE` n'est pas renseigné, demande au parent les mots à ne
jamais écrire (prénom et nom de l'enfant, établissement, professeur) et propose
`./lecon setup --prive "Mot1,Mot2"`. Ne répète jamais ces mots dans la conversation ni dans un fichier.

## Deux points d'entrée

- **Par thème** (« une vidéo sur les fractions ») → étapes 1, (2 si des photos sont fournies), 3, 4, 5.
- **Par photos** (« traite l'inbox », ou des chemins de photos) → étape 1bis, puis 3, 4, 5.

Points d'arrêt pour validation par le parent : **fin de l'étape 1** (ou 1bis), **fin de l'étape 2** (fusionnée
avec 1bis en mode photos), **fin de l'étape 3 (script) — toujours, dans les deux modes**. Pas de brouillon vidéo
à faire valider : le contrôle visuel de l'étape 5 est fait par toi seul.

## Étape 1 — Fiche de cadrage (mode thème)

Déduis tout ce que tu peux (le thème, les photos fournies, les autres leçons du même niveau dans `lecons/`,
le programme officiel) et présente **une fiche pré-remplie**, à valider en un message :

```
Thème      : Addition de fractions
Matière    : maths                       (déduit)
Niveau     : 5e                          (déduit du programme : à confirmer)
Périmètre  : ✔ même dénominateur, dénominateurs multiples l'un de l'autre
             ✘ dénominateurs quelconques (vu en 4e)
Sources    : 2 photos → TRANSCRIPTION.md à relire
Objectif   : révision générale | préparer un contrôle | difficulté précise
Adresse    : tu (l'enfant)                (par défaut ; « vous » pour une vidéo destinée aux parents)
Durée      : ≈ 4 min
Dossier    : lecons/5e/maths/fractions-addition
```

- Matière et niveau : valeurs de `shared/referentiel.yaml` uniquement. Ajouter une matière au référentiel
  seulement si aucune ne convient (et le dire).
- **Une question séparée seulement pour un point vraiment ambigu** (« les volcans » : SVT 5e ou géographie ?),
  avec ta recommandation.
- Le champ Objectif compte : « il ne comprend pas pourquoi on n'additionne pas les dénominateurs » change
  toute la vidéo. Si le parent ne précise rien : révision générale.

Après validation : `./lecon new <niveau>/<matiere>/<slug> "Titre"`, puis remplis `lecon.yaml` (périmètre,
objectif, précision, durée). Photos fournies : `./lecon ranger <leçon> <fichiers…>` (HEIC converti en JPEG).
Statut : `transcription` s'il y a des sources, sinon `script`.

## Étape 1bis — Mode photos d'abord

1. `./lecon list` : contenu d'`inbox/` (ou chemins donnés dans la conversation). Lis chaque photo.
2. Regroupe les photos par leçon (titre de chapitre, continuité du contenu, matière). Une leçon = une vidéo.
   Plusieurs chapitres ou plusieurs matières mélangés → propose plusieurs vidéos.
3. Pour chaque leçon, déduis matière, niveau, thème, périmètre exact (ce qui est réellement dans la leçon) et
   objectif (par défaut révision ; indices possibles : « contrôle le 12/12 » noté dans le cahier, exercices
   corrigés en rouge qui montrent une erreur récurrente). Marque chaque déduction « déduit de photo-X ».
   Niveau : vocabulaire, notions, en-tête du manuel, référence au programme ; si incertain, dis-le.
4. Transcris (étape 2) chaque leçon.
5. **Un seul point d'arrêt** : toutes les fiches de cadrage + toutes les transcriptions. Le parent valide ou
   corrige en un message.
6. Après validation : `./lecon new …` puis `./lecon ranger <leçon> inbox/<fichiers…>` (l'inbox se vide).

## Étape 2 — Transcription (`TRANSCRIPTION.md`)

- Transcris fidèlement chaque photo (titres, encadrés, définitions mot pour mot, exemples, schémas décrits).
  Une écriture manuscrite ou une photo penchée se lit mal : marque ❓ tout mot incertain, avec ton hypothèse.
- **Données personnelles retirées** : prénom, nom, établissement, professeur, notes, appréciations → « [retiré] ».
- Repère ce qui est imposé par la leçon : vocabulaire, notations, méthode (§ 2 du PROMPT).
- Si quelque chose te semble faux ou incomplet dans la leçon, **signale-le**, ne le corrige pas en silence.
- Point d'arrêt (sauf mode photos, où il est fusionné avec 1bis). Statut ensuite : `script`.

## Étape 3 — Le script (`PROMPT.md`)

Suis le gabarit de `lecons/_modele/PROMPT.md`. Principes : `references/pedagogie.md`.

- **Hiérarchie des sources** : 📘 la leçon de l'enfant fait foi (définitions, notations, méthode, exemples) ;
  📋 le programme officiel du niveau cadre le périmètre (ne pas déborder sur une notion d'un niveau supérieur ;
  vérifier sur eduscol.education.fr / education.gouv.fr en cas de doute) ; 💡 tes ajouts (exemples, analogies,
  pièges classiques), marqués comme tels. Chaque affirmation porte son marqueur.
- **Structure fixe**, une scène = un chapitre : accroche · notion · exemples (1 ou 2 résolus) · pièges ·
  à toi de jouer (1 ou 2 exercices : énoncé, « mets sur pause », compte à rebours 5 s, correction pas à pas) ·
  à retenir (trace écrite, reprise dans la fiche PDF ; la voix n'invite pas à faire une capture). On peut fusionner ou dédoubler une partie si le
  thème l'exige, en le justifiant.
- Exercices : du même type que ceux de la leçon, **jamais recopiés** (l'enfant doit avoir du neuf).
  Résultats calculés dans `donnees.py` avec des `assert` (maths, physique, conjugaison régulière…).
- Exemples avec des prénoms génériques, jamais celui de l'enfant ni de ses camarades.
- Langues vivantes : narration en français, mots et phrases dans la langue étudiée entre `[en]…[/en]`
  (anglais **britannique**), `[es]…[/es]`… : lus par une voix native.
- **Respiration** (retour du parent : « je préfère un peu plus long, avec des pauses ») : ne cherche jamais à
  raccourcir. Phrases courtes, une idée par phrase ; la voix marque un silence entre deux phrases et après chaque
  réplique (`pauses` de `shared/config.yaml`) ; `[pause]` ou `[pause 1.5]` pour laisser le temps de regarder un
  schéma ou de réfléchir.
  Après un nom de point, de vecteur ou de segment suivi d'un mot (« vecteur A B ⏸ plus… »), un court silence
  est ajouté (`pauses.apres_nom`) : lettres majuscules isolées, plus les motifs `pause_apres` de
  `<leçon>/prononciation.yaml` (ex. `\\b[uvk](?: prime)?\\b` pour u⃗, v⃗, k).
- Durée : ≈ 2,9 mots/s mesurés avant l'ajout des pauses (à recalibrer sur le prochain rendu) ; compte en plus
  ≈ 0,55 s par phrase, ≈ 0,8 s par réplique, 3 s d'ouverture, ≈ 6 s par exercice, ≈ 4 s sur le carton final.
- **Lire les symboles comme la leçon** : ⟺ se dit « équivaut à » (« dire que… équivaut à dire que… ») si c'est la
  formulation du cahier, pas « si et seulement si » ; de même pour ⟹, //, ∈… (retour du parent).
- **Concordance voix / écran dès le script** : chaque nombre, mot ou exemple cité par la voix est celui que
  montre l'écran au même moment (la voix disait « un quart » pendant que l'écran montrait 3/4).
- **Prononciation** : symboles, sigles, unités (`Cl⁻` lu « centilitre »), « plus » d'une addition (« plusse »),
  « tous » adjectif (« tou ») → règle dans
  `<leçon>/prononciation.yaml` (`words` ou `patterns`), ou narration en toutes lettres. `./lecon check` liste
  ce qui reste à risque ; `./lecon say --lecon <leçon> "…"` montre le texte réellement lu.
- **Point d'arrêt obligatoire.** Statut `script` jusqu'à validation, puis `script-valide`. Une correction du
  parent sur le fond se reporte dans le PROMPT avant le code.

## Étape 4 — Les scènes

- `textes.yaml` : recopie exacte du script (narration `vo_xx`, textes à l'écran, `chapitre.<fichier>` par
  scène). Aucun texte dans les scènes (`./lecon check` le refuse).
- Une classe par scène (héritant de `LeconScene`), déclarée dans `video.yaml`. Le carton d'ouverture est
  automatique : ne pas le refaire.
- Réutilise `shared/components/` (catalogue : `references/components.md`). Composant manquant et réutilisable
  (frise, carte, droite graduée, fraction, schéma légendé, tableau de conjugaison…) : crée-le **dans
  `shared/components/`** avec ses données en paramètres, un aperçu dans `shared/tools/previews.py` et une ligne
  dans `references/components.md`. Sinon, garde-le dans la leçon (`illustration.py`). Rien « au cas où ».
- Tout est dessiné en Manim : pas de photo, pas d'image du web, pas de page du cahier ou du manuel, pas de
  LaTeX. Un document précis (tableau célèbre, affiche historique) est décrit ou redessiné schématiquement, et
  le parent en est informé. Cartes : contours SVG libres (Natural Earth, domaine public) dans `shared/assets/`.
- **Synchronisation voix / animation** (« c'est ça qui rend la vidéo super ») : chaque apparition ou animation
  démarre sur le mot qui la concerne. Repère `[#nom]` dans la narration de `textes.yaml`, juste avant ce mot ;
  dans la scène `self.wait_until_bookmark("nom")` puis `self.play(…, run_time=0.5 à 1.4)`. `self.until("nom")` :
  durée d'une animation qui doit finir sur un mot. Pas d'enchaînement « au prorata » (`self.part`) pour
  déclencher quelque chose qui est nommé par la voix. Exemple : `lecons/6e/maths/fractions-decimaux/scenes/02_fractions.py`.
- Style : `references/style.md`. Jamais de secondes fixes pour se caler sur la voix : repères ou `self.part`.
- Code portable : `pathlib`, `encoding="utf-8"`, pas d'appel shell.

## Étape 5 — Contrôle visuel, puis rendu

1. `./lecon check <leçon>`.
2. `./lecon controle <leçon>` : rendu 480p muet et, par scène dans `build/<leçon>/planches/`, deux planches.
   **Regarde-les toutes** (outil Read) ; corrige, recommence jusqu'à ce que tout soit propre (pas de validation
   du parent ici) :
   - `<scène>.png` (une image toutes les 2 s) : texte qui déborde ou se chevauche, élément oublié à l'écran,
     texte trop petit, écran vide trop long, faute d'orthographe ;
   - `synchro-<scène>.png` (une ligne par réplique : son texte, une image au début, **une image 0,8 s après
     chaque repère** légendée par les mots dits à cet instant, une à la fin) : relecture voix / écran.
     Chaque nombre, mot, exemple dit par la voix est à l'écran pendant la réplique, et inversement ; l'image
     d'un repère montre l'animation de ce mot commencée ; une réplique « aucun repère » où des choses
     apparaissent est à reprendre.
3. `./lecon render <leçon>` (1080p30, voix réelle, plusieurs minutes : en arrière-plan ; **à chaque rendu lancé,
   rappeler au parent `./lecon progress`**, à ouvrir dans un autre terminal pour suivre l'avancement) →
   `output/<niveau>/<matiere>/<slug>.mp4`. Statut `rendu`.
4. **Fiche PDF** (pendant le rendu) : `fiche.yaml` (page 1 « À retenir » : points du carton final, encadrés
   avec figures SVG de `fiche_figures.py` calculées depuis `donnees.py`, astuce ; page 2 : carte mentale de 3 à
   6 branches), **uniquement à partir du script validé**. `./lecon fiche <leçon>` →
   `output/<niveau>/<matiere>/<slug>.pdf` ; regarde les aperçus `build/<leçon>/fiche/fiche-page-*.png` et
   corrige (débordement, coupure de ligne, vide). Elle doit être belle et donner envie d'être lue.
5. Compte rendu au parent : chemins du MP4 et du PDF, durée, chapitres, branches de la carte mentale, points 💡
   notables, écarts signalés avec la leçon.
6. `NOTES.md` : décisions et pièges. Piège général → `references/pitfalls.md`.

## Retours après visionnage

Le parent (ou l'enfant) signale un problème : corrige d'abord le `PROMPT.md` si c'est le fond, puis
`textes.yaml` et les scènes ; note le retour dans `NOTES.md` ; refais `controle` puis `render`.
