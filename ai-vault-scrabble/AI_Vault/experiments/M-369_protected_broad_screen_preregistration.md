# M-369: protected top-eight plus broad-screen shortlist - preregistration

## Hypothesis and mechanism

M-368 found that the full legal list included the exact-best action on all eight solved roots, versus seven of eight for the immediate-score shortlist. Its depth-one PEG top-eight screen nevertheless selected a score-rank-29 action with two points of regret in one state; the baseline's score-rank-1 action had zero regret. The coverage signal and the shallow ranking signal therefore disagreed in a consequential case.

**H1:** Preserve the control's score-ranked top-eight candidate set as a protected portfolio, then add any non-overlapping candidates among the eight highest depth-one PEG values. Deepening this union at a matched clock will improve exact move regret versus the top-eight-plus-observed control, because a single shallow PEG ranking cannot remove every baseline candidate before deeper search.

This is a new candidate-retention mechanism on fresh positions, not a retuning of M-368. The research connection is root-action best-arm identification: Kaufmann and Koolen's BAI-MCTS summarizes deeper-tree uncertainty at root actions and allocates evaluations to identify the best action. Their formal model assumes bounded i.i.d. stochastic leaf-oracle samples; M-369 does not claim those assumptions for Mitsake's deterministic PEG values. It tests a simpler protected-portfolio mechanism and does not import source code. Source: Kaufmann & Koolen, *Monte-Carlo Tree Search by Best Arm Identification*, NeurIPS 2017, https://papers.neurips.cc/paper/7075-monte-carlo-tree-search-by-best-arm-identification.pdf. A second related formulation is Maximin-LUCB/Maximin-Racing for strategic action identification: Garivier, Kaufmann & Koolen, COLT 2016, https://proceedings.mlr.press/v49/garivier16b.html.

## Fresh observation collection

- Reserve seeds `20266479-20266518` for exactly 40 serial games against the unchanged M-357 `macondo-simming` baseline, balanced seats, four-hour collection cap, no substitution/retry.
- Use the same NWL23 Rust runner, telemetry, and privacy settings as M-368.
- Verify opponent/seat identities and pass M-310 before selecting positions. Before offline selection, the frozen analyzer must also enforce the exact 40-seed block, seed-to-game-index mapping, balanced panel seats, trace/panel seat agreement, and complete trace coverage of the registered games.
- Include every empty-bag state with seven or eight combined rack tiles. Require at least eight paired exact-evaluable roots; do not widen eligibility or replace timeouts.
- This is diagnostic observation, not a strength panel. Seeds are registered before collection; next unused strength seed after this block is `20266519`.

## Arms and budget

- **Control:** M-368 control: top eight immediate-score legal plays plus the observed action if absent; shared-root alpha-beta through depth four.
- **Treatment:** Complete a full-legal depth-one screen. Form a stable, deduplicated union of (a) the eight highest returned depth-one PEG values and (b) the eight highest immediate-score legal plays; add the observed action if absent. Deepen the entire union to depth four with the same TT and remaining clock. No arm may remove one of the original top-eight score candidates.
- Both arms receive `min(control candidate count * 250 ms, 2,250 ms)` total wall time including native overhead. Incomplete iterations are discarded. Keep the last completed iteration. No exact-best injection, adaptive width, or post-result order changes.
- The native implementation must report the actual deduplicated width, root ordering, completed depth, node count, and wall time. Tier-1 checks must verify every protected baseline candidate remains in the treatment set and that candidates are legal and unique.

## Outcomes and frozen gate

Solve each eligible root and each arm's selected action exactly under the existing eight-tile solver with the 60-second per-solve cap. Exclude exact timeouts without replacement. Bootstrap paired regret by game with 10,000 resamples, seed `3690001`.

Continue only if all hold: at least eight exact-evaluable pairs; among non-pass roots, at least 90% of treatment screens complete depth one and at least 90% complete depth four; forced-pass-only roots are reported separately and do not enter these fractions; mean treatment-minus-control regret is at most `-2` points and game-cluster 95% CI upper endpoint is below zero; treatment p95 wall/budget ratio is at most `1.10`. Otherwise retire the candidate as tested and document whether the failure came from shortlist quality, depth loss, compute, correctness, or insufficient eligible states.

Report seven/eight-tile strata, exact-best coverage for static top-eight and full legal candidate sets, treatment/control selected score ranks and action identities, union widths, depth counts, nodes, actual time, and all exact timeouts. Keep discovery separate from later strength confirmation. No champion/default/production-routing/EX-182 changes.

## Caps and reproduction

Agent effort cap eight hours for this hypothesis; collection cap four hours; frozen analysis cap two hours. Register seeds before collection and preserve the same opponent seat policy and protocol as M-368. Do not use M-367 or M-368 positions for candidate tuning or result selection. If the cap prevents full collection or analysis, record an incomplete result; do not infer strength from a partial panel.

Implementation target: diagnostic-only native entry point plus a standalone analysis script, following M-368 artifact and audit procedures. Do not route this candidate through production play. Preregistration must remain unchanged after collection begins.


## Frozen implementation and reproduction

Diagnostic implementation files (no production routing): `mitsake/scrabble_native/src/endgame.rs`, `mitsake/scrabble_native/src/lib.rs`, and `mitsake/scripts/m369_protected_broad_screen.py`. The full-legal input order remains immediate-score/tie order; `protected_keys` are the control's exact top-eight-plus-observed keys. The native selector retains PEG top-eight first, then appends each missing protected key once, and returns the actual deduplicated shortlist width. The analyzer enforces panel provenance before selecting any positions.

From `mitsake/`, collect with the M-357 baseline and M-368 telemetry settings:

```powershell
..\ai-vault-scrabble\.venv\Scripts\python.exe scripts\ex043_macondo_panel.py --base-seed 20266479 --games 40 --experiment-id M-369-observation --macondo-opponent macondo-simming --json-out ..\ai-vault-scrabble\AI_Vault\experiments\bench-external\M-369_protected_observation_20266479_40games.json --turn-jsonl-out ..\ai-vault-scrabble\AI_Vault\experiments\traces\M-369_protected_observation_20266479.jsonl --include-search-rack-in-turns --overwrite --search-trials 48 --search-candidates 12 --search-rollout-depth 2 --search-rollout-depth-ms-cap 6000 --search-exact-endgame-tile-threshold 6 --search-depth2-objective spread --search-depth2-transition legacy --search-depth2-rack-sampling uniform --search-clock-policy flat --search-depth2-allocator uniform
..\ai-vault-scrabble\.venv\Scripts\python.exe scripts\m310_live_data_audit.py --panel-json ..\ai-vault-scrabble\AI_Vault\experiments\bench-external\M-369_protected_observation_20266479_40games.json --turn-jsonl ..\ai-vault-scrabble\AI_Vault\experiments\traces\M-369_protected_observation_20266479.jsonl --experiment-id M-369-observation --output-json ..\ai-vault-scrabble\AI_Vault\experiments\M-369_live_integrity.json
..\ai-vault-scrabble\.venv\Scripts\python.exe scripts\m369_protected_broad_screen.py --trace ..\ai-vault-scrabble\AI_Vault\experiments\traces\M-369_protected_observation_20266479.jsonl --panel ..\ai-vault-scrabble\AI_Vault\experiments\bench-external\M-369_protected_observation_20266479_40games.json --integrity ..\ai-vault-scrabble\AI_Vault\experiments\M-369_live_integrity.json --output ..\ai-vault-scrabble\AI_Vault\experiments\M-369_protected_broad_screen.json --wall-cap-seconds 7200
```

Completion fractions exclude forced-pass-only roots because those positions have no legal candidate screen; pass decisions are handled as forced actions in both arms.

Implementation hashes frozen before any M-369 collection:

- `scripts/m369_protected_broad_screen.py`: `d9f16229fbb7051e39a60d2cc2665f35010ac9a01b408aa2b66166df8c688f52`
- `scrabble_native/src/endgame.rs`: `e93aaf9bd31e6463f2526e08b7d9294d3a297ffcd62363cfe17f746166c4adf9`
- `scrabble_native/src/lib.rs`: `d2eb36196bdf64494cb93565fbd391ede30a9dfd9c6b72c71d1ebd45ffbc2941`
- `tests/test_m369_provenance.py`: `ce2844eaa64b50d0b4e861cd8787ff1ee375f677b4f0a8d8c8b8e2131d6ac427`

Precollection audit revision: the original M-369 analyzer did not reject an otherwise valid panel with the wrong seed block or unbalanced seats. Before any M-369 collection, its provenance gate was extended to validate the frozen seed/index mapping, balanced seats, trace/panel seat agreement, and complete trace coverage. The nine-case provenance test passes. Reproduce from `mitsake/` with `..\\ai-vault-scrabble\\.venv\\Scripts\\python.exe -m pytest -q tests/test_m369_provenance.py`. These checks do not change treatment, control, outcomes, thresholds, or seed assignments.
