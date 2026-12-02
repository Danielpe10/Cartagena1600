"""Small corrections to packed sprites that are not worth a new sheet.  Run after `art.py pack`, before `publish`:

    python tools/art/touchups.py

Each touch-up is listed here with its reason, so a re-pack can be corrected again the same way.
"""
import sys
from pathlib import Path
from PIL import Image

ROOT = Path(__file__).resolve().parents[2]
PACKED = [ROOT / "art_raw" / "_packed_hd", ROOT / "art_raw" / "_packed" / "civic-2"]


def burgundy_flag(path):
    """palacio_gobernador: the sheet came back with the red-yellow-red flag of 1785.  For 1600 the flag is the
    Cross of Burgundy: a ragged red saltire on white.  Repaint the flag's own pixels; nothing else is touched."""
    im = Image.open(path).convert("RGBA")
    px, (w, h) = im.load(), im.size
    yellow = lambda p: p[3] > 0 and p[0] > 170 and p[1] > 130 and p[2] < 110
    crimson = lambda p: p[3] > 0 and p[0] > 160 and p[1] < 80 and 35 < p[2] < 110
    seed = [(x, y) for y in range(h // 3) for x in range(w) if px[x, y][3] > 0 and px[x, y][0] > 200 and px[x, y][1] > 150 and px[x, y][2] < 90]
    if len(seed) < 200:
        return False                                            # no yellow band: already repainted, or a different drawing
    # the flag = the yellow band plus the crimson that touches it (not the roof tiles, not the pole's knob)
    flag, todo = set(), [max(seed, key=lambda p: sum(1 for q in seed if abs(q[0] - p[0]) < 4 and abs(q[1] - p[1]) < 4))]
    while todo:
        x, y = todo.pop()
        if (x, y) in flag or not (0 <= x < w and 0 <= y < h) or not (yellow(px[x, y]) or crimson(px[x, y])):
            continue
        flag.add((x, y))
        todo += [(x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)]
    fx0, fx1 = min(p[0] for p in flag), max(p[0] for p in flag)
    cols = {}
    for x, y in flag:
        lo, hi = cols.get(x, (y, y))
        cols[x] = (min(lo, y), max(hi, y))
    for x, y in flag:
        lo, hi = cols[x]                                        # the flag waves: measure each column on its own
        u, v = (x - fx0) / max(1, fx1 - fx0), (y - lo) / max(1, hi - lo)
        on_cross = abs(u - v) < 0.16 or abs(u + v - 1) < 0.16
        r, g, b = (176, 36, 40) if on_cross else (238, 232, 216)
        k = 0.9 if 0.38 < u < 0.52 else 1.0                     # keep the fold
        px[x, y] = (int(r * k), int(g * k), int(b * k), 255)
    im.save(path)
    return True


def main():
    done = 0
    for folder in PACKED:
        p = folder / "palacio_gobernador.png"
        if p.exists() and burgundy_flag(p):
            done += 1
            print("flag repainted:", p.relative_to(ROOT))
    print("{} touch-up(s) applied".format(done))


if __name__ == "__main__":
    main()
