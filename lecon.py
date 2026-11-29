#!/usr/bin/env python3
"""Outil du projet « leçons en vidéo » — identique sous Linux, macOS et Windows.

    lecon setup [--check] [--prive "mot1,mot2"]       prépare / vérifie le poste
    lecon new <niveau>/<matiere>/<slug> ["Titre"]      nouvelle leçon depuis lecons/_modele
    lecon list                                         leçons existantes et leur statut ; contenu d'inbox/
    lecon ranger <leçon> <fichier…>                    déplace des sources (photos, PDF) dans <leçon>/sources/
    lecon check <leçon>                                contrôles (fiche, textes, données personnelles…)
    lecon controle <leçon>                             rendu rapide muet + planches d'images et planches synchro
                                                       (voix / écran) par scène (contrôle visuel)
    lecon progress [--once]                            tableau de bord des rendus (autre terminal, à laisser ouvert)
    --service edge|gcloud|gemini|silent  (option de render, controle, say) : voix de cette commande seulement
    lecon render <leçon> [-ql|-qm|-qh] [--silent] [--scenes a,b] [--jobs N]   rendu (défaut -qh = 1080p30)
    lecon fiche <leçon>                                fiche de révision PDF (À retenir + carte mentale)
    lecon preview <Classe>                             image fixe d'un composant (shared/tools/previews.py)
    lecon say "texte" [--lecon L] [--voice NOM] [--no-play]
                                                       essai de voix ([en]…[/en], [pause] ; --lecon : avec les
                                                       règles de prononciation de la leçon L)

<leçon> : « 5e/maths/fractions-addition » (chemin sous lecons/).
Lanceurs : ./lecon … (Linux, macOS, Git Bash)  ·  lecon … (Windows, cmd ou PowerShell)  ·  python lecon.py …

render : vidéo finale output/<niveau>/<matiere>/<slug>.mp4 : carton d'ouverture (3 s) + scènes de video.yaml,
         un chapitre par scène (clé chapitre.<fichier>), une piste son en français, pas de sous-titres.
         Intermédiaires dans build/. --silent : voix silencieuse de durée estimée (pas de réseau) ;
         --scenes : sous-ensemble (sortie suffixée, sans carton). Scènes rendues en parallèle
         (--jobs N pour limiter ; défaut : un cœur par scène, un cœur laissé libre, 8 au plus).
"""
from __future__ import annotations

import json
import os
import platform
import re
import shutil
import subprocess
import sys
import urllib.request
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parent
SYSTEM = platform.system()  # Linux | Darwin | Windows
WIN = SYSTEM == "Windows"
VENV = ROOT / ".venv"
VENV_PY = VENV / ("Scripts/python.exe" if WIN else "bin/python")
FFMPEG_DIR = VENV / "ffmpeg"  # copie du ffmpeg d'imageio-ffmpeg (pydub la cherche dans le PATH)
LOCAL_ENV = ROOT / "local.env"
LECONS = ROOT / "lecons"
INBOX = ROOT / "inbox"
PACKAGES = ["manim", "manim-voiceover[gtts]", "edge-tts", "pyyaml", "imageio-ffmpeg", "pillow", "pillow-heif", "playwright",
            "google-auth", "requests"]
MODULES = {"edge-tts": "edge_tts", "pillow": "PIL", "pillow-heif": "pillow_heif", "playwright": "playwright",
           "google-auth": "google.auth", "requests": "requests"}  # vérifiés dans un venv existant
QUALITIES = {  # option → (arguments manim, dossier de sortie manim)
    "-ql": (["-ql"], "480p15"),
    "-qm": (["-qm"], "720p30"),
    "-qh": (["-qh", "--fps", "30"], "1080p30"),  # 1080p30 : le 60 i/s double le calcul sans rien apporter ici
}
SOURCE_EXT = {".jpg", ".jpeg", ".png", ".heic", ".heif", ".webp", ".pdf"}
SOX_NOISE = re.compile(r"SoX|sox|^\s*$|^\s*here:\s*$|proceed|- - -|path variables|should\) have|If you do")

for stream in (sys.stdout, sys.stderr):  # consoles Windows en cp1252 : pas de plantage sur ✔ ou les accents
    try:
        stream.reconfigure(encoding="utf-8", errors="replace")
    except Exception:
        pass


# ── utilitaires ────────────────────────────────────────────────────────────────
class Report:
    def __init__(self):
        self.fails = 0

    def ok(self, msg):
        print(f"  ✔ {msg}")

    def warn(self, msg):
        print(f"  ⚠ {msg}")

    def fail(self, msg):
        print(f"  ✖ {msg}")
        self.fails += 1


def read_local() -> dict:
    data = {}
    if LOCAL_ENV.exists():
        for line in LOCAL_ENV.read_text(encoding="utf-8").splitlines():
            m = re.match(r'\s*([A-Z_]+)\s*=\s*"?(.*?)"?\s*$', line)
            if m and not line.lstrip().startswith("#"):
                data[m.group(1)] = m.group(2)
    return data


def write_local(data: dict) -> None:
    lines = ["# Réglages propres à ce poste (écrit par « lecon setup », non versionné)",
             "# PRIVE : mots à ne jamais écrire dans un fichier versionné (prénom, nom, établissement…), séparés par des virgules"]
    lines += [f'{k}="{v}"' for k, v in data.items()]
    LOCAL_ENV.write_text("\n".join(lines) + "\n", encoding="utf-8")


def in_venv() -> bool:
    try:  # sys.prefix, pas sys.executable : le python du venv peut être un lien vers celui du système
        return VENV_PY.exists() and Path(sys.prefix).resolve() == VENV.resolve()
    except OSError:
        return False


def reexec_in_venv(argv: list[str]) -> None:
    """Les commandes qui utilisent manim ou yaml ont besoin du venv : relance avec son Python."""
    if in_venv():
        return
    if not VENV_PY.exists():
        sys.exit("Pas de venv : lance d'abord « lecon setup ».")
    sys.exit(subprocess.call([str(VENV_PY), str(ROOT / "lecon.py"), *argv]))


def ask(question: str) -> bool:
    return input(f"  → {question} [o/N] ").strip().lower().startswith(("o", "y"))


def tools_path() -> None:
    for p in (ROOT / "shared", ROOT / "shared" / "tools"):
        if str(p) not in sys.path:
            sys.path.insert(0, str(p))


def base_env(lecon_dir: Path | None = None) -> dict:
    env = {**os.environ, "PYTHONWARNINGS": "ignore", "PYTHONIOENCODING": "utf-8",
           "PYTHONPATH": os.pathsep.join([str(ROOT / "shared")] + ([str(lecon_dir)] if lecon_dir else [])
                                         + [os.environ.get("PYTHONPATH", "")]),
           "PATH": os.pathsep.join([str(FFMPEG_DIR), os.environ.get("PATH", "")])}
    env.pop("LECON_DIR", None)
    if lecon_dir:
        env["LECON_DIR"] = str(lecon_dir)
    return env


def run_filtered(cmd: list[str], env: dict) -> int:
    """Lance une commande en masquant l'avertissement SoX de manim-voiceover (inutile ici)."""
    proc = subprocess.Popen(cmd, cwd=ROOT, env=env, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True,
                            encoding="utf-8", errors="replace")
    muted = False  # avertissement « Some options were not used » de manim (sans effet), sur plusieurs lignes
    for line in proc.stdout:
        if "Some options were not" in line:
            muted = True
            continue
        if muted and line.startswith(" " * 20):
            continue
        muted = False
        if not SOX_NOISE.search(line):
            sys.stdout.write(line)
    return proc.wait()


# ── setup ──────────────────────────────────────────────────────────────────────
UV_VENV = ROOT / "build" / "_uv"  # mini-venv qui ne sert qu'à fournir uv (Python « externally managed », PEP 668)
UV_VENV_PY = UV_VENV / ("Scripts/python.exe" if WIN else "bin/python")


def find_uv() -> list[str] | None:
    if shutil.which("uv"):
        return ["uv"]
    for py in (sys.executable, str(UV_VENV_PY)):
        if Path(py).exists() and subprocess.call([py, "-m", "uv", "--version"],
                                                 stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL) == 0:
            return [py, "-m", "uv"]
    return None


def bootstrap_uv() -> list[str] | None:
    """uv absent : pip install --user uv, sinon (pip refusé, PEP 668) dans un mini-venv build/_uv."""
    print("  uv absent, tentative : pip install --user uv")
    if subprocess.call([sys.executable, "-m", "pip", "install", "--user", "--quiet", "uv"],
                       stderr=subprocess.DEVNULL) != 0:
        print(f"  pip --user refusé : installation de uv dans {UV_VENV.relative_to(ROOT).as_posix()}")
        if subprocess.call([sys.executable, "-m", "venv", str(UV_VENV)]) == 0:
            subprocess.call([str(UV_VENV_PY), "-m", "pip", "install", "--quiet", "uv"])
    return find_uv()


UV_HELP = {
    "Darwin": "brew install uv   (ou : curl -LsSf https://astral.sh/uv/install.sh | sh)",
    "Windows": "winget install astral-sh.uv   (ou : python -m pip install --user uv)",
    "Linux": "python3 -m pip install --user uv   (ou : curl -LsSf https://astral.sh/uv/install.sh | sh)",
}


def system_libs(r: Report) -> None:
    """pycairo n'a pas de paquet précompilé sous Linux ni macOS : cairo et pango doivent être installés."""
    if WIN:
        return
    hint = ("brew install cairo pango pkg-config" if SYSTEM == "Darwin"
            else "paquets cairo-devel pango-devel (Fedora/openSUSE) ou libcairo2-dev libpango1.0-dev (Debian/Ubuntu)")
    if not shutil.which("pkg-config"):
        r.warn(f"pkg-config absent : impossible de vérifier cairo/pango ; si l'installation de manim échoue : {hint}")
        return
    missing = [lib for lib in ("cairo", "pangocairo") if subprocess.call(["pkg-config", "--exists", lib]) != 0]
    if missing:
        r.warn(f"{', '.join(missing)} introuvable(s) : {hint}")


def ensure_venv(r: Report, check: bool, interactive: bool) -> bool:
    if VENV_PY.exists():
        return True
    if check or (interactive and not ask("Créer le venv (.venv, Python 3.12 via uv) et installer manim ?")):
        r.fail("pas de venv : lancer « lecon setup »")
        return False
    uv = find_uv() or bootstrap_uv()
    if uv is None:
        r.fail(f"uv introuvable. Installe-le puis relance « lecon setup » : {UV_HELP.get(SYSTEM, UV_HELP['Linux'])}")
        return False
    if subprocess.call([*uv, "venv", "--python", "3.12", str(VENV)], cwd=ROOT) != 0 or \
            subprocess.call([*uv, "pip", "install", "--python", str(VENV_PY), *PACKAGES], cwd=ROOT) != 0:
        r.fail("création du venv ou installation des paquets impossible (voir les messages ci-dessus)")
        return False
    return True


def ensure_packages(r: Report, check: bool) -> None:
    def missing_now():
        return [pkg for pkg, mod in MODULES.items()
                if subprocess.call([str(VENV_PY), "-c", f"import {mod}"], stdout=subprocess.DEVNULL,
                                   stderr=subprocess.DEVNULL) != 0]

    missing = missing_now()
    if missing and not check:
        uv = find_uv()
        cmd = [*uv, "pip", "install", "--python", str(VENV_PY)] if uv else [str(VENV_PY), "-m", "pip", "install"]
        subprocess.call([*cmd, *missing], cwd=ROOT)
        missing = missing_now()
    if missing:
        r.fail(f"paquets manquants dans le venv : {', '.join(missing)} (lancer « lecon setup »)")
    else:
        r.ok("voix Edge TTS, lecture des photos (HEIC compris)")
        ensure_chromium(r, check)


CHROMIUM_TEST = ("from playwright.sync_api import sync_playwright\n"
                 "with sync_playwright() as p:\n    p.chromium.launch().close()")


def ensure_chromium(r: Report, check: bool) -> None:
    """Chromium de Playwright (fiches PDF) : téléchargé une fois dans le cache de l'utilisateur."""
    def ok() -> bool:
        return subprocess.call([str(VENV_PY), "-c", CHROMIUM_TEST], stdout=subprocess.DEVNULL,
                               stderr=subprocess.DEVNULL) == 0

    if not ok() and not check:
        print("  Téléchargement de Chromium pour les fiches PDF (une seule fois)…")
        subprocess.call([str(VENV_PY), "-m", "playwright", "install", "chromium"])
    if ok():
        r.ok("Chromium (fiches PDF)")
    else:
        r.fail("Chromium absent (fiches PDF) : relancer « lecon setup »"
               + ("" if WIN or SYSTEM == "Darwin" else " ; si le lancement échoue encore : "
                  "« .venv/bin/python -m playwright install-deps chromium » (droits administrateur)"))


def ensure_ffmpeg(r: Report, check: bool) -> None:
    exe = FFMPEG_DIR / ("ffmpeg.exe" if WIN else "ffmpeg")
    if not exe.exists() and not check:
        src = subprocess.run([str(VENV_PY), "-c", "import imageio_ffmpeg; print(imageio_ffmpeg.get_ffmpeg_exe())"],
                             capture_output=True, text=True).stdout.strip()
        if src:
            FFMPEG_DIR.mkdir(parents=True, exist_ok=True)
            shutil.copy2(src, exe)  # copie, pas de lien : survit au déplacement du dossier, marche sous Windows
            if not WIN:
                exe.chmod(0o755)
    if exe.exists() or shutil.which("ffmpeg"):
        r.ok("ffmpeg")
    else:
        r.fail("ffmpeg absent : relancer « lecon setup »")


# Polices de la charte (SIL Open Font License), téléchargées depuis le dépôt Google Fonts :
# Lexend (police principale : zéro sans barre, indispensable en maths) et Atkinson Hyperlegible (repli).
GF = "https://github.com/google/fonts/raw/main/ofl/"
FONTS = {
    "Lexend[wght]": GF + "lexend/Lexend%5Bwght%5D.ttf",
    "AtkinsonHyperlegible-Regular": GF + "atkinsonhyperlegible/AtkinsonHyperlegible-Regular.ttf",
    "AtkinsonHyperlegible-Bold": GF + "atkinsonhyperlegible/AtkinsonHyperlegible-Bold.ttf",
}
FONT_FILES = list(FONTS)


def user_font_dir() -> Path:
    if WIN:
        return Path(os.environ["LOCALAPPDATA"]) / "Microsoft/Windows/Fonts"
    if SYSTEM == "Darwin":
        return Path.home() / "Library/Fonts"
    return Path.home() / ".local/share/fonts/lecons"


def font_dirs() -> list[Path]:
    home = Path.home()
    if WIN:
        return [Path(os.environ.get("WINDIR", r"C:\Windows")) / "Fonts",
                Path(os.environ.get("LOCALAPPDATA", home / "AppData/Local")) / "Microsoft/Windows/Fonts"]
    if SYSTEM == "Darwin":
        return [home / "Library/Fonts", Path("/Library/Fonts")]
    return [home / ".local/share/fonts", home / ".fonts", Path("/usr/share/fonts"), Path("/usr/local/share/fonts")]


def missing_font_files() -> list[str]:
    present = set()
    for d in font_dirs():
        if d.is_dir():
            try:
                present |= {p.stem for p in d.rglob("*.ttf")}
            except OSError:
                pass
    return [f for f in FONT_FILES if f not in present]


def install_fonts(names: list[str]) -> None:
    dest = user_font_dir()
    dest.mkdir(parents=True, exist_ok=True)
    for name in names:
        target = dest / f"{name}.ttf"
        with urllib.request.urlopen(FONTS[name], timeout=30) as resp:
            target.write_bytes(resp.read())
        if WIN:  # police par utilisateur : à déclarer dans le registre (Windows 10 1809+)
            import winreg

            with winreg.OpenKey(winreg.HKEY_CURRENT_USER,
                                r"Software\Microsoft\Windows NT\CurrentVersion\Fonts", 0, winreg.KEY_SET_VALUE) as k:
                winreg.SetValueEx(k, f"{name} (TrueType)", 0, winreg.REG_SZ, str(target))
    if SYSTEM == "Linux" and shutil.which("fc-cache"):
        subprocess.call(["fc-cache", "-f", str(dest)], stdout=subprocess.DEVNULL)
    print(f"  {len(names)} fichier(s) de police installé(s) dans {dest}")
    if WIN:
        print("  Windows : ferme et rouvre le terminal (voire la session) pour que les polices soient vues.")


def check_fonts(r: Report, check: bool) -> None:
    missing = missing_font_files()
    if missing and not check:
        try:
            install_fonts(missing)
        except Exception as exc:  # noqa: BLE001
            r.warn(f"téléchargement des polices impossible ({exc})")
        missing = missing_font_files()
    if missing:
        r.fail(f"polices manquantes ({', '.join(missing)}) : lancer « lecon setup »")
    else:
        r.ok("polices Lexend et Atkinson Hyperlegible")
    if VENV_PY.exists():
        out = subprocess.run([str(VENV_PY), "-c", "import theme as t; print(t.FONT, '/', t.FONT_MONO)"],
                             capture_output=True, text=True, cwd=ROOT, env=base_env()).stdout.strip()
        if out:
            print(f"  Polices vues par Manim : {out.splitlines()[-1]}")
            if not missing and "Lexend" not in out:
                r.warn("police installée mais pas encore vue par Manim : rouvrir le terminal ou la session")


def check_prive(r: Report, prive_arg: str | None, interactive: bool) -> None:
    local = read_local()
    if prive_arg is not None:
        local["PRIVE"] = prive_arg
        write_local(local)
    elif not local.get("PRIVE") and interactive:
        print("  Mots à ne jamais écrire dans un fichier versionné (prénom et nom de l'enfant, établissement, prof…).")
        ans = input("  → Séparés par des virgules (Entrée pour passer) : ").strip()
        if ans:
            local["PRIVE"] = ans
            write_local(local)
    n = len([w for w in read_local().get("PRIVE", "").split(",") if w.strip()])
    if n:
        r.ok(f"données personnelles : {n} mot(s) surveillé(s) par « lecon check » (local.env)")
    else:
        r.warn("PRIVE non renseigné dans local.env : « lecon setup --prive \"Prénom,Nom,Collège…\" »")


def check_voice(r: Report) -> None:
    """Service de voix de shared/config.yaml ; pour gemini, présence de GEMINI_API_KEY (jamais affichée)."""
    import yaml

    with open(ROOT / "shared" / "config.yaml", encoding="utf-8") as f:
        service = os.environ.get("TTS_SERVICE") or (yaml.safe_load(f) or {}).get("service", "edge")
    sys.path.insert(0, str(ROOT / "shared"))
    import gcloud_tts
    import gemini_tts

    keys = {"gcloud": ("GOOGLE_APPLICATION_CREDENTIALS ou GOOGLE_TTS_API_KEY", gcloud_tts.has_key()), "gemini": ("GEMINI_API_KEY", gemini_tts.has_key())}
    if service in keys:
        var, ok = keys[service]
        (r.ok if ok else r.fail)(f"service {service} : clé {var} " + ("présente" if ok else
                                 "absente (l'ajouter dans local.env, ignoré par git)"))
        return
    extra = [f"{s} (clé {v} présente)" for s, (v, ok) in keys.items() if ok]
    r.ok(f"service {service}" + (f" · aussi possible avec --service : {', '.join(extra)}" if extra else ""))


def cmd_setup(args: list[str]) -> int:
    check = "--check" in args
    prive_arg = args[args.index("--prive") + 1] if "--prive" in args and args.index("--prive") + 1 < len(args) else None
    interactive = not check and prive_arg is None and sys.stdin.isatty()
    r = Report()
    print(f"Poste : {SYSTEM} · Python {platform.python_version()}")
    print("1. Environnement Python")
    system_libs(r)
    if ensure_venv(r, check, interactive):
        v = subprocess.run([str(VENV_PY), "-c", "import manim; print(manim.__version__)"],
                           capture_output=True, text=True)
        if v.returncode == 0:
            r.ok(f"manim {v.stdout.strip().splitlines()[-1]}")
            ensure_ffmpeg(r, check)
            ensure_packages(r, check)
        else:
            r.fail("manim non importable dans .venv (supprimer .venv puis relancer « lecon setup »)")
    print("2. Police")
    check_fonts(r, check)
    print("3. Données personnelles")
    check_prive(r, prive_arg, interactive)
    print("4. Voix")
    check_voice(r)
    print()
    print("✔ Poste prêt." if r.fails == 0 else f"✖ {r.fails} point(s) à régler.")
    return 0 if r.fails == 0 else 1


# ── new / list / ranger ────────────────────────────────────────────────────────
def cmd_new(args: list[str]) -> int:
    reexec_in_venv(["new", *args])
    tools_path()
    from manifest import ManifestError, resolve, split_path

    if not args:
        print('Usage : lecon new <niveau>/<matiere>/<slug> ["Titre"]   (ex. lecon new 5e/maths/fractions-addition)')
        return 2
    try:
        niveau, matiere, slug = split_path(args[0])
    except ManifestError as exc:
        print(exc, file=sys.stderr)
        return 2
    dest = resolve(args[0])
    if dest.exists():
        print(f"{dest.relative_to(ROOT).as_posix()} existe déjà", file=sys.stderr)
        return 1
    shutil.copytree(LECONS / "_modele", dest, ignore=shutil.ignore_patterns("__pycache__", "*.pyc"))
    titre = args[1] if len(args) > 1 else slug.replace("-", " ").capitalize()
    fiche = dest / "lecon.yaml"
    text = fiche.read_text(encoding="utf-8")
    for field, value in (("titre", json.dumps(titre, ensure_ascii=False)), ("niveau", niveau),
                         ("matiere", matiere), ("cree_le", date.today().isoformat())):
        text = re.sub(rf"(?m)^{field}:[^#\n]*", (f"{field}: {value}" + " ").ljust(40), text, count=1)
    fiche.write_text(text, encoding="utf-8")
    (dest / "sources").mkdir(exist_ok=True)
    print(f"✔ {dest.relative_to(ROOT).as_posix()} créé à partir de lecons/_modele.")
    return 0


def cmd_list(args: list[str]) -> int:
    reexec_in_venv(["list", *args])
    tools_path()
    from manifest import ManifestError, all_lecons, load_lecon

    lecons = all_lecons()
    if not lecons:
        print("Aucune leçon pour l'instant.")
    for ld in lecons:
        try:
            d = load_lecon(ld)
            n = len([p for p in (ld / "sources").glob("*") if p.is_file()]) if (ld / "sources").is_dir() else 0
            out = ROOT / "output" / ld.relative_to(LECONS).parent / f"{ld.name}.mp4"
            print(f"  {ld.relative_to(LECONS).as_posix():45} {d['statut']:14} {n} source(s)"
                  f"{'  ▶ ' + out.relative_to(ROOT).as_posix() if out.exists() else ''}   {d['titre']}")
        except ManifestError as exc:
            print(f"  {ld.relative_to(LECONS).as_posix():45} ✖ {exc}")
    files = sorted(p for p in INBOX.rglob("*") if p.is_file() and p.name != ".gitkeep") if INBOX.exists() else []
    print(f"\ninbox/ : {len(files)} fichier(s)")
    for p in files:
        print(f"  {p.relative_to(INBOX).as_posix()}")
    return 0


def cmd_ranger(args: list[str]) -> int:
    """Déplace des fichiers dans <leçon>/sources/ (HEIC converti en JPEG pour être lisible partout)."""
    reexec_in_venv(["ranger", *args])
    tools_path()
    from manifest import ManifestError, resolve, split_path

    if len(args) < 2:
        print("Usage : lecon ranger <niveau>/<matiere>/<slug> <fichier…>")
        return 2
    try:
        split_path(args[0])
    except ManifestError as exc:
        print(exc, file=sys.stderr)
        return 2
    dest = resolve(args[0]) / "sources"
    if not dest.parent.exists():
        print(f"Leçon introuvable : {args[0]} (la créer avec « lecon new »)", file=sys.stderr)
        return 1
    dest.mkdir(exist_ok=True)
    for raw in args[1:]:
        src = Path(raw).expanduser().resolve()
        if not src.is_file():
            print(f"  ✖ introuvable : {raw}")
            continue
        if src.suffix.lower() not in SOURCE_EXT:
            print(f"  ⚠ extension inattendue, déplacé quand même : {src.name}")
        target = dest / src.name
        if src.suffix.lower() in (".heic", ".heif"):
            import pillow_heif
            from PIL import Image

            pillow_heif.register_heif_opener()
            target = target.with_suffix(".jpg")
            Image.open(src).convert("RGB").save(target, quality=92)
            src.unlink()
        else:
            shutil.move(str(src), str(target))
        print(f"  ✔ {target.relative_to(ROOT).as_posix()}")
    return 0


# ── check / render / controle ──────────────────────────────────────────────────
def lecon_arg(args: list[str]):
    tools_path()
    from manifest import ManifestError, load_lecon, load_video, resolve

    if not args:
        raise ManifestError("leçon manquante (ex. 5e/maths/fractions-addition) ; « lecon list » pour les voir")
    ld = resolve(args[0])
    return ld, load_lecon(ld), load_video(ld)


def cmd_check(args: list[str]) -> int:
    reexec_in_venv(["check", *args])
    if not args:
        print("Usage : lecon check <niveau>/<matiere>/<slug>")
        return 2
    return run_filtered([sys.executable, str(ROOT / "shared/tools/check_content.py"), args[0]], base_env())


JOBS = 0  # rendus Manim simultanés (0 = automatique) ; « --jobs N » sur render / controle


def default_jobs(n: int) -> int:
    """Une scène par cœur, en laissant un cœur libre, 8 au plus (chaque Manim prend quelques centaines de Mo)."""
    return max(1, min(n, (os.cpu_count() or 2) - 1, 8))


def filter_output(text: str) -> str:
    """Retire l'avertissement SoX et « Some options were not used » (sur plusieurs lignes) d'une sortie Manim."""
    out, muted = [], False
    for line in text.splitlines(keepends=True):
        if "Some options were not" in line:
            muted = True
            continue
        if muted and line.startswith(" " * 20):
            continue
        muted = False
        if not SOX_NOISE.search(line) and not line.startswith("Manim Community"):
            out.append(line)
    return "".join(out)


# ── suivi des rendus (progress.json + « lecon progress ») ──────────────────────
STATE_FILE = "progress.json"  # état du rendu en cours, dans build/<leçon>/<voix|muet>/, lu par « lecon progress »
STALE_AFTER = 20.0            # s sans mise à jour : le rendu ne tourne plus (interrompu)


def write_state(media: Path, **fields) -> None:
    """Met à jour <media>/progress.json (écriture atomique ; ``updated`` = horodatage)."""
    import time

    path = media / STATE_FILE
    try:
        state = json.loads(path.read_text(encoding="utf-8"))
    except Exception:
        state = {}
    state.update(fields, updated=time.time())
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_name(f"{STATE_FILE}.{os.getpid()}.tmp")
    tmp.write_text(json.dumps(state, ensure_ascii=False), encoding="utf-8")
    os.replace(tmp, path)


def _mmss(seconds: float) -> str:
    seconds = int(max(0, seconds))
    return f"{seconds // 60}:{seconds % 60:02d}"


def progress_line(pct: float, done: int, total: int, elapsed: float, active: list[str], width: int = 28) -> str:
    full = int(width * pct / 100)
    line = f"  {'█' * full}{'░' * (width - full)} {pct:3.0f} % · {done}/{total} scènes · {_mmss(elapsed)}"
    if 3 <= pct < 100:
        line += f" · reste ≈ {_mmss(elapsed * (100 - pct) / pct)}"
    if active:
        line += f" · en cours : {', '.join(active)}"
    return line


class Bar:
    """Une ligne réécrite sur place (terminal uniquement) ; ``say`` imprime au-dessus."""

    def __init__(self):
        self.tty = sys.stdout.isatty()
        self.width = 0

    def show(self, line: str) -> None:
        if not self.tty:
            return
        line = line[:shutil.get_terminal_size((100, 20)).columns - 1]
        sys.stdout.write("\r" + line + " " * max(0, self.width - len(line)))
        sys.stdout.flush()
        self.width = len(line)

    def clear(self) -> None:
        if self.tty and self.width:
            sys.stdout.write("\r" + " " * self.width + "\r")
            sys.stdout.flush()
            self.width = 0

    def say(self, line: str) -> None:
        self.clear()
        print(line, flush=True)


class Progress:
    """Avancement du rendu parallèle, compté en animations manim.

    Total d'une scène : « Played N animations » de son dernier journal (tous rendus confondus), sinon la médiane
    des scènes connues ; avancement : dernière « Animation N » du journal en cours, plus la fraction d'images."""

    ANIM = re.compile(r"Animation (\d+)\b")
    FRAMES = re.compile(r"Animation (\d+)[^\r\n|]*?\|[^|]*\|\s*(\d+)/(\d+)")
    PLAYED = re.compile(r"Played (\d+) animations")

    def __init__(self, files: list[str], lecon_build: Path, logs: Path):
        self.files, self.logs = files, logs
        self.total: dict[str, float] = {}
        for f in files:
            for log in sorted(lecon_build.glob(f"*/logs/{f}.log"), key=lambda q: q.stat().st_mtime, reverse=True):
                m = self.PLAYED.findall(log.read_text(encoding="utf-8", errors="replace"))
                if m:
                    self.total[f] = max(1, int(m[-1]))
                    break
        known = sorted(self.total.values())
        default = known[len(known) // 2] if known else 20
        for f in files:
            self.total.setdefault(f, default)
        self.done: set[str] = set()
        self.started: set[str] = set()  # avant son lancement, le journal d'une scène est celui du rendu précédent

    def current(self, file: str) -> float:
        if file in self.done:
            return self.total[file]
        if file not in self.started:
            return 0.0
        try:
            text = (self.logs / f"{file}.log").read_text(encoding="utf-8", errors="replace")
        except OSError:
            return 0.0
        anims = self.ANIM.findall(text)
        if not anims:
            return 0.0
        n = int(anims[-1])
        frames = self.FRAMES.findall(text[-4000:])
        frac = 0.0
        if frames and int(frames[-1][0]) == n and int(frames[-1][2]):
            frac = int(frames[-1][1]) / int(frames[-1][2])
        self.total[file] = max(self.total[file], n + 1)  # scène allongée depuis le rendu précédent
        return n + frac

    def percent(self) -> float:
        cur = sum(min(self.current(f), self.total[f]) for f in self.files)
        return 100 * cur / max(1e-9, sum(self.total.values()))


def render_scenes(ld: Path, entries: list[str], quality: str, silent: bool, media: Path, title_card: bool,
                  label: str = "") -> list[str] | None:
    """Rend les scènes en parallèle (une par processus manim). Chaque scène a son propre dossier de travail
    (media/<scène>/) : caches de voix et de textes séparés. Sortie de manim dans media/logs/<scène>.log ;
    avancement : barre dans le terminal et media/progress.json (lu par « lecon progress »)."""
    import time
    from concurrent.futures import FIRST_COMPLETED, ThreadPoolExecutor, wait

    env = base_env(ld)
    if silent:
        env["TTS_SERVICE"] = "silent"
    manim_args, res = QUALITIES[quality]
    if title_card:
        entries = ["intro:TitleCard", *entries]
    jobs = JOBS or default_jobs(len(entries))
    n = len(entries)
    logs = media / "logs"
    logs.mkdir(parents=True, exist_ok=True)
    tag = label or f"{ld.name} {quality}{' muet' if silent else ''}"
    print(f"▶ [{tag}] {n} scènes, {jobs} en parallèle · suivi : ./lecon progress · journaux : "
          f"{logs.relative_to(ROOT).as_posix()}/", flush=True)

    def script_of(entry: str) -> Path:
        return ROOT / "shared/components/intro.py" if entry == "intro:TitleCard" else ld / "scenes" / f"{entry.split(':')[0]}.py"

    files = [script_of(e).stem for e in entries]
    progress = Progress(files, media.parent, logs)
    events: list[str] = []
    t_start = time.monotonic()
    write_state(media, status="rendering", label=tag, started=time.time(), scenes=n, done=0, pct=0.0, elapsed=0.0,
                active=[], events=events, output=None, message=None)
    bar = Bar()
    outputs: dict[str, str] = {}

    def one(entry: str):
        cls = entry.split(":")[1]
        script = script_of(entry)
        scene_media = media / script.stem
        t0 = time.monotonic()
        with open(logs / f"{script.stem}.log", "w", encoding="utf-8", errors="replace") as log:
            progress.started.add(script.stem)
            rc = subprocess.call([sys.executable, "-m", "manim", *manim_args, "--media_dir", str(scene_media),
                                  str(script), cls], cwd=ROOT, env=env, stdout=log, stderr=subprocess.STDOUT)
        return entry, rc, time.monotonic() - t0, str(scene_media / "videos" / script.stem / res / f"{cls}.mp4")

    failed = None
    with ThreadPoolExecutor(max_workers=jobs) as pool:
        pending = {pool.submit(one, e) for e in entries}
        while pending:
            finished, pending = wait(pending, timeout=0.5, return_when=FIRST_COMPLETED)
            for fut in finished:
                entry, rc, secs, out = fut.result()
                stem = script_of(entry).stem
                if rc == 0:
                    progress.done.add(stem)
                    outputs[entry] = out
                    msg = f"✔ {stem} ({secs:.0f} s) · {len(progress.done)}/{n}"
                    events.append(msg)
                    bar.say("  " + msg)
                elif failed is None:
                    failed = stem
            active = [f for f in files if f in progress.started and f not in progress.done]
            pct, elapsed = progress.percent(), time.monotonic() - t_start
            write_state(media, done=len(progress.done), pct=pct, elapsed=elapsed, active=active, events=events)
            bar.show(progress_line(pct, len(progress.done), n, elapsed, active))
    bar.clear()
    if failed:
        log = logs / f"{failed}.log"
        tail = filter_output(log.read_text(encoding="utf-8", errors="replace")).strip().splitlines()[-40:]
        sys.stderr.write("\n".join(tail) + "\n")
        message = f"{failed} en échec (journal : {log.relative_to(ROOT).as_posix()})"
        print(f"  ✖ {message}", file=sys.stderr, flush=True)
        write_state(media, status="failed", active=[], message=message)
        return None
    print(f"  ⏱ scènes rendues en {time.monotonic() - t_start:.0f} s", flush=True)
    return [outputs[e] for e in entries]


class Board:
    """Zone de plusieurs lignes redessinée sur place (séquences ANSI) ; ``say`` imprime au-dessus, durablement."""

    def __init__(self):
        self.tty = sys.stdout.isatty()
        self.lines = 0
        if self.tty and WIN:
            os.system("")  # active les séquences ANSI de la console Windows

    def _erase(self) -> None:
        if self.tty and self.lines:
            sys.stdout.write("\r" + "\x1b[1A" * (self.lines - 1) + "\x1b[J")
            self.lines = 0

    def say(self, line: str) -> None:
        self._erase()
        sys.stdout.write(line + "\n")
        sys.stdout.flush()

    def draw(self, lines: list[str]) -> None:
        if not self.tty:
            return
        cols = shutil.get_terminal_size((100, 20)).columns - 1
        self._erase()
        sys.stdout.write("\n".join(line[:cols] for line in lines))
        sys.stdout.flush()
        self.lines = len(lines)

    def close(self) -> None:
        self._erase()


def cmd_progress(args: list[str]) -> int:
    """Tableau de bord des rendus : lecon progress [--once]. À laisser ouvert dans un autre terminal.

    « Aucun rendu en cours » tant que rien ne tourne ; chaque rendu qui démarre (dans un autre terminal, lancé par
    Claude…) apparaît avec sa barre, ses scènes terminées et son résultat. --once : quitte après le premier rendu."""
    import time

    once = "--once" in args
    board = Board()
    seen: set[tuple[str, float]] = set()
    shown: dict[tuple[str, float], int] = {}
    plain_step: dict[tuple[str, float], int] = {}
    followed = 0
    t0 = time.time()

    def states():
        out = []
        for path in (ROOT / "build").glob(f"*/*/*/*/{STATE_FILE}"):
            try:
                st = json.loads(path.read_text(encoding="utf-8"))
            except Exception:
                continue  # en cours d'écriture : relu au tour suivant
            out.append(((str(path), st.get("started", 0.0)), path, st))
        return sorted(out, key=lambda x: x[0][1])

    for key, _, st in states():  # l'historique ne s'affiche pas : seuls les rendus en cours ou à venir
        if st.get("status") in ("done", "failed") or time.time() - st.get("updated", 0) > STALE_AFTER:
            seen.add(key)
    try:
        while True:
            now = time.time()
            area: list[str] = []
            for key, path, st in states():
                if key in seen:
                    continue
                label = st.get("label") or path.parent.relative_to(ROOT / "build").as_posix()
                if key not in shown:
                    shown[key] = 0
                    followed += 1
                    board.say(f"▶ {label}")
                events = st.get("events") or []
                for line in events[shown[key]:]:
                    board.say(f"  {line}" if len(shown) == 1 else f"  [{label}] {line}")
                shown[key] = len(events)
                status = st.get("status")
                stale = now - st.get("updated", 0) > STALE_AFTER
                if status in ("done", "failed") or stale:
                    took = _mmss(st.get("updated", now) - st.get("started", st.get("updated", now)))
                    if status == "done":
                        board.say(f"✔ {label} : {st.get('output') or 'terminé'} ({took})")
                    elif status == "failed":
                        board.say(f"✖ {label} : {st.get('message') or 'échec'}")
                    else:
                        board.say(f"■ {label} : interrompu (plus de nouvelles depuis {int(STALE_AFTER)} s)")
                    seen.add(key)
                    continue
                elapsed = st.get("elapsed", 0.0) + now - st.get("updated", now)
                if status == "assembling":
                    line = f"  {'█' * 28} assemblage de la vidéo…"
                elif status == "sheets":
                    line = f"  {'█' * 28} planches de contrôle…"
                else:
                    pct = st.get("pct", 0.0)
                    line = progress_line(pct, st.get("done", 0), st.get("scenes", 0), elapsed, st.get("active") or [])
                    if not board.tty and int(pct // 10) != plain_step.get(key, -1):  # hors terminal : tous les 10 %
                        plain_step[key] = int(pct // 10)
                        board.say(f"  [{label}]{line}")
                area += [f"● {label}", line]
            if once and followed and not area:
                board.close()
                return 0
            if not area:
                area = [f"Aucun rendu en cours{'.' * (int(now - t0) % 4):<3}  (Ctrl+C pour quitter)"]
            board.draw(area)
            time.sleep(0.5)
    except KeyboardInterrupt:
        board.close()
        return 0


def parse_render_args(args: list[str]):
    global JOBS
    if "--jobs" in args:
        i = args.index("--jobs")
        JOBS = int(args[i + 1]) if i + 1 < len(args) and args[i + 1].isdigit() else 0
        args = args[:i] + args[i + 2:]
    silent = "--silent" in args
    wanted = None
    if "--scenes" in args:
        i = args.index("--scenes")
        wanted = [s for s in re.split(r"[,\s]+", args[i + 1]) if s] if i + 1 < len(args) else []
        args = args[:i] + args[i + 2:]
    quality = next((a for a in args if a in QUALITIES), "-qh")
    pos = [a for a in args if a != "--silent" and a not in QUALITIES]
    return pos, quality, silent, wanted


def cmd_render(args: list[str]) -> int:
    reexec_in_venv(["render", *args])
    tools_path()
    from manifest import ManifestError

    pos, quality, silent, wanted = parse_render_args(args)
    try:
        ld, fiche, entries = lecon_arg(pos)
    except ManifestError as exc:
        print(exc, file=sys.stderr)
        return 2
    if run_filtered([sys.executable, str(ROOT / "shared/tools/check_content.py"), str(ld)], base_env()) != 0:
        return 1
    if wanted:
        entries = [e for e in entries if e.split(":")[0] in wanted]
        if not entries:
            print(f"--scenes {','.join(wanted)} : aucune scène correspondante", file=sys.stderr)
            return 2
    rel = ld.relative_to(LECONS)
    media = ROOT / "build" / rel / ("muet" if silent else "voix")
    svc = "muet" if silent else (os.environ.get("TTS_SERVICE") or "")
    label = f"{rel.as_posix()} · render {quality}" + (f" · {svc}" if svc else "")
    outputs = render_scenes(ld, entries, quality, silent, media, title_card=not wanted, label=label)
    if outputs is None:
        return 1
    write_state(media, status="assembling")
    os.environ["LECON_DIR"] = str(ld)
    from textes import has, t

    def chapter(entry: str) -> str:
        if entry == "intro:TitleCard":
            return fiche["titre"]
        key = f"chapitre.{entry.split(':')[0]}"
        return t(key) if has(key) else entry.split(":")[0]

    shown = (["intro:TitleCard"] if not wanted else []) + entries
    suffix = "" if not wanted else "_" + "-".join(e.split(":")[0] for e in entries)
    suffix += "" if quality == "-qh" else f"_{QUALITIES[quality][1]}"
    suffix += "_muet" if silent else ""
    sys.path.insert(0, str(ROOT / "shared"))
    import voice as _voice

    forced = os.environ.get("TTS_SERVICE")
    if not silent and forced and forced != (_voice.load_config().get("service") or "edge"):
        suffix += f"_{forced}"  # essai d'un autre service : la vidéo de référence n'est pas écrasée
    out = ROOT / "output" / rel.parent / f"{ld.name}{suffix}.mp4"
    spec = {"output": str(out), "title": fiche["titre"],
            "scenes": [{"video": v, "chapter": chapter(e)} for e, v in zip(shown, outputs)]}
    spec_file = media / "assemble.json"
    spec_file.write_text(json.dumps(spec, ensure_ascii=False, indent=1), encoding="utf-8")
    if run_filtered([sys.executable, str(ROOT / "shared/tools/assemble.py"), str(spec_file)], base_env()) != 0:
        write_state(media, status="failed", message="assemblage en échec")
        return 1
    write_state(media, status="done", output=out.relative_to(ROOT).as_posix())
    print(f"✔ {out.relative_to(ROOT).as_posix()}")
    if not wanted and quality == "-qh" and not silent and out.stem == ld.name:
        publish(fiche, "video", out)
    return 0


def publish(fiche: dict, kind: str, src: Path) -> None:
    """Copie versionnée d'un rendu (champ « publier » de lecon.yaml, ex. la vidéo mode d'emploi dans docs/)."""
    dest = (fiche.get("publier") or {}).get(kind)
    if dest:
        target = ROOT / dest
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(src, target)
        print(f"  ↳ publié : {target.relative_to(ROOT).as_posix()}")


def cmd_controle(args: list[str]) -> int:
    """Rendu 480p muet, puis une planche d'images par scène (une image toutes les 2 s) pour le contrôle visuel."""
    reexec_in_venv(["controle", *args])
    tools_path()
    from manifest import ManifestError

    pos, _, _, wanted = parse_render_args(args)
    try:
        ld, _, entries = lecon_arg(pos)
    except ManifestError as exc:
        print(exc, file=sys.stderr)
        return 2
    if run_filtered([sys.executable, str(ROOT / "shared/tools/check_content.py"), str(ld)], base_env()) != 0:
        return 1
    if wanted:
        entries = [e for e in entries if e.split(":")[0] in wanted]
    rel = ld.relative_to(LECONS)
    media = ROOT / "build" / rel / "muet"
    outputs = render_scenes(ld, entries, "-ql", True, media, title_card=not wanted,
                            label=f"{rel.as_posix()} · controle")
    if outputs is None:
        return 1
    write_state(media, status="sheets")
    sys.path.insert(0, str(ROOT / "shared"))
    from voice import ffmpeg

    sheets = ROOT / "build" / rel / "planches"
    sheets.mkdir(parents=True, exist_ok=True)
    from assemble import duration

    for video in outputs:
        dst = sheets / f"{Path(video).stem}.png"
        rows = max(1, -(-int(duration(Path(video)) // 2 + 1) // 4))  # une image toutes les 2 s, 4 par ligne
        for stamp in (",drawtext=text='%{pts\\:hms}':x=6:y=6:fontsize=14:fontcolor=red", ""):  # sans libfreetype
            subprocess.run([ffmpeg(), "-y", "-loglevel", "quiet", "-i", video, "-vf",
                            f"fps=1/2,scale=427:-1{stamp},tile=4x{rows}:padding=4:color=gray", "-frames:v", "1",
                            "-update", "1", str(dst)], check=False)
            if dst.exists():
                break
        print(f"  ▣ {dst.relative_to(ROOT).as_posix()}" if dst.exists() else f"  ✖ planche impossible : {video}")
    from synchro import build as build_synchro

    lexend = next((str(f) for d in font_dirs() if d.exists() for f in d.rglob("Lexend*.ttf")), None)
    for video in outputs:
        v = Path(video)
        log = v.parents[3] / f"synchro_{v.stem}.json"
        dst = sheets / f"synchro-{v.parents[1].name}.png"
        if log.exists() and build_synchro(v, log, dst, lexend):
            print(f"  ⇄ {dst.relative_to(ROOT).as_posix()}")
    write_state(media, status="done", output=sheets.relative_to(ROOT).as_posix() + "/")
    print("Planches : une image toutes les 2 s (horodatée), de gauche à droite puis de haut en bas.")
    print("Planches synchro : une ligne par réplique (4 images prises pendant qu'elle est dite + texte lu) :\n"
          "  vérifie que chaque nombre, mot ou objet cité par la voix est à l'écran, et l'inverse.")
    return 0


def cmd_fiche(args: list[str]) -> int:
    """Fiche PDF : output/<niveau>/<matiere>/<slug>.pdf ; aperçus PNG dans build/<leçon>/fiche/."""
    reexec_in_venv(["fiche", *args])
    tools_path()
    from manifest import ManifestError, load_lecon, resolve

    if not args:
        print("Usage : lecon fiche <niveau>/<matiere>/<slug>")
        return 2
    ld = resolve(args[0])
    try:
        fiche = load_lecon(ld)
    except ManifestError as exc:
        print(exc, file=sys.stderr)
        return 2
    if not (ld / "fiche.yaml").exists():
        print(f"{(ld / 'fiche.yaml').relative_to(ROOT).as_posix()} introuvable (contenu de la fiche)", file=sys.stderr)
        return 1
    rel = ld.relative_to(LECONS)
    out = ROOT / "output" / rel.parent / f"{ld.name}.pdf"
    previews = ROOT / "build" / rel / "fiche"
    code = subprocess.call([sys.executable, str(ROOT / "shared/fiche/build.py"), str(ld), str(out), str(previews)],
                           cwd=ROOT, env=base_env(ld))
    if code == 0:
        print(f"✔ {out.relative_to(ROOT).as_posix()}  (aperçus : {previews.relative_to(ROOT).as_posix()}/)")
        publish(fiche, "fiche", out)
        dest = (fiche.get("publier") or {}).get("apercus")
        if dest:
            for png in sorted(previews.glob("*.png")):
                publish({"publier": {"x": f"{dest.rstrip('/')}/{png.name}"}}, "x", png)
    return code


# ── preview / say ──────────────────────────────────────────────────────────────
def cmd_preview(args: list[str]) -> int:
    reexec_in_venv(["preview", *args])
    if not args:
        print("Usage : lecon preview <Classe>   (classes de shared/tools/previews.py, ex. PreviewRecap)")
        return 2
    return subprocess.call([sys.executable, "-m", "manim", "-s", "-ql", "--media_dir", str(ROOT / "build/_previews"),
                            str(ROOT / "shared/tools/previews.py"), args[0]], cwd=ROOT, env=base_env())


def cmd_say(args: list[str]) -> int:
    """Essai de voix : lecon say "texte" [--voice NOM] [--no-play] → output/_voix/, puis lecture."""
    reexec_in_venv(["say", *args])
    play = "--no-play" not in args
    args = [a for a in args if a != "--no-play"]
    voice = None
    if "--voice" in args:
        i = args.index("--voice")
        voice = args[i + 1] if i + 1 < len(args) else None
        args = args[:i] + args[i + 2:]
    if "--lecon" in args:
        i = args.index("--lecon")
        if i + 1 >= len(args):
            print("--lecon <niveau>/<matiere>/<slug>", file=sys.stderr)
            return 2
        tools_path()
        from manifest import ManifestError, resolve

        try:
            os.environ["LECON_DIR"] = str(resolve(args[i + 1]))
        except ManifestError as exc:
            print(exc, file=sys.stderr)
            return 2
        args = args[:i] + args[i + 2:]
    if not args:
        print('Usage : lecon say "texte à prononcer"   ([en]Hello[/en] pour un passage en anglais)')
        return 2
    text = " ".join(args)
    sys.path.insert(0, str(ROOT / "shared"))
    import voice as v

    if voice:  # essai d'une autre voix française (service en cours : edge ou gemini)
        cfg = v.load_config()
        cfg["voices"]["fr"][v.service_name()]["voice"] = voice
        v.load_config = lambda: cfg  # type: ignore[assignment]
    out = ROOT / "output" / "_voix"
    audio = v.synthesize(text, out / "cache")
    dst = out / f"say{'_' + voice if voice else ''}{audio.suffix}"
    shutil.copyfile(audio, dst)
    for item in v.plan(v.BOOKMARK.sub("", text)):
        print(f"  … {item} s" if isinstance(item, float) else f"  [{item[0]}] {v.pronounce(item[1], item[0])}")
    print(f"✔ {dst.relative_to(ROOT).as_posix()}")
    if play:
        play_audio(dst)
    return 0


def play_audio(path: Path) -> None:
    """Lit un fichier audio avec le lecteur disponible (Windows, macOS, Linux)."""
    if WIN:
        os.startfile(str(path))  # type: ignore[attr-defined]
        return
    players = [["afplay"]] if SYSTEM == "Darwin" else []
    players += [["ffplay", "-nodisp", "-autoexit", "-loglevel", "quiet"], ["mpv", "--no-video", "--really-quiet"],
                ["cvlc", "--play-and-exit", "--quiet"], ["mpg123", "-q"], ["paplay"]]
    for cmd in players:
        if shutil.which(cmd[0]):
            subprocess.call([*cmd, str(path)], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            return
    opener = "open" if SYSTEM == "Darwin" else "xdg-open"
    if shutil.which(opener):
        subprocess.call([opener, str(path)], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    else:
        print("Aucun lecteur audio trouvé : ouvre le fichier ci-dessus.")


def main(argv: list[str]) -> int:
    commands = {"setup": cmd_setup, "new": cmd_new, "list": cmd_list, "ranger": cmd_ranger, "check": cmd_check,
                "controle": cmd_controle, "render": cmd_render, "fiche": cmd_fiche, "preview": cmd_preview, "say": cmd_say,
                "progress": cmd_progress}
    if not argv or argv[0] not in commands:
        print(__doc__)
        return 2
    if "--service" in argv:  # voix de cette commande (edge, gemini, silent), sans toucher à shared/config.yaml
        i = argv.index("--service")
        if i + 1 >= len(argv):
            print("--service edge|gcloud|gemini|silent", file=sys.stderr)
            return 2
        os.environ["TTS_SERVICE"] = argv[i + 1]
        argv = argv[:i] + argv[i + 2:]
    return commands[argv[0]](argv[1:])


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
