"""The city's water (plan step 2, docs/core/PLAN_FLEET_WATER_ABASTO_CENSOS.md §3; ruling E43: water is a good).

Cisterns (aljibes) catch the rains, mostly in seasons 3-4 and a little in season 2, and are sold down through the
dry season (seasons 1-2); water-carriers bring dearer water and are paid as poor households; every class buys water
first, at almost any price. Off (config.WATER_ON = False): the world before water."""
import os
import sys
from types import SimpleNamespace

import pytest

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, ROOT)
sys.path.insert(0, os.path.join(ROOT, "tools"))

import golden
from c1600.buildings.aljibe import Aljibe, make_farm
from c1600.buildings.farm import Farm
from c1600.sim import config, ledger
from c1600.sim.engine import SimEngine
from c1600.sim.resources import BASE_PRICES, WATER_CHAIN, GRAIN_CHAIN
from c1600.systems import agua
from c1600.systems.market import Market, OrderEntry

W = "water"


@pytest.fixture(autouse=True)
def _no_player_licence(monkeypatch):
    """These tests are about the player's buildings, not their licence (tests/core/test_player_licence.py, E38)."""
    monkeypatch.setattr(config, "PLAYER_LICENCE_ON", False)


@pytest.fixture()
def world():
    with golden.clean_room():
        yield SimEngine(seed=1700, verbose=False, scenario="cartagena_1600")


def _cistern(size=4, stock=0.0, season=1, rain=1.0, workers=2):
    owner = SimpleNamespace(name="Dueño", id=99, gold=500.0, bankrupt=False, inventory={W: stock}, sold_last_turn={},
                            profile=SimpleNamespace(beta=0.5))
    c = Aljibe(chain=WATER_CHAIN, land=size)
    c.owner = owner
    c.workers, c.season, c.year_rain = workers, season, rain
    return c


def _owners(e):
    return [a for a in e.agents if any(isinstance(b, Aljibe) for b in getattr(a, "buildings", []))]


# ---------------------------------------------------------------------------- the switch
def test_switched_off_there_is_no_water(monkeypatch):
    monkeypatch.setattr(config, "WATER_ON", False)
    with golden.clean_room():
        e = SimEngine(seed=1700, verbose=False, scenario="cartagena_1600")
        assert not _owners(e)
        tl = e.run_turn()
    assert "agua" not in tl and W not in tl["market"]
    assert W not in (e.town._last_demand or {})
    assert all(W not in a["inventory"] or not a["inventory"][W] for a in tl["agents"])
    assert all(t.resource != W for t in e.market.trade_log)


def test_switched_on_the_city_has_two_cisterns_and_buys_water_first(world):
    e = world
    owners = _owners(e)
    assert sorted(a.name for a in owners) == ["Aljibe de Santo Domingo", "Aljibe de los Portales"]
    for a in owners:
        c = next(b for b in a.buildings if isinstance(b, Aljibe))
        assert c.capacity == config.ALJIBE_ROSTER_SIZE * config.ALJIBE_UNITS_PER_SIZE
        assert a.inventory[W] == pytest.approx(c.capacity * config.ALJIBE_START_FULL)
    tl = e.run_turn()
    assert next(iter(e.town._last_demand)) == W                    # first in the town's buying order
    assert "agua" in tl and tl["agua"]["capacity"] > 0


def test_frontier_has_no_cistern_houses():
    with golden.clean_room():
        e = SimEngine(seed=1700, verbose=False, scenario="frontier")
    assert not _owners(e)


# ---------------------------------------------------------------------------- the cistern
def test_the_rains_fill_by_season_and_year_and_the_excess_runs_off_after_the_market():
    c = _cistern(size=4, stock=30.0, season=3, rain=0.5)
    want = 4 * config.ALJIBE_CATCH_PER_SIZE * config.ALJIBE_FILL_BY_SEASON[2] * 0.5
    c.produce()
    assert c.caught == pytest.approx(want)
    assert c.stock == pytest.approx(30.0 + want)                    # above its size until the market
    assert c.run_off() == pytest.approx(max(0.0, 30.0 + want - c.capacity))
    assert c.stock == pytest.approx(min(c.capacity, 30.0 + want))
    d = _cistern(season=1)
    d.produce()
    assert d.caught == 0.0                                          # the dry season: no rain


def test_a_rule_owner_keeps_water_for_the_dry_season_and_sells_the_overflow():
    for season in (1, 2, 3, 4):
        c = _cistern(size=4, stock=40.0, season=season)
        assert c.sell_quantity() == pytest.approx(max(0.0, 40.0 - 40.0 * config.ALJIBE_KEEP_BY_SEASON[season - 1]))
    over = _cistern(size=4, stock=70.0, season=4)                   # 30 above its size: offered with the rest
    assert over.sell_quantity() == pytest.approx(70.0 - 40.0 * config.ALJIBE_KEEP_BY_SEASON[3])
    assert _cistern(stock=40.0, season=2, workers=0).sell_quantity() == 0.0   # no hand to draw it


def test_in_the_dry_season_the_ask_rises_as_the_cistern_empties_and_overflow_is_cheaper():
    m = SimpleNamespace(get_price=lambda g: BASE_PRICES[g])
    full, low = _cistern(stock=40.0, season=1), _cistern(stock=8.0, season=1)
    full.decide_pricing(m, []); low.decide_pricing(m, [])
    assert low.ask_prices[W] > full.ask_prices[W]
    wet_full, wet_over = _cistern(stock=40.0, season=3), _cistern(stock=80.0, season=3)
    wet_full.decide_pricing(m, []); wet_over.decide_pricing(m, [])
    assert wet_over.ask_prices[W] < wet_full.ask_prices[W]
    assert wet_full.ask_prices[W] == pytest.approx(BASE_PRICES[W])  # wet and not overflowing: the usual price


def test_an_agent_price_offers_the_whole_cistern():
    c = _cistern(stock=40.0, season=4)
    c.player_price_targets[W] = 3.0
    assert c.sell_quantity() == pytest.approx(40.0)


def test_a_new_stage_one_building_of_water_is_a_cistern():
    assert isinstance(make_farm(WATER_CHAIN, 3), Aljibe)
    assert type(make_farm(GRAIN_CHAIN, 3)) is Farm


# ---------------------------------------------------------------------------- the year and the season
def test_the_years_rain_is_drawn_once_a_year_within_its_bounds_and_reaches_every_cistern(world):
    e = world
    b = agua.book(e)
    seen = {}
    for _ in range(12):
        stood = list(agua.cisterns(e))     # a cistern founded and finished this turn comes after the rain: it gets the next
        t = e.run_turn()["turn"]
        seen[t] = b.year_rain
        assert config.WATER_YEAR_RAIN_MIN <= b.year_rain <= config.WATER_YEAR_RAIN_MAX
        for c in stood:
            assert c.year_rain == b.year_rain and c.season == agua.season_of(t)
    rolls = [t for t in sorted(seen)[1:] if seen[t] != seen[t - 1]]
    assert rolls and all(agua.season_of(t) == config.WATER_RAIN_ROLL_SEASON for t in rolls)
    assert b.rain_year is not None and agua.season_of(b.rain_year) == config.WATER_RAIN_ROLL_SEASON


@pytest.mark.parametrize("turn,want", [(1, 2), (2, 1), (3, 0), (4, 0), (5, 2)])
def test_turns_to_the_rains(turn, want):
    assert agua.turns_to_rains(turn) == want


# ---------------------------------------------------------------------------- the water-carriers
def _town(pop=8000.0, allowed=None):
    return SimpleNamespace(consumer_population=pop, population=pop, allowed_goods=allowed)


def test_the_carriers_offer_a_share_of_the_demand_at_their_price_unless_a_tasa_is_under_it():
    m, b = Market(), agua.WaterBook()
    b.post_carriers(m, _town(), None)
    (o,) = [o for o in m.sell_orders if o.resource == W]
    assert o.paid_to == "poor" and not o.is_import
    assert o.ask_price == pytest.approx(BASE_PRICES[W] * config.AGUADOR_PRICE_MULT)
    assert o.quantity == pytest.approx(config.AGUADOR_SHARE * config.BASE_WATER_DEMAND)
    m2, b2 = Market(), agua.WaterBook()
    b2.post_carriers(m2, _town(), {W: agua.carriers_price() - 0.01})
    assert b2.away and not m2.sell_orders                           # a cap without supply makes a shortage
    m3, b3 = Market(), agua.WaterBook()
    b3.post_carriers(m3, _town(), {W: agua.carriers_price()})
    assert not b3.away and len(m3.sell_orders) == 1


@pytest.mark.parametrize("season", [1, 2, 3, 4])
def test_in_the_dry_season_the_carriers_bring_less_and_dearer(season):
    """E76: the mainland's springs run low too."""
    dry = season in config.WATER_DRY_SEASONS
    m, b = Market(), agua.WaterBook()
    b.season = season
    b.post_carriers(m, _town(), None)
    (o,) = [o for o in m.sell_orders if o.resource == W]
    share = config.AGUADOR_DRY_SHARE if dry else config.AGUADOR_SHARE
    mult = config.AGUADOR_DRY_PRICE_MULT if dry else config.AGUADOR_PRICE_MULT
    assert o.quantity == pytest.approx(share * config.BASE_WATER_DEMAND)
    assert o.ask_price == pytest.approx(BASE_PRICES[W] * mult) == agua.carriers_price(season)
    if dry:
        assert config.AGUADOR_DRY_SHARE < config.AGUADOR_SHARE and config.AGUADOR_DRY_PRICE_MULT > config.AGUADOR_PRICE_MULT
    m2, b2 = Market(), agua.WaterBook()
    b2.season = season
    b2.post_carriers(m2, _town(), {W: agua.carriers_price(season) - 0.01})
    assert b2.away and not m2.sell_orders


def test_the_price_cap_lets_the_dry_seasons_carriers_sell():
    assert BASE_PRICES[W] * config.PRICE_CEIL_WATER >= agua.carriers_price(config.WATER_DRY_SEASONS[0])


@pytest.mark.parametrize("season", [1, 2, 3, 4])
def test_a_cistern_loses_a_share_of_its_water_each_dry_turn(season):
    c = _cistern(size=10, stock=80.0, season=season)
    c.produce()
    dry = season in config.WATER_DRY_SEASONS
    lost = 80.0 * config.ALJIBE_DRY_LOSS if dry else 0.0
    assert c.lost == pytest.approx(lost, abs=0.01)
    assert c.stock == pytest.approx(80.0 - lost + c.caught, abs=0.02)


def test_the_record_carries_what_the_dry_season_took(world):
    tl = world.run_turn()                                             # turn 1: the dry season
    assert tl["agua"]["dry"] and tl["agua"]["lost"] > 0
    assert tl["agua"]["carriers"]["price"] == agua.carriers_price(1)


def test_the_carriers_are_paid_as_poor_households_untaxed_and_every_peso_is_kept(world):
    e = world
    for _ in range(4):                                              # a dry-season turn or two empties the cisterns
        e.run_turn()
    for c in agua.cisterns(e):                                      # no cistern water: the town must buy from them
        c.owner.inventory[W] = 0.0
    m0 = e.money_stock()
    tl = e.run_turn()
    assert abs(e.money_stock() - m0 - e.ledger.net_outside) < 1e-6
    sold = [t for t in tl["trades"] if t["seller"] == agua.CARRIERS]
    car = tl["agua"]["carriers"]
    assert car["sold"] > 0 and sold
    assert sum(t["qty"] for t in sold) == pytest.approx(car["sold"], abs=0.05)
    assert all(t["buyer"] == "TOWN" and t["tax"] == 0 for t in sold)
    assert tl["flows"]["households"]["poor:water-carriers"] == pytest.approx(car["paid"], abs=0.05)


# ---------------------------------------------------------------------------- demand
def test_water_demand_follows_the_bodies_not_the_turns_events(world):
    e = world
    a = e.town.consumer_demand(demand_mult=1.0, market=e.market)[W]
    b = e.town.consumer_demand(demand_mult=0.3, market=e.market)[W]     # Holy Week: trade stops, not thirst
    assert a == pytest.approx(b)
    e.market.last_price[W] = BASE_PRICES[W] * 4.0
    dear = e.town.consumer_demand(demand_mult=1.0, market=e.market)[W]
    assert config.BASE_WATER_DEMAND * config.WATER_DEMAND_FLOOR * e.town.consumer_population / config.DEMAND_SCALE_POP \
        <= dear < a                                                  # hardly given up, never under the floor


def test_every_class_counts_water_in_its_contentment(world):
    e = world
    e.run_turn()
    for s in ("poor", "middle", "high"):
        assert W in e.town.strata_demand[s]


def test_no_other_port_quotes_water(world):
    assert all(W not in prices for prices in world.world._prices.values())


# ---------------------------------------------------------------------------- a run
def test_a_run_keeps_every_peso_and_water_is_dearer_in_the_dry_season(world):
    e = world
    dry, wet = [], []
    for _ in range(24):
        m0 = e.money_stock()
        tl = e.run_turn()
        assert abs(e.money_stock() - m0 - e.ledger.net_outside) < 1e-6
        (dry if tl["agua"]["dry"] else wet).append(float(tl["market"][W]))
        for c in agua.cisterns(e):
            assert c.stock <= c.capacity + 1e-9                     # nothing above its size after the market
    assert sum(dry) / len(dry) > sum(wet) / len(wet)


def test_a_world_saved_before_water_gets_a_book(world):
    e = world
    if hasattr(e, "agua"):
        del e.agua
    tl = e.run_turn()
    assert isinstance(e.agua, agua.WaterBook) and "agua" in tl


# ---------------------------------------------------------------------------- growth and the owner's draw
class _Quote:
    def __init__(self, price):
        self.price = price

    def get_price(self, good):
        return self.price


def test_a_cistern_grows_while_water_is_dear_and_it_runs_low_paid_to_the_masons(monkeypatch):
    dear = _Quote(BASE_PRICES[W] * config.LAND_INVEST_THRESHOLD)
    c = _cistern(size=4, stock=0.0)
    c.owner.cost_this_turn = 0.0
    book = ledger.Ledger()
    monkeypatch.setattr(ledger, "CURRENT", book)
    assert "enlarged to 5" in c.decide_planting(dear)
    assert c.land == 5 and c.owner.gold == 500.0 - config.ALJIBE_GROW_COST
    assert book.pending[config.PAY_STRATUM["construction"]] == pytest.approx(config.ALJIBE_GROW_COST)   # paid in the city
    for _ in range(config.FARMER_COMMIT_TURNS):                     # then it waits, as a farm does
        assert c.decide_planting(dear) == "" and c.land == 5
    assert "enlarged" in c.decide_planting(dear)
    assert _cistern(stock=0.0).decide_planting(_Quote(BASE_PRICES[W])) == ""                 # not dear
    assert _cistern(stock=30.0).decide_planting(dear) == ""                                  # dear, but over half full
    monkeypatch.setattr(config, "ALJIBE_GROWS", False)
    assert _cistern(stock=0.0).decide_planting(dear) == ""


def test_a_house_of_cisterns_only_hands_its_profit_to_its_owner(world, monkeypatch):
    e = world
    house = _owners(e)[0]
    other = next(a for a in e.agents if getattr(a, "buildings", None) and a not in _owners(e))
    assert agua.profit_draw_frac(house) == config.ALJIBE_PROFIT_DRAW > config.AGENT_PROFIT_HIGH_FRAC
    assert agua.profit_draw_frac(other) == config.AGENT_PROFIT_HIGH_FRAC
    assert agua.profit_draw_frac(SimpleNamespace(buildings=list(house.buildings) + list(other.buildings))) == \
        config.AGENT_PROFIT_HIGH_FRAC                                   # a house with a farm or a mill as well: the usual share
    monkeypatch.setattr(config, "WATER_ON", False)
    assert agua.profit_draw_frac(house) == config.AGENT_PROFIT_HIGH_FRAC


# ---------------------------------------------------------------------------- QA 2026-12-17 (docs/archive/reviews/2026-12/2026-12-17_c16-qa_water-aljibes.md)
def _in_bodegas(e):
    return sum(float((b.tenant_inventory.get(a.id) or {}).get(W, 0.0)) for b in e.bodegas for a in e.agents)


def test_a_cisterns_water_leaves_it_only_by_sale_or_run_off(world):
    """F1: the bodegas took everything above three turns of a farm's yield; for a cistern that was its water."""
    e = world
    for a in _owners(e):
        assert W not in e._bodega_thresholds(a, config.BODEGA_DEPOSIT_EXCESS_TURNS)
    for _ in range(12):
        tl = e.run_turn()
        assert _in_bodegas(e) == 0.0
        held = sum(float(a.inventory.get(W, 0.0)) for a in _owners(e))
        assert tl["agua"]["held"] == pytest.approx(held, abs=0.06)          # the record rounds to 0.1
        assert held <= tl["agua"]["capacity"] + 1e-6                 # what is above the cisterns' size ran off


def test_a_world_saved_before_water_gets_water_and_its_cisterns(monkeypatch):
    """F2, rounds 1 and 2: a world built before water (main's save: no cisterns, its era's goods and its market without
    water) crashed on its first turn with water on. Now it gets the row, the good and the two houses, and every peso
    is explained (the houses' cash comes from outside)."""
    monkeypatch.setattr(config, "WATER_ON", False)
    with golden.clean_room():
        e = SimEngine(seed=1700, verbose=False, scenario="cartagena_1600")
        for _ in range(3):
            e.run_turn()
        e.goods_allowed.discard(W)                                 # main's era list has no water
        del e.market.price_history[W], e.market.last_price[W]
        assert not _owners(e)
        monkeypatch.setattr(config, "WATER_ON", True)
        for _ in range(3):
            m0 = e.money_stock()
            tl = e.run_turn()
            assert abs(e.money_stock() - m0 - e.ledger.net_outside) < 1e-6
        assert W in e.goods_allowed and W in tl["market"] and "agua" in tl
        assert sorted(a.name for a in _owners(e)) == ["Aljibe de Santo Domingo", "Aljibe de los Portales"]
        assert len({a.id for a in e.agents}) == len(e.agents)        # new houses, new ids


def test_a_world_built_with_water_founds_nothing_more(world):
    e = world
    n = len(e.agents)
    agua.adopt(e)
    assert len(e.agents) == n


def test_switched_off_no_cistern_can_be_founded_or_bought(monkeypatch):
    """F3: FOUND and the player's BUILD checked the era, not the switch."""
    from c1600.orders import agent_actions as aa, player_gates
    monkeypatch.setattr(config, "WATER_ON", False)
    with golden.clean_room():
        e = SimEngine(seed=1700, verbose=False, scenario="cartagena_1600")
        assert aa._found_what(e, "aljibe") is None
        ok = player_gates.building(e, SimpleNamespace(name="Jugador", gold=1e6), "farm:water", 100)
        assert not ok[0] if isinstance(ok, tuple) else not getattr(ok, "ok", ok)
    monkeypatch.setattr(config, "WATER_ON", True)
    with golden.clean_room():
        e = SimEngine(seed=1700, verbose=False, scenario="cartagena_1600")
        assert aa._found_what(e, "aljibe")[2] == W


def test_a_founded_aljibe_is_a_cistern():
    """F11: FOUND reaches make_farm; nothing tested that what it builds is a cistern."""
    from c1600.orders import agent_actions as aa
    from c1600.houses.casa import Casa
    from c1600.systems import politics as P
    with golden.clean_room():
        e = SimEngine(seed=1700, verbose=False, scenario="cartagena_1600")
        for _ in range(3):
            e.run_turn()
        a = next(x for x in e.agents if isinstance(x, Casa) and not x.bankrupt and x.buildings and x not in _owners(e))
        a.gold += 6000.0
        e.politics.gift(e.turn, a.name, P.GOVERNOR, 200.0)
        ok, msg = aa.apply(e, a.name, "FOUND aljibe", e.turn)
        assert ok, msg
        assert isinstance(e.obras.pending_new(a)[0]["_building"], Aljibe)


def test_with_the_needs_on_water_keeps_its_headcount_and_floor(monkeypatch):
    """F4: the needs' demand applied the turn's events to water (Holy Week cut it to 12 of 40)."""
    with golden.clean_room():
        e = SimEngine(seed=1700, verbose=False, scenario="cartagena_1600")
        heads = e.town.consumer_population / config.DEMAND_SCALE_POP
        for _ in range(3):
            e.run_turn()
            water = (e.town._last_demand or {}).get(W, 0.0)
            assert next(iter(e.town._last_demand)) == W
            assert water >= config.BASE_WATER_DEMAND * config.WATER_DEMAND_FLOOR * heads * 0.95


def test_water_has_one_price_ceiling():
    """F12: the chain's ceiling is written beside config's; the market's table and the agents' bounds read config."""
    from c1600.orders import agent_actions as aa
    assert WATER_CHAIN.price_ceil_mult == config.PRICE_CEIL_WATER == Market._PRICE_CEIL_MULT[W]
    assert aa._price_bounds(W)[1] == pytest.approx(BASE_PRICES[W] * config.PRICE_CEIL_WATER)


def test_one_cistern_a_house(world):
    """Round 2, F14: a second aljibe in one house held one stock against two sizes and was counted twice."""
    from c1600.orders import agent_actions as aa
    from c1600.systems import politics as P
    e = world
    for _ in range(3):
        e.run_turn()
    a = _owners(e)[0]
    a.gold += 6000.0
    e.politics.gift(e.turn, a.name, P.GOVERNOR, 200.0)
    ok, msg = aa.apply(e, a.name, "FOUND aljibe", e.turn)
    assert not ok and "un aljibe" in msg


def test_a_players_cistern_keeps_the_usual_share_of_its_profit(world):
    """Round 2, F15: the 85% draw is for the rule city's cistern houses, not for a building the player paid for."""
    e = world
    house = _owners(e)[0]
    c = next(b for b in house.buildings if isinstance(b, Aljibe))
    c.is_player_owned = True
    assert agua.profit_draw_frac(house) == config.AGENT_PROFIT_HIGH_FRAC


def test_with_the_needs_on_the_needs_log_shows_waters_own_amount(monkeypatch):
    """Round 2, F16: the logged needs still cut water by the turn's events."""
    with golden.clean_room():
        e = SimEngine(seed=1700, verbose=False, scenario="cartagena_1600")
        for _ in range(3):
            e.run_turn()
            logged = sum(v.get(W, 0.0) for v in e.town.needs_asked.values())
            assert logged == pytest.approx(e.town._last_demand[W], abs=0.05)


# ---------------------------------------------------------------------------- Daniel, 2026-12-17 (E50): stone
def test_every_cistern_is_stone_however_it_is_built(monkeypatch):
    """The roster's cisterns, the 1586 start's random materials, FOUND and the player's catalogue all give stone."""
    from c1600.houses.player import building_prices, new_building_work_cost
    from c1600.orders import agent_actions as aa
    from c1600.systems import obras
    from c1600.systems import politics as P
    from c1600.houses.casa import Casa
    assert Aljibe(chain=WATER_CHAIN, land=4).material == config.ALJIBE_MATERIAL == "stone"
    monkeypatch.setattr(config, "START_1586_THIRDS", True)
    with golden.clean_room():
        e = SimEngine(seed=1700, verbose=False, scenario="cartagena_1600")
        cs = agua.cisterns(e)
        assert cs and all(obras.material_of(c) == "stone" for c in cs)
        for _ in range(3):
            e.run_turn()
        a = next(x for x in e.agents if isinstance(x, Casa) and not x.bankrupt and x.buildings and x not in _owners(e))
        a.gold += 20000.0
        e.politics.gift(e.turn, a.name, P.GOVERNOR, 200.0)
        ok, msg = aa.apply(e, a.name, "FOUND aljibe madera", e.turn)
        assert ok, msg
        w = e.obras.pending_new(a)[0]
        assert w["material"] == "stone" and isinstance(w["_building"], Aljibe)
    assert building_prices()["farm:water"]["work"] == new_building_work_cost("farm", "stone")


def test_water_is_untaxed_whoever_sells_it(world):
    """E50: no alcabala on water, also from a cistern whose house is not a farmer."""
    e = world
    house = _owners(e)[0]
    house.agent_type = "casa"                       # not a farmer: other goods it sold would be taxed
    for _ in range(4):
        tl = e.run_turn()
        assert all(t["tax"] == 0.0 for t in tl["trades"] if t["resource"] == W)


# ---------------------------------------------------------------------------- the cistern's rules in one place (E51)
def _razed_cistern(e, gold):
    from c1600.houses.casa import Casa
    house = next(a for a in _owners(e) if isinstance(a, Casa))
    c = next(b for b in house.buildings if agua.is_cistern(b))
    c.condition, c.workers = "razed", 0
    house.gold = gold
    return house, c


def test_a_razed_cistern_is_rebuilt_only_in_stone_by_an_order_by_the_rule_and_in_the_briefing(world):
    """QA round 3, R1: REBUILD named thatch, the rule-driven house that cannot pay for stone, and the briefing's
    offer all gave a cistern another material."""
    from c1600.orders import agent_actions as aa
    from c1600.systems import obras
    e = world
    for _ in range(3):
        e.run_turn()
    house, c = _razed_cistern(e, 20000.0)
    offers = []
    aa._works_open(e, house, house.buildings, {"help": [], "where": []}, lambda verb, js, text: offers.append((verb, js, text)))
    rebuilds = [o for o in offers if o[0] == "REBUILD"]
    assert rebuilds and all('"material":"stone"' in js and "thatch" not in text and "timber" not in text
                            for _v, js, text in rebuilds), rebuilds
    ok, msg = aa.apply(e, house.name, "REBUILD farm thatch", e.turn)
    assert ok, msg
    assert obras.open_work(c)["material"] == "stone" and "piedra" in msg
    # The rule-driven house that can pay for the first turn of stone but not the whole of it: stone or nothing.
    with golden.clean_room():
        e2 = SimEngine(seed=1700, verbose=False, scenario="cartagena_1600")
        for _ in range(3):
            e2.run_turn()
        p = obras.plan("farm", "stone", "rebuild")
        house2, c2 = _razed_cistern(e2, obras.first_turn_cost(p, lambda g: aa._market_price(e2, g)) + 5.0)
        assert obras.rule_material(house2, "farm", lambda g: aa._market_price(e2, g)) != "stone"
        obras.rule_houses(e2, e2.turn)
        assert obras.open_work(c2) is not None and obras.open_work(c2)["material"] == "stone"


def test_a_sound_stone_cistern_is_not_rebuilt_in_thatch(world):
    from c1600.orders import agent_actions as aa
    from c1600.systems import obras
    e = world
    house = _owners(e)[0]
    house.gold += 20000.0
    c = next(b for b in house.buildings if agua.is_cistern(b))
    ok, msg = aa.apply(e, house.name, "REBUILD farm thatch", e.turn)
    assert not ok and "piedra" in msg and obras.material_of(c) == "stone" and obras.open_work(c) is None


def test_the_briefing_prices_a_new_cistern_as_found_charges_it(world, monkeypatch):
    """QA round 3, R2: the FOUND offer quoted an aljibe in timber; the order charged stone."""
    from c1600.houses.casa import Casa
    from c1600.orders import agent_actions as aa
    from c1600.systems import obras
    from c1600.systems import politics as P
    monkeypatch.setattr(config, "FOUND_OFFER_MAX", 99)
    e = world
    for _ in range(3):
        e.run_turn()
    a = next(x for x in e.agents if isinstance(x, Casa) and not x.bankrupt and x.buildings and x not in _owners(e))
    a.gold += 20000.0
    e.politics.gift(e.turn, a.name, P.GOVERNOR, 200.0)
    offers = []
    aa._found_open(e, a.name, a, a.buildings, {"help": [], "where": []}, lambda verb, js, text: offers.append((verb, js, text)))
    quote = next(text for _v, js, text in offers if '"aljibe"' in js)
    p = obras.plan("farm", "stone", "new")
    work = obras.cost(p, lambda g: aa._market_price(e, g))
    assert "licence {:.0f} + work ~{:.0f}/{}t".format(aa.licence_fee("farm", "stone"), work, p["turns"]) in quote, quote
    gold = a.gold
    ok, msg = aa.apply(e, a.name, "FOUND aljibe", e.turn)
    assert ok, msg
    assert gold - a.gold == pytest.approx(aa.licence_fee("farm", "stone"))
    assert e.obras.pending_new(a)[0]["material"] == "stone"


def test_a_private_sale_of_water_pays_no_alcabala(world):
    """QA round 3, R3: SELL between two houses taxed water at the Governor's rate."""
    from c1600.orders import agent_actions as aa
    e = world
    seller = _owners(e)[0]
    buyer = next(a for a in e.agents if a is not seller and float(getattr(a, "gold", 0.0) or 0.0) > 100 and hasattr(a, "inventory"))
    assert e.governor.tax_rate > 0
    seller.inventory[W] = max(20.0, float(seller.inventory.get(W, 0.0)))
    treasury, s_gold, money = e.governor.treasury, seller.gold, e.money_stock()
    ok, msg = aa._execute_terms(e, {"from": seller.name, "to": buyer.name,
                                    "terms": {"verb": "SELL", "good": W, "qty": 10, "price": 1.0}}, e.turn, lambda g: g)
    assert ok, msg
    assert e.governor.treasury == treasury and seller.gold == pytest.approx(s_gold + 10.0)
    assert e.money_stock() == pytest.approx(money)


def test_a_players_cistern_is_stone_whatever_material_is_named(world):
    """QA round 3, R5: nothing tested the stone line in add_player_building."""
    from c1600.systems import obras
    e = world
    e.add_player("Don Diego", "comerciante")
    e.player.gold = 50000.0
    pb = e.add_player_building("water", "farm", operating_budget=100, material="thatch")
    assert pb.agent.gold == pytest.approx(obras.cost(obras.plan("farm", "stone", "new")) + 100)   # charged for stone
    works = e.obras.pending_new(pb.agent)
    assert works and works[0]["material"] == "stone" and agua.is_cistern(works[0]["_building"])
    assert obras.material_of(works[0]["_building"]) == "stone"


def test_the_1586_start_spares_the_cisterns_and_draws_every_other_building_as_with_water_off(monkeypatch):
    """E51: a cistern comes through 1586 sound and stone, and the raid's draws for every other building are the
    same as in the world without water."""
    from c1600.systems import obras
    monkeypatch.setattr(config, "START_1586_THIRDS", True)

    def fabric(e):
        return [(a.name, obras.kind_of(b), getattr(getattr(b, "chain", None), "name", None),
                 obras.condition_of(b), obras.material_of(b))
                for a in e.agents for b in getattr(a, "buildings", None) or [] if not agua.is_cistern(b)]
    for seed in (1700, 42, 11):
        with golden.clean_room():
            on_ = SimEngine(seed=seed, verbose=False, scenario="cartagena_1600")
        cs = agua.cisterns(on_)
        assert cs and all(obras.condition_of(c) == "sound" and obras.material_of(c) == "stone" for c in cs)
        monkeypatch.setattr(config, "WATER_ON", False)
        with golden.clean_room():
            off = SimEngine(seed=seed, verbose=False, scenario="cartagena_1600")
        monkeypatch.setattr(config, "WATER_ON", True)
        assert fabric(on_) == fabric(off)


def test_a_world_saved_before_water_runs_with_water_off(monkeypatch):
    """QA round 3, R4: a save from main has no market row for water; with the switch off it crashed in the market."""
    monkeypatch.setattr(config, "WATER_ON", False)
    with golden.clean_room():
        e = SimEngine(seed=1700, verbose=False, scenario="cartagena_1600")
        e.goods_allowed.discard(W)                                 # main's era list has no water
        del e.market.price_history[W], e.market.last_price[W]
        for _ in range(2):
            m0 = e.money_stock()
            e.run_turn()
            assert abs(e.money_stock() - m0 - e.ledger.net_outside) < 1e-6
    assert W in e.market.price_history and not agua.cisterns(e) and W not in e.goods_allowed


def test_a_world_run_with_water_off_gets_its_cisterns_once_when_water_is_switched_on(monkeypatch):
    """QA round 4, S2: since the market's water row is added with the switch off (R4), a world that had run with
    water off took the row for "adopted" and never got its cisterns. The world's own flag decides; houses that
    later fail are not founded again."""
    monkeypatch.setattr(config, "WATER_ON", False)
    with golden.clean_room():
        e = SimEngine(seed=1700, verbose=False, scenario="cartagena_1600")
        for _ in range(3):
            e.run_turn()
        assert W in e.market.price_history and not _owners(e) and not e.water_founded
        monkeypatch.setattr(config, "WATER_ON", True)
        for _ in range(2):
            m0 = e.money_stock()
            e.run_turn()
            assert abs(e.money_stock() - m0 - e.ledger.net_outside) < 1e-6
        names = sorted(a.name for a in _owners(e))
        assert names == ["Aljibe de Santo Domingo", "Aljibe de los Portales"] and e.water_founded
        for a in _owners(e):
            a.bankrupt = True
        for _ in range(2):
            e.run_turn()
        assert sorted(a.name for a in e.agents if a.name.startswith("Aljibe de")) == names   # none founded again


def test_the_rule_founds_a_cistern_only_for_a_house_that_can_carry_it_in_stone(world, monkeypatch):
    """QA round 4, S1: rule_house_founds priced an aljibe in timber; a house that could carry timber and not stone
    paid the stone licence and could not finish the work."""
    from c1600.houses.casa import Casa
    from c1600.orders import agent_actions as aa
    from c1600.systems import obras
    from c1600.systems import politics as P
    monkeypatch.setattr(config, "RULE_FOUND_ON", True)
    e = world
    for _ in range(3):
        e.run_turn()
    for g in list(e.market.price_history):                     # water alone stays dear
        e.market.price_history[g] = [BASE_PRICES.get(g, 1.0)] * int(config.RULE_FOUND_TURNS)
    e.market.price_history[W] = [BASE_PRICES[W] * 2.0] * int(config.RULE_FOUND_TURNS)
    price = lambda g: aa._market_price(e, g)
    full = {m: aa.licence_fee("farm", m) + obras.cost(obras.plan("farm", m, "new"), price) for m in ("timber", "stone")}
    a = next(x for x in e.agents if isinstance(x, Casa) and not x.bankrupt and x.buildings and x not in _owners(e)
             and x.name not in aa.PERSISTENT_HOUSES and not getattr(x, "open_works", None)
             and not any(getattr(b, "is_player_owned", False) for b in x.buildings))
    for x in e.agents:
        if isinstance(x, Casa) and x is not a:
            x.gold = 1.0                                        # only `a` could found
    e.politics.gift(e.turn, a.name, P.GOVERNOR, 200.0)          # no gift needed
    keep = obras.running_cost(a) * int(config.RULE_WORKS_CASH_TURNS)
    assert full["timber"] < full["stone"]
    a.gold = (full["timber"] + full["stone"]) / 2.0 + keep      # timber, yes; stone, no
    assert aa.rule_house_founds(e, e.turn) == 0 and not e.obras.pending_new(a)
    a.gold = full["stone"] + keep + 50.0
    treasury = e.governor.treasury
    assert aa.rule_house_founds(e, e.turn) == 1
    w = e.obras.pending_new(a)[0]
    assert agua.is_cistern(w["_building"]) and w["material"] == "stone"
    assert e.governor.treasury - treasury == pytest.approx(aa.licence_fee("farm", "stone"))
