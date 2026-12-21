# -*- coding: utf-8 -*-
"""
c1600/sim/prologue.py  --  a season's opening: the prologue of 1585, then the reset to 1586
============================================================================================
docs/world/PROLOGUE_1585.md §2, §5a and §9 (step P3); Daniel's rulings N1, N2, N4, N8 (2026-12-08).

    p = Prologue(seed=1700)                  # the city before the fire, 1 October 1585
    while not p.done:
        log = p.run_turn()                   # P1 .. P10, half a month each; the news comes on its date
    sim = p.finish()                         # the raid: the world made again as the 1586 start

The reset (ruling N4) is exact by construction: finish() builds a new world from the same seed
and roster, exactly as a 1586 start is built, so nothing played in the prologue (cash, stock,
hands, favour, offices, letters) can reach Act I, and a game that played the prologue and one
that started at 1586 are the same city, seed for seed (ruling N1).

A prologue leads to the same start for every house (rulings N3-N10), so it needs
config.START_1586_THIRDS and config.START_1586_SAME_FOR_ALL on for the whole run; the host sets
them at start-up, as it does for --start 1586. Until step P2 tunes that start, a plain
--start 1586 run keeps today's start; a prologue's does not.

Model-played houses remember the fire as one line (ruling N8): finish() leaves the houses that
lived through it on the new world (sim.lived_through_fire) for the brain to read. The brain's
side, and the hosts (the seat, the game page, the stream view), are later steps (P4, P5).
"""
from __future__ import annotations

from typing import Any, Dict, List, Optional

from c1600.sim import config
from c1600.sim.engine import SimEngine
from c1600.systems import prologo


def _need_the_flags() -> None:
    if not (config.START_1586_THIRDS and config.START_1586_SAME_FOR_ALL):
        raise ValueError("a prologue leads to the same 1586 start for every house: set "
                         "config.START_1586_THIRDS and config.START_1586_SAME_FOR_ALL for the run")


class Prologue:
    """One prologue: a world of 1585 and, at its end, the 1586 world that replaces it."""

    def __init__(self, seed: Optional[int] = config.DEFAULT_SEED, scenario: str = "cartagena_1600",
                 **engine_kwargs: Any) -> None:
        _need_the_flags()
        self.seed = seed
        self.scenario = scenario
        self.engine_kwargs = dict(engine_kwargs)
        self.sim: SimEngine = SimEngine(seed=seed, scenario=scenario, prologue=True, **self.engine_kwargs)
        self.sim.prologue_kwargs = dict(self.engine_kwargs)     # kept on the world, so a save carries them (adopt)
        self.after: Optional[SimEngine] = None      # the 1586 world, once finish() has run

    @classmethod
    def adopt(cls, sim: SimEngine, **engine_kwargs: Any) -> "Prologue":
        """Wrap a prologue world that already exists, such as one loaded from a save
        (SimEngine.load). The engine arguments it was built with besides seed and scenario
        (n_agents, n_merchants, ...) come from the world itself when a Prologue built it; for a world
        built by SimEngine(prologue=True) directly, pass them here. Arguments that differ from those
        the world carries are refused, and finish() refuses a 1586 world with a house the prologue
        did not have."""
        if not getattr(sim, "prologue", False):
            raise ValueError("not a prologue world: it was not built with SimEngine(prologue=True)")
        _need_the_flags()
        kept = getattr(sim, "prologue_kwargs", None)
        if kept is not None and engine_kwargs and dict(engine_kwargs) != kept:
            raise ValueError("this prologue was built with {}, not {}".format(kept, dict(engine_kwargs)))
        p = cls.__new__(cls)
        p.seed, p.scenario = sim.seed, sim.scenario
        p.engine_kwargs = dict(kept if kept is not None else engine_kwargs)
        sim.prologue_kwargs = dict(p.engine_kwargs)
        p.sim, p.after = sim, None
        return p

    @property
    def turn(self) -> int:
        return int(self.sim.turn)

    @property
    def done(self) -> bool:
        """The calendar has reached the eve of the raid (ruling N2: it comes on its date)."""
        return self.turn >= prologo.turns()

    def date(self) -> str:
        """The date of the turn last played, or of the first if none has been."""
        return prologo.date_label(max(1, self.turn))

    def run_turn(self) -> dict:
        """One turn of the prologue. Refused once the calendar has reached the raid."""
        if self.after is not None or self.done:
            raise RuntimeError("the prologue is over: call finish() for the 1586 world")
        return self.sim.run_turn()

    def finish(self) -> SimEngine:
        """The raid and the reset: a new world built from the same seed and roster as a 1586 start.
        May be called before the last turn (a player who skips the rest of the prologue); a
        second call returns the same world."""
        if self.after is None:
            houses: List[str] = sorted(a.name for a in self.sim.agents)
            played = self.turn
            after = SimEngine(seed=self.seed, scenario=self.scenario, **self.engine_kwargs)
            strangers = sorted(a.name for a in after.agents if a.name not in set(houses))
            if strangers:      # the roster differs: built with other engine arguments than the prologue's
                raise ValueError("the 1586 world would have houses that never lived the prologue ({}): "
                                 "build it with the prologue's engine arguments".format(", ".join(strangers)))
            self.after = after
            self.after.lived_through_fire = sorted(a.name for a in self.after.agents if a.name in set(houses))
            self.after.prologue_played = played
        return self.after

    def summary(self) -> Dict[str, Any]:
        return {"seed": self.seed, "scenario": self.scenario, "turn": self.turn, "of": prologo.turns(),
                "date": self.date(), "done": self.done, "finished": self.after is not None}
