# -*- coding: utf-8 -*-
"""c1600/brain/run_log.py -- everything one play leaves behind, written as it goes.

A play (one seed, the rules' game or a model's) gets a folder; each stream is one file of JSON lines:

    calls.jsonl        one line a model call: turn, kind, house, tokens, seconds, stop, error, sizes
    decisions.jsonl    one line a decision, however it was answered: why the house was asked, what it ordered,
                       what came of it, its plan, its forecast, what it said
    journal.jsonl.gz   the same calls with the prompt, the raw answer and the thinking text
    orders.jsonl       each typed decision's orders as the model wrote them, beside what the game made of them
    messages.jsonl     each message a played house sent: to whom, what, and whether it went
    memory.jsonl       a house's plan, creed and lessons, each time they change
    turns.jsonl.gz     the world each turn: prices, trade by good, the town, every house, letters, relations

Recording changes nothing in play: the brain and the runners hand over what they already have. A write that
fails is counted and the play goes on. Nothing here reads the environment or the machine: the repository is
public, and these files are committed."""
import gzip
import json
import os
import time
from typing import Any, Dict

ZIPPED = ("journal", "turns")


class RunLog:
    def __init__(self, folder: str):
        self.folder = folder
        self.failed = 0
        self.lines: Dict[str, int] = {}
        os.makedirs(folder, exist_ok=True)

    def path(self, stream: str) -> str:
        return os.path.join(self.folder, stream + (".jsonl.gz" if stream in ZIPPED else ".jsonl"))

    def write(self, stream: str, row: Dict[str, Any]) -> None:
        """Append one row. Each write is flushed and closed, so a play that is killed keeps what it wrote
        (a zipped stream is a chain of small members, which gzip reads as one file)."""
        try:
            line = json.dumps(row, ensure_ascii=False, default=str) + "\n"
            if stream in ZIPPED:
                with gzip.open(self.path(stream), "at", encoding="utf-8") as f:
                    f.write(line)
            else:
                with open(self.path(stream), "a", encoding="utf-8") as f:
                    f.write(line)
            self.lines[stream] = self.lines.get(stream, 0) + 1
        except Exception:                                 # whatever it was: the record never stops the play
            self.failed += 1

    def finish(self, extra: Dict[str, Any] = None) -> None:
        """The index of the folder: how many rows each stream holds, and what the caller adds."""
        try:
            with open(os.path.join(self.folder, "record.json"), "w", encoding="utf-8") as f:
                json.dump(dict({"streams": self.lines, "writes_failed": self.failed,
                                "finished": time.strftime("%Y-%m-%d %H:%M:%S")}, **(extra or {})),
                          f, ensure_ascii=False, indent=1, default=str)
        except Exception:
            self.failed += 1


def read(folder: str, stream: str) -> list:
    """The rows of one stream of a play's folder (empty when the stream was never written)."""
    path = os.path.join(folder, stream + (".jsonl.gz" if stream in ZIPPED else ".jsonl"))
    if not os.path.exists(path):
        return []
    opener = gzip.open if stream in ZIPPED else open
    with opener(path, "rt", encoding="utf-8") as f:
        return [json.loads(line) for line in f if line.strip()]


def world_row(sim, tl: dict, worth) -> dict:
    """One turn of the world, from the turn log the engine already wrote: what the houses faced, and every house."""
    from c1600.sim import resources
    px = dict(resources.BASE_PRICES)
    px.update(sim.market.last_price)
    by_good: Dict[str, Dict[str, float]] = {}
    for t in tl.get("trades") or []:
        g = by_good.setdefault(str(t.get("resource")), {"qty": 0.0, "value": 0.0, "trades": 0})
        q, p = float(t.get("qty") or 0.0), float(t.get("price") or 0.0)
        g["qty"] += q
        g["value"] += q * p
        g["trades"] += 1
    for g in by_good.values():
        g["qty"], g["value"] = round(g["qty"], 2), round(g["value"], 2)
    led = tl.get("laurels") or {}
    houses = []
    for a in sim.agents:
        p = led.get(a.name) or {}
        houses.append({"name": a.name, "cash": round(a.gold, 1), "worth": round(worth(a, px), 1),
                       "hands": int(getattr(a, "workers", 0) or 0), "bankrupt": bool(a.bankrupt),
                       "stock": {g: round(q, 1) for g, q in a.inventory.items() if q},
                       "mando": float(p.get("mando") or 0.0), "honra": float(p.get("honra") or 0.0),
                       "sombra": float(p.get("sombra") or 0.0)})
    keep = ("events", "town", "governor", "messages", "relations", "petitions", "gremios", "politics", "cabildo",
            "intel", "chronicle", "exports_by_good", "muralla", "depot")
    row = {"turn": int(tl.get("turn") or 0), "prices": {g: round(float(v), 3) for g, v in (tl.get("market") or {}).items()},
           "trade": by_good, "houses": houses}
    row.update({k: tl.get(k) for k in keep if k in tl})
    return row
