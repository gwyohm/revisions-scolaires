# Composants partagés (`shared/components/`)

Import : `from components import …`. Textes : toujours via `t("clé")`. Aperçu : `./lecon preview <Classe>`.
Ajouter une ligne ici pour chaque nouveau composant.

## Scène

| Élément | Usage |
|---|---|
| `LeconScene` | Classe de base de toute scène : fond, voix off. `with self.voiceover(text=t("x.vo_01")) as tr:` |
| `self.part(tr, f)` | Durée = fraction `f` de la réplique en cours |
| `self.clear_all()` | Efface tout l'écran (fondu) |
| `self.section_title(texte, color)` | Titre de partie en haut (à animer) |
| `self.countdown(5, position)` | Compte à rebours « Mets sur pause et essaie ! » (sans voix), après la consigne |
| `glow(mob)` | Contour lumineux qui fait le tour d'un objet |

## Pédagogie (`pedagogie.py`)

| Composant | Usage | Aperçu |
|---|---|---|
| `Encadre(label, contenu, color, width, wrap, size)` | Encadré à étiquette façon cahier ; `contenu` = chaîne ou mobject. Attributs `frame`, `content`, `badge` | — |
| `DefinitionBox(contenu, label=None)` | Encadré « Définition » (bleu) | `PreviewDefinition` |
| `WarningBox(contenu, label=None)` | Encadré « Attention ! » (orange) | `PreviewWarning` |
| `ChallengeBanner(texte=None)` | Bandeau « À toi de jouer ! » + icône pause, en haut | `PreviewChallenge` |
| `RecapCard(points, title=None)` | Carton « À retenir » plein écran ; attributs `frame`, `head`, `rule`, `rows` (animer ligne par ligne) | `PreviewRecap` |
| `pause_icon()`, `check_mark()`, `cross_mark()` | Petits pictogrammes | `PreviewMarks` |
| `highlight(mob)` | Rectangle surligneur à placer **sous** le texte | `PreviewMarks` |

## Notation (`notation.py`)

| Composant | Usage |
|---|---|
| `with_sup(base, sup, size, color)` | Texte + exposant surélevé (1s², x³, Mg²⁺) ; attributs `base`, `sup` |
| `charge(n)` | 1 → « + », 2 → « 2+ », −1 → « − », −2 → « 2− » |

## Chimie (`chimie.py`) — aperçu `PreviewChimie`

| Composant | Usage |
|---|---|
| `ElectronConfig(terms, prefix, size)` | « Na : 1s² 2s² 2p⁶ 3s¹ », termes colorés s (bleu) / p (orange) ; `terms`, `prefix`, `term("3s")` |
| `SubshellLadder(order, slot, gap)` | Sous-couches empilées avec leurs places ; `rows[nom]`, `slots`, `electrons(n, start)` (points) |
| `ElementGrid(cells, columns, size)` | Tableau périodique simplifié ; `cell(sym)`, `column(c)`, `column_top/bottom(c)`, `row_left(l)` |
| `nucleus()`, `electron_dot()`, `subshell_color(nom)` | Petits éléments |

## Maths (`maths.py`) — aperçu `PreviewMaths`

| Composant | Rôle |
|---|---|
| `FractionMob(num, den, size, num_color, den_color)` | Fraction empilée ; `num`, `bar`, `den` |
| `PartitionBar(n, width, height, filled, color, widths)` | Unité en barre, parts égales (ou inégales : `widths`) ; `parts`, `fill(k)` |
| `PartitionDisk(n, radius, filled, color)` | Unité en disque (pizza) |
| `PlaceValueTable(headers, colors, comma_after)` | Tableau de numération ; `digit(col, v)`, `column(col)` |

## Vecteurs (`vecteurs.py`) — aperçu `PreviewVecteurs`

| Composant | Rôle |
|---|---|
| `vec_name(nom, size, color)` | Lettres surmontées d'une flèche ; `letters`, `arrow` (`arrow.rotate(PI)` : flèche à l'envers, pour un piège) |
| `VecExpr(spec, size, colors)` | Expression à plat : `">AB + >BC = >AC"`, `"‖>AB‖"`, `"-3>EG"`, `"1/2>AB"`, `"k(>u + >v)"` ; `terms` (un groupe par terme, pour les faire apparaître au fil de la voix), `vec("ab")` |
| `vec_text(spec, width, size, colors)` | Texte sur plusieurs lignes contenant des vecteurs (définitions, `RecapCard(render=…)`) ; un signe ne finit jamais une ligne |
| `VectorArrow(a, b, color, label, side)` | Flèche de figure ; `arrow`, `label` |
| `point(pos, nom, direction)` | Point marqué d'une croix et nommé ; `mark`, `name` |

Les spécifications (`">AB…"`) viennent de `textes.yaml`. Dans une scène, les noms passés à `colors` et `vec()`
s'écrivent en minuscules (`{"ab": U}`) : `check` refuse une chaîne en majuscules (prise pour du texte). Les
lettres des points viennent de `donnees.py` (`FIG_… = dict(A=(position, côté), …)`), jamais d'une chaîne.

## Fiche PDF (`shared/fiche/`)

`build.py` + `fiche.css` : page « À retenir » (points numérotés, encadrés avec figure SVG, astuce) et carte
mentale (3 à 6 branches placées automatiquement). Contenu : `<leçon>/fiche.yaml` ; figures :
`<leçon>/fiche_figures.py` (fonctions qui renvoient du SVG). Commande : `./lecon fiche <leçon>`.
Balisage du texte : `**gras**`, exposant `^2+`, fraction `{3/4}`, vecteur `>AB` (sans espace ; « k > 0 » reste une
comparaison). Une expression vectorielle (`>AB + >BC = >AC`) n'est jamais coupée en fin de ligne.

## Ouverture (`intro.py`)

`TitleCard` : ajouté automatiquement par `lecon render` (matière, niveau, titre de `lecon.yaml`).
`title_card(titre, matiere, niveau)` pour le réutiliser. Aperçu : `PreviewTitleCard`.

## À créer au premier besoin (puis réutiliser)

Opération posée, droite graduée, repère, figure géométrique
cotée, frise chronologique, carte (contours SVG libres), schéma légendé avec flèches, tableau (conjugaison,
proportionnalité), bulle de dialogue (langues), carte de vocabulaire (mot + traduction + voix native).

## Cartes SVG (histoire, géographie) — à mettre en place à la première leçon qui en a besoin

Demande du parent (2026-11-29) : pouvoir récupérer des cartes au format SVG.

- Sources libres : Natural Earth (domaine public, contours des pays, côtes, fleuves), Wikimedia Commons
  (vérifier la licence de chaque fichier : domaine public ou CC BY / CC BY-SA, avec attribution).
- Rangement : `shared/assets/cartes/<nom>.svg` + `shared/assets/cartes/SOURCES.md` (URL, auteur, licence, date).
- Chargement : `SVGMobject` de Manim ; simplifier le fichier avant (retirer textes et calques inutiles, une
  forme par zone avec un `id` lisible) pour pouvoir colorier une région, l'animer ou y poser une étiquette.
- Composant partagé à créer : `Carte(fichier, regions_mises_en_valeur, ...)` dans `shared/components/`.
