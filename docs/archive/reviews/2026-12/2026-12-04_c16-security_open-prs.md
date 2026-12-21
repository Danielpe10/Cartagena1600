# c16-security — open PRs #4, #8, #11, #12, #13/#14 — 2026-12-04
**Status:** AMBER — nothing new that is RED. No key, token or personal address is in any commit of the five branches; no route, save format, dependency or workflow was added. What is AMBER is inherited from the baseline (home paths on main, open routes, unpinned requirements) and one history item on #4.
**Looked at:** heads 7708c88 (crew), 29e0a0e (art-ashes), df4497b (construction-goods), 48a3ef4 (construction-works), e659af2 (rulings-1204b), each against main 139666e; every commit in 139666e..head (patch text, not only the final diff). No network call; "published" here means the local origin/* branches. No server started, no model called. Working trees not touched.

## Bottom line
Safe to merge on security grounds. Before #4 or any of them is merged, decide whether the old home-path text in commit history matters (it is already on nine origin branches). Open #8's image-service result links and credit ledger are the only new publication of a vendor detail.

## What I ran
Python scan (the caller's interpreter, `-I`) of every added line of `git log -p 139666e..<head>` for key shapes (Google, xAI, Anthropic/OpenAI style, GitHub, AWS, private-key blocks), e-mail-like strings, and home or machine paths. `git grep` of each tip for home paths. Commit author/committer fields of all new commits. Diff of play_server.py, requirements.txt, .github/, spectate.py, server.py, worldstate.py, agent_actions.py, obras.py, export_html.py, tools/. Binary files added: PNG chunk list. Grep of added lines for eval, exec, compile, subprocess, pickle.load, network calls.

## Findings, per PR
**#4 crew (7708c88)**
1. AMBER (run). Home path with a Windows user name sits in the history of commit 22e3ffb (in docs/archive/reviews/2026-12/QA_2026-12-03_steps_0_1.md, two lines); the tip is clean (written as <Projects>). That commit is already on nine origin branches, so merging #4 adds no new exposure. Removing it means rewriting history.
2. AMBER (read). crew/ACKNOWLEDGED.md and the baseline note publish a map of the open routes (no sign-in, open CORS, pickle saves) and what each can do. The repository is public, so this is a roadmap for anyone who can reach a running server. Fine while the server is only on this machine; revisit before any hosting.
3. Briefs under .claude/agents (7 files), crew/GUIDE.md, docs/project/CREW.md: no home path, user name, e-mail or tool name from another project. They say "Daniel's laptop" and "two laptops" (mild). They carry no instruction that makes a reader run text from a PR or a model; running branch code is limited to the repository's own tests and `archive` into scratch. Sound. A brief reads documents from branches under review, so an instruction hidden in a PR document could reach an agent; each brief says the caller's message directs the work, which covers it.
4. Commit metadata: the new commits use a placeholder address. Sound.

**#8 art-ashes (29e0a0e)**
1. AMBER (read). tools/art/assets.json (+212 lines) and tools/art/style.json (+20) add generation task ids, result links on the image service's file host, the provider and model name, and a running credit ledger with the account balance at the start. No key or token. The links are unauthenticated public URLs; the ledger tells a reader what the art costs. The baseline already listed about 430 such links (finding 11); this adds more. Decide whether to keep the ledger public.
2. Sound (run). docs/shots/ashes_stages_v1.png has only IHDR, IDAT and IEND chunks: no text chunk, no EXIF. tools/art/ashes.py reads local sprites with PIL only; no network, no environment variable, no key.
3. Inherited (read): studio/README.md:3 and :86 still hold a home path with a user name, on main; #4 and #14 remove it, #8, #11, #12 do not.

**#11 construction-goods (df4497b) and #12 construction-works (48a3ef4)**
1. No new route, no change to play_server.py beyond three goods names in a display table, none to spectate.py, server.py, worldstate.py, requirements.txt or .github (run: empty diff).
2. Sound (read). REBUILD and REPAIR orders (agent_actions.py, obras.py) come from a model or a rule-driven house. The text order is split into words and each word must be a key of two fixed tables (building, material); a leftover word or a second match returns no order. The typed form takes `where` and `material` through the same tables, and the schema gives the material as an enum. Nothing reaches eval, exec, a file path, a shell or HTML. The gates (standing, legality, rate, means) run for every route; the cost is checked against the house's own gold. No new spend path: no provider call is added; BRIEFING_TOKEN_BUDGET goes from 5850 to 6000 (about 2.5% more per briefing, bounded by CEREBRO_BUDGET_USD).
3. AMBER (read). tools/works_solvency.py runs the engine offline and I found no redirect of agent_actions.DECISIONS_FILE; a run appends to logs/decisions.jsonl on the machine. The folder is git-ignored. Mention only so nobody commits it.
4. A guard with no test: none added that needs one. tests/test_obras.py (705 lines) and tests/test_construction.py cover the parser and the gates. The "email-like" hits there are pytest decorators.

**#13/#14 rulings (e659af2)**
1. Sound (read, run for the scan). export_html.py now passes every embedded JSON through `_js`, which replaces "<" with its escape: this closes baseline finding 4 (a letter ending the script block). A test in tests/test_small_defects.py checks it by compiling one function out of export_html.py's own source with exec; the input is the repository's own file, not a model or request. Not a risk.
2. Still open from the baseline (read): finding 3 (speech guard not on the text-format path), 5 (letters not scrubbed), 6 and 7 (open CORS, game page innerHTML), 10 (NaN). play_server.py changes in this PR are display text and removal of the labour-calm cards; no route added or changed. I did not re-check whether tests/test_guardrails.py (+16 lines) now covers finding 3: CANNOT TELL without reading it against the server path.
3. worldstate.py: the save is still a pickle, now with a body hash in the header and one error type for a bad file; no path chosen by a request. Reading is unchanged in risk: loading a file runs code if the file is hostile. Nothing in the diff loads from an upload, URL or request path.
4. docs/archive/reviews notes added (12): no key, e-mail, user name or home path found by the scan; paths appear as <Projects>.
5. Commit messages: no secret; author lines carry the placeholder address; Co-Authored-By lines name only models.

## Acknowledged
K1 and K2 (routes without gates, open CORS), K3 (pickle saves), K9 (unpinned requirements): seen again, unchanged by any of the five PRs.

## Not checked
No network: whether any commit was pushed under a different address than the local copies show; PR base branches (I diffed against main, so stacked branches include earlier work, which I scanned too). Binary file metadata beyond the one PNG (none other added). Whether the quoted image-service links still resolve (not probed). tests/test_guardrails.py against the server's real path. No code run.

## Asks
Keep the image credit ledger and result links public, or move them out of the repository (#8)?
Rewrite history for the old home path in 22e3ffb, or accept it (#4)?

## Next
Next: Tomas - does the +16 in tests/test_guardrails.py (rulings) cover the text-format answer path on the server; baseline finding 3.
Next: Vera - whether 22e3ffb (home path in history) is on origin/main or only on branches.

## State I left
Scratch subfolder _crew_scratch/sofia deleted. No logs written. Other files in the working tree left as found.

## About my brief
Nothing wrong. The brief did not say how to scan the full history of stacked branches against main; I used `git log -p main..head` per branch.
