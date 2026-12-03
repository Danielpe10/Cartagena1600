# Acknowledged

Known things that the crew reports under "Acknowledged" and that do not raise a note's status, each with the limit inside which that holds and a date to look again. **Only Daniel adds or removes lines.** Proposed 2026-12-03 from today's reviews; a line counts once Daniel has read this file. Lines and changes marked "proposed" with a later note came from the crew's first trial the same day and wait for him in the same way.

| # | What | Why it stands for now | Limit | Look again | For |
|---|---|---|---|---|---|
| K1 | `POST /directives` in `play_server.py` changes the Governor's orders without the agents' gates; there is no sign-in on any route | The server runs on Daniel's laptop only. Ruling A4 says one path for everyone and is ruled, not yet built (`docs/DECISIONS.md`, A4). The `/api/player/*` routes bypass the gates too; this line does not cover them | The server binds to 127.0.0.1 only | 2027-01-15, or the day anything is hosted | Sofia, Tomas |
| K2 | `CORS(app)` is open to any origin in `play_server.py` and `server.py` | Same as K1 | Same as K1 | 2027-01-15 | Sofia |
| K3 | A save (`worldstate.py`) is a Python pickle, tied to the code version that wrote it | Step 2 of `docs/FOUNDATION_PLAN.md` replaces it with JSON per system | No route or tool loads a save from an upload, a URL or a path a request can choose | When step 2 is built | Sofia, Tomas |
| K4 | The cast, the order table, the alcabala rates and the ledger in use live in modules and are shared by every world in a process. So does the player's id counter, `PlayerCasa._id_counter`, a class value (proposed addition, from Tomas's re-check) | Step 2 moves them into the engine | One world with a cast per process | When step 2 is built | Tomas |
| K5 | The golden run does not reach: failed houses, slums, piracy risk, the guild join rule, the other scenarios, the player's paths, later eras | Listed in `docs/FOUNDATION_PLAN.md`, step 1 | The list does not grow | 2027-01-15 | Tomas |
| K6 | The agent brain's memory is not in a save; a live agent run cannot be resumed | Step 1, still open | - | When A6 is built | Tomas |
| K7 | `docs/AGENT_SYSTEM_DESIGN.md` has a header that says "proposal, nothing built" | In the tidy-up list in `docs/README.md` | That one header | 2027-01-15 | Laura |
| K8 | The briefs `docs/WORKSTREAM_*.md` name branches `economy-review` and `art-pipeline` that do not exist | Same | Those two names | 2027-01-15 | Laura, Vera |
| K9 | `requirements.txt` gives lower bounds, not pinned versions | A game on one laptop; the tests need only pytest | Nothing is deployed | The day anything is hosted | Sofia |
| K10 | `engine.run_turn` (about 990 lines), `play_server.py` (about 5,700) and `export_html.build_html` (about 2,400) are very long | Step 2 for the first; the other two wait until they must change | They do not grow without a reason given | When step 2 is built | Tomas |
| K11 (proposed, from Tomas's re-check) | A save file carries the whole turn log, so it grows every turn (about 89 KB a turn on `cartagena_1600`, about 125 KB on the default roster, measured by Laura 2026-12-03) | Step 2 of `docs/FOUNDATION_PLAN.md` replaces the save format; `worldstate.py` says so in its header | Only the tests write or load a save; no server or tool does | When step 2 is built | Tomas |
