# Script — « Leçons en vidéo : mode d'emploi » (tous niveaux, méthodologie)

> Rédigé le 2026-11-29, passé au vouvoiement le 2026-11-29 (demande du parent). Sources : le projet lui-même (README, skill `lecon-video`, commandes de `lecon.py`).
> Marqueurs : 🛠 fonctionnement réel du projet · 💡 exemple ou illustration.
> **Ce script fait foi** : après validation, il est recopié tel quel dans `textes.yaml`.
> C'est la seule vidéo versionnée dans git (`docs/mode-emploi.mp4`). Les leçons restent sur le poste.

## 1. Cadrage

| | |
|---|---|
| Public | un parent (ou un développeur) qui découvre le dépôt sur GitHub. **Vouvoiement** (`adresse: vous`, choix du parent) |
| Objectif | comprendre ce que fait le projet, l'installer, demander une première vidéo, savoir ce qui est contrôlé |
| Dans la vidéo | ce que produit le projet · installation · deux façons de demander · le script validé et ses sources · la fabrication (synchro voix / animation, contrôle, rendu) · les règles (données perso, tout dessiné) · récapitulatif des commandes |
| Hors vidéo | le détail des composants Manim, la configuration des voix, l'écriture d'une scène à la main (dans le README) |
| Structure | adaptée : pas d'« À toi de jouer » (pas d'exercice dans un mode d'emploi) ; le reste suit la structure habituelle, la démonstration de synchro tient lieu d'exemple |
| Durée visée | ≈ 3 min |

## 2. Vocabulaire imposé

- « leçon » (un dossier = une vidéo), « script » (pas « scénario »), « fiche » (le PDF), « planche » (contrôle).
- Les commandes sont montrées telles qu'on les tape : `./lecon setup`, `./lecon render …`.

## 3. Script

Format : `clé` — narration (lue, jamais affichée). *Mise en scène en italique* (textes à l'écran entre
guillemets).

### 01_accroche — Introduction (≈ 25 s)

*Un cahier dessiné s'ouvre : « Les fractions ». Une flèche le transforme en un écran de vidéo (miniature avec
la tablette 3/4) et une fiche (deux pages en miniature).*

- `accroche.vo_01` — Votre enfant rentre avec une leçon à réviser. Il est seul devant son cahier. [💡]
- `accroche.vo_02` — Ce projet lui prépare une vidéo de quelques minutes qui explique l'essentiel, avec les mots de son professeur. Et une fiche à imprimer : ce qu'il faut retenir, et une carte mentale. [🛠]

### 02_installer — Installer (≈ 25 s)

*Trois pastilles « Linux », « macOS », « Windows ». Un terminal dessiné : « ./lecon setup », puis une liste qui
se coche : « Python et Manim », « la voix », « les polices », « ffmpeg ». Puis « claude » dans le terminal.*

- `installer.vo_01` — Le projet fonctionne sous Linux, macOS et Windows. Une seule commande prépare tout : Python, Manim pour les animations, la voix, les polices. [🛠]
- `installer.vo_02` — Ensuite, vous ouvrez Claude Code dans le dossier du projet. C'est lui qui va travailler. [🛠]

### 03_demander — Demander une vidéo (≈ 30 s)

*Deux colonnes. À gauche, une bulle : « Fais une vidéo sur les fractions en 6e ». À droite, trois photos de
cahier qui glissent dans un dossier « inbox ». Puis une fiche de cadrage remplie : « Matière : maths »,
« Niveau : 6e », « Durée : ≈ 4 min », avec une coche « validé ».*

- `demander.vo_01` — Deux façons de demander. Vous donnez un thème, en une phrase. Ou vous déposez des photos de sa leçon dans le dossier inbox. [🛠]
- `demander.vo_02` — Claude déduit la matière, le niveau, ce qu'il faut traiter, et transcrit le cahier. Il vous présente une fiche de cadrage : vous la validez en un message. [🛠]

### 04_script — Le script (≈ 30 s)

*Une page de script. Trois lignes s'allument, chacune avec une pastille de couleur : « leçon du professeur »,
« programme officiel », « ajout de Claude ». Puis un tampon « validé par vous ».*

- `script.vo_01` — Avant toute animation, Claude écrit le script : chaque phrase que dira la voix. [🛠]
- `script.vo_02` — La leçon du professeur fait foi. Le programme officiel fixe les limites. Et ce que Claude ajoute, un exemple ou une astuce, est marqué. [🛠]
- `script.vo_03` — Vous relisez ce script et vous le validez. Rien n'est animé avant. [🛠]

### 05_fabrication — La fabrication (≈ 45 s)

*Démonstration : une tablette apparaît, se partage en quatre, trois parts se colorent, la fraction 3/4
s'écrit, chaque fois exactement sur le mot dit par la voix. Puis une planche d'images en miniature avec une
loupe. Puis « ./lecon render » et « ./lecon fiche » → une vidéo (avec ses chapitres) et une fiche PDF.*

- `fabrication.vo_01` — Ensuite, Claude anime chaque scène. Chaque animation démarre sur le mot qui la nomme. Regardez : on partage une tablette en quatre parts. On en prend trois. On écrit trois quarts. [🛠 · 💡]
- `fabrication.vo_02` — Puis il vérifie lui-même le résultat, image par image : un texte qui déborde, ou une voix qui dit autre chose que l'écran, et il corrige. [🛠]
- `fabrication.vo_03` — Enfin, deux commandes produisent la vidéo, découpée en chapitres, et la fiche à imprimer. [🛠]

### 06_regles — Les règles (≈ 25 s)

*Trois encadrés apparaissent l'un après l'autre : un cadenas dessiné « aucune donnée personnelle », un crayon
« tout est dessiné », un cahier « la leçon fait foi ».*

- `regles.vo_01` — Trois règles ne changent jamais. Aucune donnée personnelle : ni le prénom de votre enfant, ni son école, dans les fichiers ou les vidéos. [🛠]
- `regles.vo_02` — Tout est dessiné : pas de photo, pas d'image prise sur internet. Et si le script n'est pas d'accord avec la leçon, Claude vous le signale, il ne corrige pas en silence. [🛠]

### 07_retenir — À retenir (≈ 25 s)

*Carton « À retenir » :*
1. « ./lecon setup : prépare le poste (une fois). »
2. « Dans Claude Code : un thème, ou des photos dans inbox/. »
3. « Vous validez la fiche de cadrage, puis le script. »
4. « Claude anime, contrôle, puis produit la vidéo et la fiche PDF. »

- `retenir.vo_01` — Voici l'essentiel. Le mode d'emploi complet est dans le fichier README du projet, et cet écran est repris dans la fiche PDF. Bonnes révisions ! [🛠]

## 4. Points à confirmer

- La démonstration reprend la tablette 3/4 de la leçon de 6e, redessinée ici (la leçon elle-même n'est pas
  versionnée).
- Une fiche PDF du mode d'emploi (« À retenir » + carte mentale du projet) : ses aperçus serviraient d'images
  au README (`docs/`).
