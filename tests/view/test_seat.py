# -*- coding: utf-8 -*-
"""The seat host (c1600/server/seat_play.py): the person's desk over the spectator view (/play) and the 3D view (/play3d).

The host keeps its game in module globals and adds routes and a request guard to play_server's app,
so it runs in a process of its own: nothing here can leak into the other tests. Its files go to
runs/_test_seat/ (git-ignored), removed before and after.
Reviews: docs/archive/reviews/2026-12/2026-12-04_c16-qa_human-seat.md and its re-check; ..._c16-security_human-seat.md.
"""
import json, os, shutil, subprocess, sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
DIR = os.path.join(ROOT, "runs", "_test_seat")

DRIVER = r'''
import json, os, sys
ROOT, DIR, NEW = sys.argv[1], sys.argv[2], sys.argv[3] == "new"
sys.path.insert(0, ROOT)
from c1600.server import seat_play
args = ["--no-browser", "--dir", DIR, "--turns", "8"] + (["--new"] if NEW else ["--start", "1600"])
app = seat_play.main(args, serve=False)
c = app.test_client()
S, out = seat_play.S, {}
from c1600.sim import config
out["start"] = S["start"], config.START_1586_THIRDS
state = lambda **kw: c.get("/api/seat/state", **kw)
decide = lambda body: c.post("/api/seat/decide", json=body)
step = lambda: c.post("/api/spectate/step")
if not NEW:
    s = state().get_json()
    out["continued"] = {"turn": s["turn"], "over": s.get("over"), "ledgers": s["ledgers"]}
    print(json.dumps(out)); sys.exit(0)
out["first"] = state().status_code, state().get_json()["turn"]
for page, script, desk in (("/play", "spectate", "/static/seat.js"), ("/play3d", "vista3d/main.js", "/static/seat/dock.js")):   # the desk over the isometric view, the dock under the 3D one
    r = c.get(page); html = r.get_data(as_text=True)
    out[page] = r.status_code, desk in html, script in html
s0 = state().get_json()
out["screen"] = [[t["key"] for t in s0["tabs"]], sorted({c_["tab"] for c_ in s0["cards"]} - {t["key"] for t in s0["tabs"]}),
                 all(c_.get("sub") and c_.get("sub_name") for c_ in s0["cards"]), bool(s0["casa"].get("buildings")),
                 sorted(c_["sub"] for c_ in s0["cards"] if c_["verb"] == "HIRE" and not c_["sub"].startswith("obra:"))]
step()
out["unsealed_step_turn"] = state().get_json()["turn"]
out["foreign_origin"] = c.post("/api/spectate/step", headers={"Origin": "http://elsewhere.example"}).status_code
out["foreign_origin_get"] = state(headers={"Origin": "http://elsewhere.example"}).status_code
out["foreign_host"] = state(base_url="http://elsewhere.example").status_code
out["old_turn_route"] = c.post("/turn", json={}).status_code
out["too_big"] = c.post("/api/seat/decide", data="x" * 200000, content_type="application/json").status_code
d = decide({"orders": [{"verb": "GIFT", "house": "Bodega Castillo", "amount": 10}], "letters": ["say Taller Moreau: Buenos dias"]})
out["decide"] = d.status_code, d.get_json().get("ok")
out["second_seal"] = decide({"orders": [], "letters": []}).status_code
out["sealed_flag"] = state().get_json()["decided"]
step()
s = state().get_json()
out["after_step"] = s["turn"], [n["from"] for n in s["news"]]
sombra = next(r for r in s["ledgers"] if r["key"] == "sombra")
out["sombra_in_play"] = {"hidden": sombra.get("hidden"), "leader": sombra["leader"], "top": sombra["top"], "rank": sombra["rank"]}
# a letter waits for the person: the state must still answer (the first review's RED)
S["aa"].apply(S["sim"], "Obraje de Getsemaní", "OFFER {} | GREMIO clothing 30".format(S["name"]), S["sim"].turn)
r = state()
out["letter_waiting"] = r.status_code, len((r.get_json() or {}).get("letters") or [])
codes = []
while True:
    r = state(); codes.append(r.status_code); s = r.get_json()
    if s.get("over"):
        break
    decide({"orders": [], "letters": []}); step()
out["codes"] = sorted(set(codes))
out["end"] = {"turn": s["turn"], "over": s["over"], "sombra_top": len(next(r for r in s["ledgers"] if r["key"] == "sombra")["top"]),
              "ledgers": s["ledgers"]}
out["after_end_decide"] = decide({"orders": [], "letters": []}).status_code
step()
out["after_end_turn"] = state().get_json()["turn"]
print(json.dumps(out))
'''


def _drive(new):
    env = dict(os.environ, PYTHONUTF8="1")
    r = subprocess.run([sys.executable, "-c", DRIVER, ROOT, DIR, "new" if new else "continue"], cwd=ROOT, env=env,
                       capture_output=True, text=True, encoding="utf-8", timeout=600)
    assert r.returncode == 0, r.stderr[-2000:]
    return json.loads(r.stdout.strip().splitlines()[-1])


def test_seat_host_end_to_end():
    shutil.rmtree(DIR, ignore_errors=True)
    try:
        o = _drive(new=True)
        assert o["first"] == [200, 1]
        assert o["start"] == ["1586", True]                        # a new game: the city after Drake's fire
        assert o["/play"] == [200, True, True] and o["/play3d"] == [200, True, True]
        # the seat's screen (SEAT_UI_PLAN S1): the four tabs, every card on one of them, the house's works, hands on their works' own sub-tab
        assert o["screen"] == [["persona", "casa", "gremio", "cabildo"], [], True, True, []]
        assert o["unsealed_step_turn"] == 1                        # no turn before the desk is sealed
        assert o["foreign_origin"] == 403 and o["foreign_origin_get"] == 403 and o["foreign_host"] == 403
        assert o["old_turn_route"] == 409                          # the old game UI cannot move the city
        assert o["too_big"] == 413
        assert o["decide"] == [200, True]
        assert o["second_seal"] == 409 and o["sealed_flag"] is True
        turn, writers = o["after_step"]
        assert turn == 2 and "Taller Moreau" in writers and "Bodega Castillo" in writers   # a letter answered, a gift thanked
        assert o["sombra_in_play"] == {"hidden": True, "leader": "", "top": [], "rank": None}
        assert o["letter_waiting"][0] == 200 and o["letter_waiting"][1] >= 1
        assert o["codes"] == [200]
        assert o["end"]["turn"] == 8 and o["end"]["over"] is True and o["end"]["sombra_top"] == 5   # shown at the close
        assert o["after_end_decide"] == 409 and o["after_end_turn"] == 8

        c = _drive(new=False)                                      # continue the saved game: the same game
        assert c["continued"]["turn"] == 8 and c["continued"]["over"] is True
        assert c["start"] == ["1586", True]                        # it keeps its own start, whatever --start says
        assert c["continued"]["ledgers"] == o["end"]["ledgers"]
    finally:
        shutil.rmtree(DIR, ignore_errors=True)


PLAY = r'''
import hashlib, json, os, sys
ROOT, DIR, MODE, UPTO = sys.argv[1], sys.argv[2], sys.argv[3], int(sys.argv[4])
sys.path.insert(0, ROOT)
from c1600.server import seat_play
args = ["--no-browser", "--dir", DIR, "--turns", "20"] + (["--new"] if MODE == "new" else [])
app = seat_play.main(args, serve=False)
c = app.test_client()
S = seat_play.S
at_start = len(S["aa"]._overrides)
# the same play: a price order on the house's first good in turns 1-3 and 6-7, none after
while S["sim"].turn < UPTO:
    st = c.get("/api/seat/state").get_json()
    cards = [k for k in st["cards"] if k["verb"] == "PRICE"]
    early = S["sim"].turn <= 3 or S["sim"].turn in (6, 7)   # turns 6-7: an order still stands across the stop at 8
    c.post("/api/seat/decide", json={"orders": [cards[0]["order"]] if (cards and early) else [], "letters": []})
    c.post("/api/spectate/step")
h = lambda x: hashlib.sha1(json.dumps(x, sort_keys=True, default=str).encode()).hexdigest()
print(json.dumps({"turn": S["sim"].turn, "logs": [h(t) for t in S["sim"].log], "orders_at_start": at_start,
                  "orders": len(S["aa"]._overrides), "ledgers": c.get("/api/seat/state").get_json()["ledgers"]}))
'''


def _play(mode, upto):
    env = dict(os.environ, PYTHONUTF8="1")
    r = subprocess.run([sys.executable, "-c", PLAY, ROOT, DIR, mode, str(upto)], cwd=ROOT, env=env,
                       capture_output=True, text=True, encoding="utf-8", timeout=600)
    assert r.returncode == 0, r.stderr[-2000:]
    return json.loads(r.stdout.strip().splitlines()[-1])


def test_a_continued_game_is_the_game_played_straight_through():
    """QA 2026-12-06 (land-human-seat, finding 1): stop at turn 8 with an order standing, continue to 16; it must
    equal 16 turns played at once: every turn log and the ledgers."""
    shutil.rmtree(DIR, ignore_errors=True)
    try:
        straight = _play("new", 16)
        shutil.rmtree(DIR, ignore_errors=True)
        stopped = _play("new", 8)
        assert stopped["orders"] > 0, "no order stands at the stop, so the continue checks no order table"
        continued = _play("continue", 16)
        assert continued["orders_at_start"] == stopped["orders"]      # the order table comes back with the city
        assert straight["turn"] == continued["turn"] == 16
        assert continued["logs"] == straight["logs"]
        assert continued["ledgers"] == straight["ledgers"]
    finally:
        shutil.rmtree(DIR, ignore_errors=True)


def test_the_3d_page_leaves_the_turn_to_the_desk():
    """VISTA_PLAN F: on /play3d the city never steps by itself, space and the right arrow do not move it, a key typed
    in the desk's fields is not the city's, and the desk drives the page through window.Vista3D."""
    page = open(os.path.join(ROOT, "static", "vista3d", "main.js"), encoding="utf-8").read()
    desk = open(os.path.join(ROOT, "static", "seat.js"), encoding="utf-8").read()
    assert "const SEAT = location.pathname" in page and "|| SEAT;" in page.split("let paused", 1)[1].split("\n", 1)[0]
    assert "if (SEAT && (e.key === ' ' || e.key === 'ArrowRight')) return;" in page
    assert "closest('input, select, textarea" in page
    assert "if (SEAT) window.Vista3D = {" in page and "followHouse(" in page
    assert "IS3D ? step3() : step()" in desk and "if (!IS3D) paused = true;" in desk
    dock = open(os.path.join(ROOT, "static", "seat", "dock.js"), encoding="utf-8").read()       # the 3D seat's screen: the same hooks
    assert "v.step()" in dock and "v.followHouse(st.house)" in dock and "/api/seat/decide" in dock
    places = open(os.path.join(ROOT, "static", "seat", "places.js"), encoding="utf-8").read()   # S3: the marks read the page through three calls
    assert all(call in page for call in ("kit: () =>", "eachFrame(fn)", "look(c, r, dist)")) and "/api/spectate/places" in places
    assert "V.kit()" in places and "V.eachFrame(frame)" in places and "P.load(st.house)" in dock
    # S5: a room is opened in a frame of the seat's screen, and the framed room hands Esc back; the keys never act in a field
    assert "&seat=1&embed=1" in dock and "e.data.seat === 'room-close'" in dock and "location.href = '/vista3d?room=" not in dock
    assert "parent.postMessage({ seat: 'room-close' }, location.origin)" in page and "return BARE || EMBED ? ''" in page
    assert "closest('input, select, textarea, [contenteditable]')" in dock and "k >= '1' && k <= '4'" in dock
    assert "go(house, name, n)" in places and "data-n=" in dock                      # S2: one of two works of one name, by its number


INQUIRY = r'''
import json, os, sys
ROOT, DIR = sys.argv[1], sys.argv[2]
sys.path.insert(0, ROOT)
os.environ["CEREBRO_PROVIDER"] = "offline"
from c1600.server import seat_play
from c1600.systems import intel
app = seat_play.main(["--no-browser", "--new", "--dir", DIR, "--turns", "8"], serve=False)
c, S, out = app.test_client(), seat_play.S, {}
state = lambda: c.get("/api/seat/state").get_json()
s = state()
who = next(h["name"] for h in s["houses"] if not h["me"])
out["who"], out["before"] = who, [s["inquiries"], s["gold"]]
out["preview"] = c.post("/api/seat/preview", json={"orders": [], "letters": ["spy " + who]}).get_json()["results"]
c.post("/api/seat/decide", json={"orders": [], "letters": ["spy " + who]})
c.post("/api/spectate/step")
s = state()
tl = S["pending"]["tl"]
out["turn2"] = {"turn": s["turn"], "inquiries": s["inquiries"], "letters": s["report"]["letters"], "report_turn": s["report"]["turn"]}
out["model"] = [l for l in intel.lines_for(tl.get("intel") or {}, S["name"]) if who in l]       # what a model-played house is told of it
out["facts"] = S["sim"].intel.learned[S["name"]][who]["facts"]
out["again"] = c.post("/api/seat/preview", json={"orders": [], "letters": ["spy " + who]}).get_json()["results"]
c.post("/api/seat/decide", json={"orders": [], "letters": []})
c.post("/api/spectate/step")
s = state()
out["turn3"] = {"turn": s["turn"], "inquiries": s["inquiries"]}
print(json.dumps(out))
'''


def test_a_letter_of_inquiry_is_answered_on_the_seats_screen():
    """The letter of inquiry costs 40 pesos and the engine keeps what it found (c1600/systems/intel.py): the seat's
    state carries it the turn after, for that house's page and the report, with the turn it was true, and it says what
    a model-played house's briefing says, no more (review 2026-12-27, finding 1)."""
    folder = os.path.join(ROOT, "runs", "_test_seat_inquiry")
    shutil.rmtree(folder, ignore_errors=True)
    try:
        r = subprocess.run([sys.executable, "-c", INQUIRY, ROOT, folder], cwd=ROOT, env=dict(os.environ, PYTHONUTF8="1"),
                           capture_output=True, text=True, encoding="utf-8", timeout=600)
        assert r.returncode == 0, r.stderr[-2000:]
        o = json.loads(r.stdout.strip().splitlines()[-1])
    finally:
        shutil.rmtree(folder, ignore_errors=True)
    who = o["who"]
    assert o["before"][0] == {"learned": [], "watched": []}
    assert o["preview"][0]["ok"] and o["preview"][0]["message"] == "Cuesta 40 pesos." and o["preview"][0]["words"] == "Mandas averiguar las cuentas de {}".format(who)
    t2 = o["turn2"]
    assert t2["turn"] == 2 and t2["report_turn"] == 1 and t2["letters"][0]["kind"] == "SPY" and t2["letters"][0]["ok"]
    got = t2["inquiries"]["learned"]
    assert [(q["about"], q["turn"]) for q in got] == [(who, 1)]                 # the turn it was true: the turn the letter went
    said, facts = got[0]["said"], o["facts"]
    assert said.startswith("caja {} peso".format(round(facts["GOLD"]))) and said.endswith(".")
    assert ("guarda " in said) == bool(facts.get("STOCK")) and ("vende " in said) == bool(facts.get("PRICE"))
    assert len(o["model"]) == 1 and "(turn 1): cash {:.0f}".format(facts["GOLD"]) in o["model"][0]      # the same figure the model reads
    assert not o["again"][0]["ok"] and o["again"][0]["message"].startswith("Mandaste averiguar las cuentas de {} hace 1 vuelta".format(who))
    assert o["turn3"]["turn"] == 3 and o["turn3"]["inquiries"]["learned"] == got                         # it stays on the house's page
