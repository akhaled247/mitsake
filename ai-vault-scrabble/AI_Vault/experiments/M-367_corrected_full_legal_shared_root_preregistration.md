# M-367: corrected full-legal shared-root observation and diagnostic — preregistration

## Correction and objective

M-366's 40-game block is consumed and excluded: its collector used `macondo-hasty` instead of the required M-357 `macondo-simming` baseline, and M-310 rejected all games for agent/seat mismatch. M-367 uses a new seed block and pins the exact M-357 opponent explicitly.

Test whether searching every legal root move with the M-364 shared-root alpha-beta procedure reduces exact minimax regret relative to its top-eight-plus-observed shortlist under the same total clock.

**H1:** On fresh empty-bag positions with seven or eight combined rack tiles, full-legal shared-root search reduces exact regret versus the top-eight shared-root shortlist.

## Fresh observation collection

- Use exactly 40 serial M-357 baseline games on seeds `20266399-20266438`; balanced seats, four-hour cap, no substitutions/retries.
- Invoke `scripts/ex043_macondo_panel.py` with `--macondo-opponent macondo-simming` explicitly. Pin `--search-trials 48 --search-candidates 12 --search-rollout-depth 2 --search-rollout-depth-ms-cap 6000 --search-exact-endgame-tile-threshold 6`, NWL23, Rust engine, unchanged M-357 runner/seed schedule, and own-acting-rack telemetry.
- Before integrity or position analysis, assert that the panel's opponent is `macondo-simming`, every Macondo trace row has `agent_id=macondo-simming`, and search rows agree with `search_seat`. If any check fails, stop analysis and preserve the block as a protocol failure.
- Record public actions and Mitsake's acting rack only. Do not record opponent racks, hidden particles, or bag order.
- The block is diagnostic observation only, not a strength panel. Next fresh strength seed after it is `20266439`.
- M-366 traces are explicitly excluded.

## Position extraction and arms

After M-310 passes, select every valid search turn with bag count zero and seven or eight combined rack tiles; validate unseen counts equal the opponent rack size. Require eight positions minimum; do not widen eligibility.

- **Control:** legal plays sorted by immediate score; shortlist top eight plus observed play if absent. Run shared-root alpha-beta with one shared TT and iterative root depth four.
- **Treatment:** every legal play sorted by the same immediate-score and tie key; same shared-root code, TT, depth limit, and clock.
- Matched total compute budget for both arms: `control candidate count × 250ms`, including the observed move when appended, capped at 2,250ms. Treatment gets the same fixed budget. Incomplete root iterations are discarded; fallback is the highest immediate-score legal play.
- Do not inject exact-best moves or alter candidate order, clock, or depth after seeing outcomes.

## Exact outcomes and continuation gate

Solve every eligible root exactly under the existing 8-tile solver cap and 60-second per-solve limit. For selected actions, apply the move, solve from the opponent-to-move perspective, then negate. On exact timeout, preserve and mark the state unevaluable without substitution.

Primary: paired exact-regret difference, full-legal treatment minus top-eight control. Report exact-best natural top-eight/full-list coverage, selected score-rank, root depth completion, nodes, actual wall time, and seven/eight-tile strata. Game-cluster bootstrap: 10,000 resamples, seed `3670001`.

Continue only if there are at least eight paired exact-evaluable states, at least 90% of treatment root iterations complete, treatment mean regret improves by >=2 points with game-cluster 95% CI upper endpoint below zero, and p95 wall time remains within 110% of the matched budget. Otherwise stop this candidate-coverage mechanism and record the specific failure. No tuning on this cohort.

## Correctness, resource and promotion boundaries

Before collection, verify the shared-root fixed-depth parity and zero-time fallback fixture, and the release extension exports the root binding. Preserve the M-366 Rust implementation and M-310 validator; do not weaken either. Collection cap four hours; offline exact analysis cap two hours. No strength panel, production routing, exact-threshold change, champion change, or EX-182 modification. Positive results require a new independent strength preregistration.

## Reproduction

Collection (from `mitsake/`):

```powershell
..\.venv\Scripts\python.exe scripts\ex043_macondo_panel.py --base-seed 20266399 --games 40 --experiment-id M-367-observation --macondo-opponent macondo-simming --json-out ..\ai-vault-scrabble\AI_Vault\experiments\bench-external\M-367_full_legal_observation_20266399_40games.json --turn-jsonl-out ..\ai-vault-scrabble\AI_Vault\experiments\traces\M-367_full_legal_observation_20266399.jsonl --include-search-rack-in-turns --overwrite --search-trials 48 --search-candidates 12 --search-rollout-depth 2 --search-rollout-depth-ms-cap 6000 --search-exact-endgame-tile-threshold 6 --search-depth2-objective spread --search-depth2-transition legacy --search-depth2-rack-sampling uniform --search-clock-policy flat --search-depth2-allocator uniform
```

Run the M-310 audit with experiment ID `M-367-observation` before position selection. The M-367 analysis command and frozen artifact hashes will be recorded in the results memo.
