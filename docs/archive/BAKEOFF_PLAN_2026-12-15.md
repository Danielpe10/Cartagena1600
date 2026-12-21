# Bake-off head to head: plan for 15 December 2026

Status: a plan, written 14 December 2026. Nothing in it has run. No billed run starts without Daniel's word.

Figures marked *measured* come from the score sheets of 14 December (`scriptoutputs/bakeoff_*_20261214/`).
Figures marked *estimate* are scaled from a 4-turn smoke run or from list prices, and can be wrong by half.

## 1. What the sitting must answer

1. **Does thinking pay, family by family?** Haiku, Qwen 3.5, Qwen4 and grok-4.20, each with thinking on and off, on the same seeds.
2. **How do the families rank at their best setting?** Local against cloud, with cost and time beside the score.
3. **Does more thinking pay more?** Haiku at three levels: off, medium effort, high effort.
4. **Does the memory hold over a long game?** 100 turns (25 game years), where the 30-turn runs stop just as behaviour settles.

The plan is written before the runs so that seeds, the reference contestant and the comparisons cannot be chosen after seeing results.

## 2. Contestants

Names are the ones in `tools/bake_off_contestants.json`.

| Contestant | Model | Thinking | Runs on | USD a 30-turn run | Minutes a run |
|---|---|---|---|---|---|
| `haiku` | claude-haiku-5-5 | off | this laptop | 0.047 *measured* | 2 *measured* |
| `haiku-thinking` | claude-haiku-5-5 | adaptive, medium | this laptop | 0.093 *measured* | 9 *measured* |
| `local-qwen35-9b` | qwen3.5-9b | off | this laptop, GPU | 0 | about 26 *estimate* |
| `local-qwen35-9b-thinking` | qwen3.5-9b | on, capped | this laptop, GPU | 0 | about 130 *estimate* |
| `local-qwen4-35b` | qwen4-35b-a3b | off | this laptop, GPU | 0 | 37 *measured* |
| `local-qwen4-35b-thinking` | qwen4-35b-a3b | on, low effort, thinking capped at 3,000 tokens | this laptop, GPU | 0 | 105 to 130 *estimate* |
| `grok-4.20` | grok-4.20-0309-non-reasoning | off | second laptop | 0.69 *measured* | 6 *measured* |
| `grok-4.20-reasoning` | grok-4.20-0309-reasoning | on | second laptop | 1.99 *measured* | 77 *measured* |
| `haiku-thinking-high` (new entry) | claude-haiku-5-5 | adaptive, high | this laptop | about 0.15 *estimate* | about 15 *estimate* |

All play the usual cast of three (Casa Aguirre, Compañía de Algodón, El Gobernador). The first eight enter the main statistics; the high-effort Haiku is read inside the Haiku family only (section 5).

## 3. Design of the main sitting

- **Seeds, named now:** 2001 to 2020. None has been played. Seeds 1700, 7 and 42 are retired from scoring because settings were tuned against them.
- **Core seeds 2001, 2002, 2003:** every one of the eight contestants plays these. All head-to-head figures use the core seeds.
- **Extra seeds:** fast contestants go further, which narrows their own intervals but does not enter the head-to-head.

| Contestant | Seeds | Runs | Why this depth |
|---|---|---|---|
| `haiku`, `haiku-thinking` | 2001 to 2020 | 20 each | Cheap and fast; twenty seeds give the one tight interval of the sitting (section 6) |
| `haiku-thinking-high` | 2001 to 2005 | 5 | A new setting; its cost is an estimate |
| `grok-4.20` | 2001 to 2010 | 10 | An hour and about 7 USD |
| `grok-4.20-reasoning` | 2001 to 2005 | 5 | 77 minutes and 2 USD a run |
| `local-qwen35-9b`, `local-qwen4-35b` | 2001 to 2005 | 5 each | One GPU, one run at a time |
| `local-qwen4-35b-thinking` | 2001 to 2003 | 3 | About two hours a run at the 3,000-token cap |
| `local-qwen35-9b-thinking` | 2001 to 2003 | 3 | About two hours a run; the weakest case for its cost (decision 5) |

- **Turns 30, one run a seed.** The seed is the unit. More seeds beat repeats of a seed.
- **Reference contestant:** `haiku-thinking`, passed as `--reference` before the first run.
- **Comparisons, fixed now:**
  1. Each contestant against the reference on worth against the rules (Caudal). Seven comparisons, so intervals at 99.29% (Bonferroni).
  2. Thinking on against off inside each family: four paired comparisons on the core seeds, at 98.75%.
  3. Balance by A28 (lowest place on Caudal, Mando, Honra), with Sombra beside it. Reported, not ranked.
  4. Score for each USD and for each hour. Reported, not tested.
- **What three core seeds can show:** only large effects. On 14 December three seeds could not tell Qwen4's balance from the rules. A result "within noise" on three seeds is not a result of "no difference".

## 4. Record everything: what we keep today and what is missing

Today's data exists because the sheets kept more than the score. The same rule, applied harder.

### Kept today

| What | Where |
|---|---|
| For each house: worth, cash, workers, the four ledgers, standing, deeds, with the rules' figures on the same seed | score sheet, `agents` |
| Behaviour: orders, orders passed, verbs, same-move streak, idle and glut turns, plans made, forecasts | score sheet, `agents` |
| Memory at the end: books, orders, lessons, lessons refused, expectations, size of the page | score sheet, `memory` |
| Totals: calls, errors, latency p50/p95/max, tokens in/cached/out, cost, by kind and by house | score sheet, `report` |
| Turn by turn for watched houses: worth, cash, hands, stock, the ledgers | score sheet, `timeline` |
| Prompt and raw answer of each decision | `logs/cerebro_journal.txt`, shared by all runs, rotated at 40 MB |

### Gaps, and the fix for each

| # | Gap | Why it matters | Fix before the sitting |
|---|---|---|---|
| 1 | The per-call log (turn, house, kind, tokens, latency, error) lives in memory and is thrown away; only totals are saved | No prompt size by turn, no latency by turn, no way to see where errors fall | Write `calls.jsonl` in the run folder, one line a call |
| 2 | Prompts and answers go to one rotating file | Runs overwrite each other's evidence; nothing ties a prompt to a seed | Write the journal into each run folder, compressed |
| 3 | Thinking text is dropped | We score thinking without reading it | Anthropic: ask for `display: "summarized"` (billed the same). Local: keep `reasoning_content`. xAI: keep whatever the answer carries, and its count of reasoning tokens |
| 4 | Plan, creed and lessons: only counts, and the last state | Cannot see lock-in, churn or forgetting | Save the text each time it changes, with the turn |
| 5 | Size of the memory page is saved once, at the end | Cannot see growth against the 7,000-character tripwire | Save the size of each tab with every call (in `calls.jsonl`) |
| 6 | Orders: totals only | Cannot say why an order failed or what a model kept repeating | Save each order with its turn and outcome: passed, refused (with the reason), repaired |
| 7 | The market is not recorded: prices, volumes, stocks, tax, unrest | Cannot explain a score by the market the house faced | Save the market each turn, for the model's game and the rules' game |
| 8 | The timeline covers watched houses only | Rivals shape the result | Watch every house of the cast, and the same houses in the rules' game |
| 9 | Events (pirates, fires, taxes) are not tied to runs | A bad seed looks like a bad model | Save the event list of each run by turn |
| 10 | Settings of the local server are not in `plan.json` | The 14 December capped sitting of Qwen 3.5 cannot be repeated | Ask the server for its settings at the start (`/props`) and save them; add the file name and size of the model, thinking cap, layers on the GPU |
| 11 | The code stamp depends on line endings and covers 9 files | One commit gave four stamps on 14 December | Add `.gitattributes`; stamp the git commit plus a flag for uncommitted changes; hash with line endings normalised |
| 12 | A run does not refuse code that differs from the plan | Money spent on runs that cannot be compared | `run` stops before the first call if the stamp differs from the folder's |
| 13 | The scoring rule is not stamped | The Qwen4 sheet scored balance the old way and had to be recomputed | Save a scoring version (A28) in each sheet |
| 14 | Which questions each house was asked is not saved (decide, vote, reflect) | Haiku was rarely asked to vote, so vote counts are not comparable | Save the kind of each call (gap 1 does this); fixing the asking itself changes play and is decision 7 |
| 15 | Machine and clock | Two laptops; xAI's speed varies by hour | Save machine name (a label, not the user name), start and end time of each call |
| 16 | Budget stops and cut answers are counted, not located | A run that stopped at turn 24 looks like a weak run | Save the turn of each stop, timeout and cut answer |
| 17 | Copied filler in orders is not flagged | With the 15-field order schema, Qwen4 copies filler into every order and the game reads some of it: in one full run 24 of 70 STOCK orders carried a copied `"auto": true` that overrode the level the model wrote, and 2 of 25 votes went to El Gobernador (found by the local-models session, 14 December). Grok is held to the same schema and has not been checked | Save each order as the model wrote it beside what the game read, and count the orders where a field the model did not need changed the outcome. The cure (a leaner schema) changes play and waits for a later sitting |
| 18 | The machine's state during a run is not recorded | On 14 December, 25 calls in a row (22:33 to 22:57) wrote at about 8 tokens a second against 30, while reading slowed only by a fifth. Writing is bound by the processor and memory, reading by the GPU, so the processor side slowed fourfold. Windows logged no power or thermal event; a Defender cloud lookup at 22:33:05 is the only event at the start. The cause cannot be named from what was kept | A sampler beside every local run, one line every 10 seconds: processor load and clock speed, the five busiest processes, free memory, GPU load, temperature and memory, mains or battery. The run flags any stretch of three calls under 15 tokens a second |
| 19 | Messages between houses and their relations are counted, not kept | Houses send each other offers, answers and words, and the game keeps a record between each pair (`relations.py`). The sheets hold only how many messages of each kind there were. Who wrote to whom, what was offered, what was accepted, and how each pair stands were lost | Each message a played house sends is saved as written with its outcome (`messages.jsonl`); every turn of the world saves all letters open and recent, their events, and the relations table (`turns.jsonl.gz`), for the rules' game too |

Rule for the repo (it is public): nothing saved may carry a home path, a user name, an e-mail address or a key. Journals hold prompts and answers only. A check of the folder for those strings runs before any commit.

Size: about 55 calls a run at about 30 KB each is under 2 MB a run before compression. Journals stay out of git unless Daniel says otherwise; the sheets and `calls.jsonl` go in.

### Built on 15 December (uncommitted until Daniel says)

Each contestant's sheet now has a folder beside it, `<contestant>_record/seed<seed>/rules` and `.../model`, holding:

| File | What |
|---|---|
| `calls.jsonl` | One line a model call: turn, kind, house, when, seconds, tokens in/cached/out, why it stopped, error, size of the prompt and of each part of the brief (memory, letters, relations, politics...), a local server's read and write speed (gaps 1, 5, 14, 15, 16) |
| `journal.jsonl.gz` | The same calls with the prompt, the answer and the thinking text (gaps 2, 3) |
| `decisions.jsonl` | One line a decision: why the house was asked, what it ordered, what came of it, its plan, forecast and words |
| `orders.jsonl` | Each typed answer's orders as the model wrote them, before and after a repair, beside what the game made of them (gaps 6, 17) |
| `messages.jsonl` | Each message a played house sent, as written, and whether it went (gap 19) |
| `memory.jsonl` | A house's plan, creed and lessons each time they change (gap 4) |
| `turns.jsonl.gz` | The world each turn, in both plays: prices, trade by good, the town, the Governor, every house (cash, worth, hands, stock, ledgers), events, letters, relations, politics, the Cabildo (gaps 7, 8, 9, 19) |
| `machine.jsonl` | Local contestants only: the machine every 10 seconds, with the processor's speed as a share of nominal (gap 18). `slow_stretches.json` lists three or more calls in a row under 15 tokens a second |

Also built: the plan file keeps the code stamp, the git commit, the scoring rule, a label for the machine and the local server's own settings (gaps 10, 13, 15); a folder refuses a run unless the stamp, the git commit and the state of the files that play (`c1600`, `tools`: changed or new against the commit, as one hash) all match (gap 12); the stamp reads every line ending as LF, so one commit gives one stamp (gap 11; stamps from before 15 December do not compare with new ones). A run from uncommitted code says so before it starts. Claude's thinking summary is asked for by `CEREBRO_THINKING_DISPLAY`, set on the two thinking Haiku entries; `haiku-thinking-high` is added as an optional entry.

Kept out of git by `.gitignore`: the journals (decision 6), the world-by-turn files (large) and the machine record (it names the programs running). They stay on the machine that played; bring them over with the folder. A run that is started again sets the failed attempt's record aside as `<contestant>_record_failed_<time>`.

Not built: `.gitattributes` (it would rewrite line endings across the repository; the stamp no longer needs it). The count of orders where copied filler changed the outcome (gap 17) is a reading of `orders.jsonl` after the runs, not a field.

Operator's settings for a sitting: `C16_MACHINE` names the machine in the plan (a label, such as `laptop-a`); `C16_LOCAL_SERVER_NOTE` carries the local server's launch flags, which the server does not report.

## 5. Claude lane: Haiku at three levels of thinking

Claude's 5.00 USD goes to Haiku only. It buys three things.

- **Depth on the pair.** `haiku` and `haiku-thinking` play seeds 2001 to 2020. On 14 December, three seeds gave thinking +47.5 points of worth against the rules, with an interval from +17.6 to +77.5. Twenty seeds should narrow that to something usable, and give every other contestant a firm reference.
- **An effort ladder.** A new entry, `haiku-thinking-high` (the same model, `CEREBRO_EFFORT` high), plays seeds 2001 to 2005. Off, medium and high on the same five seeds show whether more thinking keeps paying or flattens. Its cost is an estimate, so its runs carry a ceiling of 0.20 USD each.
- **The long game at both settings** (section 7), on two seeds each.

Thinking text: ask for `display: "summarized"` on the thinking contestants (gap 3). It is billed the same, and the summaries are saved with each call.

Prompt caching: the sheets show 0% cached for every Claude contestant; the brain sets no cache marker. Marking the fixed opening of the prompt (the rules of the world) would cut Haiku's input cost, which is most of its bill. It does not alter play. Worth a look before the sitting; if the fixed opening is too short to cache, leave it.

## 6. Budget

### Claude: 5.00 USD

| Item | Runs | USD |
|---|---|---|
| `haiku`, seeds 2001 to 2020 | 20 | 0.94 |
| `haiku-thinking`, seeds 2001 to 2020 | 20 | 1.86 |
| `haiku-thinking-high`, seeds 2001 to 2005, ceiling 0.20 a run | 5 | 1.00 |
| Long game, 100 turns, `haiku` on seeds 2001 and 2002 | 2 | 0.32 |
| Long game, 100 turns, `haiku-thinking` on seeds 2001 and 2002 | 2 | 0.62 |
| Smoke run | 3 | 0.03 |
| Reserve | | 0.23 |
| **Total** | | **5.00** |

The pair and the long games are at measured prices. The high-effort line is its ceiling, so the total cannot pass 5.00. Time: about 4 hours for the pair, 1.5 for the high-effort runs, 1.5 for the long games; the lanes can run side by side.

### xAI (second laptop; this laptop cannot reach api.x.ai)

| Item | Runs | USD | Hours |
|---|---|---|---|
| `grok-4.20`, seeds 2001 to 2010 | 10 | 6.90 | 1 |
| `grok-4.20-reasoning`, seeds 2001 to 2005 | 5 | 9.95 | 6.5 |
| Long game, `grok-4.20`, 100 turns | 1 | 2.30 | 0.3 |
| **Total** | | **19.15** | about 8 |

### Local GPU (free, but one run at a time)

| Item | Runs | Hours |
|---|---|---|
| `local-qwen4-35b`, seeds 2001 to 2005 | 5 | 3.1 |
| `local-qwen4-35b-thinking`, seeds 2001 to 2003 | 3 | 5.3 to 6.5 |
| Long game, `local-qwen4-35b`, 100 turns | 1 | about 2 |
| `local-qwen35-9b`, seeds 2001 to 2005 | 5 | 2.2 |
| `local-qwen35-9b-thinking`, seeds 2001 to 2003 | 3 | 6.5 |
| **Total** | | **about 19 to 20** |

The local lane does not fit in one working day. Qwen4 without thinking and the long game run by day (about 5 hours); Qwen4 with thinking runs that evening; Qwen 3.5 runs overnight or the next day, since the server holds one model at a time.

## 7. Long game: does the memory hold?

The worry: a long memory makes the calls foggy. The design caps the page (about 4,000 characters of a prompt near 6,500 tokens), so the prompt should not grow. The real risks are different: **forgetting** (history older than about 70 turns drops out of the chapters) and **lock-in** (a plan or lesson from turn 20 still steering turn 90).

- **Runs:** 100 turns, usual cast. `haiku` and `haiku-thinking` on seeds 2001 and 2002 (0.94 USD together); `local-qwen4-35b` (free) and `grok-4.20` (2.30 USD) on seed 2001.
- **Read by turn, from the new records:**
  - Size of the prompt and of each memory tab. Flat is the design working.
  - Errors, repairs and cut answers. A rise late in the game is the fog.
  - Plans and lessons: how often rewritten, how many refused by the books, how long the oldest lesson has stood.
  - Same-move streaks and orders refused for the same reason twice.
  - Forecasts against what happened.
  - Worth against the rules: does the gap of turn 30 hold, widen or close by turn 100?
- **The test:** turns 1 to 30 against turns 71 to 100 on each measure. Turn 70 is where the oldest chapters first drop, so it is where forgetting would show.
- **Limit:** one or two seeds a model. It finds failures; it does not measure their rate.

## 8. Fairness rules

1. One commit for every run on both laptops. Each laptop plays into its own folder, so the refusal (gap 12) guards a folder that is resumed; when the second laptop's sheets are brought over, the report compares stamp, commit and state across all sheets and says so if they differ. Check `git rev-parse HEAD` on both before the first run.
2. The same prompt, cast, turns, a check-in every 3 turns when nothing wakes a house (the runner's `--every`, as in every sitting so far), a reflection every 10.
3. Each contestant's token cap, thinking setting, effort and timeout are written in the plan file before the run and not changed during the sitting.
4. Timeouts generous enough that no model is cut by the clock: a timeout counts as an error against the model, so it must be the model's fault.
5. The local server's settings are fixed for the sitting and saved (gap 10). The GPU is reserved: the other session's tests wait.
6. No tuning between runs. Anything changed after seeing a result belongs to a later sitting with new seeds.
7. A failed run is rerun once for a failure of the machine (network, power, server down) and kept as failed for a failure of the model. Both are logged.
8. Tomas reviews the recording changes before the first run, and the folders before anything is published.

## 9. Order of the day

| Step | What | Where | Needs |
|---|---|---|---|
| 1 | Build the recording changes (section 4), tests, Tomas's check, commit | this laptop | Daniel's word to commit |
| 2 | Push; pull the same commit on the second laptop | both | Daniel pushes |
| 3 | `check`, then a 4-turn smoke of all nine on seed 1700 (about 0.03 USD Claude, 0.10 xAI); read one `calls.jsonl` and one journal by eye | both | approval of the spend |
| 4 | Cloud lanes: Haiku at three levels (about 5 hours), grok pair on the second laptop (about 8 hours) | both | |
| 5 | Local lane by day: Qwen4, then Qwen4 thinking | this laptop | GPU reserved |
| 6 | Long games: Haiku and grok any time; Qwen4 after step 5 | both | |
| 7 | Overnight: Qwen 3.5, both settings | this laptop | laptop awake, on power |
| 8 | Next morning: bring the second laptop's folders over, `report`, statistics, Tomas, then the page | this laptop | |

## 10. Risks

- **High effort costs more than estimated.** The ceiling of 0.20 USD a run bounds it; a run that hits it stops early and says at which turn.
- **The local lane overruns.** Qwen 3.5 with thinking is last in line and is the one to cut.
- **Background work is killed on this laptop** after about 16 minutes when not in a visible terminal. Long runs start from Daniel's own terminal.
- **The server changes between runs** (the other session). The saved settings show it; the rule is that it does not happen.
- **Three core seeds.** Expect several "within noise" lines. The extra seeds and the records are what make the day worth it either way.
- **The second laptop drifts** (different commit, line endings). The stamp refuses it.

## 11. Decisions

Settled by Daniel on 14 December:

1. **Seeds 2001 to 2020** (2011 to 2020 for the Haiku pair only), core 2001 to 2003.
2. **Claude is Haiku only**, 5.00 USD as in section 6. No Fable, Sonnet or Opus.
3. **xAI in full** as in section 6; it runs on a subscription.
4. **Qwen 3.5 with thinking stays**, three seeds.
5. **Qwen4 thinking cap: 3,000 tokens** (`--reasoning-budget 3000` on the server, as in the recorded test of 14 December).
6. **Journals stay out of git**; sheets and call logs go in.

Notes from the night of 14 December (the local-models session's recorded test):

- At the 3,000-token cap, 25 of 30 thinking calls hit the cap, so Qwen4's thinking is cut off on most calls. Uncapped it runs from 1,600 to past 12,000 tokens. The cap stays as Daniel set it; the sheet must say how many calls hit it (gap 16).
- The schema filler of gap 17 touches every contestant held to the schema. Read the Qwen and grok results with its count beside them.

Still open:

7. **The vote question.** Fix when a house is asked to vote before the sitting (it changes play, so it must precede every run), or leave play alone and only record it.
8. **The high-effort Haiku setting:** keep it (1.00 USD, five seeds), or put that money into ten more seeds for the pair.
9. **Prompt caching for Claude:** look at it before the sitting, or leave it.

## 12. Not in this sitting

- Sonnet, Opus and Fable: outside the 5 USD.
- The daily game (one turn a day, two streams of orders): after this sitting, built on its records.
- Replays of seed 1700 for the turn-by-turn charts: replaced by the new timelines on seed 2001, which every contestant plays.
