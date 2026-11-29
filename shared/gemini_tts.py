"""Service de voix Gemini (Google AI Studio, payant) : une phrase à la fois, avec une consigne de lecture.

Repris du projet de podcasts. Atout par rapport à Edge : une consigne en langage naturel (``gemini.style`` de
``shared/config.yaml``) règle l'accent, le débit, les pauses après les noms de points, la lecture des formules ;
la langue est imposée (``languageCode``). Limite : l'API ne donne pas l'instant de chaque mot ; il est estimé
dans la phrase (``voice._estimate``), la synchronisation est donc un peu moins précise qu'avec Edge.

Clé : ``GEMINI_API_KEY``, dans l'environnement ou dans ``local.env`` / ``.env`` à la racine (ignorés par git).
Jamais affichée, jamais écrite dans un fichier versionné. Utiliser un projet AI Studio avec facturation : au palier
gratuit, Google peut réutiliser les textes envoyés.
"""
from __future__ import annotations

import base64
import io
import json
import os
import re
import time
import urllib.error
import urllib.request
import wave
from pathlib import Path

from textes import ROOT

API = "https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent"


def settings() -> dict:
    from voice import load_config

    return load_config().get("gemini") or {}


def api_key() -> str:
    key = os.environ.get("GEMINI_API_KEY", "")
    for name in ("local.env", ".env"):
        if key:
            break
        path = ROOT / name
        if path.exists():
            m = re.search(r'(?m)^\s*GEMINI_API_KEY\s*=\s*"?([^"\s]+)"?\s*$', path.read_text(encoding="utf-8"))
            key = m.group(1) if m else ""
    if not key:
        raise RuntimeError("Service gemini : GEMINI_API_KEY absente (la mettre dans local.env, ignoré par git)")
    return key


def has_key() -> bool:
    try:
        api_key()
        return True
    except RuntimeError:
        return False


def _post(body: dict) -> dict:
    model = settings().get("model", "gemini-2.5-pro-preview-tts")
    req = urllib.request.Request(API.format(model=model), data=json.dumps(body).encode("utf-8"),
                                 headers={"x-goog-api-key": api_key(), "Content-Type": "application/json"})
    last = ""
    for attempt in range(8):
        try:
            with urllib.request.urlopen(req, timeout=300) as r:
                return json.load(r)
        except urllib.error.HTTPError as e:
            detail = e.read().decode("utf-8", "replace")[:1500]
            if e.code not in (429, 500, 502, 503, 504):
                raise RuntimeError(f"Gemini {e.code} : {detail}") from None
            if e.code == 429 and "per_day" in detail.replace("PerDay", "per_day"):
                raise RuntimeError(f"Gemini : quota journalier du modèle {model} atteint (palier du projet AI Studio) ; "
                                   "réessayer demain, ou changer de modèle (gemini.model dans shared/config.yaml)") from None
            last = f"{e.code} {detail}"
        except (urllib.error.URLError, TimeoutError) as e:
            last = str(e)
        time.sleep(min(5 * (attempt + 1), 40))  # 429 : quota par minute, on patiente
    raise RuntimeError(f"Gemini n'a pas répondu après 8 essais : {last[:200]}")


def _write_audio(resp: dict, dest: Path) -> None:
    try:
        part = next(p for p in resp["candidates"][0]["content"]["parts"] if "inlineData" in p)["inlineData"]
    except (KeyError, IndexError, StopIteration):
        raise RuntimeError(f"Gemini n'a pas renvoyé d'audio : {json.dumps(resp)[:300]}") from None
    data = base64.b64decode(part["data"])
    if data[:4] == b"RIFF":
        dest.write_bytes(data)
        return
    rate = int((re.search(r"rate=(\d+)", part.get("mimeType", "")) or re.search(r"(\d+)", "24000")).group(1))
    buf = io.BytesIO()
    with wave.open(buf, "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(rate)
        w.writeframes(data)
    dest.write_bytes(buf.getvalue())


def synth(text: str, dest: Path, voice: str, langue: str = "fr") -> None:
    """Une phrase → WAV (24 kHz mono), lue avec la consigne ``gemini.style[langue]`` et la langue imposée."""
    cfg = settings()
    style = ((cfg.get("style") or {}).get(langue) or "").strip()
    prompt = f"{style}\n\n{text}" if style else text
    speech = {"voiceConfig": {"prebuiltVoiceConfig": {"voiceName": voice}}}
    code = (cfg.get("language_codes") or {}).get(langue)
    if code:
        speech["languageCode"] = code
    body = {"contents": [{"parts": [{"text": prompt}]}],
            "generationConfig": {"responseModalities": ["AUDIO"], "speechConfig": speech}}
    if cfg.get("temperature") is not None:
        body["generationConfig"]["temperature"] = float(cfg["temperature"])
    for attempt in range(5):  # Flash renvoie parfois une réponse sans audio (finishReason « OTHER ») : on relance
        try:
            _write_audio(_post(body), dest)
            return
        except RuntimeError as exc:
            if "pas renvoyé d'audio" not in str(exc) or attempt == 4:
                raise
            time.sleep(2 * (attempt + 1))
