"""Contrôles d'une leçon (hors rendu) :

1. ``lecon.yaml`` et ``video.yaml`` valides (niveau, matière, statut, scènes existantes) ;
2. aucun texte en dur dans ``scenes/`` (chaîne contenant des lettres et qui n'est pas une clé ; les chaînes sans
   lettre comme « + », « = », « 3 » sont permises) ;
3. toutes les clés citées par ``t("…")`` existent : leçon dans la fusion shared + leçon, ``shared/`` dans les
   seuls textes partagés ; une clé ``chapitre.<fichier>`` par scène de ``video.yaml`` ; chaque repère attendu
   (``wait_until_bookmark("x")`` / ``self.until("x")``) existe (``[#x]``) dans une narration citée par la scène ;
4. ni LaTeX (Tex / MathTex), ni image matricielle chargée (ImageMobject, .jpg, .png, ``sources/``) ;
5. découplage : aucun ``import donnees`` / ``import illustration`` dans ``shared/`` ;
6. ``donnees.py`` de la leçon (s'il existe) s'importe : ses ``assert`` vérifient les résultats des exercices ;
7. données personnelles : aucun des mots de ``PRIVE`` (local.env, non versionné) dans les fichiers versionnés
   de la leçon ;
   Repères : chaque ``wait_until_bookmark("x")`` / ``self.until("x")`` d'une scène correspond à un ``[#x]`` d'une
   narration citée par la scène.
8. prononciation (avertissement, n'échoue pas) : sigles, symboles (Cl, Na…), chiffres collés à des lettres ou
   signes restant dans une narration après application des règles de prononciation.

    python shared/tools/check_content.py <dossier de la leçon>

Code retour ≠ 0 en cas d'échec.
"""
from __future__ import annotations

import ast
import importlib
import os
import re
import sys
from pathlib import Path

SHARED = Path(__file__).resolve().parents[1]
ROOT = SHARED.parent
for p in (SHARED, SHARED / "tools"):
    if str(p) not in sys.path:
        sys.path.insert(0, str(p))

KEYLIKE = re.compile(r"^[a-z0-9_.]+$")
LETTER = re.compile(r"[^\W\d_]")
T_CALL = re.compile(r"""\bt\(\s*["']([a-z0-9_.]+)["']""")
FORBIDDEN = re.compile(r"\bMathTex\b|\bTex\(|\bImageMobject\b|\.jpe?g\b|\.png\b|\.heic\b|sources/")
LECON_IMPORT = re.compile(r"^\s*(?:from|import)\s+(?:donnees|illustration)\b", re.M)
VERSIONED = ("*.md", "*.yaml", "*.py", "scenes/*.py")
# Prononciation : deux lettres dont une majuscule (Cl, Na…), sigle (ADN), chiffre collé à des lettres (1s2, 3cm), signe.
RISKY = re.compile(r"\b[A-ZÀ-Ý][a-zà-ÿ]\b(?!')|\b[A-Z]{2,}\b|\b\d+[A-Za-z]\w*|[+=/%²³⁺⁻−]")
COMMON = {"Il", "Le", "La", "Un", "On", "Ce", "Ça", "En", "Au", "Du", "De", "Je", "Tu", "Ni", "Si", "Ou", "Où", "Et",
          "Ma", "Ta", "Sa", "Ne", "Me", "Te", "Se", "Ils", "Qu", "Oh", "Ah", "Eh", "Va", "Vu", "Dé"}
LANG_SPANS = re.compile(r"\[([a-z]{2})\].*?\[/\1\]|\[pause[^\]]*\]|\[#[a-z0-9_]+\]", re.S)
MARK = re.compile(r"\[#([a-z0-9_]+)\]")
WAIT_MARK = re.compile(r"""(?:wait_until_bookmark|until)\(\s*["']([a-z0-9_]+)["']""")


def rel(path: Path) -> str:
    try:
        return str(path.relative_to(ROOT))
    except ValueError:
        return str(path)


def docstrings(tree) -> set[int]:
    ids = set()
    for node in ast.walk(tree):
        if isinstance(node, (ast.Module, ast.ClassDef, ast.FunctionDef)) and node.body:
            first = node.body[0]
            if isinstance(first, ast.Expr) and isinstance(first.value, ast.Constant):
                ids.add(id(first.value))
    return ids


def read_local() -> dict:
    data, path = {}, ROOT / "local.env"
    if path.exists():
        for line in path.read_text(encoding="utf-8").splitlines():
            m = re.match(r'\s*([A-Z_]+)\s*=\s*"?(.*?)"?\s*$', line)
            if m and not line.lstrip().startswith("#"):
                data[m.group(1)] = m.group(2)
    return data


def main(argv: list[str]) -> int:
    from manifest import ManifestError, load_lecon, load_video, resolve

    if len(argv) != 2:
        print(__doc__)
        return 2
    ld = resolve(argv[1])
    os.environ["LECON_DIR"] = str(ld)
    errors: list[str] = []
    try:
        load_lecon(ld)
        entries = load_video(ld)
    except ManifestError as exc:
        print(f"check [{rel(ld)}] : ÉCHEC\n  - {exc}")
        return 1

    from textes import load

    load.cache_clear()
    try:
        merged, shared_only = load(True), load(False)
    except (KeyError, FileNotFoundError) as exc:
        print(f"check [{rel(ld)}] : ÉCHEC\n  - {exc}")
        return 1

    scenes = sorted((ld / "scenes").glob("*.py"))
    lecon_py = sorted(ld.glob("*.py"))
    shared_py = sorted(p for p in SHARED.rglob("*.py") if "__pycache__" not in p.parts)
    components = sorted((SHARED / "components").glob("*.py"))

    # 2. texte en dur
    for path in scenes:
        tree = ast.parse(path.read_text(encoding="utf-8"))
        skip = docstrings(tree)
        for node in ast.walk(tree):
            if isinstance(node, ast.Constant) and isinstance(node.value, str) and id(node) not in skip:
                v = node.value
                if LETTER.search(v) and not KEYLIKE.match(v):
                    errors.append(f"{rel(path)}:{node.lineno} texte en dur (le mettre dans textes.yaml) : {v!r}")

    # 3. clés
    for paths, table, scope in ((scenes + lecon_py, merged, "shared + leçon"),
                                ([p for p in shared_py if p.parent.name != "tools" or p.name == "previews.py"],
                                 shared_only, "shared seul")):
        for path in paths:
            for m in T_CALL.finditer(path.read_text(encoding="utf-8")):
                if m.group(1) not in table:
                    errors.append(f"{rel(path)} clé inconnue ({scope}) : {m.group(1)}")
    for e in entries:
        key = f"chapitre.{e.split(':')[0]}"
        if key not in merged:
            errors.append(f"textes.yaml : clé de chapitre manquante {key}")

    # 3 bis. repères de synchronisation : chaque repère attendu par une scène existe dans une narration qu'elle cite
    for path in scenes:
        text = path.read_text(encoding="utf-8")
        marks = set()
        for key in T_CALL.findall(text):
            value = merged.get(key)
            if isinstance(value, str):
                found = MARK.findall(value)
                if len(found) != len(set(found)):
                    errors.append(f"textes.yaml {key} : repère en double {found}")
                marks.update(found)
        for m in WAIT_MARK.finditer(text):
            if m.group(1) not in marks:
                errors.append(f"{rel(path)}:{text[:m.start()].count(chr(10)) + 1} repère [#{m.group(1)}] absent "
                              f"des narrations citées par la scène")

    # 4. interdits
    for path in scenes + lecon_py + components:
        for i, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
            if FORBIDDEN.search(line) and not line.lstrip().startswith("#"):
                errors.append(f"{rel(path)}:{i} interdit (LaTeX ou image) : {line.strip()}")

    # 5. découplage
    for path in shared_py:
        text = path.read_text(encoding="utf-8")
        for m in LECON_IMPORT.finditer(text):
            errors.append(f"{rel(path)}:{text[:m.start()].count(chr(10)) + 1} shared/ ne doit pas importer un "
                          f"module de leçon : {m.group(0).strip()}")

    # 6. donnees.py
    if (ld / "donnees.py").exists():
        sys.path.insert(0, str(ld))
        try:
            sys.modules.pop("donnees", None)
            importlib.import_module("donnees")
        except AssertionError as exc:
            errors.append(f"{rel(ld / 'donnees.py')} : assert en échec ({exc or 'voir la trace'})")
        except Exception as exc:  # noqa: BLE001
            errors.append(f"{rel(ld / 'donnees.py')} : import impossible ({type(exc).__name__}: {exc})")

    # 7. données personnelles
    words = [w.strip() for w in read_local().get("PRIVE", "").split(",") if len(w.strip()) >= 3]
    if words:
        pattern = re.compile(r"\b(" + "|".join(re.escape(w) for w in words) + r")\b", re.I)
        for glob in VERSIONED:
            for path in ld.glob(glob):
                for i, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
                    m = pattern.search(line)
                    if m:
                        errors.append(f"{rel(path)}:{i} donnée personnelle (PRIVE de local.env) : {m.group(0)!r}")

    # 8. prononciation (avertissement) : sigles, symboles chimiques, unités, signes lus tels quels par la voix
    from voice import pronounce

    warnings: list[str] = []
    for key, value in merged.items():
        if not key.split(".")[-1].startswith("vo_") or key not in merged or isinstance(value, list):
            continue
        spoken = pronounce(LANG_SPANS.sub(" ", str(value)), "fr")
        risky = sorted({m.group(0) for m in RISKY.finditer(spoken)} - COMMON)
        if risky:
            warnings.append(f"{key} : {', '.join(risky)}")
    if warnings:
        print(f"check [{rel(ld)}] : prononciation à vérifier (sigle, symbole, unité ou signe lu tel quel ; ajouter "
              f"une règle dans {rel(ld / 'prononciation.yaml')} ou écrire la narration en toutes lettres) :")
        print("\n".join(f"  ? {w}" for w in warnings))

    if errors:
        print(f"check [{rel(ld)}] : ÉCHEC")
        print("\n".join(f"  - {e}" for e in errors))
        return 1
    print(f"check [{rel(ld)}] : OK ({len(entries)} scènes, {len(merged) - len(shared_only)} textes)"
          + ("" if words else " — PRIVE non renseigné dans local.env : contrôle des données personnelles sauté"))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
