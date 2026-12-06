"""tools/econ_ledger.py -- money ledger for Cartagena 1600 (Workstream A, Phase 1).

Traces every write to agent.gold, governor.treasury, governor.housing_build_fund and
town.strata_gold, attributed to the file:function:line that made it. No simulation code is changed.

Usage:  python tools/econ_ledger.py [turns=30] [seed=1700] [CONFIG_NAME=value ...]
  e.g.  python tools/econ_ledger.py 100 1700 STRATA_SAVINGS_CAP_POOR=20000

Reading the output: a call site whose net is not zero either created (+) or destroyed (-) money.
Matched pairs (a buyer line and a seller line) are transfers. Note the engine is not yet
deterministic per seed (global `random` in engine.run_turn), so this script seeds it too.
"""
import sys, os, collections, random, json
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, ROOT)
TURNS = int(sys.argv[1]) if len(sys.argv) > 1 else 30
SEED  = int(sys.argv[2]) if len(sys.argv) > 2 else 1700
from c1600.sim import config
for kv in sys.argv[3:]:
    k, v = kv.split("="); setattr(config, k, type(getattr(config, k))(float(v)))
from c1600.sim.engine import SimEngine
from c1600.houses import base as ab; from c1600.systems import governor as gv

FLOW = collections.defaultdict(float)   # (holder_kind, site) -> net
CNT  = collections.Counter()
def site(depth=2):
    f = sys._getframe(depth)
    return f"{os.path.basename(f.f_code.co_filename)}:{f.f_code.co_name}:{f.f_lineno}"
def kind(o):
    return type(o).__name__
def patch(cls, fields):
    orig = cls.__setattr__
    def sa(self, name, value, _o=orig):
        if name in fields and name in self.__dict__:
            d = value - self.__dict__[name]
            if abs(d) > 1e-9:
                k = (kind(self) + "." + name, site()); FLOW[k] += d; CNT[k] += 1
        _o(self, name, value)
    cls.__setattr__ = sa
patch(ab.Agent, {"gold"}); patch(gv.Governor, {"treasury", "housing_build_fund"})
class TD(dict):
    def __setitem__(self, k, v):
        d = v - self.get(k, 0.0)
        if abs(d) > 1e-9:
            kk = ("Town.strata_" + k, site()); FLOW[kk] += d; CNT[kk] += 1
        dict.__setitem__(self, k, v)

random.seed(SEED)
e = SimEngine(seed=SEED, verbose=False)
e.town.strata_gold = TD(e.town.strata_gold)
def stock():
    a = sum(x.gold for x in e.agents); g = e.governor.treasury
    f = getattr(e.governor, "housing_build_fund", 0.0); s = sum(e.town.strata_gold.values())
    return a, g, f, s
rows = [(0,) + stock()]
stats = []
for t in range(TURNS):
    log = e.run_turn(); rows.append((t + 1,) + stock())
    ag = log["agents"]
    stats.append(dict(t=t+1, bankrupt=sum(1 for a in e.agents if a.bankrupt),
        workers=sum(getattr(a, "workers", 0) for a in e.agents if not a.bankrupt),
        happy=log["town"].get("happiness"), pop=log["town"].get("population")))
print(f"seed {SEED}  turns {TURNS}  agents {len(e.agents)}")
print("turn   houses  treasury  hfund  strata   TOTAL")
for r in rows[::max(1, TURNS // 10)] + [rows[-1]]:
    print(f"{r[0]:4d} {r[1]:8.0f} {r[2]:8.0f} {r[3]:6.0f} {r[4]:7.0f} {sum(r[1:]):8.0f}")
print("stats:", [stats[i] for i in sorted({0, min(29, TURNS-1), min(99, TURNS-1), TURNS - 1})])
agg = collections.defaultdict(float)
for (h, s), v in FLOW.items(): agg[s] += v
print("\n== net by call site (sum over all holders); nonzero = money created(+)/destroyed(-) ==")
for s, v in sorted(agg.items(), key=lambda x: x[1]):
    if abs(v) > 1: 
        parts = ", ".join(f"{h}{FLOW[(h, s2)]:+.0f}" for (h, s2) in FLOW if s2 == s)
        print(f"{v:10.0f}  {s:45s} {parts}")
print("TOTAL net", round(sum(agg.values())), " stock delta", round(sum(rows[-1][1:]) - sum(rows[0][1:])))
print("bankrupt:", [a.name for a in e.agents if a.bankrupt])
m = e.market; from c1600.sim import resources as R
pr = {g: round(m.last_price[g] / R.BASE_PRICES[g], 2) for g in R.BASE_PRICES}
print("price/base low:", {g: v for g, v in pr.items() if v <= 0.45}, "\nhigh:", {g: v for g, v in pr.items() if v >= 1.8})
sp = [sum(x["qty"] * x["price"] for x in L["trades"] if x["buyer"] == "TOWN") for L in e.log]
ex = [sum(x["qty"] * x["price"] for x in L["trades"] if x["seller"] in ("IMPORT",)) for L in e.log]
ix = sorted({min(i, TURNS - 1) for i in (9, 29, 59, 99, TURNS - 1)})
print("town spend per turn at t=", [i + 1 for i in ix], [round(sp[i]) for i in ix], " of which IMPORT:", [round(ex[i]) for i in ix])
