#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
art.py -- Cartagena 1600 art pipeline (SJinn sheets, gated)
===========================================================
The glue between Claude (who talks to SJinn) and this computer (which holds the files).
Pattern taken from the GVP studio: the look is locked in style.json, each sheet is a spec
in assets.json, requests are compiled (never hand-written), and nothing is generated from
a parent Daniel has not approved.

    python tools/art/art.py status                 every sheet: spec / generated / pulled / approved
    python tools/art/art.py emit <sheet>           print the exact SJinn request (refuses if a gate is closed)
    python tools/art/art.py record <sheet> <task> <url> [--why "reason the old one was replaced"]
    python tools/art/art.py approve <sheet>        Daniel has looked at it and said yes   (use "style" for the style sheet)
    python tools/art/art.py pull                   download every recorded result into art_raw/   (run on Windows)
    python tools/art/art.py palette                derive the locked palette from the approved style sheet
    python tools/art/art.py pack <sheet>           slice, key out the background, downsize, re-map to the palette,
                                                   write sprites + a contact sheet to art_raw/_review/

pull needs only the standard library. palette and pack need Pillow and numpy.
Claude's shells cannot reach SJinn's file host, so `pull` is the one step Daniel runs.
"""

import datetime
import json
import pathlib
import sys
import urllib.request

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parent.parent
RAW = ROOT / "art_raw"
STYLE_FILE = HERE / "style.json"
ASSETS_FILE = HERE / "assets.json"
PALETTE_FILE = HERE / "palette.json"
KEY = (255, 0, 255)          # background colour every sheet is asked to use


def die(msg):
    sys.exit("STOPPED: " + msg)


def load(p):
    return json.loads(p.read_text(encoding="utf-8"))


def save(p, data):
    p.write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")


def today():
    return datetime.date.today().isoformat()


def sheet_of(assets, sid):
    s = assets["sheets"].get(sid)
    if s is None:
        die("no sheet '{}' in assets.json (have: {})".format(sid, ", ".join(assets["sheets"])))
    return s


def raw_path(sid, task, url):
    ext = pathlib.PurePosixPath(url.split("?")[0]).suffix or ".png"
    return RAW / sid / (task[:8] + ext)


# ---- emit -------------------------------------------------------------------------------------------------

def compile_request(style, sheet):
    cells = sheet["cells"]
    n = len(cells)
    listing = " ".join("{}. {}.".format(i + 1, c["desc"]) for i, c in enumerate(cells))
    prompt = (
        "Image 1 is the approved style reference. Match its pixel size, palette, outlines, light direction and "
        "viewing angle exactly. Do not copy its layout or its scene.\n\n"
        "Draw a sprite sheet of {n} separate {what}, arranged in {cols} columns and {rows} rows, one per cell, "
        "evenly spaced, all at the same scale. Each one is centred in its cell with clear empty space on every "
        "side; none touch, overlap or get cut off by the edge of the image. {each}\n\n"
        "Background: one flat solid magenta (#FF00FF) everywhere between and around them. No ground, no floor "
        "tiles, no grass, no shadows cast onto the background, no grid lines, no cell borders.\n\n"
        "The {n} cells, left to right, top to bottom: {listing}\n\n"
        "View: {view}.\nStyle: {style}\n{negative} Exactly {n} {what}, nothing else."
    ).format(n=n, what=sheet["what"], cols=sheet["cols"], rows=sheet["rows"], each=sheet.get("each", ""),
             listing=listing, view=style["view"], style=style["style"], negative=style["negative"])
    return {
        "model": style["model"],
        "aspect_ratio": sheet.get("aspect_ratio", "16:9"),
        "resolution": style["resolution"],
        "image_urls": [style["style_sheet"]["url"]],
        "prompt": prompt,
    }


def cmd_emit(sid):
    style, assets = load(STYLE_FILE), load(ASSETS_FILE)
    if not style["style_sheet"].get("approved") or not style["style_sheet"].get("url"):
        die("the style sheet is not approved yet. Nothing is generated before it is.")
    sheet = sheet_of(assets, sid)
    parent = sheet.get("needs")
    if parent and not assets["sheets"][parent].get("approved"):
        die("'{}' needs '{}' approved first.".format(sid, parent))
    if sheet["cols"] * sheet["rows"] != len(sheet["cells"]):
        die("'{}': {}x{} grid but {} cells listed.".format(sid, sheet["cols"], sheet["rows"], len(sheet["cells"])))
    print(json.dumps(compile_request(style, sheet), indent=2, ensure_ascii=False))


# ---- record / approve / status ----------------------------------------------------------------------------

def cmd_record(sid, task, url, why=""):
    assets = load(ASSETS_FILE)
    sheet = sheet_of(assets, sid)
    if sheet.get("task"):
        sheet.setdefault("rejected", []).append(
            {"task": sheet["task"], "url": sheet.get("url"), "why": why or "replaced", "at": today()})
    sheet.update({"task": task, "url": url, "approved": None, "recorded": today()})
    save(ASSETS_FILE, assets)
    style = load(STYLE_FILE)
    style["ledger"].append({"at": today(), "stage": sid, "credits": style["credits_per_image"]})
    save(STYLE_FILE, style)
    print("recorded {} -> {}".format(sid, task))


def cmd_approve(sid):
    if sid == "style":
        style = load(STYLE_FILE)
        if not style["style_sheet"].get("url"):
            die("the style sheet has no result recorded.")
        style["style_sheet"]["approved"] = today()
        save(STYLE_FILE, style)
    else:
        assets = load(ASSETS_FILE)
        sheet = sheet_of(assets, sid)
        if not sheet.get("url"):
            die("'{}' has no result to approve.".format(sid))
        sheet["approved"] = today()
        save(ASSETS_FILE, assets)
    print("approved {}".format(sid))


def cmd_status():
    style, assets = load(STYLE_FILE), load(ASSETS_FILE)
    ss = style["style_sheet"]
    spent = sum(e.get("credits", 0) for e in style["ledger"])
    print("style sheet : {}".format("approved " + ss["approved"] if ss.get("approved") else "NOT approved"))
    print("spent       : {} credits (~${:.2f})".format(spent, spent * style["usd_per_credit"]))
    for sid, s in assets["sheets"].items():
        if not s.get("url"):
            state = "spec only"
        else:
            here = raw_path(sid, s["task"], s["url"]).exists()
            state = ("approved " + s["approved"]) if s.get("approved") else "generated, awaiting approval"
            state += "" if here else "  [not pulled]"
        print("{:<18} {:>2} cells  {}".format(sid, len(s["cells"]), state))


# ---- pull -------------------------------------------------------------------------------------------------

def cmd_pull():
    style, assets = load(STYLE_FILE), load(ASSETS_FILE)
    jobs = []
    if style["style_sheet"].get("url"):
        jobs.append(("style", style["style_sheet"]["task"], style["style_sheet"]["url"]))
    for sid, s in assets["sheets"].items():
        if s.get("url"):
            jobs.append((sid, s["task"], s["url"]))
    got = 0
    for sid, task, url in jobs:
        out = raw_path(sid, task, url)
        if out.exists():
            continue
        out.parent.mkdir(parents=True, exist_ok=True)
        part = out.with_suffix(out.suffix + ".part")
        for attempt in range(3):
            try:
                req = urllib.request.Request(url, headers={"User-Agent": "cartagena-art/1"})
                with urllib.request.urlopen(req, timeout=60) as r:
                    part.write_bytes(r.read())
                part.replace(out)
                got += 1
                print("pulled  {}".format(out.relative_to(ROOT)))
                break
            except Exception as e:
                if attempt == 2:
                    print("FAILED  {}: {}".format(sid, e))
    print("{} new file(s), {} already here".format(got, len(jobs) - got))


# ---- palette / pack ---------------------------------------------------------------------------------------

def cmd_palette():
    from PIL import Image
    style = load(STYLE_FILE)
    ss = style["style_sheet"]
    src = raw_path("style", ss["task"], ss["url"])
    if not src.exists():
        die("style sheet not pulled yet: run  python tools/art/art.py pull")
    n = style["targets"]["palette_colours"]
    im = Image.open(src).convert("RGB")
    im = im.resize((im.width // 4, im.height // 4), Image.BOX)       # average out JPEG noise first
    q = im.quantize(colors=n, method=Image.MEDIANCUT, dither=Image.NONE)
    pal = q.getpalette()[: n * 3]
    colours = [pal[i:i + 3] for i in range(0, len(pal), 3)]
    save(PALETTE_FILE, {"from": str(src.relative_to(ROOT)), "colours": colours})
    print("palette: {} colours -> {}".format(len(colours), PALETTE_FILE.relative_to(ROOT)))


def _blobs(mask, min_area):
    """Bounding boxes of connected foreground regions (4-neighbour), largest noise filtered out."""
    import numpy as np
    h, w = mask.shape
    seen = np.zeros_like(mask, dtype=bool)
    boxes = []
    ys, xs = np.nonzero(mask)
    for y0, x0 in zip(ys, xs):
        if seen[y0, x0]:
            continue
        stack = [(y0, x0)]
        seen[y0, x0] = True
        x_min = x_max = x0
        y_min = y_max = y0
        area = 0
        while stack:
            y, x = stack.pop()
            area += 1
            if x < x_min: x_min = x
            if x > x_max: x_max = x
            if y < y_min: y_min = y
            if y > y_max: y_max = y
            for ny, nx in ((y + 1, x), (y - 1, x), (y, x + 1), (y, x - 1)):
                if 0 <= ny < h and 0 <= nx < w and mask[ny, nx] and not seen[ny, nx]:
                    seen[ny, nx] = True
                    stack.append((ny, nx))
        if area >= min_area:
            boxes.append((x_min, y_min, x_max + 1, y_max + 1))
    return boxes


def cmd_pack(sid):
    import numpy as np
    from PIL import Image, ImageDraw
    style, assets = load(STYLE_FILE), load(ASSETS_FILE)
    sheet = sheet_of(assets, sid)
    if not sheet.get("url"):
        die("'{}' has no result recorded.".format(sid))
    src = raw_path(sid, sheet["task"], sheet["url"])
    if not src.exists():
        die("not pulled yet: run  python tools/art/art.py pull")
    if not PALETTE_FILE.exists():
        die("no palette yet: run  python tools/art/art.py palette")
    tile = style["targets"]["tile_px"]
    pal = [tuple(c) for c in load(PALETTE_FILE)["colours"]]
    pal_img = Image.new("P", (1, 1))
    flat = [v for c in pal for v in c]
    pal_img.putpalette(flat + [0] * (768 - len(flat)))

    im = Image.open(src).convert("RGB")
    a = np.asarray(im, np.int16)
    # magenta key: far from green, close to red+blue.  Tolerant, because results come back as JPEG.
    is_bg = (a[..., 0] > 150) & (a[..., 2] > 150) & (a[..., 1] < 110) & (np.abs(a[..., 0] - a[..., 2]) < 90)
    work = 4                                                           # find blobs at 1/4 size: fast and noise-proof
    small = ~np.asarray(Image.fromarray(is_bg).resize((im.width // work, im.height // work), Image.NEAREST))
    boxes = _blobs(small, min_area=(im.width // work) * (im.height // work) // 400)
    rows = {}
    row_h = im.height / work / sheet["rows"]
    for b in boxes:
        rows.setdefault(int(((b[1] + b[3]) / 2) // row_h), []).append(b)
    ordered = [b for r in sorted(rows) for b in sorted(rows[r], key=lambda b: b[0])]

    cells = sheet["cells"]
    report = []
    if len(ordered) != len(cells):
        report.append("REDO  found {} objects, the spec lists {}".format(len(ordered), len(cells)))
    out_dir = RAW / "_packed" / sid
    out_dir.mkdir(parents=True, exist_ok=True)
    thumbs = []
    for cell, b in zip(cells, ordered):
        x0, y0, x1, y1 = [v * work for v in b]
        pad = work * 2
        x0, y0, x1, y1 = max(0, x0 - pad), max(0, y0 - pad), min(im.width, x1 + pad), min(im.height, y1 + pad)
        clipped = x0 == 0 or y0 == 0 or x1 == im.width or y1 == im.height
        crop = im.crop((x0, y0, x1, y1))
        alpha = Image.fromarray((~is_bg[y0:y1, x0:x1] * 255).astype("uint8"))
        tw = cell["w_tiles"] * tile
        th = max(1, round(tw * crop.height / crop.width))
        rgb = crop.resize((tw, th), Image.BOX).quantize(palette=pal_img, dither=Image.NONE).convert("RGB")
        al = alpha.resize((tw, th), Image.BOX).point(lambda v: 255 if v >= 128 else 0)
        sprite = rgb.convert("RGBA")
        sprite.putalpha(al)
        sprite.save(out_dir / (cell["id"] + ".png"))
        ok = not clipped
        report.append("{}  {:<22} {}x{} px ({} tiles wide){}".format(
            "PASS" if ok else "REDO", cell["id"], tw, th, cell["w_tiles"], "" if ok else "  cut off by the sheet edge"))
        thumbs.append((cell["id"], ok, sprite))

    if thumbs:                                                         # contact sheet at 3x on the game's street colour
        z, gap = 3, 14
        W = sum(t[2].width * z + gap for t in thumbs) + gap
        H = max(t[2].height for t in thumbs) * z + 40
        sheet_img = Image.new("RGB", (W, H), (108, 100, 88))
        d = ImageDraw.Draw(sheet_img)
        x = gap
        for cid, ok, sp in thumbs:
            big = sp.resize((sp.width * z, sp.height * z), Image.NEAREST)
            sheet_img.paste(big, (x, H - 26 - big.height), big)
            d.text((x, H - 20), cid, fill=(255, 255, 255) if ok else (255, 90, 90))
            x += big.width + gap
        rev = RAW / "_review"
        rev.mkdir(parents=True, exist_ok=True)
        sheet_img.save(rev / (sid + ".png"))
        report.append("contact sheet: {}".format((rev / (sid + ".png")).relative_to(ROOT)))
    print("\n".join(report))


# ---- main -------------------------------------------------------------------------------------------------

def main(argv):
    if not argv:
        sys.exit(__doc__)
    cmd, args = argv[0], argv[1:]
    why = ""
    if "--why" in args:
        i = args.index("--why")
        why = args[i + 1] if i + 1 < len(args) else ""
        args = args[:i]
    if cmd == "status":
        cmd_status()
    elif cmd == "emit" and len(args) == 1:
        cmd_emit(args[0])
    elif cmd == "record" and len(args) == 3:
        cmd_record(args[0], args[1], args[2], why)
    elif cmd == "approve" and len(args) == 1:
        cmd_approve(args[0])
    elif cmd == "pull":
        cmd_pull()
    elif cmd == "palette":
        cmd_palette()
    elif cmd == "pack" and len(args) == 1:
        cmd_pack(args[0])
    else:
        sys.exit(__doc__)


if __name__ == "__main__":
    main(sys.argv[1:])
