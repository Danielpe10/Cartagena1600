# c1600/buildings/ — what a house owns and works

One file per building kind: `farm.py`, `mill.py`, `workshop.py`, `bodega.py`, `housing.py`, on the shared `base.py`.

- Numbers come from `config.py`; production chains from `resources.py` (a chain change there is reflected here and in config).
- A building is built, repaired and rebuilt through the book of works (`obras.py`): materials and time (E27).
- `Casa.workers` is read-only: set `agent.buildings[i].workers`.
