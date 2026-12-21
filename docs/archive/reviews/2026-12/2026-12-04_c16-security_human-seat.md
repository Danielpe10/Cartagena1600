# c16-security — branch `human-seat` before it is shown or shared — 2026-12-04
**Status:** AMBER — nothing secret or personal in the three published commits, and the page escapes every string a model or house name can reach; but any web page open on this machine can run, read and finish the player's game, and the autosave makes that loss permanent.
**Looked at:** `origin/human-seat` at `6801202` (3 commits on `main`, 9 new files, no existing file edited), checked out in the review worktree. Working tree: two modified map PNGs and untracked `docs/archive/reviews/`, `_review_out/` belong to other sessions. Not a re-check: the baseline of 2026-12-03 is the comparison.

## Bottom line
Safe to leave public as it stands: no key, token, path, name or e-mail in the commits, the metadata or `docs/world/GAME_CONCEPT.md`. Before the game is streamed or run on a machine other than a private laptop, fix finding 1 (one origin check, or a header the page sends) and ignore the extra save files (finding 3). The server binds to 127.0.0.1 only, so every finding is reachable from this machine, which keeps them AMBER.

## What I ran
- `git diff origin/main...origin/human-seat`, `git log` with author and committer fields, pattern scan of the nine files and of `docs/world/GAME_CONCEPT.md` for paths, user names, e-mail addresses, key shapes and URLs.
- The server once: `tools/seat_play.py --port 5091 --no-browser --new` (default scenario `cartagena_1600`, seed 1700, offline provider, no model call), then three requests with `curl`, then stopped it and deleted the two `runs/saves/seat_*` files and my sitting log it made. The server also appended to `logs/cerebro_journal.txt` and `logs/decisions.jsonl` (ignored by git; I could not redirect them from the command line).
- One offline script (the interpreter the caller named) giving `agent_actions` the values NaN, infinity and 10^12 as order numbers.

## Findings
1. **Any web page in any browser tab can run, read and end the game** (run). `static/seat.js` and `/play` change nothing here; the fault is the route set. `tools/seat_play.py:172-177` replaces the view of `POST /api/spectate/step` with one that runs a city turn and never looks at whether the desk was sealed (`S["decided"]`). `play_server.py:27` is `CORS(app)`. Reproduced: a POST with no body and a foreign `Origin` header got 200, the answer was readable (`Access-Control-Allow-Origin` echoed the foreign origin), the turn went from 1 to 2 and `decided` stayed false. A body-less POST is a "simple" request, so the browser sends it without asking. A page could send 96 of them: the game ends at `--turns`, and `keep()` (`seat_play.py:79-91`) overwrote the save after each turn, with no backup unless `--new`. The same page can read `GET /api/seat/state` (all houses, characters, wants, letters) and, with a JSON body, call `/api/seat/preview` and `/api/seat/decide`, which send orders and letters for the player's house through the usual gates. A `Host: <other name>` header was also answered 200 (DNS rebinding reaches it without CORS). Breaks: the player's 24-year game, silently. Direction: allow only the page's own origin, refuse a `Host` that is not localhost, make the step route refuse an unsealed desk, and keep one backup of the last save. This is K1 and K2 inside their limit (loopback), but those lines name `/directives` and do not cover save loss.
2. **K11's limit is no longer true; K3 holds** (read). `tools/seat_play.py:300-303` loads a pickle at start and `:85` writes one after every turn; K11 says "only the tests write or load a save; no server or tool does". Growth is about 89 KB a turn (K11); at turn 96 a save is about 9 MB (a fresh game was 314 KB after two turns). K3 holds: the path is `runs/saves/seat_<slug>.world`, the slug is the `--house` text with every character that is not a letter or digit turned into `_` (`:297`), so no separator or dot can come through; no request chooses it. The save's header hash detects damage, not tampering; a file placed in that folder by anyone runs code at start. Direction: Daniel to update K11 or move step 2 up.
3. **Extra save files are not git-ignored** (run). `.gitignore:19` is `*.world` only. `git check-ignore` ignores `seat_x.world` but not `seat_x.world.desk.json`, `.world.old` (what `--new` and a failed load create, `seat_play.py:310-316`) or `.world.tmp`; `git status` listed the `runs/saves/` folder as untracked after my run. `git add -A` would publish a pickle of a whole game. Direction: ignore `runs/saves/`.
4. **A request can grow the log and the CPU use without limit** (read). `seat_play.py:249` and `:270` write the request's `orders` and `raw_letters` to the sitting log whatever their size; `agent_actions.preview` deep-copies the whole city each call, under the turn lock. Needs no sign-in (finding 1). Direction: cap the body size and the list lengths before `log()`.
5. **The speech guard still misses the text-answer path, now also under `/play`** (read). Unchanged from baseline finding 3: `cerebro_cartagena.py` `_take` scrubs speech only on the typed-orders branch; the `elif` branch (an answer that is not a JSON decision) does not. A local model's neighbour that answers badly reaches `st.said` and the plaza card with unscrubbed words (escaped, so no markup). The player's own `say` and the town's fixed sentences are on the safe branch. Letters, typed or from a neighbour, are not scrubbed (baseline 5).
6. **Seven fields reach HTML or an attribute without `esc()`; all are numbers today** (read). `static/seat.js`: `data-id="' + l.id` (letter card buttons; `messages.py` gives an integer counter), `x.age`, `c.age`, `x.rank`, `r.rank`, `r.of`, `d.times`, `d.points`, `st.turn`, `st.max_orders` / `st.max_letters`. All come from the engine as integers; none passes through a model. If one ever carries text (a head's age as "unknown" typed by a model) it is an injection. Direction: wrap them in `esc()` so the rule is "everything".
7. **A turn can be sealed twice at once** (read). `seat_play.py:257` tests `S["decided"]` outside the lock and `:265-267` sets it after; with `threaded=True` two requests can both pass. Integrity only.
8. **`--local` takes any URL scheme** (read). `seat_desk.local_call` (`:67-79`) uses `urllib.request.urlopen`, which also opens `file:` and `ftp:`; the argument is the player's own command line, the default is loopback, and what is sent is the briefing and the decision schema only, with no key and no header. No finding unless the server is ever started by a service. Direction: accept `http`/`https` only.

## Acknowledged
- K1 and K2: no sign-in, open CORS, on the new routes too; limit (127.0.0.1) holds. See finding 1 for what the limit leaves out.
- K3: pickle saves. Limit holds (no request or upload chooses a path); finding 2.
- K9: no new dependency. `seat_*` use `flask`, `flask-cors` and the standard library only.
- K10: not touched; the new files are 145 to 390 lines each.
- K11: its limit is exceeded by `seat_play.py`; finding 2 (it is a finding again, not acknowledged).

## Checked and sound
- Published content: the 3 commits carry the author and committer `Daniel <daniel@local>` (the placeholder, not the work e-mail of baseline finding 1) and a model trailer. The nine files and `docs/world/GAME_CONCEPT.md` contain no home path, Windows user name, e-mail address, key shape, token or private URL; the only URLs are `http://127.0.0.1:8090` and `http://localhost:<port>/play`. `tools/seat_desk_check*.txt` hold scripted-run text only.
- `esc()` (`seat.js`) covers `& < > "`, and every attribute is double-quoted. Every string that can come from a model or a person goes through it: `voice`, letter `words`, `terms`, outcomes, chronicle lines, steward result text and message, house and head names, character traits and wants, the last turn's action and result, the closing page's deeds.
- The bind: `seat_play.py:352` calls `app.run(debug=False, port=..., threaded=True)` with no host; `netstat` showed `127.0.0.1` only. Debugger off.
- The save path: no request, URL or upload reaches `worldstate.load`; the slug cannot hold a separator.
- Model and person text into code: no `eval`, `exec`, shell or file path built from it. Orders from a request are dicts that pass `order_from_json` and the gates, are capped at 3 orders and 2 letters, and act only for the player's own house (`S["name"]`). NaN and infinity: `PRICE` with NaN was clamped to the gate's range (market price 37.28 to 48.46); `GIFT` with infinity was refused ("over 25% of the cash"); `HIRE` 10^12 was refused. The brain's gates hold.
- Spend: the player's brain and the plaza are `provider="offline"`; the neighbours' brain uses a `local` provider with a huge budget, which costs nothing. A failed local call falls back to the offline writer (source `offline`, skipped), not to a paid provider. Importing `cerebro_cartagena` reads `.env` into the process environment (existing behaviour); nothing in this branch calls a paid provider.
- `seat_town.py`: sentences come from fixed tables; the only variable text is house names from the scenario and numbers; it goes through `agent_actions.apply`, and what a gate refuses does not happen. `plain_words` (`seat_desk.py:229-273`) turns the player's typed words into typed orders, catches bad numbers and unknown verbs, and canonicalises house names.
- The route page: `/play` serves `static/spectate.html` unchanged plus one script tag with a numeric cache-buster; no user text in it.

## Not checked
- A browser run of `/play`: I read `seat.js`; I did not load it, so a runtime error (for example the assignment to the page's `paused`) is untested.
- What GitHub holds now: I made no network call; "published" means the local `origin/*` refs.
- Whether `seat_ledgers.py` and `local_model_check.py` hold anything beyond what the pattern scan covered; read for secrets, not for logic.
- A real local model's answers (none was run), so finding 5 is read from the code.

## Asks
1. Finding 1: accept it while the server is private, or add a same-origin check now? (A check costs a few lines in `seat_play.py` and touches no file of the spectator view.)
2. K11: edit its limit to say `seat_play.py` writes and loads a save, or leave it as a finding until step 2?

## Next
- Next: Tomas - a test that a body-less `POST /api/spectate/step` is refused while the desk is unsealed, and one that no ignored-name save file is left unignored (finding 3).
- Next: Vera - whether `runs/saves/` or any `seat_*` file was ever pushed (I saw none in the three commits).

## State I left
- `_crew_scratch/sofia/` (my two scripts and the server output) deleted at the end; other sessions' files and the two modified map PNGs left alone.
- Server stopped; the two `runs/saves/seat_*` files and my sitting log under `logs/` deleted; `runs/saves/` removed (it was created by my run). `logs/cerebro_journal.txt` and `logs/decisions.jsonl` (git-ignored) received the offline brain's lines from my run.

## About my brief
- It says `.gitignore` covers `_crew_scratch/`; on this branch it does not (`git status` shows `?? _crew_scratch/`), so a scratch file could be committed by `git add -A`.
- K11 gives a limit ("only the tests write or load a save") that a new tool can break without anyone noticing; a one-line check in the brief ("does a new tool load or write `*.world`?") would catch it.
- The brief says to check the bind address of `app.run`; it should also say that a route replaced through `app.view_functions` keeps the old route's methods and CORS, which is what makes finding 1 possible.
- The note rule "no personal names" was easy to meet; a pointer to which of the two e-mail placeholders is acceptable would help.
