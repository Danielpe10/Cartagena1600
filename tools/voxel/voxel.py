"""The gate of the 3D view's building kit (docs/view/VISTA_3D_PLAN.md, section 8 and stage 2.2).

    python tools/voxel/voxel.py check                                  # the specs in studio/voxels.json, no server needed
    python tools/voxel/voxel.py sheet [http://127.0.0.1:5000] [out_dir]   # the contact sheet, a picture a page

check reads studio/voxels.json and static/buildings.json and fails (exit 1) when a spec cannot be built as written:
a colour that is not #rrggbb, a house that names a palette, door or balcony the kit does not have, a share or a count
out of range, a shape with no sizes, a prefix that matches no sprite, a sprite whose height cannot be read or is out
of range. It also lists, as notes, the buildings that still fall to the last, catch-all rule.

sheet needs a running server. It asks the page how many pages the contact sheet has and takes each with
tools/qa/shots3d.py (the Chrome or Edge on the machine, in software). The pictures are for the studio's QA and then
for Daniel: approval of a look is his alone. Works on Python 3.9.
"""
import io
import json
import os
import re
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(ROOT, "tools", "qa"))
HEX = re.compile(r"^#[0-9a-fA-F]{6}$")
BALCONIES = ("none", "short", "long")
MAX_HEIGHT = 14.0          # picture tiles; the tallest sprite today (a cathedral tower) is under this


def _load(rel):
    with io.open(os.path.join(ROOT, rel), encoding="utf-8") as f:
        return json.load(f)


def _colours(node, path, bad):
    """Every string that starts with # anywhere under node must be a colour."""
    if isinstance(node, dict):
        for k, v in node.items():
            _colours(v, path + "." + k, bad)
    elif isinstance(node, list):
        for i, v in enumerate(node):
            _colours(v, "%s[%d]" % (path, i), bad)
    elif isinstance(node, str) and node.startswith("#") and not HEX.match(node):
        bad.append("%s: '%s' is not a colour (#rrggbb)" % (path, node))


def check(vox=None, sprites=None):
    """Returns (failures, notes): two lists of plain sentences."""
    vox = vox or _load("studio/voxels.json")
    sprites = sprites or _load("static/buildings.json")["sprites"]
    built = {i: s for i, s in sprites.items() if s.get("kind") != "people"}
    fails, notes = [], []
    _colours({k: v for k, v in vox.items() if k != "concept"}, "voxels", fails)

    rules = (vox.get("kinds") or {}).get("rules") or []
    if not rules or rules[-1].get("prefix") != [""]:
        fails.append("kinds.rules must end with the catch-all rule (prefix [\"\"])")
    for n, rule in enumerate(rules):
        where = "kinds.rules[%d]" % n
        for pre in rule.get("prefix", []):
            if pre and not any(i.startswith(pre) for i in built):
                fails.append("%s: prefix '%s' matches no sprite in static/buildings.json" % (where, pre))
        if "shape" in rule:
            if rule["shape"] not in (vox.get("props") or {}):
                fails.append("%s: shape '%s' has no sizes under props" % (where, rule["shape"]))
        elif rule.get("roof") not in ("tile", "thatch", "flat", "none"):
            fails.append("%s: roof '%s' is not tile, thatch, flat or none" % (where, rule.get("roof")))

    def rule_for(i):
        return next((r for r in rules if any(i.startswith(p) for p in r.get("prefix", []))), {})

    kit = vox.get("kit") or {}
    houses = kit.get("houses") or []
    if houses and houses[-1].get("prefix") != [""]:
        fails.append("kit.houses must end with the catch-all entry (prefix [\"\"])")
    for n, h in enumerate(houses):
        where = "kit.houses[%d] (%s)" % (n, ", ".join(h.get("prefix", [])) or "catch-all")
        for pre in h.get("prefix", []):
            if pre and not any(i.startswith(pre) and rule_for(i).get("body") == "lime" for i in built):
                fails.append("%s: prefix '%s' matches no lime-washed building, so it changes nothing" % (where, pre))
        if h.get("walls") not in (kit.get("palettes") or {}):
            fails.append("%s: walls '%s' is not a palette of the kit" % (where, h.get("walls")))
        if h.get("door") not in (kit.get("doors") or {}):
            fails.append("%s: door '%s' is not a door of the kit" % (where, h.get("door")))
        if h.get("balcony", "none") not in BALCONIES:
            fails.append("%s: balcony '%s' is not none, short or long" % (where, h.get("balcony")))
        if not 0 <= h.get("wing", 0) <= 1:
            fails.append("%s: wing %s is not a share between 0 and 1" % (where, h.get("wing")))
        if not (isinstance(h.get("windows", 1), int) and 0 <= h.get("windows", 1) <= 3):
            fails.append("%s: windows %s is not a whole number from 0 to 3" % (where, h.get("windows")))
    for name, pal in (kit.get("palettes") or {}).items():
        if not pal:
            fails.append("kit.palettes.%s is empty" % name)
    for name, d in (kit.get("doors") or {}).items():
        if not (0 < d.get("w", 0) <= 6 and 0 < d.get("h", 0) <= 8):
            fails.append("kit.doors.%s: w and h must be blocks, up to 6 wide and 8 high" % name)

    scale = vox.get("scale") or {}
    for i, s in sorted(built.items()):
        fp = s.get("footprint") or [1, 1]
        if "h" not in s:
            fails.append("sprite %s has no height (h) to read a building's height from" % i)
            continue
        tall = max(scale.get("min_height", 0.75), (s["h"] - (fp[0] + fp[1]) * 16) / float(scale.get("px_per_unit", 32)))
        if tall > MAX_HEIGHT:
            fails.append("sprite %s would stand %.1f tiles tall, over %.0f" % (i, tall, MAX_HEIGHT))

    last = rules[-1] if rules else None
    plain = sorted(i for i, s in built.items() if s.get("kind") == "buildings" and rule_for(i) is last
                   and next((h for h in houses if any(i.startswith(p) for p in h.get("prefix", []))), None) is (houses[-1] if houses else None))
    if plain:
        notes.append("%d buildings have no entry of their own and take the catch-all house: %s" % (len(plain), ", ".join(plain)))
    stone = sorted(i for i in built if rule_for(i).get("body") == "stone")
    if stone:
        notes.append("%d stone buildings are still plain bodies with one door (stage 2.3): %s" % (len(stone), ", ".join(stone)))
    return fails, notes


def sheet(base, out_dir):
    import shots3d
    exe = shots3d.browser()
    out_dir = os.path.abspath(out_dir)
    os.makedirs(out_dir, exist_ok=True)
    dom = subprocess.run([exe, "--headless=new", "--use-angle=swiftshader", "--enable-unsafe-swiftshader",
                          "--user-data-dir=" + os.path.join(out_dir, "_profile_pages"), "--virtual-time-budget=20000",
                          "--dump-dom", base + "/vista3d?sheet=1"], capture_output=True, timeout=180).stdout.decode("utf-8", "replace")
    m = re.search(r'data-sheet-pages="(\d+)"', dom)
    if not m:
        print("The page did not say how many pages the contact sheet has: is the server running at %s?" % base)
        return 1
    pages = int(m.group(1))
    print("contact sheet: %d pages -> %s" % (pages, out_dir))
    failed = [n for n in range(1, pages + 1) if not shots3d.shoot(exe, base, "sheet%d" % n, out_dir)]
    return 1 if failed else 0


def main():
    args = sys.argv[1:]
    if args[:1] == ["check"]:
        fails, notes = check()
        for line in notes:
            print("note: " + line)
        for line in fails:
            print("FAIL: " + line)
        print("voxel check: %s" % ("%d failures" % len(fails) if fails else "passed"))
        return 1 if fails else 0
    if args[:1] == ["sheet"]:
        base = args[1].rstrip("/") if len(args) > 1 and args[1].startswith("http") else "http://127.0.0.1:5000"
        rest = [a for a in args[1:] if not a.startswith("http")]
        return sheet(base, rest[0] if rest else os.path.join(ROOT, "logs", "vista3d_shots", "sheet"))
    print(__doc__)
    return 2


if __name__ == "__main__":
    sys.exit(main())
