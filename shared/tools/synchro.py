"""Planche « synchro » d'une scène : une ligne par réplique, avec son texte et des images prises pendant qu'elle
est dite : au début, juste après chaque repère [#nom] (légendée par les mots prononcés à cet instant), à la fin.

Sert à relire deux choses :
- la concordance voix / écran (« on dit un quart, l'écran montre 3/4 ») : chaque nombre, mot ou objet cité par
  la voix est visible pendant la réplique, et ce qui apparaît est ce qui est dit ;
- le démarrage des animations : l'image d'un repère (prise 0,8 s après le mot) montre l'animation de ce mot
  commencée, pas celle du mot suivant ni rien du tout. Une réplique sans repère où plusieurs choses apparaissent
  est suspecte.

Usage : python synchro.py <vidéo.mp4> <synchro_Scène.json> <planche.png> [police.ttf]
"""
from __future__ import annotations

import json
import subprocess
import sys
import textwrap
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from voice import ffmpeg  # noqa: E402

THUMB_W, THUMB_H = 320, 180
FPS = 5
PER_LINE = 4
AFTER_MARK = 0.8
TEXT_W = 600
PAD = 10
BG, INK, MUTED, RED = (200, 200, 200), (20, 24, 32), (90, 90, 90), (210, 0, 0)


def frames(video: Path) -> list[Image.Image]:
    raw = subprocess.run([ffmpeg(), "-loglevel", "error", "-i", str(video), "-vf",
                          f"fps={FPS},scale={THUMB_W}:{THUMB_H}", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"],
                         check=True, capture_output=True).stdout
    size = THUMB_W * THUMB_H * 3
    return [Image.frombytes("RGB", (THUMB_W, THUMB_H), raw[i:i + size]) for i in range(0, len(raw) - size + 1, size)]


def font(path: str | None, size: int):
    if path:
        try:
            return ImageFont.truetype(path, size)
        except OSError:
            pass
    return ImageFont.load_default(size)


def build(video: Path, synchro: Path, dst: Path, font_path: str | None = None) -> bool:
    blocks = json.loads(synchro.read_text(encoding="utf-8"))
    imgs = frames(video) if blocks else []
    if not imgs:
        return False
    f_text, f_head, f_cap = font(font_path, 19), font(font_path, 15), font(font_path, 16)
    cap_h = 24
    rows = []
    for n, b in enumerate(blocks, 1):
        start, end = b["debut"], b["fin"]
        shots = [(start + 0.3, "début")]
        shots += [(m["t"] + AFTER_MARK, f"[#{m['repere']}] « {m['mots']}… »") for m in b.get("reperes", [])]
        shots.append((max(start, end - 0.2), "fin"))
        lines = textwrap.wrap(b["texte"], width=56) or [""]
        n_lines = -(-len(shots) // PER_LINE)
        grid_h = n_lines * (THUMB_H + cap_h + PAD)
        h = max(grid_h, 30 + 25 * len(lines)) + 2 * PAD
        row = Image.new("RGB", (PER_LINE * (THUMB_W + PAD) + TEXT_W + PAD, h), (255, 255, 255))
        d = ImageDraw.Draw(row)
        for i, (tt, label) in enumerate(shots):
            x = PAD + (i % PER_LINE) * (THUMB_W + PAD)
            y = PAD + (i // PER_LINE) * (THUMB_H + cap_h + PAD)
            row.paste(imgs[max(0, min(len(imgs) - 1, int(tt * FPS)))], (x, y))
            d.text((x + 4, y + 2), f"{tt:.1f}s", fill=RED, font=f_head)
            d.text((x, y + THUMB_H + 3), label[:40], fill=INK if label.startswith("[#") else MUTED, font=f_cap)
        x = PAD + PER_LINE * (THUMB_W + PAD)
        warn = "" if b.get("reperes") else "  · aucun repère"
        d.text((x, PAD), f"réplique {n} · {start:.1f}–{end:.1f} s{warn}", fill=RED if warn else MUTED, font=f_head)
        for j, line in enumerate(lines):
            d.text((x, PAD + 26 + 25 * j), line, fill=INK, font=f_text)
        rows.append(row)
    width = max(r.width for r in rows)
    sheet = Image.new("RGB", (width, sum(r.height for r in rows) + 4 * (len(rows) + 1)), BG)
    y = 4
    for r in rows:
        sheet.paste(r, (0, y))
        y += r.height + 4
    dst.parent.mkdir(parents=True, exist_ok=True)
    sheet.save(dst)
    return True


if __name__ == "__main__":
    if len(sys.argv) < 4:
        print(__doc__)
        sys.exit(2)
    ok = build(Path(sys.argv[1]), Path(sys.argv[2]), Path(sys.argv[3]), sys.argv[4] if len(sys.argv) > 4 else None)
    sys.exit(0 if ok else 1)
