# EX-020 — Match-prefix timing for depth-2 (no strength claim yet)

Preregistered 2026-10-13 session 23, after EX-019 was **invalid** on combined wall (1361 s > 1200 s) and **before** any EX-020 JSON.

## Why this id exists

EX-018’s three-fixture ratio (1.025) did not predict EX-019’s match ratio (1.807). The next depth-2 strength match needs a timing estimate from `match_eval` itself. This file authorizes only a **4-game prefix**. It does not authorize a 40-game match unless the prefix gate below passes.

## Prefix (authorized)

Both arms: search vs heuristic, ENABLE, `wespa_double`, candidates 6, trials 4, `max_score`, `legacy`, exact endgame on, `SCRABBLE_NATIVE=1`, no pair samples, no isolated sampling.

- Games: **4**
- Seed base: **20261050** (not 20261010)
- Control: `--search-rollout-depth 1`
- Treatment: `--search-rollout-depth 2 --search-rollout-depth-ms-cap 2500`

Artifacts:

- `EX-020_timing_probe_depth1_2026-10-13.json`
- `EX-020_timing_probe_depth2_2026-10-13.json`

Do not overwrite EX-014–EX-019 files. Do not `--overwrite` these if they exist.

## Gate

Let `W` be the sum of the two arms’ `total_wall_seconds`. Point estimate for a 40-game pair is `W × 10`.

- If `W × 10` **> 1200 s**: stop. No 40-game match. Depth-2 at cap 2500 stays opt-in and unadopted. Next work is a **new** id that changes the cap or the candidate/trial budget, preregistered before any further match.
- If `W × 10` **≤ 1200 s**: a confirmatory 40-game match is authorized under **this same id**, seed base **20261110**, same flags, artifacts `EX-020_search_vs_heuristic_depth1_control_2026-10-13.json` and `EX-020_search_vs_heuristic_depth2_treatment_2026-10-13.json`. Adoption bar matches EX-019: paired mean Δ ≥ 8, 95% CI lower > 0, combined wall ≤ 1200 s, pytest exit 0 on both backends. Default stays depth 1 on success (opt-in only).

The prefix spreads are not the adoption sample. Seed 20261010 is closed for this hypothesis.

## Non-goals

Raising 1200 s. Retuning leave. HY-020 candidate cuts (separate id if the prefix fails). CSW. Commit.
