# c16-qa — FX stage 3 harbour sounds (`fx-foam..fx-sound`, PR #74) — 2026-12-14
**Status:** AMBER — the main claims hold when run against a fake audio clock. Five gaps remain. With `fx=0`, gulls and street cries now come half as often, and every gull and cry sounds from the middle. The rooster and the donkey are not "as before". The creak can sound into a song and cut the 8 s quiet short. A page that opens at the plaza keeps the sea at the wrong level. Two statements in `docs/view/FX_PLAN.md` are false.
**Looked at:** commit 6acd6d8 on `fx-sound` (commits 3400f71 and 6acd6d8 on top of `fx-foam`); working tree clean.

## Bottom line
Nothing breaks and nothing leaks. In a one-hour run, every sound source and oscillator that started was stopped or had a set length. A throwing `onSound` hook did not reach the pump. No two one-shots overlapped. Before merging, fix three things. First, the place-weighting must stop changing `fx=0`, the rooster and the donkey. Second, the creak's planned length (3 s) must match what it plays (up to 4.25 s). Third, the sea level must be set the first time the place is sent, even when the view is inland. The two document lines in finding 6 also need a fix.

## What I ran
- `node --check static/ambience.js`; the inline script of `static/spectate.html` pulled out and checked with `node --check`. Both pass (node 26).
- A scan for mojibake (`Ã`, `â€`, `Â`, U+FFFD) in all four files found none. The only non-ASCII character added is `♪` (bytes `e2 99 aa`, correct UTF-8; the page declares utf-8).
- A Node harness in `_crew_scratch/tomas/`. It fakes the Web Audio API and the timers, loads `static/ambience.js` as it is and calls `pump()` every 0.25 s on a fake audio clock. It records every node, every `start`/`stop` and every `onSound` call. Runs:
  - 1 h with songs (120 s every 300 s), a salute asked every 40 s, and three views: at the harbour, inland, and no place sent (fx=0). Result: no overlaps between one-shots and no told sound over a song. 14-18 salutes an hour.
  - 10 h with no place sent: the old `ambience.js` (from `fx-foam`, via `git show`) against the new one, by day and at dawn.
  - A forced longest creak just before a song.
  - 200 trials of a salute asked during a song.
  - A throwing `onSound` hook with bad pan values (2, 'x').
  - A count of nodes that were started and never stopped.
- No pytest, no server, no Docker (the caller was running the suite and a soak on port 5002).

## Findings
1. **`fx=0` (and any page that sends no place) changes the one-shots: half as many gulls and cries, all from the middle (run).** `static/ambience.js:150,155,181,239`. With no `harbour`/`market` in the mood, `nearness` is 0. The interval is then divided by 0.5 (twice as long), the level is ×0.7, and `panOf` puts every gull and cry at 0±0.15 (before: ±0.8). Ten hours by day, old → new: gulls 984 → 506, cries 459 → 237. `fx=0` is the page's "old behaviour" switch (`spectate.html:2489` sends the place only `if FX`). Reproduce: drive both versions' `pump` with `setMood({night:false,dawn:false})` and count shots by buffer name. This breaks claim 2 ("level and interval follow nearness": here they follow a nearness that was never sent). Direction: with no place known, use the old interval, level and random pan.
2. **The rooster and the donkey are no longer "as before" (run).** `ambience.js:150` gives a kind with no place a nearness of 0.5. Line 239 then divides its interval by 1.25 (25% more often), and lines 178/181 change its distance and level. Ten hours: donkey 137 → 161 by day, rooster 836 → 1110 at dawn. Their pan is still random, as claimed. This breaks claim 2 and makes `docs/view/FX_PLAN.md` ("The rooster and the donkey are as before") false. Direction: leave the factor at 1 for a kind with no `near`.
3. **The creak is planned as 3 s but plays up to 4.25 s. It can sound into a song, and the quiet after it can be as short as about 6.75 s (run).** `ambience.js:159` (`len: 3`), used by `pump` at 237-238. `creak()` returns its real length, but `shot()`'s return value is ignored. Forced run: song at 9.66 s, the last creak oscillator stops at 9.85 s, 0.19 s into the song. One-hour run at the harbour: the smallest gap between told sounds was 6.85 s (GAP is 8). This breaks claim 3 (one at a time with 8 s round each; nothing over a song). Direction: plan the creak at its longest length, or use the length `shot` returns.
4. **A page that opens inland never sets the sea's level for inland (read; the mood part run).** `ambience.js:22,274`. `mood.harbour` starts at 0. A first value ≤ 0.03 is therefore "no change", and `seaGain`/`waveBus` keep their build values, 0.18 and 1.0. Those are the levels for about harbour 0.4-0.5, not the inland levels 0.126 and 0.6. `goHome` starts the stream at the plaza, which the plan reads as harbour 0.0. So the same plaza view has the swell about 3 dB louder and the waves about 4.4 dB louder before the camera's first visit to the docks than after. Harness: `setMood({harbour:0.02})` leaves `look().mood.harbour` at 0. Direction: start `mood.harbour` at a value that cannot occur (for example -1), or set the gains in `build()` from the mood.
5. **A waiting salute does not always have "first claim" (run).** `ambience.js:225-237`. When a song is about to end, the salute test runs from `now+0.3` and fails `at > song.end+1`. The KINDS loop, which looks 2 s ahead, can then fit a gull or a cry just after the song. In 200 trials, the first sound after the song was not the salute in 26 (13%). The salute comes one sound and 8 s later, so nothing is lost. This makes claim 4 "first claim on the next clear quiet" partly false. Direction: when a song is playing, try the salute at `max(quietUntil, song.end + 1.01)`.
6. **Two statements in `docs/view/FX_PLAN.md` are false (read).**
   - The added Stage 3 text says the creak comes "every 18-45 s there". With the divisor at line 239 and harbour between 0.25 and 1, it is 9-51 s, and 9-22.5 s right over the docks.
   - "The rooster and the donkey are as before": see finding 2.
   - Direction: correct both lines with the code fix.
7. **Low: the market's place can stay on the old map's stalls after a map change (read).** `spectate.html:2206`. `refreshMap` is async. `setCrowd` runs in the same `applyState` while `MAP` is still old, so `crowdSpots` is rebuilt only at the next state. In between, `placeNear` caches `placeAt` under the new `MAP.rev` with the old stalls' middle. The key (`rev`, `stalls` true) then never changes, so the stale middle stays until the next map rev. Direction: key `placeAt` on `crowdSpots.rev` too.
8. **Low, debug only (read).**
   - `hear('salute')` sets `lastSalute`, which blocks real salutes for 150 s. It ignores songs, and it can set `quietUntil` earlier than a shot already planned.
   - `creak()` makes a gain `am` at `ambience.js:117` that is never used.
   - With `fx=0`, key `n` turns `SOUNDMAP` on but nothing is drawn, because `placeAt` is never built (`spectate.html:2228`). Not a crash, but a silent no-op.
   - The header comment (lines 11-17) does not list `harbourPan`/`marketPan`, `hear`, `look` or `onSound`.

## Acknowledged
None that apply (`crew/ACKNOWLEDGED.md` has nothing on sound or the stream page).

## Checked and sound
- **Claim 5, run:** over one hour, 989 sources and oscillators were started. All were stopped, or bounded by a duration argument, except the 6 built once (3 loops, 3 LFOs). Every exponential ramp target is > 0.
- **Claim 6, run and read:** the `onSound` hook is wrapped in `try`, and a throwing hook did not stop `pump`. `soundsNow` is capped at 12 and pruned. The sound map returns at once when off. It handles a null `placeAt`, a missing `dock` landmark (`continue`) and places off screen (clamped). `SOUND_NAME` covers every kind, salute included.
- **Bad inputs, run:** pan values are clamped (`harbourPan: 2` gives 1, `'x'` gives 0).
- **`FX=0` / `AMB=0`, read:** `salute()` is asked only `if (AMB && FX)`, and `shipComes` only runs with FX. `onSound` is set only with AMB.
- **Salute while the context is suspended, read:** returns false and asks nothing, so nothing is held over.
- **Hidden tab, read:** while hidden, the salute and the one-shots look 65 s ahead. `shipComes` comes from `step` in `frame`, which stops while hidden, so no salute is asked then.
- **Salute vs KINDS loop:** `guns` sets `quietUntil` before the loop runs, and the salute's start is at or after `quietUntil`. No overlap was seen in any run.
- **Key `n`:** no other handler uses it. `seat.js` keeps the desk's keys off the map.
- **Doc figures that match the code:** swell 0.7-1.45×, waves 0.6-1.4×, creak above 0.25, band 450-900 Hz, three guns 2.6 s apart, rumble about 3.2 s, wait 180 s, every 150 s.
- **`static/sfx/SOURCES.md` line:** matches the code.

## Not checked
- What anything sounds like. Real browser scheduling. The figures "harbour 1.0 / market 0.0 over the docks, about 0.3 of each for the whole city" (no browser; I could not run the page without a server). The 7 dB loudness claim.
- The full pytest suite and golden (by the caller's instruction; the change touches no Python).

## Asks
- Should `fx=0` keep the old one-shot rates and pans exactly, or is a page without place information meant to sound sparser? Finding 1 assumes the old behaviour.

## Next
None needed.

## State I left
`_crew_scratch/tomas/` (the harness, an exported old `ambience.js`, extracted page script) deleted at the end. I wrote nothing else except this note. No server, no container, port 5002 untouched.

## About my brief
The brief's steps are for the simulation (gate, golden, PYTHONHASHSEED). For page-only JavaScript with no browser, a fake audio clock in Node was the only way to run the claims. It would help if the guide named that as an accepted method for `static/` reviews.
