"""Service de voix Google Cloud Text-to-Speech : SSML complet et instant exact de chaque mot.

Une requête par passage d'une même langue (toute une réplique en général), en SSML :
- un repère ``<mark name="wN"/>`` devant chaque mot : l'API renvoie son instant (``enableTimePointing``), donc la
  synchronisation des animations est aussi précise qu'avec Edge ;
- de vrais silences ``<break>`` entre deux phrases (``pauses.phrase``) et après un nom de point, de vecteur ou de
  segment suivi d'un mot (``pauses.apres_nom``), sans couper la phrase : l'intonation reste continue ;
- la langue est celle de la voix (``fr-FR-Chirp3-HD-Erinome``…), elle ne peut pas dériver.

Accès (API « Cloud Text-to-Speech » activée sur le projet), dans l'environnement ou dans ``local.env`` / ``.env``
(ignorés par git), jamais affiché :
- ``GOOGLE_APPLICATION_CREDENTIALS`` : chemin d'une clé JSON de compte de service, rangée HORS du projet ;
- ou ``GOOGLE_TTS_API_KEY`` : une clé d'API.
Facturé au caractère, avec un quota gratuit mensuel.
"""
from __future__ import annotations

import base64
import html
import json
import os
import re
import time
import urllib.error
import urllib.request
from pathlib import Path

from textes import ROOT

API = "https://texttospeech.googleapis.com/v1beta1/text:synthesize"
SENTENCE = re.compile(r"(?<=[.!?…])\s+(?=\S)")


def settings() -> dict:
    from voice import load_config

    return load_config().get("gcloud") or {}


def _local(var: str) -> str:
    value = os.environ.get(var, "")
    for name in ("local.env", ".env"):
        if value:
            break
        path = ROOT / name
        if path.exists():
            m = re.search(rf'(?m)^\s*{var}\s*=\s*"?([^"\n]+?)"?\s*$', path.read_text(encoding="utf-8"))
            value = m.group(1).strip() if m else ""
    return value


_TOKEN: dict = {}


def auth_headers() -> dict:
    """En-tête d'accès : jeton du compte de service (clé JSON) si configuré, sinon clé d'API."""
    creds_path = _local("GOOGLE_APPLICATION_CREDENTIALS")
    if creds_path:
        path = Path(creds_path).expanduser()
        if not path.exists():
            raise RuntimeError(f"Service gcloud : GOOGLE_APPLICATION_CREDENTIALS désigne un fichier introuvable")
        if not _TOKEN or _TOKEN["expiry"] - time.time() < 120:
            from google.auth.transport.requests import Request
            from google.oauth2 import service_account

            creds = service_account.Credentials.from_service_account_file(
                str(path), scopes=["https://www.googleapis.com/auth/cloud-platform"])
            creds.refresh(Request())
            _TOKEN.update(token=creds.token, expiry=time.time() + 3000)
        return {"Authorization": f"Bearer {_TOKEN['token']}"}
    key = _local("GOOGLE_TTS_API_KEY")
    if key:
        return {"x-goog-api-key": key}
    raise RuntimeError("Service gcloud : ni GOOGLE_APPLICATION_CREDENTIALS (clé JSON) ni GOOGLE_TTS_API_KEY dans "
                       "local.env (ignoré par git)")


def has_key() -> bool:
    path = _local("GOOGLE_APPLICATION_CREDENTIALS")
    return bool(_local("GOOGLE_TTS_API_KEY")) or (bool(path) and Path(path).expanduser().exists())


def ssml(spoken: str, names: re.Pattern | None, phrase: float, after_name: float) -> tuple[str, list[str]]:
    """Texte prononcé → (SSML avec un repère par mot et les silences, liste des mots dans l'ordre des repères)."""
    cut_after = set()
    if names is not None and after_name:
        for m in names.finditer(spoken):
            nxt = spoken[m.end():m.end() + 2]
            if len(nxt) == 2 and nxt[0] == " " and nxt[1].isalpha():
                cut_after.add(m.end())
    out, words, pos = [], [], 0
    sentences = SENTENCE.split(spoken)
    for si, sentence in enumerate(sentences):
        if si:
            out.append(f'<break time="{int(phrase * 1000)}ms"/>')
        start = spoken.index(sentence, pos)
        for m in re.finditer(r"\S+", sentence):
            i = len(words)
            words.append(m.group(0))
            out.append(f'<mark name="w{i}"/>{html.escape(m.group(0), quote=False)}')
            if start + m.end() in cut_after:
                out.append(f'<break time="{int(after_name * 1000)}ms"/>')
            out.append(" ")
        pos = start + len(sentence)
    return "<speak>" + "".join(out).strip() + "</speak>", words


def synth(spoken: str, dest: Path, voice: str, langue: str = "fr-FR", names: re.Pattern | None = None,
          phrase: float = 0.55, after_name: float = 0.1):
    """Passage → MP3 dans ``dest`` ; retourne [(secondes, mot)] (instants exacts, via les repères)."""
    doc, words = ssml(spoken, names, phrase, after_name)
    cfg = settings()
    body = {"input": {"ssml": doc}, "voice": {"languageCode": langue, "name": voice},
            "audioConfig": {"audioEncoding": "MP3", "sampleRateHertz": 24000,
                            "speakingRate": float(cfg.get("speaking_rate", 1.0))},
            "enableTimePointing": ["SSML_MARK"]}
    req = urllib.request.Request(API, data=json.dumps(body).encode("utf-8"),
                                 headers={**auth_headers(), "Content-Type": "application/json"})
    last = ""
    for attempt in range(6):
        try:
            with urllib.request.urlopen(req, timeout=120) as r:
                resp = json.load(r)
            break
        except urllib.error.HTTPError as e:
            detail = e.read().decode("utf-8", "replace")[:600]
            if e.code not in (429, 500, 502, 503, 504):
                raise RuntimeError(f"Google Cloud TTS {e.code} : {detail}") from None
            last = f"{e.code} {detail}"
        except (urllib.error.URLError, TimeoutError) as e:
            last = str(e)
        time.sleep(3 * (attempt + 1))
    else:
        raise RuntimeError(f"Google Cloud TTS n'a pas répondu : {last[:200]}")
    dest.write_bytes(base64.b64decode(resp["audioContent"]))
    points = {p["markName"]: float(p["timeSeconds"]) for p in resp.get("timepoints") or []}
    if not points:
        return None  # voix sans repères : instants estimés
    return [(points[f"w{i}"], w) for i, w in enumerate(words) if f"w{i}" in points]
