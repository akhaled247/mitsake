# SLATE census: collapsed-slate opportunity too rare (closed after census)

**Tree node:** SLATE (parent ROOT).
**Status:** ROOT H planning/diagnostic only; default-off; no official seeds,
promotion, defaults, or strength claim. **Census trigger failed: 50/512 =
9.766% < 10% required.** By the preregistered stop rule, no wide-reference
world evaluation or admission change was run. Route closed without retuning
or expanding the census denominator.

## Census design

512 fresh local nonofficial natural self-play games (`9120000001-9120000512`)
with frozen champion guarded Rust 6x4 depth-1 legacy-equity court, both seats
(deterministic seat seeds `game_seed*10+seat`). Per-game deterministic
preselected actor seat uniform `{0,1}` and 1-based own turn uniform
`{2,3,4,5,6,7}` (RNG stream `9120009001+game_index`). Natural game played to
the selected actor's own turn; unreached or `bag_count < 20` kept as zero
opportunity. All seeds exact-boundary collision-scanned before execution.

## Census result

- 512 games: **507 eligible**, **5 `bag_lt20` zero opportunity**, 0 unreached.
- Support: all 507 eligible roots had 6 plays; floor = rank-one static score.
- **Collapsed slate** (only one score-feasible play in the six): **269/507 =
  53.06%** of eligible roots (52.54% of all 512 natural games).
- **Collapsed slate with an eligible omission** (some legal play outside the
  six has raw score >= floor): **50/512 = 9.766% of natural games**
  (50/507 = 9.862% of eligible roots). Required `>=10%` (`>=52/512`): **FAIL**
  by 2 games.
- Veto/f feasible-six histogram over 507 eligible roots: feasible six 1:269,
  2:104, 3:41, 4:42, 5:30, 6:21; vetoes = 6 - feasible, i.e. 0:21, 1:30,
  2:42, 3:41, 4:104, 5:269.
- Eligible roots with any score-feasible omission (regardless collapsed):
  192/507; outside feasible options per eligible root: mean 8.51, median 0,
  p90 19, max 327 (heavy tail; median zero). Mean all-legal placement
  successors: 1044.5 (median 415, max 27,129); distinct legal spend
  multisets: mean 63.4 (median 60).
- Public/own-rack only; no words, racks, hidden draws, or outcomes were used
  beyond natural prefix states. No timeouts or dropped rows.

## Decision

Census trigger failed (`50 < 52`). Per preregistration the conditional
incremental wide-reference screen (`32` selection / `16` evaluation worlds
per continuation, C1 static-equity and C2 reply-aware guarded, 35-point
admission gate) was **not run**, and no admission/default/engine change was
made. Record the route as closed on the preregistered incidence gate; do not
retune the threshold, pool extra seeds, or infer strength.

Evidence: `SLATE_CENSUS_2026-12-28.json`,
`SLATE_CENSUS_PREREG_2026-12-28.md`,
`docs/research/discovery/tools/slate_census.py`.
