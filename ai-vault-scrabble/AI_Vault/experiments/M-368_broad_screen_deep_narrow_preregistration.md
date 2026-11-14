# M-368: broad depth-one screen, narrow deepening — preregistration

## Hypothesis

M-367 found that full-legal root coverage can recover moves outside the static top eight, but spending the entire shared-root clock on every legal move reduces completed depth and did not improve regret by the required amount. M-368 tests a two-stage allocation: complete one shared depth-one root iteration across all legal plays, rank by those bounded PEG values, then deepen only the best eight through depth four with the remaining clock and shared transposition table.

**H1:** At the same per-position clock, broad depth-one screening followed by top-eight deepening reduces exact endgame regret versus top-eight shared-root search throughout all completed iterations.

This is a new mechanism on fresh positions. M-367 is closed as development evidence and is not used to tune or select M-368.

## Fresh observation collection

- Reserve seeds `20266439-20266478` for exactly 40 serial games on the unchanged M-357 `macondo-simming` baseline; balanced seats, four-hour cap, no substitution/retry.
- Use the same NWL23 Rust runner and telemetry/privacy settings as M-367. Record only public actions and Mitsake's acting rack.
- Verify opponent and seat identities, then require M-310 integrity and unseen-multiset checks before selecting states.
- Eligible states are every search turn with empty bag and seven or eight combined rack tiles. Minimum eight; do not widen eligibility.
- This is diagnostic observation, not a strength panel. Next unused strength seed after this registered block is `20266479`.

## Arms and budget

- **Control:** top eight immediate-score legal plays plus observed play if absent; shared-root alpha-beta, one shared TT, iterative depth through four.
- **Treatment:** all legal plays in the identical score/tie order. Complete depth one over the full list. If that iteration completes, retain the eight moves with highest returned depth-one PEG values (stable ties follow the preregistered input order), then deepen those eight to depth four using the same TT and remaining wall-clock budget. If depth one is incomplete, discard its partial values and use the highest immediate-score legal play fallback. No-play states are forced pass in both arms.
- Both arms receive `min(control candidate count × 250 ms, 2,250 ms)` total wall-clock budget, including native call overhead. Incomplete deeper iterations are discarded; retain the last complete iteration.
- No exact-best injection, adaptive threshold, candidate-count tuning, or order changes after seeing outcomes.

## Exact outcomes and gate

Solve every eligible root and each selected action exactly under the existing eight-tile solver and 60-second per-solve cap. Exact timeout states remain unevaluable without substitution. Bootstrap paired regret by game, 10,000 resamples, seed `3680001`.

Continue this candidate only if all preregistered conditions hold: at least eight paired exact-evaluable states; at least 90% of treatment root searches complete depth one; paired mean treatment-minus-control regret is at most `-2` points with game-cluster 95% CI upper endpoint below zero; and p95 treatment wall/budget ratio is at most `1.10`. Otherwise record the failure mechanism and do not tune on this cohort.

Report results by seven/eight-tile strata, exact-best top-eight/all-legal coverage, selected immediate-score ranks, depth counts, selected action identities, nodes, and actual wall time. Offline analysis cap is two hours.

## Boundaries and reproduction

No strength panel, production routing, default, exact threshold, champion, rung status, M-301 data, or EX-182 promotion court changes. A positive diagnostic requires a separate independent strength preregistration.

Collection (from `mitsake/`):

```powershell
..\.venv\Scripts\python.exe scripts\ex043_macondo_panel.py --base-seed 20266439 --games 40 --experiment-id M-368-observation --macondo-opponent macondo-simming --json-out ..\ai-vault-scrabble\AI_Vault\experiments\bench-external\M-368_broad_screen_observation_20266439_40games.json --turn-jsonl-out ..\ai-vault-scrabble\AI_Vault\experiments\traces\M-368_broad_screen_observation_20266439.jsonl --include-search-rack-in-turns --overwrite --search-trials 48 --search-candidates 12 --search-rollout-depth 2 --search-rollout-depth-ms-cap 6000 --search-exact-endgame-tile-threshold 6 --search-depth2-objective spread --search-depth2-transition legacy --search-depth2-rack-sampling uniform --search-clock-policy flat --search-depth2-allocator uniform
```

Then run the M-310 audit before selection:

```powershell
..\.venv\Scripts\python.exe scripts\m310_live_data_audit.py --panel-json ..\ai-vault-scrabble\AI_Vault\experiments\bench-external\M-368_broad_screen_observation_20266439_40games.json --turn-jsonl ..\ai-vault-scrabble\AI_Vault\experiments\traces\M-368_broad_screen_observation_20266439.jsonl --experiment-id M-368-observation --output-json ..\ai-vault-scrabble\AI_Vault\experiments\M-368_live_integrity.json
```

Only after the M-310 audit passes, record final input SHA-256 values and run the frozen analysis:

```powershell
..\.venv\Scripts\python.exe scripts\m368_broad_screen_deep_narrow.py --trace ..\ai-vault-scrabble\AI_Vault\experiments\traces\M-368_broad_screen_observation_20266439.jsonl --panel ..\ai-vault-scrabble\AI_Vault\experiments\bench-external\M-368_broad_screen_observation_20266439_40games.json --integrity ..\ai-vault-scrabble\AI_Vault\experiments\M-368_live_integrity.json --output ..\ai-vault-scrabble\AI_Vault\experiments\M-368_broad_screen_deep_narrow.json --wall-cap-seconds 7200
```
