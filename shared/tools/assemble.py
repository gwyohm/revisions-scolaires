"""Assemble la vidéo finale : scènes concaténées (une piste son, en français) et un chapitre par scène.

    python shared/tools/assemble.py <manifeste.json>

Le manifeste (écrit par ``lecon render``) :

    {"output": "output/5e/maths/fractions-addition.mp4", "title": "Additionner des fractions",
     "scenes": [{"video": "…/TitleCard.mp4", "chapter": "Additionner des fractions"}, …]}

Pas de sous-titres (choix validé). MP4 H.264 + AAC, lisible partout (tablette, TV, téléphone).
"""
from __future__ import annotations

import json
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

import av


def ffmpeg() -> str:
    exe = shutil.which("ffmpeg")
    if exe:
        return exe
    import imageio_ffmpeg

    return imageio_ffmpeg.get_ffmpeg_exe()


def duration(path: Path) -> float:
    with av.open(str(path)) as c:
        if c.duration is not None:
            return c.duration / 1_000_000
        stream = c.streams.video[0]
        return float(stream.duration * stream.time_base)


def esc(s: str) -> str:
    """Échappement FFMETADATA."""
    for ch in ("\\", "=", ";", "#", "\n"):
        s = s.replace(ch, "\\" + ch)
    return s


def main(argv: list[str]) -> int:
    if len(argv) != 2:
        print(__doc__)
        return 2
    spec = json.loads(Path(argv[1]).read_text(encoding="utf-8"))
    out = Path(spec["output"])
    scenes = spec["scenes"]
    missing = [s["video"] for s in scenes if not Path(s["video"]).exists()]
    if missing:
        print("Fichiers manquants :", *missing, sep="\n  ")
        return 1
    out.parent.mkdir(parents=True, exist_ok=True)
    tmp = Path(tempfile.mkdtemp(prefix="lecon-assemble-"))

    # utf-8 et chemins en « / » : liste lisible par ffmpeg aussi sous Windows (accents, antislashs)
    listing = tmp / "list.txt"
    listing.write_text("".join(f"file '{Path(s['video']).resolve().as_posix()}'\n" for s in scenes), encoding="utf-8")
    joined = tmp / "joined.mp4"
    base = [ffmpeg(), "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", str(listing)]
    if subprocess.run(base + ["-c", "copy", str(joined)]).returncode != 0:
        print("Concaténation sans réencodage impossible, réencodage…")
        subprocess.run(base + ["-c:v", "libx264", "-pix_fmt", "yuv420p", "-c:a", "aac", str(joined)], check=True)

    offsets, offset = [], 0.0
    for s in scenes:
        offsets.append(offset)
        offset += duration(Path(s["video"]))
    total = offset
    meta = [";FFMETADATA1", f"title={esc(spec.get('title', out.stem))}"]
    for s, a, z in zip(scenes, offsets, offsets[1:] + [total]):
        meta += ["[CHAPTER]", "TIMEBASE=1/1000", f"START={int(a * 1000)}", f"END={int(z * 1000)}",
                 f"title={esc(s.get('chapter') or Path(s['video']).stem)}"]
    meta_file = tmp / "chapters.txt"
    meta_file.write_text("\n".join(meta) + "\n", encoding="utf-8")

    subprocess.run([ffmpeg(), "-y", "-loglevel", "error", "-i", str(joined), "-i", str(meta_file),
                    "-map", "0", "-map_metadata", "1", "-map_chapters", "1", "-c:v", "copy", "-c:a", "aac",
                    "-b:a", "160k", "-metadata:s:a:0", "language=fra", "-movflags", "+faststart", str(out)],
                   check=True)
    shutil.rmtree(tmp, ignore_errors=True)
    print(f"{out.as_posix()} — {int(total // 60)} min {int(total % 60):02d} s, {len(scenes)} chapitres")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
