"""The briefing's bound: in the worst case, with every list a briefing reads filled past its cap with the longest
words, the briefing and the answer schema stay inside cerebro_cartagena.BRIEFING_TOKEN_BUDGET and
SCHEMA_TOKEN_BUDGET. Moved from tests/agents/test_brain.py on 2026-12-21: the slow budget checks are files of
their own, so pytest-xdist runs them beside the rest of the suite."""
import os, sys, re
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
from c1600.sim import config
import pytest
from c1600.sim.engine import SimEngine


def _brain():
    root = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    from c1600.brain import cerebro_cartagena
    return cerebro_cartagena


def _censos_for_the_bound(monkeypatch, e, cast, houses):
    """The convent's lines at their longest (QA 2026-12-17, F1): every cast building pledged, those razed by the 1586
    start too (pledged, then burned: a state the game reaches), so one house has more censos than a briefing shows; and
    more remates open than a briefing offers, seized from the houses with the longest names. A free building's CENSO
    offer (~57 tokens) weighs what the censo line and REDIMIR it would stand for do (~58), so pledging all is the bound.
    Nothing is seized from the cast and no remate closes in the run. Returns the cast's censos."""
    from c1600.systems import censos
    monkeypatch.setattr(config, "CENSO_ARREARS_TURNS", 1000)
    monkeypatch.setattr(config, "CENSO_REMATE_TURNS", 1000)
    cb = e.censos
    for a in [a for a in e.agents if a.name in cast]:
        for b in a.buildings:
            was = b.condition
            b.condition = "sound" if was == "razed" else was
            if censos.unfit(b) is None:
                assert cb.take(e, a, a.name, b, {"amount": float(int(cb.most_on(b)))}, e.turn, False)[0]
            b.condition = was
    for name in houses:
        if len(cb.open_remates()) > config.CENSO_OFFER_MAX:
            break
        h = next(a for a in e.agents if a.name == name)
        b = next((b for b in getattr(h, "buildings", None) or [] if censos.unfit(b) is None), None)
        if b is not None and isinstance(getattr(h, "licenses", None), set) and \
                cb.take(e, h, name, b, {"amount": float(config.CENSO_MIN)}, e.turn, False)[0]:
            cb._seize(e, cb.on_building(b), h, e.turn, "rezago")
    pledged = [c for c in cb.open_censos() if c["house"] in cast]
    assert len(cb.open_remates()) > config.CENSO_OFFER_MAX and any(
        sum(c["house"] == h for c in pledged) > config.CENSO_BRIEF_MAX for h in cast)
    return pledged


def _abasto_for_the_bound(e, holder, houses):
    """The abasto's lines at their longest (abasto.py): the holder makes every staple (a house may found a cistern and
    the meat mill, QA 2026-12-18 loose-ends, F1), holds each contract while it is cried again, so its briefing carries
    the contract line and the bid line of every row, with the longest figures; the lowest bid a rival's. Put in after a
    turn for its briefing and taken out before the next (_abasto_out), so the run itself is not fined or changed."""
    from c1600.systems import abasto
    b = abasto.book(e)
    for g in abasto.table(e):
        lo, hi = abasto.bounds(g)
        b.contracts[g] = {"holder": holder, "price": hi, "since": e.turn, "until": e.turn + 1000, "short_turns": 2,
                          "fines": 99999.5, "behind": 9999.5, "last": {"turn": e.turn, "due": 9999.5, "sold": 9999.5,
                                                                        "behind": 9999.5, "short": 9999.5, "fine": 99999.5}}
        if abasto.dry_mult(g) != 1.0:
            b.contracts[g]["dry_price"] = round(hi * abasto.dry_mult(g), 2)
        b.auctions[g] = {"opened": e.turn, "closes": e.turn + 1000, "floor": lo, "ceiling": hi,
                         "bids": {houses[0]: {"price": round(hi - 0.01, 2), "turn": e.turn, "seq": 1}}, "_bound": True}
        b.contracts[g]["_bound"] = True


def _abasto_out(e):
    from c1600.systems import abasto
    b = abasto.book(e)
    for d in (b.contracts, b.auctions):
        for g in [g for g, x in d.items() if x.get("_bound")]:
            d.pop(g)


def _fiel_for_the_bound(e, cast, houses, officer=None):
    """The Fiel Ejecutor's lines at their longest (fiel.py): a tasa on every good, high enough not to bind, so every good
    a cast house sells has its OVERCHARGE; one cast house the only regidor (officer; else the first), so it is the officer
    every turn and its INSPECT meets every other long line (QA 2026-12-18, F3: two regidores in turn missed them); and as
    many actas open against each as can be (FIEL_GRACE_TURNS: one a turn, collected after that many), their officer the
    house with the longest name."""
    from c1600.sim.resources import BASE_PRICES as _bp
    from c1600.systems import fiel
    for g in _bp:
        e.cabildo.tasas[g] = round(_bp[g] * 50.0, 2)
        e.cabildo._tasa_until[g] = e.turn + 1000
    e.cabildo.seats = dict({h: o for h, o in e.cabildo.seats.items() if o != "regidor"},
                           **{officer or next(h for h in cast if h != "El Gobernador"): "regidor"})
    fb = fiel.book(e)
    for aid in [k for k, a in fb.actas.items() if a.get("_bound")]:
        fb.actas.pop(aid)
    for h in cast:
        if h == "El Gobernador":
            continue
        for _ in range(int(config.FIEL_GRACE_TURNS)):
            aid, fb.next_id = fb.next_id, fb.next_id + 1
            fb.actas[aid] = {"id": aid, "house": h, "officer": houses[0], "goods": {}, "excess": 9999.5, "fine": 19999.0,
                             "turn": e.turn, "due": e.turn + 1000, "status": "open", "bribe": None, "_bound": True}


def _fill_every_list(tl: dict, cast: list, houses: list, goods: list, words: str) -> None:
    """Every list a briefing reads from the turn log, filled far past its cap with the longest
    names and figures (QA 2026-12-04, finding 4): debts both ways, cases, landings off the
    books, gifts, grants, goods held by the Crown, gremios with every house in them, the
    Cabildo with every house standing and voting, inquiries after the books, a household
    with many children and kin, a petition from every house, answers and words in the letters.
    Texts the engine writes (motions, petitions, terms) are the longest it writes; words are
    messages.MAX_WORDS long."""
    gov = "El Gobernador"
    big, t = 999999.5, int(tl.get("turn", 0))
    many = range(40)
    pol = tl.setdefault("politics", {})
    pol["loans"] = [{"id": 9000 + 2 * i + k, "lender": (houses[i % len(houses)] if k else c), "borrower": (c if k else houses[i % len(houses)]),
                     "balance": big - i, "rate": 0.25, "due": 1, "kind": "loan"}
                    for c in cast for i in many for k in (0, 1)]
    pol["docket"] = [{"kind": "case", "case_kind": ("debt", "denounce")[i % 2], "id": 8000 + i, "house": houses[i % len(houses)],
                      "against": cast[i % len(cast)], "amount": big, "filed": t} for i in many]
    pol["_mine"] = {c: [{"qty": big, "good": goods[i % len(goods)], "turn": t, "cost": big, "status": "found"} for i in many] for c in cast + [gov]}
    pol["gifts"] = [{"from": houses[i % len(houses)], "to": to, "amount": big, "turn": t} for i in many for to in cast + [gov]] + \
                   [{"from": c, "to": houses[i % len(houses)], "amount": big, "turn": t} for i in many for c in cast]
    pol["grants"] = [{"turn": t, "house": c, "what": "industry", "revoked": bool(i % 2)} for i in many for c in cast]
    pol["impounded"] = {h: {g: big for g in goods} for h in houses + cast}
    tl["gremios"] = {"gremios": {g: {"good": g, "floor": big, "members": houses + cast, "since": t,
                                     "breaches": {h: 2 for h in houses + cast}, "fines": {h: big for h in houses + cast},
                                     "motion": {"by": houses[0], "floor": big, "agreed": houses + cast}} for g in goods},
                     "proposals": {}, "events": []}
    # The cast sits (QA 2026-12-08: a seated house reads the council's menu), the last election is told, Honra is shown.
    tl["cabildo"] = {"seats": {h: ("alcalde" if i < 2 else "regidor") for i, h in enumerate(cast + houses[:8 - len(cast)])},
                     "candidates": houses + cast, "ballots": {c: houses[0] for c in cast}, "next_election": t + 4,
                     "last_result": {h: 99 for h in houses + cast}, "term_from": t,
                     "motions": [{"id": 700 + i, "by": houses[i % len(houses)], "text": "proponer a {} para licencia de comercio".format(houses[0]), "status": ("open", "passed")[i % 2],
                                  "votes": {h: bool(j % 2) for j, h in enumerate(houses + cast)}} for i in many],
                     "tasas": {g: {"cap": big, "until": t + 99} for g in goods}}
    intel = tl.setdefault("intel", {})
    intel["watched"] = {c: [{"by": houses[i % len(houses)], "turn": t} for i in many] for c in cast + [gov]}
    tl["people"] = {"year": 99, "events": [], "households": {c: {
        "head": {"name": "Bartolomé Hernández de Villalobos", "age": 99}, "steward": False, "surname": "Hernández de Villalobos y Mendoza",
        "spouse": {"name": "María de la Concepción", "age": 99},
        "children": [{"name": "Juan Nepomuceno de Villalobos", "sex": "m", "age": 99, "married": True} for _ in many],
        "married_out": [{"name": "María de los Dolores", "into": h} for h in houses],
        "kin": houses, "held_by": houses[0],
        "character": {"traits": ["codicioso", "envidioso"], "trait_notes": ["quiere saber lo que otros callan", "gana amigos con la mano abierta"],
                      "want": "ruina", "want_text": "ver caer a {}".format(houses[0]), "rival": houses[0]}} for c in cast}}
    tl["laurels"] = {h: {"mando": 999.5, "honra": 999.5 - i, "sombra": 999.5} for i, h in enumerate(houses + cast)}
    pet = tl.setdefault("petitions", {})
    pet["open"] = {h: {"text": "TARIFF cured_tobacco 150%", "turn": t} for h in houses + cast}       # the longest order text
    # The city's news, past the briefing's cap of 6 with the longest descriptions it keeps (160 characters): the
    # sample drew 1 to 3 (QA 2026-12-17, water F5).
    tl["events"] = [{"name": "Yellow Fever Outbreak", "description": words} for _ in range(8)] + list(tl.get("events") or [])
    # The dealings tab at its longest (QA 2026-12-22, PR 92 r4, finding 1): between each cast house and every other, and
    # the Governor, a pair with every count relations.lines_for prints, both ways and with long figures, kin, and a last
    # event longer than config.BRIEFING_DEALINGS_LAST_CHARS. The engine's own pairs here are short SELL offers.
    counted = ("offered_sell", "offered_buy", "offered_marry", "accepted", "rejected", "told_true", "told_false", "spied_on",
               "broke_floor", "left_guild", "was_expelled", "petitioned", "granted", "granted_in_part", "denied", "gave_gift",
               "lent", "repaid", "defaulted", "forgave", "demanded", "denounced", "accused_falsely", "voted_for")
    rel = tl.setdefault("relations", {})
    for c in cast:
        for o in [h for h in houses + cast + [gov] if h != c]:
            a, b = sorted((c, o))
            rel["|".join((a, b))] = {"a": a, "b": b, "since": 0, "guild_turns": 99999, "deals": 99999, "kin": True,
                                     "by": {c: {k: 99999 for k in counted}, o: {k: 99999 for k in counted}},
                                     "events": [{"turn": t, "by": o, "text": words}]}
    mb = tl.setdefault("messages", {})
    mb["recent"] = list(mb.get("recent") or []) + [
        {"id": 6000 + i, "from": c, "to": houses[i % len(houses)], "kind": "OFFER", "terms_text": "SELL cut_timber 99999 a 99999.5 la pieza", "outcome": "rejected", "note": words}
        for i in many for c in cast] + [
        {"id": 7000 + i, "from": houses[i % len(houses)], "to": c, "kind": "SAY", "turn": t, "words": words}
        for i in many for c in cast + [gov]]


@pytest.mark.slow
def test_the_briefing_worst_case_with_an_auction_open_and_many_offers_stays_inside_its_budget(monkeypatch):
    """PR #12 note, finding 3: the budget was checked on one sample with no headroom, and
    the open offers in the letters section had no cap. Worst case: the 1586 start with
    every building of the cast razed or damaged, a stretch of the wall cried all run
    (the BID line and its fields), and every turn twelve houses each send every cast
    member an offer with the longest words a letter may carry. Only
    config.BRIEFING_MAX_OPEN_OFFERS of them are listed, so the briefing has a bound."""
    monkeypatch.setattr(config, "START_1586_THIRDS", True)
    monkeypatch.setattr(config, "MURALLA_TREASURY_FLOOR", -1e9)    # cried at once...
    monkeypatch.setattr(config, "MURALLA_AUCTION_TURNS", 1000)     # ...and open all run
    c = _brain()
    import json as _json; from c1600.orders import agent_actions; from c1600.systems import messages
    sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), "tools"))
    import agent_eval
    seen = []
    def spy(prompt, model, schema=None):
        if "Answer now, for:" in prompt:
            seen.append((re.search(r"Answer now, for: (.*)", prompt).group(1).strip(), len(prompt) // 4,
                         len(_json.dumps(schema or {})) // 4, "BID" in prompt, prompt.count(": OFFER ")))
        return agent_eval.scripted(prompt, model, schema)
    c.PROVIDER_CALLS["spy"] = spy
    try:
        e = SimEngine(seed=1700, verbose=False, scenario="cartagena_1600")
        cast = ["Casa Aguirre", "Compañía de Algodón", "El Gobernador"]
        pledged = _censos_for_the_bound(monkeypatch, e, cast, sorted((a.name for a in e.agents if a.name not in cast),
                                                                     key=lambda n: (-len(n), n)))
        for i, b in enumerate(b for a in e.agents if a.name in cast for b in a.buildings):
            b.condition = ("razed", "damaged")[i % 2]
        agent_actions.PERSISTENT_HOUSES = set(cast)
        brain = c.Cerebro(provider="spy", background=False, cast=cast, governor_every=0)
        agent_actions.wire(brain, e, c.GOOD_ES)
        senders = [a.name for a in e.agents if a.name not in cast][:12]
        words = ("Muy señor mío, " + "le ruego considere esta oferta con la prudencia de siempre; " * 6)[:messages.MAX_WORDS]
        for _ in range(16):
            for to in cast:
                for frm in senders:
                    e.messages.post(e.turn, "OFFER", frm, to, {"verb": "SELL", "good": "cut_timber", "qty": 99999, "price": 99999.5}, words)
            for a in [x for x in e.agents if x.name in cast and x.name != "El Gobernador"]:
                a.gold = max(float(a.gold), 5000.0)               # REDIMIR and the remates' BID in the schema (QA 2026-12-17, F5)
            tl = e.run_turn()
            for cz in pledged:
                cz["arrears"] = 0.0
            brain.submit(tl)
        assert e.muralla.auction is not None
        houses = [x for x in seen if x[0] != "El Gobernador"]
        assert any(x[3] for x in houses)                                      # the BID line was in the briefing
        assert max(x[4] for x in seen) == config.BRIEFING_MAX_OPEN_OFFERS     # offers listed: capped
        worst = max(seen, key=lambda x: x[1])
        assert worst[1] <= c.BRIEFING_TOKEN_BUDGET, "briefing of {} is ~{} tokens (budget {})".format(worst[0], worst[1], c.BRIEFING_TOKEN_BUDGET)
        assert max(x[2] for x in seen) <= c.SCHEMA_TOKEN_BUDGET
    finally:
        c.PROVIDER_CALLS.pop("spy", None); agent_actions.PERSISTENT_HOUSES = set()


@pytest.mark.slow
@pytest.mark.parametrize("found", [False, True])
def test_the_briefing_with_every_list_full_stays_inside_its_budget(monkeypatch, found):
    """QA 2026-12-04, finding 4: the budget's 'bound' was a sample; the debts, the cases and the
    gremio lists had no cap (45 open debts took a briefing to 7,439). Every list a briefing
    reads is now capped in config (BRIEFING_MAX_*). The worst case here fills every one of
    them far past its cap, every turn, on top of the 1586 start with the cast's buildings
    razed or damaged, a stretch of the wall cried all run and twelve houses each sending every
    cast member an offer with the longest words: the briefing and the schema stay in budget.
    found: the cast's houses are also rich and in the Governor's favour, so their briefings carry
    the FOUND lines (QA 2026-12-10, finding 1: 9,022 tokens with three such lines).
    The needs (the town's demand since N6): each good a cast house makes has its Usual need met line, at most BRIEFING_MAX_NEED_LINES (N5)."""
    monkeypatch.setattr(config, "START_1586_THIRDS", True)
    monkeypatch.setattr(config, "MURALLA_TREASURY_FLOOR", -1e9)
    monkeypatch.setattr(config, "MURALLA_AUCTION_TURNS", 1000)
    c = _brain()
    import json as _json; from c1600.orders import agent_actions; from c1600.systems import messages
    sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), "tools"))
    import agent_eval
    seen = []
    def spy(prompt, model, schema=None):
        if "Answer now, for:" in prompt:
            seen.append((re.search(r"Answer now, for: (.*)", prompt).group(1).strip(), len(prompt) // 4,
                         len(_json.dumps(schema or {})) // 4, prompt))
        return agent_eval.scripted(prompt, model, schema)
    c.PROVIDER_CALLS["spy"] = spy
    try:
        e = SimEngine(seed=1700, verbose=False, scenario="cartagena_1600")
        cast = ["Casa Aguirre", "Compañía de Algodón", "El Gobernador"]
        houses = sorted((a.name for a in e.agents if a.name not in cast), key=lambda n: (-len(n), n))
        pledged = _censos_for_the_bound(monkeypatch, e, cast, houses)
        from c1600.systems import abasto as _abasto
        _makes = agent_actions._makes
        monkeypatch.setattr(agent_actions, "_makes", lambda a, g: _makes(a, g) or (getattr(a, "name", None) == "Compañía de Algodón"
                                                                                    and g in _abasto.table(e)))
        for i, b in enumerate(b for a in e.agents if a.name in cast for b in a.buildings):
            b.condition = ("razed", "damaged")[i % 2]
        agent_actions.PERSISTENT_HOUSES = set(cast)
        brain = c.Cerebro(provider="spy", background=False, cast=cast, governor_every=0)
        agent_actions.wire(brain, e, c.GOOD_ES)
        senders = houses[:12]
        words = ("Muy señor mío, " + "le ruego considere esta oferta con la prudencia de siempre; " * 6)[:messages.MAX_WORDS]
        for _ in range(16):
            for to in cast:
                for frm in senders:
                    e.messages.post(e.turn, "OFFER", frm, to, {"verb": "SELL", "good": "cut_timber", "qty": 99999, "price": 99999.5}, words)
            for a in [x for x in e.agents if found and x.name in cast]:
                a.gold = 60000.0
                e.politics.gift(e.turn, a.name, "El Gobernador", 500.0)
            _abasto_out(e)
            tl = e.run_turn()
            _fill_every_list(tl, [x for x in cast if x != "El Gobernador"], houses, sorted(tl["market"]), words)
            for ag in tl["agents"]:            # the bodegas' line at its longest: three goods, the longest names (E68; QA F3)
                if ag.get("name") in cast:
                    ag["stored"] = {g: 999999.0 for g in sorted(tl["market"], key=len)[-3:]}
            for cz in pledged:                 # turn about: interest unpaid (the long line), or paid (a CENSO offered)
                cz["arrears"] = 9999.5 if e.turn % 2 else 0.0
            _fiel_for_the_bound(e, cast, houses, officer="Compañía de Algodón")   # the longer briefing of the two
            _abasto_for_the_bound(e, "Compañía de Algodón", houses)
            # A31 (QA 2026-12-21, candidacy F5): turn about, the cast's candidacies last between elections (the tab's
            # longest line, WITHDRAW on the menu), or they do not and their heads want an office (the STAND form's note).
            chars = e.people.__dict__.setdefault("characters", {})
            lasting = bool(e.turn % 2)
            e.cabildo.lasting = [x for x in cast if x != "El Gobernador"] if lasting else []
            tl["cabildo"]["lasting"] = list(e.cabildo.lasting)
            if lasting:
                tl["cabildo"]["candidates"] = [h for h in tl["cabildo"]["candidates"] if h not in cast]
            for x in cast:
                chars.setdefault(x, {})["want"] = "ruina" if lasting else "oficio"
            brain.submit(tl)
        worst = max(seen, key=lambda x: x[1])
        assert worst[3].count('"verb":"BRIBE"') == 1 and ", +{} more (".format(int(config.FIEL_GRACE_TURNS) - 1) in worst[3] and '"verb":"OVERCHARGE"' in worst[3]
        assert '"verb":"INSPECT"' in worst[3] and "in the bodegas, at a fee:" in worst[3]
        assert worst[3].count('"verb":"BID"') >= 2 and worst[3].count("Your abasto of") == 2
        assert "...and" in worst[3] and " more" in worst[3]                    # the caps were reached
        for line in ("You hold a seat", "Above all he wants", "Last election", "Remembered:", "(Honra 9"):       # this is the briefing with every line shown
            assert line in worst[3], line
        assert any("Your candidacy lasts" in x[3] and '"verb":"WITHDRAW"' in x[3] for x in seen)            # A31, both states measured
        assert any("your head wants an office: no seat without standing" in x[3] for x in seen)
        assert not found or sum('"verb":"FOUND"' in x[3] for x in seen) > 0 and worst[3].count('"verb":"FOUND"') == config.FOUND_OFFER_MAX
        assert "more censo" in worst[3] and (not found or worst[3].count('"verb":"REDIMIR"') == config.CENSO_BRIEF_MAX
                                              and worst[3].count('"obra":"remate-') == config.CENSO_OFFER_MAX)
        assert worst[3].count("Usual need met:") == config.BRIEFING_MAX_NEED_LINES   # N5: at its cap
        deal = worst[3].split("Who you deal with")[1].split("\n")[1:5]                    # the dealings tab at its cap (PR 92 r4)
        assert all("; also, not counted: " in x and x.endswith("...") for x in deal), deal
        for x in seen:                         # every offer a house may answer has its terms in the letters and in its form
            for ref in re.findall(r'\{"kind":"ACCEPT","ref":(\d+)\}', x[3]):
                assert re.search(r"#{} from .*: OFFER \S+".format(ref), x[3]), (x[0], ref)
                assert re.search(r'"ref":{0}\}} +answers #{0} from [^:(]+: \S+'.format(ref), x[3]), (x[0], ref)
                assert "(its terms: in the letters)" not in x[3]
            assert "=" * 41 not in x[3]         # the rules are 40 wide (A30)
        assert worst[1] <= c.BRIEFING_TOKEN_BUDGET, "briefing of {} is ~{} tokens (budget {})".format(worst[0], worst[1], c.BRIEFING_TOKEN_BUDGET)
        assert max(x[2] for x in seen) <= c.SCHEMA_TOKEN_BUDGET
    finally:
        c.PROVIDER_CALLS.pop("spy", None); agent_actions.PERSISTENT_HOUSES = set()
