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
    python tools/art/art.py approve <sheet>        Daniel has looked at it and said yes   (use "style" or "reference")
    python tools/art/art.py reject <sheet> --why "reason"     throw a result away; the reason is kept
    python tools/art/art.py sync                   send queued uploads, then download every recorded result   (run on Windows)
    python tools/art/art.py pull                   download only
    python tools/art/art.py palette                derive the locked palette from the approved style sheet
    python tools/art/art.py pack <sheet>           slice, key out the background, downsize, re-map to the palette,
                                                   write sprites + a contact sheet to art_raw/_review/
    python tools/art/art.py polish                 cut every art_raw/polish/<id>.jpg (a hand-made high-resolution redraw
                                                   of an approved object) into a double-resolution sprite
    python tools/art/art.py publish <sheet>        add one approved sheet's sprites to the manifest, deleting nothing
    python tools/art/art.py publish                copy every approved sheet's sprites to static/buildings, characters, items, ships + manifest
                                                   (a polished sprite replaces the plain one)

pull needs only the standard library. palette and pack need Pillow and numpy.
Claude's shells cannot reach SJinn's file host, so `pull` is the one step Daniel runs.
"""

import datetime
import json
import pathlib
import subprocess
import sys
import urllib.request

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parent.parent
RAW = ROOT / "art_raw"
STYLE_FILE = HERE / "style.json"
# Spend is kept out of git: published files carry no credit figures (Daniel, 2026-12-04).
LEDGER_FILE = RAW / "ledger.json"
# Until 2026-12-04 the ledger was style.json["ledger"]; a copy that has no ledger file yet
# seeds it once from that commit's style.json, so no past spend is lost.
LEDGER_SEED_COMMIT = "29e0a0e"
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
        "{intro}\n\n"
        "Draw a sprite sheet of {n} separate {what}, arranged in {cols} columns and {rows} rows, one per cell, "
        "evenly spaced, all at the same scale. Each one is centred in its cell with clear empty space on every "
        "side; none touch, overlap or get cut off by the edge of the image. {each}\n\n"
        "Background: one flat solid magenta (#FF00FF) everywhere between and around them, right to all four "
        "edges of the image. No grid lines, no cell borders. {sheet_rule}\n\n"
        "The {n} cells, left to right, top to bottom: {listing}\n\n"
        "View: {view}.\nStyle: {style}\n{negative} Exactly {n} {what}, nothing else."
    ).format(n=n, what=sheet["what"], cols=sheet["cols"], rows=sheet["rows"], each=sheet.get("each", ""),
             listing=listing, view=sheet.get("view") or style["view"],   # a sheet may say its own view (walls-across-1)
             style=style["style"], negative=style["negative"],
             sheet_rule=style.get("sheet_rule", ""), intro=reference_of(style, sheet)["intro"])
    return {
        "model": style["model"],
        "aspect_ratio": sheet.get("aspect_ratio", "16:9"),
        "resolution": style["resolution"],
        "image_urls": [reference_of(style, sheet)["url"]],
        "prompt": prompt,
    }


def reference_of(style, sheet=None):
    """The one image sent with every request.  A sheet may name its own (spec field 'reference': url + intro),
    e.g. a back-view sheet is drawn from the approved front-view sheet of the same people.  A clean format reference (our own approved sprites on flat
    magenta) replaces the style sheet as soon as it is uploaded and approved: the style sheet is a scene on a
    terrain slab, and the model copied that slab and its backdrop into the sheets."""
    if sheet and (sheet.get("reference") or {}).get("url"):
        return {"url": sheet["reference"]["url"], "intro": sheet["reference"]["intro"]}
    ref = style.get("reference") or {}
    if ref.get("url") and ref.get("approved"):
        return {"url": ref["url"], "intro": ref["intro"]}
    return {"url": style["style_sheet"]["url"],
            "intro": "Image 1 is the approved style reference. Match its pixel size, palette, outlines, light "
                     "direction and viewing angle exactly. Do not copy its layout or its scene."}


def layout_of(style, sheet):
    ref = "own reference: " + sheet["reference"].get("kind", "sheet") if (sheet.get("reference") or {}).get("url") else reference_of(style)["url"]
    return [sheet["cols"], sheet["rows"], sheet.get("aspect_ratio", "16:9"), ref]


def cmd_emit(sid):
    style, assets = load(STYLE_FILE), load(ASSETS_FILE)
    if not style["style_sheet"].get("approved") or not style["style_sheet"].get("url"):
        die("the style sheet is not approved yet. Nothing is generated before it is.")
    sheet = sheet_of(assets, sid)
    parent = sheet.get("needs")
    if parent and not assets["sheets"][parent].get("approved"):
        die("'{}' needs '{}' approved first.".format(sid, parent))
    if sheet["cols"] * sheet["rows"] != len(sheet["cells"]) and not (sheet.get("reference") or {}).get("url"):   # a sheet drawn from another copies its places
        die("'{}': {}x{} grid but {} cells listed.".format(sid, sheet["cols"], sheet["rows"], len(sheet["cells"])))
    # No batches on an unproven recipe.  A layout (grid, aspect, reference image) is proven once one sheet made
    # with it has been approved.  Until then only one sheet may be out at a time.  (2026-12-01: nine sheets were
    # run at once on a layout that had never passed; all nine were rejected.)
    layout = layout_of(style, sheet)
    proven = any(s.get("approved") and s.get("made_with") == layout for s in assets["sheets"].values())
    waiting = [k for k, s in assets["sheets"].items() if s.get("url") and not s.get("approved") and k != sid]
    if not proven and waiting:
        die("this layout {} has never produced an approved sheet, and {} is still waiting for a verdict. "
            "One test sheet at a time until a layout is proven.".format(layout[:3], ", ".join(waiting)))
    print(json.dumps(compile_request(style, sheet), indent=2, ensure_ascii=False))


# ---- record / approve / status ----------------------------------------------------------------------------

def load_ledger():
    """Spend so far: art_raw/ledger.json (git-ignored). Seeded once from git history if missing."""
    if LEDGER_FILE.exists():
        return json.loads(LEDGER_FILE.read_text(encoding="utf-8"))
    ledger = load(STYLE_FILE).get("ledger")          # an older style.json still holding it
    if ledger is None:
        try:
            old = subprocess.run(["git", "show", LEDGER_SEED_COMMIT + ":tools/art/style.json"],
                                 cwd=ROOT, capture_output=True, text=True, encoding="utf-8", check=True).stdout
            ledger = json.loads(old).get("ledger", [])
        except (OSError, subprocess.CalledProcessError, ValueError):
            ledger = []
    save_ledger(ledger)
    return ledger


def save_ledger(ledger):
    RAW.mkdir(parents=True, exist_ok=True)
    LEDGER_FILE.write_text(json.dumps(ledger, indent=1, ensure_ascii=False), encoding="utf-8")


def cmd_record(sid, task, url, why=""):
    assets = load(ASSETS_FILE)
    sheet = sheet_of(assets, sid)
    if sheet.get("task"):
        sheet.setdefault("rejected", []).append(
            {"task": sheet["task"], "url": sheet.get("url"), "why": why or "replaced", "at": today()})
    style = load(STYLE_FILE)
    sheet.update({"task": task, "url": url, "approved": None, "recorded": today(),
                  "made_with": layout_of(style, sheet)})
    save(ASSETS_FILE, assets)
    ledger = load_ledger()
    ledger.append({"at": today(), "stage": sid, "credits": style["credits_per_image"]})
    save_ledger(ledger)
    print("recorded {} -> {}".format(sid, task))


def cmd_reject(sid, why):
    if not why:
        die('say why:  reject {} --why "..."'.format(sid))
    assets = load(ASSETS_FILE)
    sheet = sheet_of(assets, sid)
    if not sheet.get("task"):
        die("'{}' has no result to reject.".format(sid))
    sheet.setdefault("rejected", []).append(
        {"task": sheet["task"], "url": sheet.get("url"), "why": why, "at": today(), "made_with": sheet.get("made_with")})
    for k in ("task", "url", "approved", "recorded", "made_with"):
        sheet.pop(k, None)
    save(ASSETS_FILE, assets)
    print("rejected {}: {}".format(sid, why))


def cmd_approve(sid):
    if sid == "reference":
        style = load(STYLE_FILE)
        if not (style.get("reference") or {}).get("url"):
            die("no reference recorded in style.json.")
        style["reference"]["approved"] = today()
        save(STYLE_FILE, style)
        print("approved reference")
        return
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
    spent = sum(e.get("credits", 0) for e in load_ledger())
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


def cmd_sync():
    """Send what is queued in art_raw/_uploads.json (signed links from SJinn, valid about an hour), then pull."""
    q = RAW / "_uploads.json"
    jobs = load(q) if q.exists() else []
    for j in jobs:
        if j.get("done"):
            continue
        f = ROOT / j["file"]
        if not f.exists():
            print("UPLOAD FAILED  {}: file missing".format(j["file"]))
            continue
        try:
            req = urllib.request.Request(j["put_url"], data=f.read_bytes(), method="PUT",
                                         headers={"Content-Type": j["content_type"]})
            with urllib.request.urlopen(req, timeout=120) as r:
                r.read()
            j["done"] = today()
            print("uploaded  {} -> {}".format(j["file"], j["asset_url"]))
        except Exception as e:
            print("UPLOAD FAILED  {}: {}  (the link may have expired: ask Claude for a new one)".format(j["file"], e))
    if jobs:
        save(q, jobs)
    cmd_pull()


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
    colours += [c for c in style["targets"].get("accents", []) if c not in colours]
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


def _labels(mask):
    """Every connected foreground region (4-neighbour): an array of labels (0 = none) and each label's box."""
    import numpy as np
    h, w = mask.shape
    lab = np.zeros((h, w), dtype=np.int32)
    boxes = {}
    ys, xs = np.nonzero(mask)
    n = 0
    for y0, x0 in zip(ys, xs):
        if lab[y0, x0]:
            continue
        n += 1
        stack = [(y0, x0)]
        lab[y0, x0] = n
        x_min = x_max = x0
        y_min = y_max = y0
        while stack:
            y, x = stack.pop()
            if x < x_min: x_min = x
            if x > x_max: x_max = x
            if y < y_min: y_min = y
            if y > y_max: y_max = y
            for ny, nx in ((y + 1, x), (y - 1, x), (y, x + 1), (y, x - 1)):
                if 0 <= ny < h and 0 <= nx < w and mask[ny, nx] and not lab[ny, nx]:
                    lab[ny, nx] = n
                    stack.append((ny, nx))
        boxes[n] = (x_min, y_min, x_max + 1, y_max + 1)
    return lab, boxes


def _own_masks(small, ordered):
    """For objects whose boxes overlap (a big building beside its neighbours): per box, the pixels of the regions
    that are its own, so a neighbour's corner inside the rectangle is not cut into the sprite. A region belongs
    to the box that holds all of it; held by several, to the one whose centre is nearest. None for a box that
    overlaps no other: it is cut as a plain rectangle, as always."""
    import numpy as np
    def meets(p, q):
        return p[0] < q[2] and q[0] < p[2] and p[1] < q[3] and q[1] < p[3]
    if not any(meets(p, q) for i, p in enumerate(ordered) for q in ordered[i + 1:]):
        return [None] * len(ordered)
    lab, regions = _labels(small)
    owner = np.zeros(len(regions) + 1, dtype=np.int32) - 1
    for n, r in regions.items():
        inside = [i for i, b in enumerate(ordered) if b[0] <= r[0] and b[1] <= r[1] and r[2] <= b[2] and r[3] <= b[3]]
        if inside:
            cx, cy = (r[0] + r[2]) / 2, (r[1] + r[3]) / 2
            owner[n] = min(inside, key=lambda i: (cx - (ordered[i][0] + ordered[i][2]) / 2) ** 2
                                                 + (cy - (ordered[i][1] + ordered[i][3]) / 2) ** 2)
    own = owner[lab]
    return [own == i for i in range(len(ordered))]


def _is_background(rgb):
    """True where a pixel is the magenta key or a shadow cast on it (same hue, darker)."""
    import numpy as np
    a = rgb.astype(np.float32) / 255.0
    r, g, b = a[..., 0], a[..., 1], a[..., 2]
    mx, mn = a.max(axis=2), a.min(axis=2)
    d = mx - mn
    sat = np.where(mx > 0, d / np.maximum(mx, 1e-6), 0)
    hue = np.zeros_like(mx)
    m = d > 1e-6
    rm, gm, bm = m & (mx == r), m & (mx == g) & (mx != r), m & (mx == b) & (mx != r) & (mx != g)
    hue[rm] = (60 * ((g - b)[rm] / d[rm])) % 360
    hue[gm] = 60 * ((b - r)[gm] / d[gm]) + 120
    hue[bm] = 60 * ((r - g)[bm] / d[bm]) + 240
    # up to 332: plaza-2 came back on a muted magenta (194,66,140), hue 325; terracotta sits near 15, red near 0
    return (hue > 286) & (hue < 332) & (sat > 0.55) & (mx > 0.30)


def cmd_pack(sid):
    import numpy as np
    from PIL import Image, ImageDraw, ImageFilter
    style, assets = load(STYLE_FILE), load(ASSETS_FILE)
    sheet = sheet_of(assets, sid)
    if not sheet.get("url"):
        die("'{}' has no result recorded.".format(sid))
    src = raw_path(sid, sheet["task"], sheet["url"])
    if not src.exists():
        die("not pulled yet: run  python tools/art/art.py pull")
    if not PALETTE_FILE.exists():
        die("no palette yet: run  python tools/art/art.py palette")
    half = style["targets"]["iso_tile_w"] // 2
    pal = [tuple(c) for c in load(PALETTE_FILE)["colours"]]
    pal_img = Image.new("P", (1, 1))
    flat = [v for c in pal for v in c]
    pal_img.putpalette(flat + flat[:3] * (256 - len(pal)))

    im = Image.open(src).convert("RGB")
    if sheet.get("region"):
        x, y, w, h = sheet["region"]
        im = im.crop((round(x * im.width), round(y * im.height),
                      round((x + w) * im.width), round((y + h) * im.height)))
    a = np.asarray(im, np.uint8)
    fg = ~_is_background(a)
    # shave 2 px off every edge of the foreground: removes the pink JPEG fringe, harmless at this pixel size
    fg = np.asarray(Image.fromarray((fg * 255).astype("uint8")).filter(ImageFilter.MinFilter(5))) > 0
    work = 4                                                           # find objects at 1/4 size: fast and noise-proof
    small = np.asarray(Image.fromarray(fg).resize((im.width // work, im.height // work), Image.NEAREST))
    boxes = _blobs(small, min_area=(im.width // work) * (im.height // work) // 300)
    # An object drawn in two pieces (a cannon and its pile of shot) comes back as two blobs: join the two
    # nearest boxes until the count matches the spec.
    def _gap(p, q):
        dx = max(q[0] - p[2], p[0] - q[2], 0)
        dy = max(q[1] - p[3], p[1] - q[3], 0)
        return dx + dy
    def _area(b):
        return (b[2] - b[0]) * (b[3] - b[1])
    while len(boxes) > len(sheet["cells"]):
        # the smallest piece joins its nearest neighbour. (Before 2026-12-06: the two nearest boxes of all, which
        # joined two big buildings whose rectangles overlap and left a plank pile as an object of its own.)
        i = min(range(len(boxes)), key=lambda k: _area(boxes[k]))
        j = min((k for k in range(len(boxes)) if k != i), key=lambda k: (_gap(boxes[i], boxes[k]), _area(boxes[k])))
        p, q = boxes[i], boxes[j]
        boxes = [b for k, b in enumerate(boxes) if k not in (i, j)] + [(min(p[0], q[0]), min(p[1], q[1]), max(p[2], q[2]), max(p[3], q[3]))]
    rows = {}
    row_h = im.height / work / sheet["rows"]
    for b in boxes:
        rows.setdefault(int(((b[1] + b[3]) / 2) // row_h), []).append(b)
    ordered = [b for r in sorted(rows) for b in sorted(rows[r], key=lambda b: b[0])]

    own = _own_masks(small, ordered)
    cells = sheet["cells"]
    report = []
    if len(ordered) != len(cells):
        report.append("REDO  found {} objects, the spec lists {}".format(len(ordered), len(cells)))
    # The backdrop must be ONE flat magenta.  Measure the frame of the picture: anything there that is not the
    # key colour (terrain, a brown backdrop, a gradient) fails the sheet before anyone has to look at it.
    raw_bg = _is_background(a)
    edge = np.concatenate([raw_bg[:12].ravel(), raw_bg[-12:].ravel(), raw_bg[:, :12].ravel(), raw_bg[:, -12:].ravel()])
    key_px = a[raw_bg]
    spread = float(key_px.std(axis=0).max()) if len(key_px) else 99.0
    if edge.mean() < 0.97:
        report.append("REDO  backdrop: only {:.0%} of the picture's frame is magenta (terrain or another colour got in)".format(edge.mean()))
    elif spread > 22:
        report.append("REDO  backdrop: the magenta is not one flat colour (shades vary by {:.0f})".format(spread))
    out_dir = RAW / "_packed" / sid
    out_dir.mkdir(parents=True, exist_ok=True)
    thumbs = []
    for k_cell, (cell, b) in enumerate(zip(cells, ordered)):
        x0, y0, x1, y1 = [v * work for v in b]
        pad = work
        x0, y0, x1, y1 = max(0, x0 - pad), max(0, y0 - pad), min(im.width, x1 + pad), min(im.height, y1 + pad)
        clipped = x0 == 0 or y0 == 0 or x1 == im.width or y1 == im.height
        m = fg[y0:y1, x0:x1].astype(np.float32)
        if k_cell < len(own) and own[k_cell] is not None:               # its own pixels only (boxes overlap)
            mine = Image.fromarray(own[k_cell]).filter(ImageFilter.MaxFilter(3)).resize(
                (small.shape[1] * work, small.shape[0] * work), Image.NEAREST)
            mine = np.asarray(mine)
            full = np.zeros(fg.shape, dtype=bool)
            full[:mine.shape[0], :mine.shape[1]] = mine[:fg.shape[0], :fg.shape[1]]
            m = m * full[y0:y1, x0:x1]
        rgb = a[y0:y1, x0:x1].astype(np.float32) * m[..., None]       # premultiplied: no magenta bleeds in on downscale
        tw = cell.get("px_w") or (cell["footprint"][0] + cell["footprint"][1]) * half   # px_w: things that are not a tile wide
        if cell.get("px_h"):                                           # px_h: people are sized by height, whatever they hold
            tw = max(1, round(cell["px_h"] * (x1 - x0) / (y1 - y0)))
        th = max(1, round(tw * (y1 - y0) / (x1 - x0)))
        small_rgb = np.stack([np.asarray(Image.fromarray(rgb[..., k]).resize((tw, th), Image.BOX)) for k in range(3)], axis=2)
        small_a = np.asarray(Image.fromarray(m).resize((tw, th), Image.BOX))
        colour = (small_rgb / np.maximum(small_a[..., None], 1e-3)).clip(0, 255).astype("uint8")
        sprite = Image.fromarray(colour).quantize(palette=pal_img, dither=Image.NONE).convert("RGBA")
        sprite.putalpha(Image.fromarray(((small_a >= 0.5) * 255).astype("uint8")))
        sprite.save(out_dir / (cell["id"] + ".png"))
        if sheet.get("hd", True) and (x1 - x0) >= tw * HD:
            # Sheets made with the clean reference come back as detailed as a polished redraw, so the
            # double-resolution sprite is cut from the sheet itself, in its own colours.  A hand polish in
            # art_raw/polish/ still overrides it.
            hw, hh = tw * HD, max(1, round(tw * HD * (y1 - y0) / (x1 - x0)))
            big = np.stack([np.asarray(Image.fromarray(rgb[..., k]).resize((hw, hh), Image.BOX)) for k in range(3)], axis=2)
            big_a = np.asarray(Image.fromarray(m).resize((hw, hh), Image.BOX))
            hd_sprite = Image.fromarray((big / np.maximum(big_a[..., None], 1e-3)).clip(0, 255).astype("uint8")).convert("RGBA")
            hd_sprite.putalpha(Image.fromarray(((big_a >= 0.5) * 255).astype("uint8")))
            hd_dir = RAW / "_packed_hd"
            hd_dir.mkdir(parents=True, exist_ok=True)
            if not (RAW / "polish" / (cell["id"] + ".jpg")).exists():
                hd_sprite.save(hd_dir / (cell["id"] + ".png"))
            sprite = hd_sprite.resize((tw * HD, hh), Image.NEAREST)        # the contact sheet shows what the game will show
        ok = not clipped
        report.append("{}  {:<12} {}x{} px, footprint {}x{}{}".format(
            "PASS" if ok else "REDO", cell["id"], tw, th, cell["footprint"][0], cell["footprint"][1],
            "" if ok else "  cut off by the sheet edge"))
        thumbs.append((cell["id"], ok, sprite))

    if thumbs:                                                         # contact sheet at 3x on a street-coloured ground
        z, gap = (1, 16) if any(t[2].width > 400 for t in thumbs) or sheet.get("hd", True) else (3, 16)
        W = sum(t[2].width * z + gap for t in thumbs) + gap
        H = max(t[2].height for t in thumbs) * z + 44
        sheet_img = Image.new("RGB", (W, H), (150, 138, 116))
        d = ImageDraw.Draw(sheet_img)
        x = gap
        for cid, ok, sp in thumbs:
            big = sp.resize((sp.width * z, sp.height * z), Image.NEAREST)
            sheet_img.paste(big, (x, H - 28 - big.height), big)
            d.text((x, H - 20), cid, fill=(255, 255, 255) if ok else (255, 60, 60))
            x += big.width + gap
        rev = RAW / "_review"
        rev.mkdir(parents=True, exist_ok=True)
        sheet_img.save(rev / (sid + ".png"))
        report.append("contact sheet: {}".format((rev / (sid + ".png")).relative_to(ROOT)))
    print("\n".join(report))


# ---- polish ------------------------------------------------------------------------------------------------

HD = 2          # a polished sprite holds HD x HD pixels for every pixel of the plain one


def cmd_polish():
    """Daniel may redraw an approved object at high resolution in another tool (so far: Grok), one object per
    image, on a flat pink or magenta backdrop, no shadow, same angle.  Drop it in art_raw/polish/<id>.jpg."""
    import numpy as np
    from PIL import Image, ImageDraw, ImageFilter
    assets = load(ASSETS_FILE)
    known = {c["id"]: (sid, c) for sid, sh in assets["sheets"].items() if sh.get("approved") for c in sh["cells"]}
    src_dir, out_dir = RAW / "polish", RAW / "_packed_hd"
    out_dir.mkdir(parents=True, exist_ok=True)
    half = load(STYLE_FILE)["targets"]["iso_tile_w"] // 2
    thumbs, report = [], []
    for f in sorted(src_dir.glob("*.*")):
        cid = f.stem
        if cid not in known:
            report.append("SKIP  {:<14} not an approved object id".format(cid))
            continue
        sid, cell = known[cid]
        plain = RAW / "_packed" / sid / (cid + ".png")
        if not plain.exists():
            report.append("SKIP  {:<14} pack {} first".format(cid, sid))
            continue
        a = np.asarray(Image.open(f).convert("RGB"), np.int16)
        edge = np.concatenate([a[:6].reshape(-1, 3), a[-6:].reshape(-1, 3), a[:, :6].reshape(-1, 3), a[:, -6:].reshape(-1, 3)])
        bg = np.median(edge, axis=0)
        # backdrop: close to the border colour AND in the pink family (strong red and blue, almost no green)
        is_bg = (np.abs(a - bg).sum(axis=2) < 110) & (a[..., 1] < 70) & (a[..., 0] > 120) & (a[..., 2] > 70)
        # ... and a shadow the other tool cast on the backdrop: the same pink, darker (red and blue alike, hardly any green)
        is_bg |= (a[..., 1] * 2.5 < np.minimum(a[..., 0], a[..., 2])) & (np.abs(a[..., 0] - a[..., 2]) < 60) & (a[..., 0] > 80)
        # ... and a hot-pink backdrop that is graded or shadowed (Grok's): strong red, almost no green, blue about half the red
        is_bg |= (a[..., 1] < 0.3 * a[..., 0]) & (a[..., 2] > 0.3 * a[..., 0]) & (a[..., 2] < 0.78 * a[..., 0]) & (a[..., 0] > 70)
        if not (bg[1] < 70 and bg[0] > 120 and bg[2] > 70):
            report.append("REDO  {:<14} backdrop is not pink/magenta (border colour {})".format(cid, [int(v) for v in bg]))
            continue
        fg = np.asarray(Image.fromarray((~is_bg * 255).astype("uint8")).filter(ImageFilter.MinFilter(5))) > 0
        ys, xs = np.nonzero(fg)
        x0, y0, x1, y1 = xs.min(), ys.min(), xs.max() + 1, ys.max() + 1
        clipped = x0 == 0 or y0 == 0 or x1 == a.shape[1] or y1 == a.shape[0]
        tw = Image.open(plain).width * HD                                  # same footprint as the plain sprite
        th = round(tw * (y1 - y0) / (x1 - x0))
        m = fg[y0:y1, x0:x1].astype(np.float32)
        rgb = a[y0:y1, x0:x1].astype(np.float32) * m[..., None]
        small = np.stack([np.asarray(Image.fromarray(rgb[..., k]).resize((tw, th), Image.BOX)) for k in range(3)], axis=2)
        sa = np.asarray(Image.fromarray(m).resize((tw, th), Image.BOX))
        sprite = Image.fromarray((small / np.maximum(sa[..., None], 1e-3)).clip(0, 255).astype("uint8")).convert("RGBA")
        sprite.putalpha(Image.fromarray(((sa >= 0.5) * 255).astype("uint8")))
        if not clipped:                                       # a redraw cut off by its frame is not used: the plain sprite stays
            sprite.save(out_dir / (cid + ".png"))
        report.append("{}  {:<14} {}x{} px".format("REDO" if clipped else "PASS", cid, tw, th)
                      + ("  cut off by the image edge" if clipped else ""))
        thumbs.append((cid, sprite))
    if thumbs:
        gap = 18
        W = sum(t[1].width + gap for t in thumbs) + gap
        H = max(t[1].height for t in thumbs) + 40
        img = Image.new("RGB", (W, H), (183, 161, 122))
        d = ImageDraw.Draw(img)
        x = gap
        for cid, sp in thumbs:
            img.paste(sp, (x, H - 26 - sp.height), sp)
            d.text((x, H - 20), cid, fill=(40, 30, 20))
            x += sp.width + gap
        (RAW / "_review").mkdir(parents=True, exist_ok=True)
        img.save(RAW / "_review" / "polish.png")
        report.append("contact sheet: art_raw/_review/polish.png")
    print("\n".join(report) or "nothing in art_raw/polish/")


# ---- publish ----------------------------------------------------------------------------------------------

def cmd_publish(only=None, preview=False):
    """Copy the sprites of every APPROVED sheet into static/buildings/ and rewrite static/buildings.json.
    With one sheet named: add or update only that sheet's sprites in the existing manifest and delete nothing (the
    full form rebuilds the manifest from what is packed HERE, and in a copy missing packed sheets it wiped them).
    --preview skips the approval check, for a working copy only, never Daniel's."""
    import shutil
    from PIL import Image
    assets = load(ASSETS_FILE)
    # one folder per kind of thing, so the art can be found by eye: static/buildings, characters, items, ships
    folder_of = lambda kind: {"people": "characters", "small objects": "items", "ships": "ships"}.get(kind, "buildings")
    folders = ("buildings", "characters", "items", "ships")
    for f in folders:
        (ROOT / "static" / f).mkdir(parents=True, exist_ok=True)
    written = set()
    manifest = {"about": "Isometric object sprites. anchor_x = the x of the sprite's lowest point, which sits on the near "
                         "corner of its footprint. footprint = [tiles along the left-front wall, tiles along the "
                         "right-front wall], measured from the sprite. Mirroring a sprite swaps the two. "
                         "Written by tools/art/art.py publish.",
                "sprites": {}}
    n = 0
    if only:
        if only not in assets["sheets"]:
            die("no sheet '{}'".format(only))
        if not assets["sheets"][only].get("approved") and not preview:
            die("'{}' is not approved: Daniel looks at it first.".format(only))
        old = load(ROOT / "static" / "buildings.json")
        manifest["sprites"] = dict(old.get("sprites", {}))
    if not only:                                              # the full form rebuilds everything: only where everything is packed
        gone = [c["id"] for k, sh in assets["sheets"].items() if sh.get("approved") for c in sh["cells"]
                if not (RAW / "_packed" / k / (c["id"] + ".png")).exists() and not (RAW / "_packed_hd" / (c["id"] + ".png")).exists()]
        if gone:
            die("{} approved sprite(s) are not packed in this copy ({}...): a full publish here would drop them from "
                "the manifest and delete their files. Use 'publish <sheet>' or pack them first.".format(len(gone), ", ".join(gone[:4])))
    for sid, sheet in assets["sheets"].items():
        if only and sid != only:
            continue
        if not sheet.get("approved") and not (only and preview):
            continue
        for cell in sheet["cells"]:
            src = RAW / "_packed" / sid / (cell["id"] + ".png")
            hd = RAW / "_packed_hd" / (cell["id"] + ".png")
            scale = 1
            if hd.exists():                                   # a polished redraw replaces the plain sprite
                src, scale = hd, HD
            if not src.exists():
                print("missing (run pack {}): {}".format(sid, cell["id"]))
                continue
            kind = cell.get("kind", sheet["what"])
            rel = folder_of(kind) + "/" + cell["id"] + ".png"
            shutil.copyfile(src, ROOT / "static" / rel)
            written.add(rel)
            im = Image.open(src).convert("RGBA")
            w, h = im.size
            # The lowest opaque pixels are the near corner of the object: that is where it touches the map.
            alpha = im.split()[3].load()
            xs = [x for y in range(h - 1, max(h - 4, -1), -1) for x in range(w) if alpha[x, y] > 0]
            auto = (round(sum(xs) / len(xs)) if xs else w // 2) / scale
            override = cell.get("anchor_x_hd") if scale > 1 else cell.get("anchor_x")   # spec may override
            w, h = round(w / scale), round(h / scale)        # sizes are in map pixels; 'scale' says how dense the image is
            half = load(STYLE_FILE)["targets"]["iso_tile_w"] // 2
            if override:
                anchor = round(override)
                fw, fd = max(1, round(anchor / half)), max(1, round((w - anchor) / half))
            else:
                # The spec says how many tiles the object covers; the sprite says which way round it lies.
                # (The lowest pixel alone is fooled by a barrel or a cart standing in front of the wall.)
                sw, sd = cell["footprint"]
                fw, fd = min(((sw, sd), (sd, sw)), key=lambda f: abs(auto - f[0] * half))
                anchor = round(w * fw / (fw + fd))
            manifest["sprites"][cell["id"]] = {"image": rel, "w": w, "h": h,
                                               "scale": scale, "anchor_x": anchor, "footprint": [fw, fd], "sheet": sid,
                                               "kind": kind}
            n += 1
    save(ROOT / "static" / "buildings.json", manifest)
    if only:                                                  # one sheet merged in: nothing else is touched
        print("published {} sprite(s) of {} into the manifest ({} sprites in all){}".format(
            n, only, len(manifest["sprites"]), " [PREVIEW, not approved]" if preview else ""))
        return
    stale = [p for f in folders for p in (ROOT / "static" / f).glob("*.png") if f + "/" + p.name not in written]
    for p in stale:                                           # a sprite that moved folder or is no longer published
        try:
            p.unlink()
        except OSError:                                       # deleting is not allowed from Claude's shell: set it aside
            aside = ROOT / "static" / "_to_delete"
            aside.mkdir(exist_ok=True)
            p.rename(aside / (p.parent.name + "__" + p.name))
    counts = {f: sum(1 for r in written if r.startswith(f + "/")) for f in folders}
    print("published {} sprite(s) -> static/: {}".format(n, ", ".join("{} {}".format(v, k) for k, v in counts.items())))


# ---- main -------------------------------------------------------------------------------------------------

def main(argv):
    if not argv:
        sys.exit(__doc__)
    preview = "--preview" in argv
    argv = [a for a in argv if a != "--preview"]          # a flag, not an argument (it once turned 'publish <sheet>' into the full publish)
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
    elif cmd == "reject" and len(args) == 1:
        cmd_reject(args[0], why)
    elif cmd == "sync":
        cmd_sync()
    elif cmd == "pull":
        cmd_pull()
    elif cmd == "palette":
        cmd_palette()
    elif cmd == "pack" and len(args) == 1:
        cmd_pack(args[0])
    elif cmd == "polish":
        cmd_polish()
    elif cmd == "publish" and len(args) == 1:
        cmd_publish(args[0], preview=preview)
    elif cmd == "publish":
        cmd_publish()
    else:
        sys.exit(__doc__)


if __name__ == "__main__":
    main(sys.argv[1:])
