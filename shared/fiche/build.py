"""Fiche de révision PDF d'une leçon (A4 paysage) : page 1 « À retenir », page 2 carte mentale.

    python shared/fiche/build.py <dossier de la leçon> <sortie.pdf> [<dossier des aperçus PNG>]

Contenu : ``<leçon>/fiche.yaml`` (tiré du script validé, aucun fait nouveau) :

    retenir:                 # page 1, colonne de gauche : points numérotés
      - "Texte avec **mots clés** et exposants 1s^2, Na^+, Mg^2+, Cl^−."
    cartes:                  # page 1, colonne de droite : encadrés
      - {titre: "…", figure: nom, legende: "…", couleur: "#…"}   # figure = fonction de fiche_figures.py (SVG)
      - {astuce: "…"}
    carte_mentale:           # page 2
      centre: "…"
      branches:              # 3 à 6 branches
        - {titre: "…", couleur: "#…", items: ["…", "…"]}

Mise en forme du texte : ``**gras**``, exposant ``^2``, ``^2+``, ``^−`` (chiffres et signes après ^),
fraction empilée ``{3/4}``, vecteur ``>AB`` (flèche au-dessus, sans espace après ``>`` ; « k > 0 » reste une
comparaison).
Rendu HTML/CSS (``fiche.css``) imprimé en PDF par Chromium (Playwright).
"""
from __future__ import annotations

import html
import importlib
import re
import sys
from pathlib import Path

import yaml

FICHE = Path(__file__).resolve().parent
SHARED = FICHE.parent
sys.path.insert(0, str(SHARED))

SUP = re.compile(r"\^([0-9]*[+\-−]?)")
BOLD = re.compile(r"\*\*(.+?)\*\*")
FRAC = re.compile(r"\{(\d[\d\s]*)/(\d[\d\s]*)\}")
VEC = re.compile(r"&gt;([A-Za-z0-9']+)")
# expression vectorielle (« AB⃗ + BC⃗ = AC⃗ ») : gardée sur une ligne (les vecteurs sont des inline-block, entre
# lesquels le navigateur couperait même avec des espaces insécables)
_TOK = r'(?:[\w(−‖-]*<span class="vec">[^<]*</span>[\w)‖]*|[\w()‖−-]+)'
EXPR = re.compile(rf'{_TOK}(?:(?: |&nbsp;)(?:=|\+|≠)(?: |&nbsp;){_TOK})+')

# Emplacements des branches de la carte mentale (centre de la carte, en % de la zone), selon leur nombre
SLOTS = {
    3: [(19, 28), (81, 28), (50, 84)],
    4: [(19, 25), (81, 25), (19, 76), (81, 76)],
    5: [(18, 21), (82, 21), (16, 72), (84, 72), (50, 85)],
    6: [(17, 22), (50, 14), (83, 22), (17, 76), (50, 87), (83, 76)],
}


def fmt(text: str) -> str:
    """Texte → HTML : échappement, **gras**, exposants ^…, espaces insécables avant ? ! : ;."""
    s = html.escape(str(text))
    s = BOLD.sub(r"<strong>\1</strong>", s)
    s = SUP.sub(lambda m: f"<sup>{m.group(1)}</sup>", s)
    s = FRAC.sub(lambda m: f'<span class="frac"><span>{m.group(1)}</span><span>{m.group(2)}</span></span>', s)
    s = VEC.sub(r'<span class="vec">\1</span>', s)
    s = EXPR.sub(lambda m: f'<span class="nw">{m.group(0)}</span>' if 'class="vec"' in m.group(0) else m.group(0), s)
    s = re.sub(r"(</sup>) (?=\d[a-z])", r"\1&nbsp;", s)
    s = re.sub(r"(?<=[\d)]) ([=≠<>]) (?=[\d(])", r"&nbsp;\1&nbsp;", s)  # « 3,50 = 3,5 » sur une seule ligne  # « 1s² 2s² 2p⁶ » ne se coupe pas en fin de ligne
    return re.sub(r" ([?!:;»])", "&nbsp;\\1", s)


def load(ld: Path) -> tuple[dict, dict, dict]:
    with open(ld / "lecon.yaml", encoding="utf-8") as f:
        lecon = yaml.safe_load(f)
    with open(ld / "fiche.yaml", encoding="utf-8") as f:
        fiche = yaml.safe_load(f)
    with open(SHARED / "referentiel.yaml", encoding="utf-8") as f:
        ref = yaml.safe_load(f)
    return lecon, fiche, ref


def header(lecon: dict, ref: dict, kind: str) -> str:
    m = ref["matieres"][lecon["matiere"]]
    return f"""
<header>
  <div class="head-left">
    <div class="tags"><span class="chip">{fmt(m['libelle'])}</span>
      <span class="level">{fmt(ref['niveaux'][lecon['niveau']])}</span></div>
    <h1>{fmt(lecon['titre'])}</h1>
    <div class="rule"></div>
  </div>
  <div class="kind">{fmt(kind)}</div>
</header>"""


def footer(lecon: dict, ref: dict, n: int, total: int) -> str:
    m = ref["matieres"][lecon["matiere"]]["libelle"]
    return (f"<footer><span>Fiche de révision · {fmt(ref['niveaux'][lecon['niveau']])} · {fmt(m)}</span>"
            f"<span>{n} / {total}</span></footer>")


def page_retenir(lecon, fiche, ref, figures) -> str:
    points = "".join(f'<div class="point"><div class="num">{i}</div><div>{fmt(p)}</div></div>'
                     for i, p in enumerate(fiche["retenir"], 1))
    cards = []
    for c in fiche.get("cartes", []):
        if "astuce" in c:
            cards.append(f'<div class="astuce"><b>Astuce&nbsp;:</b> {fmt(c["astuce"])}</div>')
            continue
        svg = getattr(figures, c["figure"])() if c.get("figure") else ""
        legend = f'<div class="legend">{fmt(c["legende"])}</div>' if c.get("legende") else ""
        color = f' style="--c:{c["couleur"]}"' if c.get("couleur") else ""
        cards.append(f'<div class="card"{color}><h3><span class="dot"></span>{fmt(c["titre"])}</h3>{svg}{legend}</div>')
    return f"""
<section class="page">
  {header(lecon, ref, "À retenir")}
  <div class="retenir">
    <div class="points"><div class="section-title">L'essentiel en {len(fiche['retenir'])} points</div>{points}</div>
    <div class="side">{''.join(cards)}</div>
  </div>
  {footer(lecon, ref, 1, 2)}
</section>"""


def page_carte(lecon, fiche, ref) -> str:
    cm = fiche["carte_mentale"]
    branches = cm["branches"]
    slots = SLOTS[len(branches)]
    cx, cy = 50, 50
    links, cards = [], []
    for i, (b, (x, y)) in enumerate(zip(branches, slots), 1):
        mx = (cx + x) / 2
        links.append(f'<path d="M {cx} {cy} C {mx} {cy}, {mx} {y}, {x} {y}" stroke="{b["couleur"]}"/>')
        items = "".join(f"<li>{fmt(it)}</li>" for it in b["items"])
        cards.append(f'<div class="branch" style="left:{x}%;top:{y}%;--c:{b["couleur"]}">'
                     f'<h4><span class="n">{i}</span>{fmt(b["titre"])}</h4><ul>{items}</ul></div>')
    return f"""
<section class="page">
  {header(lecon, ref, "Carte mentale")}
  <div class="mindmap">
    <svg class="links" viewBox="0 0 100 100" preserveAspectRatio="none">{''.join(links)}</svg>
    <div class="center" style="left:{cx}%;top:{cy}%">{fmt(cm['centre'])}</div>
    {''.join(cards)}
  </div>
  {footer(lecon, ref, 2, 2)}
</section>"""


def build_html(ld: Path) -> str:
    lecon, fiche, ref = load(ld)
    sys.path.insert(0, str(ld))
    figures = importlib.import_module("fiche_figures") if (ld / "fiche_figures.py").exists() else None
    color = ref["matieres"][lecon["matiere"]]["couleur"]
    css = (FICHE / "fiche.css").read_text(encoding="utf-8")
    return f"""<!doctype html><html lang="fr"><head><meta charset="utf-8">
<title>{fmt(lecon['titre'])}</title><style>{css}</style>
<style>:root {{ --matiere: {color}; }}</style></head><body>
{page_retenir(lecon, fiche, ref, figures)}
{page_carte(lecon, fiche, ref)}
</body></html>"""


def main(argv: list[str]) -> int:
    if len(argv) < 3:
        print(__doc__)
        return 2
    ld, out = Path(argv[1]).resolve(), Path(argv[2]).resolve()
    previews = Path(argv[3]).resolve() if len(argv) > 3 else None
    doc = build_html(ld)
    out.parent.mkdir(parents=True, exist_ok=True)
    if previews:
        previews.mkdir(parents=True, exist_ok=True)
        (previews / "fiche.html").write_text(doc, encoding="utf-8")
    from playwright.sync_api import sync_playwright

    with sync_playwright() as p:
        browser = p.chromium.launch()
        page = browser.new_page(viewport={"width": 1123, "height": 794}, device_scale_factor=2)
        page.set_content(doc, wait_until="networkidle")
        page.evaluate("document.fonts.ready")
        page.pdf(path=str(out), format="A4", landscape=True, print_background=True,
                 margin={"top": "0", "right": "0", "bottom": "0", "left": "0"})
        if previews:
            previews.mkdir(parents=True, exist_ok=True)
            for i, el in enumerate(page.query_selector_all(".page"), 1):
                el.screenshot(path=str(previews / f"fiche-page-{i}.png"))
        browser.close()
    print(f"{out}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
