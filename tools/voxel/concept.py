"""The 3D view's concept pictures (docs/view/VISTA_PLAN.md, gate 1): the city ('concept', approved 2026-12-15) and one
per part still to be drawn from approved art (plan B1, B2), named after the command: 'people' is 'concept_people'.

    python tools/voxel/concept.py status
    python tools/voxel/concept.py emit                  # the SJinn request, compiled from studio/voxels.json
    python tools/voxel/concept.py reference <url>       # the uploaded reference image's link
    python tools/voxel/concept.py record <task> <url>   # a result came back; spend goes to the art ledger
    python tools/voxel/concept.py approve               # only after Daniel's yes
    python tools/voxel/concept.py reject --why "..."
    python tools/voxel/concept.py people emit           # the same steps for another picture: people (plan B1);
                                                        # landmarks, harbour, poor (plan B2); rooms (plan D)

Same rules as tools/art/art.py: a request is compiled, never written by hand; one result out at a time; spend is
written to art_raw/ledger.json (git-ignored), never to a published file; approval only on Daniel's word.
"""
import datetime
import json
import pathlib
import sys

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parent.parent
VOX_FILE = ROOT / "studio" / "voxels.json"
sys.path.insert(0, str(ROOT / "tools" / "art"))
import art  # noqa: E402  (the studio's ledger: load_ledger / save_ledger)


def die(msg):
    sys.exit("STOPPED: " + msg)


def today():
    return datetime.date.today().isoformat()


def load():
    return json.loads(VOX_FILE.read_text(encoding="utf-8"))


def save(d):
    VOX_FILE.write_text(json.dumps(d, indent=2, ensure_ascii=False) + "\n", encoding="utf-8", newline="\n")


def request(c):
    if not (c.get("reference") or {}).get("url"):
        die("the reference image has no link yet: upload it, then `concept.py reference <url>`.")
    return {"model": c["model"], "prompt": " ".join(c["lines"]), "image_urls": [c["reference"]["url"]] + list(c.get("style_urls") or []),
            "aspect_ratio": c["aspect_ratio"], "resolution": c["resolution"]}


PARTS = ("people", "maria", "landmarks", "harbour", "poor", "rooms", "rooms_food", "rooms_works", "halls", "animals", "trades")   # the other pictures, each its own entry in voxels.json


def main(args):
    d = load()
    part = args[0] if args and args[0] in PARTS else None
    if part:
        args = args[1:]
    key = "concept_" + part if part else "concept"
    if key not in d:
        die("no " + key + " in studio/voxels.json.")
    c = d[key]
    cmd = args[0] if args else "status"
    if cmd == "status":
        print(json.dumps({k: c.get(k) for k in ("task", "url", "recorded", "approved")}, indent=2))
        print("rejected:", len(c.get("rejected") or []))
    elif cmd == "emit":
        if c.get("url") and not c.get("approved"):
            die("a result is waiting for Daniel's verdict: approve or reject it first.")
        if c.get("approved"):
            die("the concept is approved; reject it with a reason before asking for another.")
        print(json.dumps(request(c), indent=2, ensure_ascii=False))
    elif cmd == "reference" and len(args) == 2:
        c["reference"]["url"] = args[1]
        save(d)
        print("reference ->", args[1])
    elif cmd == "record" and len(args) == 3:
        if c.get("task"):
            c.setdefault("rejected", []).append({"task": c["task"], "url": c.get("url"), "why": "replaced", "at": today()})
        c.update({"task": args[1], "url": args[2], "recorded": today(), "approved": None})
        save(d)
        ledger = art.load_ledger()
        ledger.append({"at": today(), "stage": "vista3d-" + key.replace("_", "-"), "credits": c["credits"]})
        art.save_ledger(ledger)
        print("recorded", key, "->", args[1])
    elif cmd == "approve":
        if not c.get("url"):
            die("nothing to approve.")
        c["approved"] = today()
        if not part:
            d["approved"] = today()                                   # the kit's parent: the city picture alone
        save(d)
        print(key, "approved", today())
    elif cmd == "reject":
        why = " ".join(args[args.index("--why") + 1:]) if "--why" in args else ""
        if not why:
            die('say why:  reject --why "..."')
        if not c.get("task"):
            die("no result to reject.")
        c.setdefault("rejected", []).append({"task": c["task"], "url": c.get("url"), "why": why, "at": today()})
        for k in ("task", "url", "recorded", "approved"):
            c[k] = None
        save(d)
        print("rejected:", why)
    else:
        print(__doc__)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
