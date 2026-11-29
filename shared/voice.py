"""Voix off : narration française, passages [en]…[/en] lus par une voix native, pauses, repères, prononciation.

Le service (edge, gtts ou silent) et les voix viennent de ``shared/config.yaml`` ; ``TTS_SERVICE`` le surcharge.

Une réplique est découpée en morceaux (``plan``) : par langue, puis par phrase. Chaque morceau est synthétisé avec
la voix de sa langue (et mis en cache) ; un silence est inséré entre deux phrases (``pauses.phrase`` de
``config.yaml``) et à chaque balise ``[pause]`` / ``[pause 1.5]`` (secondes). Les morceaux sont mis bout à bout
par ffmpeg : manim-voiceover ne voit qu'un fichier audio par réplique.

Synchronisation : pour chaque mot, l'instant où il est prononcé est connu (Edge TTS le fournit ; ailleurs, estimé).
Ces « word boundaries » sont rendues à manim-voiceover : un repère ``[#nom]`` placé dans la narration
(converti en ``<bookmark mark="nom"/>`` par ``LeconScene``) permet à la scène d'attendre ce mot
(``self.wait_until_bookmark("nom")``) pour lancer l'animation correspondante.

Prononciation : ``shared/pronunciation.yaml`` (toutes les leçons), complété ou surchargé par
``<leçon>/prononciation.yaml`` (même format) : ``words`` (mots entiers) et ``patterns`` (expressions régulières).
"""
from __future__ import annotations

import asyncio
import hashlib
import json
import os
import re
import shutil
import subprocess
import time
import wave
from pathlib import Path

import yaml

from textes import SHARED

SEGMENT = re.compile(r"\[([a-z]{2})\](.*?)\[/\1\]", re.S)
PAUSE = re.compile(r"\[pause(?:\s+(\d+(?:[.,]\d+)?))?\]")
BOOKMARK = re.compile(r"<bookmark\s*mark\s*=['\"]\w*[\"']\s*/>|\[#[a-z0-9_]+\]")
SENTENCE_END = re.compile(r"(?<=[.!?…])\s+(?=\S)")
DEFAULT_LANG = "fr"
DEFAULT_PAUSE = 0.8
RESOLUTION = 10_000_000  # unité des audio_offset de manim-voiceover (100 ns)
CACHE_VERSION = 2


def load_config() -> dict:
    with open(SHARED / "config.yaml", encoding="utf-8") as f:
        return yaml.safe_load(f) or {}


# ── prononciation ─────────────────────────────────────────────────────────────
def _read_rules(path: Path, lang: str) -> dict:
    if not path.exists():
        return {}
    with open(path, encoding="utf-8") as f:
        return (yaml.safe_load(f) or {}).get(lang) or {}


def rules(lang: str) -> tuple[dict, list]:
    """(mots, motifs) : règles partagées, puis celles de la leçon en cours (LECON_DIR) qui les complètent.

    Un mot défini dans la leçon remplace la règle partagée du même mot ; ``mot: mot`` la neutralise."""
    from textes import lecon_dir

    files = [SHARED / "pronunciation.yaml"]
    ld = lecon_dir()
    if ld is not None:
        files.append(ld / "prononciation.yaml")
    words: dict = {}
    patterns: list = []
    for path in files:
        table = _read_rules(path, lang)
        words.update({str(k): str(v) for k, v in (table.get("words") or {}).items()})
        patterns = [*(table.get("patterns") or []), *patterns]  # motifs de la leçon d'abord
    return words, patterns


def pronounce(text: str, lang: str) -> str:
    """Texte réécrit pour la voix : motifs (regex) d'abord, puis mots entiers (sensible à la casse)."""
    words, patterns = rules(lang)
    for p in patterns:
        text = re.sub(str(p["regex"]), str(p["dire"]), text)
    for k, v in words.items():
        text = re.sub(rf"(?<![\w-]){re.escape(k)}(?![\w-])", v, text)
    return text


# ── découpage ─────────────────────────────────────────────────────────────────
def _pieces(text: str):
    """(début, fin, langue) des passages de texte, et (position, secondes) des [pause], dans l'ordre."""
    events = []
    pos = 0
    lang_spans = [(m.start(), m.end(), m.start(2), m.end(2), m.group(1)) for m in SEGMENT.finditer(text)]

    def plain_text(a: int, b: int, lang: str):
        cur = a
        for m in PAUSE.finditer(text, a, b):
            events.append(("text", cur, m.start(), lang))
            events.append(("pause", float((m.group(1) or str(DEFAULT_PAUSE)).replace(",", "."))))
            cur = m.end()
        events.append(("text", cur, b, lang))

    for start, end, inner_a, inner_b, lang in lang_spans:
        plain_text(pos, start, DEFAULT_LANG)
        plain_text(inner_a, inner_b, lang)
        pos = end
    plain_text(pos, len(text), DEFAULT_LANG)
    return events


CAPS_NAME = r"(?<![\w'’])[A-Z](?![\w'’])"   # A, B, I… (lettre majuscule isolée : point, vecteur, segment)


def name_runs() -> re.Pattern:
    """Suite de noms (« A B D C », « k prime u ») après laquelle la voix marque un silence (``pauses.apres_nom``).

    Noms : lettres majuscules isolées, plus les motifs ``pause_apres`` de ``<leçon>/prononciation.yaml``
    (ex. ``\\b[uvk]\\b`` pour des vecteurs u, v et un réel k)."""
    from textes import lecon_dir

    extra = []
    ld = lecon_dir()
    if ld is not None:
        extra = [str(x) for x in (_read_rules(ld / "prononciation.yaml", DEFAULT_LANG).get("pause_apres") or [])]
    name = "(?:" + "|".join([CAPS_NAME, *extra]) + ")"
    return re.compile(rf"{name}(?: {name})*")


def _name_cuts(text: str, s: int, e: int) -> list[int]:
    """Positions (dans ``text``) juste après un nom suivi d'un autre mot, entre s et e."""
    cuts = []
    for m in name_runs().finditer(text, s, e):
        nxt = text[m.end():m.end() + 2]
        if len(nxt) == 2 and nxt[0] == " " and nxt[1].isalpha():
            cuts.append(m.end())
    return cuts


def plan(text: str, name: str | None = None) -> list:
    """Morceaux d'une réplique, dans l'ordre : ``(langue, phrase, début, fin)`` (position du morceau dans
    ``text``) ou un silence en secondes. Silence entre deux phrases (``pauses.phrase``), après un nom de point ou
    de vecteur suivi d'un mot (``pauses.apres_nom``) et à chaque [pause] ; rien en début ni en fin de réplique
    (la scène gère l'espace entre deux répliques)."""
    pauses = load_config().get("pauses") or {}
    phrase, after_name = float(pauses.get("phrase", 0)), float(pauses.get("apres_nom", 0))
    svc = name or service_name()
    if svc in NO_NAME_CUTS or (svc == "gcloud" and _gcloud_by_passage()):
        after_name = 0.0
    elif svc == "gcloud":
        after_name = float((load_config().get("gcloud") or {}).get("apres_nom_coupe", after_name))
    out: list = []
    for ev in _pieces(text):
        if ev[0] == "pause":
            if out:
                out.append(ev[1])
            continue
        _, a, b, lang = ev
        split = lang == DEFAULT_LANG and not (svc == "gcloud" and _gcloud_by_passage())
        cuts = [a, *(m.end() for m in SENTENCE_END.finditer(text, a, b)), b] if split else [a, b]
        for s, e in zip(cuts, cuts[1:]):
            if not re.search(r"\w", text[s:e]):
                continue
            if out and not isinstance(out[-1], float) and s != a and phrase:
                out.append(phrase)
            inner = [s, *(_name_cuts(text, s, e) if lang == DEFAULT_LANG and after_name else []), e]
            for i, (ps, pe) in enumerate(zip(inner, inner[1:])):
                piece = " ".join(text[ps:pe].split())
                if not re.search(r"\w", piece):
                    continue
                if i > 0 and out and not isinstance(out[-1], float):
                    out.append(after_name)
                out.append((lang, piece, ps, pe))
    while out and isinstance(out[-1], float):
        out.pop()
    merged: list = []
    for item in out:  # deux silences de suite : le plus long seulement
        if isinstance(item, float) and merged and isinstance(merged[-1], float):
            merged[-1] = max(merged[-1], item)
        else:
            merged.append(item)
    return merged


def segments(text: str) -> list[tuple[str, str]]:
    """« Dis [en]Hello[/en] ! » → [("fr", "Dis"), ("en", "Hello"), ("fr", "!")] (phrases regroupées par langue)."""
    out: list[tuple[str, str]] = []
    for item in plan(BOOKMARK.sub("", text)):
        if isinstance(item, float):
            continue
        lang, sentence = item[0], item[1]
        if out and out[-1][0] == lang:
            out[-1] = (lang, f"{out[-1][1]} {sentence}")
        else:
            out.append((lang, sentence))
    return out


# ── outils ────────────────────────────────────────────────────────────────────
def ffmpeg() -> str:
    exe = shutil.which("ffmpeg")
    if exe:
        return exe
    import imageio_ffmpeg

    return imageio_ffmpeg.get_ffmpeg_exe()


def service_name() -> str:
    return os.environ.get("TTS_SERVICE") or load_config().get("service", "edge")


def voice_params(lang: str, name: str | None = None) -> dict:
    name = name or service_name()
    voices = load_config().get("voices") or {}
    if lang not in voices:
        raise ValueError(f"Langue sans voix dans shared/config.yaml : {lang!r}")
    return dict(voices[lang].get(name) or {})


def audio_duration(path: Path) -> float:
    if path.suffix == ".wav":
        with wave.open(str(path), "rb") as w:
            return w.getnframes() / float(w.getframerate())
    from mutagen.mp3 import MP3

    return float(MP3(str(path)).info.length)


# ── synthèse d'un morceau : écrit l'audio, retourne les mots [(secondes, mot)] ou None (à estimer) ──────────
def _patch_edge_language() -> None:
    """edge-tts déclare toujours le texte en anglais (``xml:lang='en-US'``). Une voix « Multilingual » devine
    alors la langue phrase par phrase et lit parfois en anglais une phrase française pleine de lettres isolées
    (« k plus k prime, facteur de u »). On déclare la langue de la voix (fr-FR, en-GB…)."""
    from edge_tts import communicate

    if getattr(communicate.mkssml, "_lecons", False):
        return
    original = communicate.mkssml

    def mkssml(tc, escaped_text):
        m = re.search(r"\(([a-z]{2}-[A-Z]{2}),", tc.voice) or re.search(r"\b([a-z]{2}-[A-Z]{2})-", tc.voice)
        ssml = original(tc, escaped_text)
        return ssml.replace("xml:lang='en-US'", f"xml:lang='{m.group(1)}'", 1) if m else ssml

    mkssml._lecons = True
    communicate.mkssml = mkssml


def _edge(text: str, dest: Path, voice: str, rate: str = "+0%", pitch: str = "+0Hz"):
    import edge_tts

    _patch_edge_language()

    async def run():
        audio, words = bytearray(), []
        comm = edge_tts.Communicate(text, voice, rate=rate, pitch=pitch, boundary="WordBoundary")
        async for chunk in comm.stream():
            if chunk["type"] == "audio":
                audio.extend(chunk["data"])
            elif chunk["type"] == "WordBoundary":
                words.append((chunk["offset"] / RESOLUTION, chunk["text"]))
        return bytes(audio), words

    for attempt in range(5):  # service en ligne : échecs passagers (NoAudioReceived, coupure réseau)
        try:
            audio, words = asyncio.run(run())
            if not audio:
                raise RuntimeError("aucun audio reçu")
            dest.write_bytes(audio)
            return words
        except Exception:
            if attempt == 4:
                raise
            time.sleep(2 * (attempt + 1))
    return None


def _gtts(text: str, dest: Path, lang: str = "fr", tld: str = "fr"):
    from gtts import gTTS

    gTTS(text, lang=lang, tld=tld).save(str(dest))
    return None


def _silent(text: str, dest: Path, words_per_second: float = 2.4):
    _silence(len(text.split()) / float(words_per_second) + 0.3, dest)
    return None


def _silence(seconds: float, dest: Path) -> None:
    with wave.open(str(dest), "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(24000)
        w.writeframes(b"\x00\x00" * int(24000 * seconds))


def _gemini(text: str, dest: Path, voice: str, langue: str = "fr"):
    from gemini_tts import synth

    synth(text, dest, voice, langue)
    return None  # instants des mots estimés


def _gcloud(text: str, dest: Path, voice: str, langue: str = "fr-FR"):
    from gcloud_tts import synth

    pauses = load_config().get("pauses") or {}
    names = name_runs() if langue.startswith(DEFAULT_LANG) else None
    if not _gcloud_by_passage():  # une phrase ou un morceau : SSML sans repère, bords de silence retirés
        synth(text, dest, voice, langue, None, 0.0, 0.0)
        _trim_silence(dest)
        return None  # instants des mots estimés dans ce morceau court ; son début, lui, est exact
    after = (load_config().get("gcloud") or {}).get("apres_nom", pauses.get("apres_nom", 0.1))
    return synth(text, dest, voice, langue, names, float(pauses.get("phrase", 0.55)), float(after))


def _trim_silence(path: Path, keep: float = 0.04) -> None:
    """Retire le silence au début et à la fin d'un fichier audio (les pauses viennent alors de « pauses »)."""
    tmp = path.with_name(path.stem + "_trim" + path.suffix)
    f = f"silenceremove=start_periods=1:start_threshold=-45dB:start_silence={keep}"
    subprocess.run([ffmpeg(), "-y", "-loglevel", "error", "-i", str(path), "-af", f"{f},areverse,{f},areverse",
                    "-ar", "24000", "-ac", "1", str(tmp)], check=True)
    tmp.replace(path)


BACKENDS = {"edge": (_edge, ".mp3"), "gcloud": (_gcloud, ".mp3"), "gemini": (_gemini, ".wav"),
            "gtts": (_gtts, ".mp3"), "silent": (_silent, ".wav")}
def _gcloud_by_passage() -> bool:
    """gcloud.decoupage = passage : une requête par réplique en SSML (voix qui renvoient les repères : Neural2,
    WaveNet). Sinon (« phrase », défaut) : comme Edge, une requête par phrase, coupée après les noms."""
    return (load_config().get("gcloud") or {}).get("decoupage", "phrase") == "passage"


NO_NAME_CUTS = {"gemini"}  # pauses après les noms : consigne de lecture


def _estimate(spoken: str, duration: float) -> list[tuple[float, str]]:
    """Mots répartis selon leur longueur sur la durée (services sans horodatage des mots)."""
    words = spoken.split()
    total = sum(len(w) + 1 for w in words) or 1
    out, acc = [], 0
    for w in words:
        out.append((duration * 0.95 * acc / total, w))
        acc += len(w) + 1
    return out


def _boundaries(sentence: str, spoken: str, words, start: float, a: int, e: int) -> list[dict]:
    """Mots d'une phrase → word boundaries (position dans la réplique, instant dans l'audio de la réplique).

    La position de chaque mot dans le texte prononcé (après les règles de prononciation) est ramenée à
    proportion sur la phrase écrite."""
    out, cursor = [], 0
    scale = (e - a) / max(1, len(spoken))
    for t, w in words:
        i = spoken.find(w, cursor)
        if i < 0:
            continue
        cursor = i + len(w)
        out.append({"audio_offset": int((start + t) * RESOLUTION), "text_offset": a + int(i * scale),
                    "word_length": len(w), "text": w, "boundary_type": "Word"})
    return out


def synthesize_timed(text: str, cache_dir: Path, name: str | None = None) -> tuple[Path, list[dict]]:
    """Synthétise une réplique (langues, pauses, repères compris). Retourne l'audio (en cache) et les word
    boundaries, dont les positions se rapportent à ``text`` sans ses repères (convention manim-voiceover)."""
    name = name or service_name()
    if name not in BACKENDS:
        raise ValueError(f"Service de voix inconnu : {name} ({', '.join(BACKENDS)})")
    fn, ext = BACKENDS[name]
    cache_dir.mkdir(parents=True, exist_ok=True)
    text = BOOKMARK.sub("", text)
    parts: list[Path] = []
    bounds: list[dict] = []
    clock = 0.0
    for item in plan(text, name):
        if isinstance(item, float):
            dest = cache_dir / f"pause_{int(item * 1000)}.wav"
            if not dest.exists():
                _silence(item, dest)
            parts.append(dest)
            clock += audio_duration(dest)
            continue
        lang, sentence, a, e = item
        params = voice_params(lang, name)
        spoken = pronounce(sentence, lang)
        extra = (load_config().get(name) or {}) if name in ("gemini", "gcloud") else "lang-ssml"  # réglages du service
        if name == "gcloud":
            extra = (extra, load_config().get("pauses"), name_runs().pattern)
        key = hashlib.sha1(repr((name, lang, spoken, sorted(params.items()), repr(extra))).encode("utf-8")).hexdigest()[:16]
        dest, meta = cache_dir / f"seg_{key}{ext}", cache_dir / f"seg_{key}.json"
        if dest.exists() and meta.exists():
            words = json.loads(meta.read_text(encoding="utf-8"))
        else:
            words = fn(spoken, dest, **params)
            meta.write_text(json.dumps(words, ensure_ascii=False), encoding="utf-8")
        duration = audio_duration(dest)
        bounds += _boundaries(sentence, spoken, words or _estimate(spoken, duration), clock, a, e)
        parts.append(dest)
        clock += duration
    if not parts:
        raise ValueError(f"Réplique vide : {text!r}")
    bounds.append({"audio_offset": int(clock * RESOLUTION), "text_offset": len(text), "word_length": 0,
                   "text": "", "boundary_type": "Word"})
    if len(parts) == 1:
        return parts[0], bounds
    key = hashlib.sha1("|".join(p.name for p in parts).encode("utf-8")).hexdigest()[:16]
    dest = cache_dir / f"mix_{key}{ext}"
    if not dest.exists():
        cmd = [ffmpeg(), "-y", "-loglevel", "error"]
        for p in parts:
            cmd += ["-i", str(p)]
        norm = "".join(f"[{i}:a]aformat=sample_fmts=s16:sample_rates=24000:channel_layouts=mono[a{i}];"
                       for i in range(len(parts)))
        streams = "".join(f"[a{i}]" for i in range(len(parts)))
        cmd += ["-filter_complex", f"{norm}{streams}concat=n={len(parts)}:v=0:a=1[a]", "-map", "[a]",
                "-ar", "24000", "-ac", "1", str(dest)]
        subprocess.run(cmd, check=True)
    return dest, bounds


def synthesize(text: str, cache_dir: Path, name: str | None = None) -> Path:
    return synthesize_timed(text, cache_dir, name)[0]


def make_service():
    """Service manim-voiceover qui délègue à ``synthesize_timed`` (audio + instants des mots)."""
    from manim_voiceover.services.base import SpeechService

    class NarrationService(SpeechService):
        def generate_from_text(self, text, cache_dir=None, path=None, **kwargs):
            cache = Path(cache_dir or self.cache_dir)
            audio, bounds = synthesize_timed(text, cache)
            return {"input_text": text,
                    "input_data": {"input_text": text, "service": service_name(), "v": CACHE_VERSION},
                    "original_audio": audio.name, "word_boundaries": bounds}

    return NarrationService()
