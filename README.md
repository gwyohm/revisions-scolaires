# Lessons on video

**English** · [Français](#leçons-en-vidéo)

**Revision videos that explain to a child what they need to remember from a lesson, with a printable PDF
sheet.** You give a topic ("fractions in 6e") or photos of the exercise book, Claude Code drafts the script,
the parent approves it, and the project renders the animated video with a voice-over, then the sheet.

<p align="center">
  <img src="docs/video.png" width="49%" alt="Frame from the user guide video">
  <img src="docs/fiche-page-1.png" width="49%" alt="“À retenir” page of the PDF sheet">
</p>

▶ **[The user guide as a video](docs/mode-emploi.mp4)** (2 min 30, in French), made with the project itself,
and [its PDF sheet](docs/mode-emploi.pdf).

Runs on **Linux, macOS and Windows**. A personal project, not affiliated with any educational publisher.
This repository holds **the engine**: the lessons you produce stay on your machine, out of git.

> [!NOTE]
> The videos are made for the French school system: narration, on-screen text and sheets are in French, and
> levels follow French grades (6e to Terminale). Foreign-language passages are read by a native voice.

---

## What it produces

**An MP4 video** of 3 to 7 minutes (1080p30), always built the same way:

| Chapter | Purpose |
|---|---|
| Opening | subject, level, title (3 s) |
| Hook | a concrete situation that makes the child want to know more |
| Concept | the definition, with the teacher's words and notation |
| Examples | one or two worked examples, step by step |
| Pitfalls | the classic mistakes, shown, crossed out, then corrected |
| Your turn | an exercise, "pause the video", countdown, solution |
| Key points | the summary, also printed on the PDF sheet |

- French voice-over, addressing the child informally (*tu*), slightly slowed down, with pauses. Passages in a
  foreign language are read by a native voice (British English, Spanish, German, Italian).
- **Each animation starts on the word that names it**: when the voice says "take three of them", the three
  parts light up at that very moment.
- Everything is drawn (cream background, one colour per concept, Lexend font). No photos, no images from the web.
- One chapter per part (in VLC: *Playback › Chapter*). No subtitles.

**A PDF sheet** (A4 landscape, 2 pages): an illustrated "key points" page, then a mind map.

<p align="center">
  <img src="docs/fiche-page-2.png" width="70%" alt="Mind map from the PDF sheet">
</p>

## How it works

```mermaid
flowchart LR
    A["Topic<br>or photos of the exercise book"] --> B["Scoping<br>subject, level, scope"]
    B --> C["Sourced script<br>PROMPT.md"]
    C -->|approved by the parent| D["Manim scenes<br>+ Edge TTS voice"]
    D --> E["Visual check<br>frame and sync contact sheets"]
    E --> F["MP4 + PDF sheet"]
```

The work is driven by the Claude Code skill [`lecon-video`](.claude/skills/lecon-video/SKILL.md). The parent
steps in at three points: they approve the scoping sheet, the transcription of the photos (if any) and
**the script, always**. Then Claude writes the scenes and checks the result itself: it reads contact sheets of
frames (overflow, overlaps) and sync sheets that put each line of narration next to what the screen shows.
There is no draft to watch.

### Principles

- **The child's lesson is the reference.** Every statement in the script is tagged: 📘 the teacher's lesson,
  📋 the official curriculum, 💡 added by Claude. A disagreement with the lesson is flagged, never silently
  corrected.
- **The curriculum sets the scope.** Nothing from a higher grade sneaks in.
- **What the voice says, the screen shows.** At the same moment, with the same numbers.
- **Results are checked.** Numbers quoted in the script are computed in `donnees.py`, with `assert`s.
- **No personal data.** The child's name, school and teachers never appear in a versioned file or in a video.
  The watched words live in `local.env` (not versioned), and `./lecon check` looks for them. Photos stay on
  the machine (`inbox/`, `sources/`).

## Installation

First, install the following for your system:

| System | Install |
|---|---|
| Linux | Python 3, `cairo` and `pango` (`cairo-devel pango-devel` or `libcairo2-dev libpango1.0-dev`), `pkg-config` |
| macOS | Python 3, then `brew install cairo pango pkg-config` |
| Windows | Python 3 (`winget install Python.Python.3.12`) |

Then:

```bash
./lecon setup            # Windows (cmd / PowerShell): lecon setup
./lecon setup --check    # checks without changing anything
```

`setup` takes care of everything else:

- a Python 3.12 environment (via uv) with Manim, manim-voiceover, edge-tts and Playwright;
- Chromium, for the sheets;
- ffmpeg;
- the Lexend and Atkinson Hyperlegible fonts (OFL licence, from Google Fonts).

It also asks for the words that must never be published.

The voice needs an Internet connection (Edge TTS, free, no key). `./lecon controle` and `--silent` work
offline.

## Usage

Open Claude Code in the folder and ask, for example (in English or French):

> make a video on electron configuration, 2nde level

> make a video on the preterite in 4e, he always mixes up *did* and *was*

> I put photos of her lesson in inbox, process them

In photo mode, Claude groups the photos by lesson, infers the subject, level and scope, and transcribes the
exercise book. The parent approves it all in one go.

### Commands

Every command goes through `./lecon` (Linux, macOS, Git Bash) or `lecon` (Windows).

```bash
./lecon list                                    # lessons, status, contents of inbox/
./lecon new 5e/maths/fractions-addition "Additionner des fractions"
./lecon ranger 5e/maths/fractions-addition inbox/IMG_1234.HEIC   # → sources/ (HEIC converted to JPEG)
./lecon check 5e/maths/fractions-addition       # texts, markers, personal data, results, pronunciation
./lecon controle 5e/maths/fractions-addition    # fast silent render + contact sheets in build/…/planches/
./lecon render 5e/maths/fractions-addition      # final video → output/5e/maths/fractions-addition.mp4
./lecon render 5e/maths/fractions-addition -ql --scenes 02_notion   # one scene, fast
./lecon progress                                # in another terminal, left open: every render shows up with its bar
./lecon fiche 5e/maths/fractions-addition       # sheet → output/5e/maths/fractions-addition.pdf
./lecon say "On dit [en]Good morning[/en] le matin."                # voice test
./lecon say --lecon 2nde/physique-chimie/configuration-electronique "l'ion Cl moins"
./lecon preview PreviewRecap                    # still image of a shared component
```

Scenes render in parallel (`--jobs N` to cap it). `./lecon progress` shows the progress of every running
render, even one started by Claude or in another terminal: bar, finished scenes, estimated time left. Manim's
output goes to `build/<lesson>/<voix|muet>/logs/`. Expect about 2 minutes for a 5-minute video on an 8-core
machine.

## Writing a scene

Texts are never written in the code: they live in `textes.yaml`, copied from the approved script. A
`[#name]` marker flags the word an animation must start on. The voice does not read it.

```yaml
# the lesson's textes.yaml
fractions:
  vo_01: "On partage une tablette de chocolat [#parts]en quatre parts égales, et [#prend]on en prend trois."
```

```python
# scenes/02_fractions.py
with self.voiceover(text=t("fractions.vo_01")):
    self.wait_until_bookmark("parts")
    self.play(FadeIn(bar), run_time=0.8)                                # the bar, on "en quatre parts"
    self.wait_until_bookmark("prend")
    self.play(LaggedStart(*bar.fill(3), lag_ratio=0.4), run_time=1.4)   # the parts, on "on en prend trois"
```

The engine knows when each word is spoken: Edge TTS provides it. It inserts a silence between two sentences
and after each line. `[pause]` or `[pause 1.5]` adds a deliberate silence.

### Voice and pronunciation

Three voice services, set in `shared/config.yaml` (`service`) or for a single command with `--service`:

| Service | Cost | Strengths | Limits |
|---|---|---|---|
| `edge` (default) | free, no key, sometimes disappointing | exact timing of every word (precise sync) | no fine control: no language tag, pause or phonetics; fixes go through pronunciation rules |
| `gcloud` (recommended) | paid per character, generous monthly free tier (Google Cloud) | natural voice (Erinome, Chirp 3 HD), forced language, one request per sentence: each chunk starts at an exact time, silences set to the hundredth of a second | Google Cloud project and service account JSON key |
| `gemini` | paid (Google AI Studio) | reading instructions in natural language (accent, pace, pause after "A B", "plus" read "pluss"), forced language | word timings are estimated; quota of 50 (Pro) or 100 (Flash) requests per day on tier 1: less than one video a day |

> [!WARNING]
> **The free voice (Edge) is sometimes disappointing.** It is fine to get started, but expect flaws.
>
> - **Language switching:** a "multilingual" voice switched to Russian in the middle of a sentence full of
>   letters ("k plus k prime"). The project therefore uses a French-only voice.
> - **Misreadings:** "plus" is read "plu" in an addition, "tous les" is read "touss". They have to be fixed by
>   hand, one rule at a time.
> - **Approximate pauses:** the pause after a point name ("A B") comes from splitting the sentence. It stays a
>   little long, and the intonation drops at each cut.
>
> Edge accepts no fine control: no forced language, no pause, no phonetics.
>
> **Google's voices give better results.** The recommended choice is **Google Cloud Text-to-Speech**
> (`gcloud`): natural voice, forced language, exact pauses, and a generous monthly free tier. Gemini (AI
> Studio) reads beautifully, but its daily quota (50 to 100 requests) is not enough for one video a day.

To use Google Cloud (recommended):

1. In the Google Cloud console, create a project with billing enabled. The monthly free tier covers many
   videos.
2. Enable the **Cloud Text-to-Speech** API.
3. Create a service account and its JSON key. Store the file **outside the project**, for example in
   `~/.config/lecons-video/gcloud-tts.json`.
4. Add `GOOGLE_APPLICATION_CREDENTIALS=<path to the JSON file>` to `local.env`. A plain API key works too:
   `GOOGLE_TTS_API_KEY=…`.
5. `./lecon setup --check` confirms the key is there, without printing it.
6. Render the video: `./lecon render <lesson> --service gcloud`, which writes `<slug>_gcloud.mp4`. To use it
   everywhere, set `service: gcloud` in `shared/config.yaml`.

The voice (`fr-FR-Chirp3-HD-Erinome`) and the chunking are set in `shared/config.yaml`, `gcloud` section.
`phrase` chunking (the default) sends one request per sentence and trims the silence around each chunk: pauses
are then exactly those of the configuration. `passage` chunking sends one request per line in SSML, with a
marker per word: it only works with Neural2 and WaveNet voices, because Chirp 3 HD voices ignore markers.

To try Gemini:

1. Create a key in Google AI Studio, on a project with billing (on the free tier, Google may reuse the texts
   you send).
2. Add the line `GEMINI_API_KEY=…` to `local.env`, which is not versioned.
3. `./lecon setup --check` confirms the key is there, without printing it.
4. Listen to a sample, then render the video:

```bash
./lecon say --service gemini --lecon 2nde/maths/calcul-vectoriel "Le vecteur A B plus le vecteur B C égale le vecteur A C."
./lecon render 2nde/maths/calcul-vectoriel --service gemini     # → output/…/calcul-vectoriel_gemini.mp4
```

The test video gets the `_gemini` suffix, so the reference one is not overwritten. To use it everywhere, set
`service: gemini` in `shared/config.yaml`. The model (Flash), the voice (Erinome) and the reading instructions
are in the `gemini` section of the same file.

Edge voices: FR `fr-FR-DeniseNeural` (a French-only voice: the "multilingual" voices switched language on
sentences full of letters), EN `en-GB-SoniaNeural`, ES, DE and IT planned.

- Silences: between two sentences, after each line, and after a point or vector name followed by a word
  (`pauses` section of `shared/config.yaml`). `[pause]` or `[pause 1.5]` adds a deliberate silence.
- `shared/pronunciation.yaml`: rules for every lesson (`PGCD` → "P G C D", "si et seulement si", "tous les"
  read "tou").
- `<lesson>/prononciation.yaml`: rules for one lesson, which add to or override the shared ones. For example,
  in chemistry, `Cl: "C L"`, while elsewhere "cl" stays "centilitre". A rule can also be a regular expression
  (`patterns`) when it depends on context: "plus" read "plusse" in an addition, but not in "deux fois plus
  long".
- `./lecon check` lists the acronyms, symbols and signs no rule covers yet.

## Repository layout

```
lecon.py, lecon, lecon.cmd     single command, cross-platform
shared/
  theme.py                     "tableau clair" style: colours, sizes, font
  textes.py, textes.yaml       shared texts + merge with the lesson's own
  voice.py, config.yaml        voice-over: languages, pauses, word timings, pronunciation
  referentiel.yaml             levels, subjects (and their colour), statuses
  components/                  reusable Manim components: callouts, countdown,
                               fractions, place-value chart, electron configurations…
  fiche/                       HTML/CSS template for the PDF sheet
  tools/                       checks, MP4 + chapters assembly, contact sheets, previews
lecons/
  _modele/                     skeleton copied by "lecon new"
  <level>/<subject>/<slug>/
    lecon.yaml                 lesson card: subject, level, scope, goal, status
    PROMPT.md                  sourced script (📘 📋 💡), approved by the parent
    textes.yaml                narration and on-screen text
    prononciation.yaml         lesson-specific pronunciation rules (optional)
    donnees.py                 results checked by assert (optional)
    scenes/, video.yaml        one scene per chapter
    fiche.yaml, fiche_figures.py   PDF sheet
    NOTES.md                   decisions, pitfalls, feedback
.claude/skills/lecon-video/    the method Claude follows for every lesson
```

Not versioned: the lessons (except `_modele` and the user guide, `lecons/tous/methodologie/mode-emploi`),
`inbox/`, `build/`, `output/` and `local.env`. The `publier` field in `lecon.yaml` copies the user guide's
renders into `docs/`.

## Credits

- [Manim Community](https://www.manim.community/) (MIT) and
  [manim-voiceover](https://github.com/ManimCommunity/manim-voiceover) (MIT): animation and voice-over;
- [edge-tts](https://github.com/rany2/edge-tts) (LGPL-3.0): Microsoft Edge neural voices;
- [Lexend](https://www.lexend.com/) and
  [Atkinson Hyperlegible](https://www.brailleinstitute.org/freefont/) (SIL OFL 1.1): fonts;
- [Playwright](https://playwright.dev/) (Apache-2.0): PDF sheet rendering.

## Licence

[MIT](LICENSE) for the engine. The lessons you produce stay on your machine and are not part of the repository.

---

# Leçons en vidéo

[English](#lessons-on-video) · **Français**

**Des vidéos de révision qui expliquent à un enfant ce qu'il doit retenir de sa leçon, avec une fiche PDF à
imprimer.** On donne un thème (« les fractions en 6e ») ou des photos du cahier, Claude Code prépare le script,
le parent le valide, et le projet produit la vidéo animée avec voix off, puis la fiche.

<p align="center">
  <img src="docs/video.png" width="49%" alt="Image de la vidéo mode d'emploi">
  <img src="docs/fiche-page-1.png" width="49%" alt="Page « À retenir » de la fiche PDF">
</p>

▶ **[Le mode d'emploi en vidéo](docs/mode-emploi.mp4)** (2 min 30), fait avec le projet lui-même, et
[sa fiche PDF](docs/mode-emploi.pdf).

Fonctionne sous **Linux, macOS et Windows**. Projet personnel, sans lien avec un éditeur scolaire.
Ce dépôt contient **le moteur** : les leçons que vous produisez restent sur votre poste, hors de git.

---

## Ce que ça produit

**Une vidéo MP4** de 3 à 7 minutes (1080p30), toujours construite de la même façon :

| Chapitre | Rôle |
|---|---|
| Ouverture | matière, niveau, titre (3 s) |
| Accroche | une situation concrète qui donne envie |
| Notion | la définition, avec les mots et les notations du professeur |
| Exemples | un ou deux exemples résolus pas à pas |
| Pièges | les erreurs classiques, montrées, barrées, puis corrigées |
| À toi de jouer | un exercice, « mets sur pause », compte à rebours, correction |
| À retenir | la trace écrite, reprise dans la fiche PDF |

- Voix off en français, au tutoiement, un peu ralentie et ponctuée de pauses. Les passages en langue
  étrangère sont lus par une voix native (anglais britannique, espagnol, allemand, italien).
- **Chaque animation démarre sur le mot qui la nomme** : quand la voix dit « on en prend trois », les trois
  parts se colorent à ce moment-là.
- Tout est dessiné (fond crème, une couleur par notion, police Lexend). Pas de photo, pas d'image du web.
- Un chapitre par partie (dans VLC : *Lecture › Chapitre*). Pas de sous-titres.

**Une fiche PDF** (A4 paysage, 2 pages) : « À retenir » illustré, puis une carte mentale.

<p align="center">
  <img src="docs/fiche-page-2.png" width="70%" alt="Carte mentale de la fiche PDF">
</p>

## Comment ça marche

```mermaid
flowchart LR
    A["Thème<br>ou photos du cahier"] --> B["Cadrage<br>matière, niveau, périmètre"]
    B --> C["Script sourcé<br>PROMPT.md"]
    C -->|validé par le parent| D["Scènes Manim<br>+ voix Edge TTS"]
    D --> E["Contrôle visuel<br>planches d'images et de synchro"]
    E --> F["MP4 + fiche PDF"]
```

Le travail est guidé par la skill Claude Code [`lecon-video`](.claude/skills/lecon-video/SKILL.md). Le parent
intervient à trois moments : il valide la fiche de cadrage, la transcription des photos (s'il y en a) et le
**script, toujours**. Ensuite, Claude écrit les scènes et contrôle lui-même le résultat : il relit des
planches d'images (débordements, chevauchements) et des planches de synchro qui placent chaque réplique à côté
de ce que montre l'écran. Il n'y a pas de brouillon à regarder.

### Les principes

- **La leçon de l'enfant fait foi.** Chaque affirmation du script est marquée : 📘 leçon du professeur,
  📋 programme officiel, 💡 ajout de Claude. Un désaccord avec la leçon est signalé, jamais corrigé en silence.
- **Le programme fixe le périmètre.** On ne déborde pas sur une notion d'une classe supérieure.
- **Ce que dit la voix, l'écran le montre.** Au même moment, avec les mêmes nombres.
- **Les résultats sont vérifiés.** Les nombres cités par le script sont calculés dans `donnees.py`, avec des
  `assert`.
- **Aucune donnée personnelle.** Le prénom, l'école et le professeur n'apparaissent dans aucun fichier
  versionné ni dans aucune vidéo. Les mots surveillés sont dans `local.env` (non versionné), et
  `./lecon check` les cherche. Les photos restent sur le poste (`inbox/`, `sources/`).

## Installation

Avant tout, installez ce qui suit selon votre système :

| Système | À installer |
|---|---|
| Linux | Python 3, `cairo` et `pango` (`cairo-devel pango-devel` ou `libcairo2-dev libpango1.0-dev`), `pkg-config` |
| macOS | Python 3, puis `brew install cairo pango pkg-config` |
| Windows | Python 3 (`winget install Python.Python.3.12`) |

Ensuite :

```bash
./lecon setup            # Windows (cmd / PowerShell) : lecon setup
./lecon setup --check    # vérifie sans rien modifier
```

`setup` prépare tout le reste :

- un environnement Python 3.12 (via uv) avec Manim, manim-voiceover, edge-tts et Playwright ;
- Chromium, pour les fiches ;
- ffmpeg ;
- les polices Lexend et Atkinson Hyperlegible (licence OFL, depuis Google Fonts).

Il demande aussi les mots à ne jamais publier.

La voix demande une connexion Internet (Edge TTS, gratuit, sans clé). `./lecon controle` et `--silent`
fonctionnent hors ligne.

## Utilisation

Ouvrez Claude Code dans le dossier et demandez, par exemple :

> fais une vidéo sur la configuration électronique, niveau 2nde

> fais une vidéo sur le prétérit en 4e, il confond toujours *did* et *was*

> j'ai mis des photos de sa leçon dans inbox, traite-les

En mode photos, Claude regroupe les photos par leçon, déduit la matière, le niveau et le périmètre, et
transcrit le cahier. Le parent valide le tout en une seule fois.

### Commandes

Toutes les commandes passent par `./lecon` (Linux, macOS, Git Bash) ou `lecon` (Windows).

```bash
./lecon list                                    # leçons, statut, contenu d'inbox/
./lecon new 5e/maths/fractions-addition "Additionner des fractions"
./lecon ranger 5e/maths/fractions-addition inbox/IMG_1234.HEIC   # → sources/ (HEIC converti en JPEG)
./lecon check 5e/maths/fractions-addition       # textes, repères, données perso, résultats, prononciation
./lecon controle 5e/maths/fractions-addition    # rendu rapide muet + planches dans build/…/planches/
./lecon render 5e/maths/fractions-addition      # vidéo finale → output/5e/maths/fractions-addition.mp4
./lecon render 5e/maths/fractions-addition -ql --scenes 02_notion   # une scène, rapide
./lecon progress                                # dans un autre terminal, à laisser ouvert : chaque rendu y apparaît avec sa barre
./lecon fiche 5e/maths/fractions-addition       # fiche → output/5e/maths/fractions-addition.pdf
./lecon say "On dit [en]Good morning[/en] le matin."                # essai de voix
./lecon say --lecon 2nde/physique-chimie/configuration-electronique "l'ion Cl moins"
./lecon preview PreviewRecap                    # image fixe d'un composant partagé
```

Les scènes sont rendues en parallèle (`--jobs N` pour limiter). `./lecon progress` affiche l'avancement de chaque rendu
en cours, même lancé par Claude ou dans un autre terminal : barre, scènes terminées, temps restant estimé.
La sortie de manim est dans `build/<leçon>/<voix|muet>/logs/`. Comptez environ 2 minutes pour une vidéo de
5 minutes sur une machine à 8 cœurs.

## Écrire une scène

Les textes ne sont jamais écrits dans le code : ils sont dans `textes.yaml`, recopiés du script validé. Un
repère `[#nom]` marque le mot sur lequel une animation doit démarrer. La voix ne le lit pas.

```yaml
# textes.yaml de la leçon
fractions:
  vo_01: "On partage une tablette de chocolat [#parts]en quatre parts égales, et [#prend]on en prend trois."
```

```python
# scenes/02_fractions.py
with self.voiceover(text=t("fractions.vo_01")):
    self.wait_until_bookmark("parts")
    self.play(FadeIn(bar), run_time=0.8)                                # la tablette, sur « en quatre parts »
    self.wait_until_bookmark("prend")
    self.play(LaggedStart(*bar.fill(3), lag_ratio=0.4), run_time=1.4)   # les parts, sur « on en prend trois »
```

Le moteur connaît l'instant où chaque mot est prononcé : Edge TTS le fournit. Il insère un silence entre deux
phrases et après chaque réplique. `[pause]` ou `[pause 1.5]` ajoute un silence voulu.

### Voix et prononciation

Trois services de voix, réglés dans `shared/config.yaml` (`service`) ou pour une seule commande avec
`--service` :

| Service | Coût | Points forts | Limites |
|---|---|---|---|
| `edge` (défaut) | gratuit, sans clé, résultats parfois décevants | instant exact de chaque mot (synchronisation précise) | aucun réglage fin : pas de balise de langue, de pause ni de phonétique ; corrections par règles de prononciation |
| `gcloud` (conseillé) | payant au caractère, large quota gratuit mensuel (Google Cloud) | voix naturelle (Erinome, Chirp 3 HD), langue imposée, une requête par phrase : chaque morceau démarre à un instant exact, silences réglés au centième | projet Google Cloud et clé JSON de compte de service |
| `gemini` | payant (Google AI Studio) | consigne de lecture en langage naturel (accent, débit, pause après « A B », « plus » dit « pluss »), langue imposée | instants des mots estimés ; quota de 50 (Pro) ou 100 (Flash) requêtes par jour au palier 1 : moins d'une vidéo par jour |

> [!WARNING]
> **La voix gratuite (Edge) est parfois décevante.** Elle convient pour démarrer, mais attendez-vous à des défauts.
>
> - **Changement de langue :** une voix « multilingue » est passée au russe au milieu d'une phrase pleine de
>   lettres (« k plus k prime »). Le projet utilise donc une voix uniquement française.
> - **Mauvaises lectures :** « plus » se dit « plu » dans une addition, « tous les » se dit « touss ». Il faut les
>   corriger à la main, règle par règle.
> - **Pauses approximatives :** la pause après un nom de point (« A B ») est obtenue en découpant la phrase. Elle
>   reste un peu longue, et l'intonation retombe à chaque coupure.
>
> Edge n'accepte aucun réglage fin : pas de langue imposée, pas de pause ni de phonétique.
>
> **On obtient de meilleurs résultats avec les voix de Google.** Le choix conseillé est **Google Cloud
> Text-to-Speech** (`gcloud`) : voix naturelle, langue imposée, pauses exactes, et un quota gratuit mensuel large.
> Gemini (AI Studio) donne une très belle lecture, mais son quota journalier (50 à 100 requêtes) ne permet pas
> de faire une vidéo par jour.

Pour utiliser Google Cloud (conseillé) :

1. Dans la console Google Cloud, créez un projet avec la facturation activée. Le quota gratuit mensuel suffit
   pour de nombreuses vidéos.
2. Activez l'API **Cloud Text-to-Speech**.
3. Créez un compte de service et sa clé JSON. Rangez le fichier **hors du projet**, par exemple dans
   `~/.config/lecons-video/gcloud-tts.json`.
4. Ajoutez `GOOGLE_APPLICATION_CREDENTIALS=<chemin du fichier JSON>` dans `local.env`. Une clé d'API simple marche
   aussi : `GOOGLE_TTS_API_KEY=…`.
5. `./lecon setup --check` confirme que la clé est présente, sans l'afficher.
6. Rendez la vidéo : `./lecon render <leçon> --service gcloud`, qui écrit `<slug>_gcloud.mp4`. Pour l'adopter
   partout, mettez `service: gcloud` dans `shared/config.yaml`.

La voix (`fr-FR-Chirp3-HD-Erinome`) et le découpage se règlent dans `shared/config.yaml`, section `gcloud`. Le
découpage `phrase` (par défaut) envoie une requête par phrase et retire les bords de silence de chaque morceau :
les pauses sont alors exactement celles de la configuration. Le découpage `passage` envoie une requête par
réplique en SSML, avec un repère par mot : il ne marche qu'avec les voix Neural2 et WaveNet, car les voix
Chirp 3 HD ignorent les repères.

Pour essayer Gemini :

1. Créez une clé dans Google AI Studio, sur un projet avec facturation (au palier gratuit, Google peut
   réutiliser les textes envoyés).
2. Ajoutez la ligne `GEMINI_API_KEY=…` dans `local.env`, qui n'est pas versionné.
3. `./lecon setup --check` confirme que la clé est présente, sans l'afficher.
4. Écoutez un extrait, puis rendez la vidéo :

```bash
./lecon say --service gemini --lecon 2nde/maths/calcul-vectoriel "Le vecteur A B plus le vecteur B C égale le vecteur A C."
./lecon render 2nde/maths/calcul-vectoriel --service gemini     # → output/…/calcul-vectoriel_gemini.mp4
```

La vidéo d'essai porte le suffixe `_gemini` : celle de référence n'est pas écrasée. Pour l'adopter partout,
mettez `service: gemini` dans `shared/config.yaml`. Le modèle (Flash), la voix (Erinome) et la consigne de lecture
sont dans la section `gemini` du même fichier.

Voix Edge : FR `fr-FR-DeniseNeural` (une voix uniquement française : les voix « multilingues » changeaient de
langue sur les phrases pleines de lettres), EN `en-GB-SoniaNeural`, ES, DE et IT prévus.

- Silences : entre deux phrases, après chaque réplique, et après un nom de point ou de vecteur suivi d'un mot
  (section `pauses` de `shared/config.yaml`). `[pause]` ou `[pause 1.5]` ajoute un silence voulu.
- `shared/pronunciation.yaml` : règles pour toutes les leçons (`PGCD` → « P G C D », « si et seulement si »,
  « tous les » dit « tou »).
- `<leçon>/prononciation.yaml` : règles d'une leçon, qui complètent ou remplacent les règles communes. Par
  exemple, en chimie, `Cl: "C L"`, alors qu'ailleurs « cl » reste « centilitre ». Une règle peut aussi être une
  expression régulière (`patterns`) quand le cas dépend du contexte : « plus » dit « plusse » dans une addition,
  mais pas dans « deux fois plus long ».
- `./lecon check` liste les sigles, symboles et signes qu'aucune règle ne couvre encore.

## Organisation du dépôt

```
lecon.py, lecon, lecon.cmd     commande unique, multi-OS
shared/
  theme.py                     charte « tableau clair » : couleurs, tailles, police
  textes.py, textes.yaml       textes communs + fusion avec ceux de la leçon
  voice.py, config.yaml        voix off : langues, pauses, instants des mots, prononciation
  referentiel.yaml             niveaux, matières (et leur couleur), statuts
  components/                  composants Manim réutilisables : encadrés, compte à rebours,
                               fractions, tableau de numération, configurations électroniques…
  fiche/                       gabarit HTML/CSS de la fiche PDF
  tools/                       contrôles, assemblage MP4 + chapitres, planches, aperçus
lecons/
  _modele/                     squelette copié par « lecon new »
  <niveau>/<matiere>/<slug>/
    lecon.yaml                 fiche : matière, niveau, périmètre, objectif, statut
    PROMPT.md                  script sourcé (📘 📋 💡), validé par le parent
    textes.yaml                narration et textes à l'écran
    prononciation.yaml         règles de prononciation propres à la leçon (facultatif)
    donnees.py                 résultats vérifiés par assert (facultatif)
    scenes/, video.yaml        une scène par chapitre
    fiche.yaml, fiche_figures.py   fiche PDF
    NOTES.md                   décisions, pièges, retours
.claude/skills/lecon-video/    la méthode, que Claude suit à chaque leçon
```

Ne sont pas versionnés : les leçons (sauf `_modele` et le mode d'emploi, `lecons/tous/methodologie/mode-emploi`),
`inbox/`, `build/`, `output/` et `local.env`. Le champ `publier` de `lecon.yaml` copie les rendus du mode
d'emploi dans `docs/`.

## Crédits

- [Manim Community](https://www.manim.community/) (MIT) et
  [manim-voiceover](https://github.com/ManimCommunity/manim-voiceover) (MIT) : animation et voix off ;
- [edge-tts](https://github.com/rany2/edge-tts) (LGPL-3.0) : voix neuronales Microsoft Edge ;
- [Lexend](https://www.lexend.com/) et
  [Atkinson Hyperlegible](https://www.brailleinstitute.org/freefont/) (SIL OFL 1.1) : polices ;
- [Playwright](https://playwright.dev/) (Apache-2.0) : rendu des fiches PDF.

## Licence

[MIT](LICENSE) pour le moteur. Les leçons produites restent sur votre poste et ne font pas partie du dépôt.
