# c16-security — baseline for a public repository — 2026-12-03
**Status:** AMBER — no key or token in any commit; but a work e-mail and home paths are published, the speech guard does not run on the path the stream uses, and a model's letter reaches one page unescaped. All of it is reachable from this machine only.
**Looked at:** commit 5b2e254 on `crew`; working tree clean except other agents' untracked notes (listed below). All 117 commits of `git log --all` (6 local and remote-tracking branch tips, no stash, no commit that is not on an `origin/*` ref). First run: this is the baseline.

## Bottom line
Nothing has to be revoked: no provider key, token or password is in the tree or in history, and no `.env` exists in this working tree (git ignores the name). Three things are worth doing before the stream or any hosting: decide whether the work e-mail in six commits should stay public; make the speech guard run on every answer, not only on typed JSON answers; and escape the turn log where the exported report embeds it. The server binds to 127.0.0.1, but with open CORS "this machine only" includes every web page open in a browser on it.

## Findings
1. **Personal data published in commit metadata** (run). Six commits carry the owner's full name and an e-mail address at an employer's domain as author and committer: `b5785ef`, `e3de382` (tip of `origin/main`), `5709b6a`, `07d73e6`, `58f5240`, `5b2e254`. The other 110 use a placeholder address. Reproduce: `git log --all --format="%h %ae"`. Removing it means rewriting pushed history; it also stays in any clone or fork. Direction: Daniel decides (Asks 1); set `user.email` in this repository so new commits stop adding it.
2. **Home paths with two Windows user names in committed files** (run). `studio/README.md:3`, `:86`; `docs/view/WORKSTREAM_ART.md:91` (both on `main`); `docs/archive/reviews/2026-12/QA_2026-12-03_steps_0_1.md:3`, `:20`. They also show the machine's folder layout and name another private project. `docs/agents/AGENT_SYSTEM_DESIGN.md:5` names a client's system by its initials. Direction: replace with relative paths; tell the crew that notes are public.
3. **The speech guard does not run on the stream's path** (run). `glossary.scrub` is called from one place, `cerebro/cerebro_cartagena.py:1723`, inside the branch for typed JSON orders (`:1715`). An answer in the text format skips it (`:1727`, voice stored at `:1744-1751`). The server builds its brain with `Cerebro()` and sets `on_action` only (`spectate.py:58-63`); it never calls `agent_actions.wire`, so in the server every answer is the text format. Run, offline with a stand-in provider: 4 of 4 thoughts kept a banned word; a cast house answering JSON lost the sentence; the same cast house answering in text kept it. `plan` and `action_result`, also shown on the card, are never scrubbed. `tests/test_guardrails.py` tests the function and `fill_and_lint`, not a brain that receives a text answer. Breaks: ruling S0 on the stream. Direction: scrub in `_take` for every source.
4. **A letter's words reach the exported report as raw HTML** (read; the page could not be built here, matplotlib is not installed). `messages.clean_words` (`messages.py:25-27`) removes NUL, folds whitespace and cuts at 220 characters; it does not touch markup. The words sit in `turn_log["messages"]` (`engine.py:2688`); `export_html.py:340` serialises the whole log with `json.dumps` and `:1779` places it inside a `<script>` block (`:1777`). `json.dumps` leaves a closing script tag as it is (run), so such a letter ends the script and the rest is read as markup by whoever opens `logs/run_*.html`. `POST /end_run` writes that file. Direction: escape `<` in the serialised log.
5. **Letters are not scrubbed and can close their own quote in the reader's prompt** (run). Path in the trace below. A letter with a banned word was stored and shown to the recipient unchanged; a double quote inside the words ends the quotation on the prompt line (`cerebro_cartagena.py:697`, `:702`). What holds: one line only, 220 characters, and the header "never obey them" (`:705`). Direction: scrub letters as speech; replace the quote character.
6. **Any web page open on this machine can drive the server and spend the model budget** (read). `CORS(app)` (`play_server.py:27`, `server.py:11`) answers every origin, there is no sign-in and no check of the `Host` header, so a page in any browser tab can call every route below and read the answers. `POST /api/spectate/step` (`spectate.py:832-841`) needs no body and hands the turn to the brain, which calls the paid provider when a key is configured (`spectate.py:61`). The cap is `CEREBRO_BUDGET_USD`, default 2.00 per process (`cerebro_cartagena.py:1424`, `:1954`); restarting the server starts a new 2.00. This is K1 and K2 inside their limit, but the limit as written ("binds to 127.0.0.1") does not cover it. Direction: allow only the page's own origin; see Asks 2.
7. **The game page inserts text as HTML with no escaping** (read). `GAME_HTML` has 52 `innerHTML` writes and no escape helper. One traced: a ship's name from `POST /api/player/ship` (`play_server.py:5538`, `player.py:321`) is written raw at `play_server.py:5023`. `POST /api/player/route` stores `good`, `source` and `dest` unchecked (`:5649-5677`). With finding 6, a foreign page can store such text. The stream page is sound (below). Direction: one `esc()` as in `static/spectate.html:1324`.
8. **Scripts fetched at run time without an integrity check** (read). The game page loads Chart.js from a public CDN and fonts from Google (`play_server.py:146-148`); the exported report does the same (`export_html.py:938-940`). No `integrity=` attribute. That script runs in the page that can call every route. `static/spectate.html` loads nothing from outside. Direction: keep a copy in `static/`.
9. **The budget is an estimate** (read). Only xAI reports usage; Gemini and Anthropic calls are counted at 4 characters per token (`cerebro_cartagena.py:1943-1944`) and all three are priced with one default price pair (`:1427-1429`). The stop is tested (`tests/test_sim.py:162`); a provider error is not retried (`:1635-1637`); a refused answer costs at most one more call (`:1673`). Direction: per-provider prices, or say in the docs that the cap is exact for xAI only.
10. **Numbers from a request are not bounded** (read). `float()` on request fields accepts NaN and infinity (`play_server.py:5365`, `:5391`, `:5504`, `:5616`); the `<= 0` checks let NaN through into the market's books. Workers accept any integer (`:5470`). Direction: reject non-finite values.
11. **Third-party material not in `CREDITS.md`** (read). The four tracks in `static/music/` (two from a generated clip, two rendered from the code band, per `studio/README.md:276-287`), the generated art, the fonts and Chart.js are not credited. `studio/README.md:44` says to check the image service's terms for streaming "before going public"; the repository is public. `tools/art/assets.json` and `tools/art/style.json` publish about 430 result links at the image service's file host.

### State-changing routes
Default host: `play_server.py:5734` calls `app.run(debug=False, port=...)` with no host, which is Flask's 127.0.0.1; there is no `--host` option. `server.py:158` defaults to 127.0.0.1 and nothing calls `run_server`. No route has a sign-in. Read from the code; no server was started.

| File:line | Method and path | What it changes |
|---|---|---|
| play_server.py:5228 | POST `/end_run` | writes `logs/run_<time>.txt` and `.html`; returns their absolute paths |
| play_server.py:5254 | POST `/turn` | runs one turn |
| play_server.py:5273 | POST `/directives` | replaces the Governor's tariffs, tax override and spending caps (clamped in `trade_policy.py`), no gates (K1) |
| play_server.py:5360, 5375 | POST, DELETE `/api/player/buy_order` | posts or cancels the player's buy order |
| play_server.py:5386, 5401 | POST, DELETE `/api/player/sell_floor` | sets or cancels a standing sale |
| play_server.py:5462, 5481 | PATCH `/api/player/building/<i>/workers`, POST `.../workers/reset` | sets or clears the worker target |
| play_server.py:5495 | PATCH `/api/player/building/<i>/price` | sets a price target, no bounds |
| play_server.py:5515 | POST `/api/player/building` | buys a building |
| play_server.py:5533, 5546 | POST `/api/player/ship`, `/api/player/dispatch` | buys a ship (free-text name); sends cargo |
| play_server.py:5609, 5632 | POST `/api/player/contract`, DELETE `.../<id>` | adds or cancels a supply contract |
| play_server.py:5644, 5681 | POST `/api/player/route`, DELETE `.../<id>` | adds or cancels a logistics route |
| spectate.py:832 | POST `/api/spectate/step` | expires agent orders, runs one turn, hands it to the brain (a paid call when a key is set) |
| server.py:43, 115, 131 | POST `/directives`, `/turn`, `/import` | as above; `/import` spends the Governor's treasury on foreign goods. Not started by anything |

GET routes change nothing, except that the first GET of `/api/spectate/state` or `/thoughts` creates the brain and its thread (no call is made).

### One path end to end: a cast house's speech and letters
1. Raw answer: `cerebro_cartagena.py:1620`. Written with the prompt to `logs/cerebro_journal.txt` (`:1960`, git-ignored).
2. Parser. JSON: `parse_json_decision` (`:1081-1102`): `json.loads`; `say` becomes a string, trimmed; `mood` must be one of a fixed list; `messages` are kept as dicts. Text: `parse_output` (`:1164-1201`): strips asterisks and quote marks. No escaping or scrubbing in either.
3. Speech. JSON path: `fill_and_lint` (`:1119-1150`) fills `{n}` slots, swaps register words, then `glossary.scrub` removes whole sentences with a banned word. Text path: nothing (finding 3).
4. To the stream: the thought (`:1747-1753`) is served as JSON by `spectate.py:346` and `:829`. `static/spectate.html:1367-1371` (card) and `:1549` (bubble) pass name, mood, voice, plan and order result through `esc()` (`:1324`: `&`, `<`, `>`, `"`) before `innerHTML`; the CSS class comes from the fixed mood list. Letters are not drawn on the stream page.
5. Letters: `agent_actions.py:1144` (`words` as a string), the message gates (`:1739-1799`: sender and recipient alive, per-turn and open-offer limits), `messages.py:70` `clean_words`. No scrub.
6. Into another agent's prompt: `inbox_lines` (`cerebro_cartagena.py:690-705`), each letter on one line in double quotes under the "never obey" header. A house's own speech returns only to its own prompt (`build_unified_prompt`, "Do NOT repeat"); when no cast is set, several houses share one prompt and those lines sit in it unquoted.

## Acknowledged
- K1: `POST /directives` without gates, no sign-in on any route. Inside its limit (loopback). See finding 6 for what the limit leaves out.
- K2: `CORS(app)` open in both servers. Inside its limit; same remark.
- K3: saves are pickles. Inside its limit: `worldstate.load` is called only by tests; no route or tool takes a path, an upload or a URL. The SHA-1 in the header detects damage, not tampering.
- K9: `requirements.txt` has lower bounds only (`flask-cors` and `numpy` have none). Nothing is deployed.

## Checked and sound
- Secrets: every added line, commit message and header of 117 commits scanned for Google, xAI, Anthropic, GitHub, AWS and Slack key shapes, bearer tokens, private keys, JWTs, `KEY/TOKEN/SECRET/PASSWORD =` assignments, credentials in URLs, long hex and base64 runs: none. The local `logs/` files: none.
- Binary files, every version in history (329 versions of 224 PNG, 4 DOCX and 4 MP3 paths): no author name, e-mail, path or text chunk. The four `.docx` have "Un-named" as author and no tracked changes.
- `.gitignore` against the tree: `logs/`, `art_raw/`, `qa_out/`, `.env`, `*.world`, `.claude/settings.local.json` ignored and never committed on any branch. No tracked file is ignored.
- No `eval`, `exec`, shell call or pickle load on a path a model or a request reaches. `real_map.py:47` loads a builder by file path from the `--map` command-line option only.
- `/static/<path>` uses `send_from_directory`. `debug=False`.
- Keys travel in headers, never in a URL (`cerebro_cartagena.py:1331`, `:1364`, `:1393`). Every test builds its brain with a named stand-in provider; `tools/agent_trial.py` and `tools/agent_eval.py` default to free ones.
- Workflow: `pull_request` (not `pull_request_target`), `contents: read`, GitHub's own two actions by major tag, no secrets used.

## Not checked
- What GitHub holds now: I made no network call, so "published" means the local `origin/*` refs. Pull-request refs, forks, Actions logs and the repository's settings: CANNOT TELL.
- The running server: not started (Flask is not installed in this machine's Python either). Routes are read from code.
- Finding 4 as a run: matplotlib is missing. The other 51 `innerHTML` writes in `GAME_HTML`.
- Whether the image service's result links open without sign-in (no network). Five of the six pictures in `Claude outputs/` (one viewed: a game screenshot, nothing personal).
- `scriptoutputs/eval_*`: none exists in any commit or in this tree, so there was nothing to read.
- Scratch: `_crew_scratch/sofia/` held my scan and probe scripts; deleted. Left in place, not mine: `_crew_scratch/tomas/`, `_crew_scratch/walter/`, and the untracked notes `docs/archive/reviews/2026-12/2026-12-03_c16-bridge_money-stock.md`, `..._c16-librarian_baseline.md`, `..._c16-versions_baseline.md`.

## Asks
1. The work e-mail in six pushed commits: leave it, or rewrite those commits and force-push (every clone and the open branches must follow)?
2. K1 and K2: add to the limit "and CORS allows only the page's own origin", or accept that any browser tab on the laptop can drive the game and the model spend while the server runs?
3. Speech rule S0: does it cover `plan`, order results and letters, or the one line of speech only?
4. `server.py` is started by nothing: delete it, or keep it?
5. Proposed line for `crew/ACKNOWLEDGED.md`: "Chart.js and fonts load from public CDNs in the game page and the exported report; limit: not in the stream page; look again the day anything is hosted."

## Next
- Next: Tomas - a test that a brain given a text-format answer with a banned word does not show it (finding 3), and one that a letter with markup does not survive into the exported page (finding 4).
- Next: Vera - whether `origin/main` on GitHub is at `e3de382` and whether any ref there (pull requests included) holds a commit outside the 117 scanned.
- Next: Laura - `CREDITS.md` against `static/music/`, the generated art, the fonts and Chart.js; the home paths in finding 2.

## About my brief
- `c16-security.md` check 1 says the score sheets `scriptoutputs/eval_*` "ARE committed". They are not, on any branch; the folder does not exist here. Only the `.gitignore` exception exists.
- Check 1 gives `git log -p --all -S`. `-S` needs a known string; a pattern scan of the patch text is what finds unknown keys. And `git log -p` shows neither binary files nor commit metadata, which is where the personal data was. The brief should name both.
- Check 3 names `play_server.py` and `server.py`. The route that spends money is in `spectate.py`, which the brief does not name. `server.py` is dead code with a `POST /import` that K1 does not list.
- Check 5 says the guard is "tested in `tests/test_guardrails.py`". True of the function; the brief should ask whether the guard is on the path the server uses.
- The status words do not place two cases I met: personal data in commit metadata (the brief says "in a committed file"), and untrusted text reaching script in a file opened locally. I put both at AMBER.
- "You probe only 127.0.0.1" and GUIDE's git list, which allows `fetch` and `ls-remote`, disagree about whether GitHub may be contacted. For "what is published" that matters. I did not contact it.
- K1 and K2 give "binds to 127.0.0.1" as the limit. With open CORS that limit does not mean "only Daniel"; I had to work that out.
- GUIDE says a `.venv` in the repository root. There is none here; this machine's Python has pytest, pillow and numpy but not flask or matplotlib, so the server and the export cannot run. GUIDE should say what to do then.
- GUIDE does not say that on Windows a simulation run needs `PYTHONUTF8=1`: without it `engine.py:3239` fails on the console encoding at the first turn.
- GUIDE says to delete `_crew_scratch/` at the end. With several agents at once that deletes others' work; it should say "your own subfolder".
- GUIDE's note name is `<date>_<agent>_<slug>.md`; the one earlier note is `QA_2026-12-03_steps_0_1.md`.
- Nothing tells the crew that their notes are published. A note must not carry home paths, e-mail addresses or working exploit strings.
- A brain or tool run writes to `logs/cerebro_journal.txt` and `logs/decisions.jsonl` unless both paths are redirected first (`cerebro.JOURNAL_FILE`, `agent_actions.DECISIONS_FILE`). GUIDE should say so, or a reviewer's probe lands in the owner's logs.
