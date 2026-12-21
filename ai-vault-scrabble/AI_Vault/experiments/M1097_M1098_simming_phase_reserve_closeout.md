# M1097/M1098 phase-aware SIMMING closeout

## Result

The pinned v0.13.9 Macondo route supports a useful bag-empty exact slice and a distinct legal static fallback. On a disjoint actor-only public view with 14 tiles remaining and a 50-point gap, `SIMMING_BOT` returned an uncancelled legal exact result in **18.807 s**; helper outer wall was **18.985 s**, leaving 41.015 s from a simulated 60 s actor clock. Ordinary seedless SIMMING at 2.5 s returned legal rank-1 choices after **22–28 completed iterations** on the tested control. Two difficult exact probes capped at 20 s; `SIMMING_BOT_NO_EG` then returned a legal static best move in **56 ms** outer wall. Pinned Macondo source confirms NO_EG bypasses the endgame solver and returns `GenerateMoves(1)[0]`; it is a legal fallback, not completed search.

## Pair lifecycle and evidence

- **M1097 / seed 20301825:** retired after the frozen runner failed to unwrap `_EndToEndDecisionWallAgent`; the phase-aware cap never activated. Both games hit historical 2.5 s exact/preendgame no-proof forfeits. Full trace replay passed, but the frozen telemetry check failed; `INTEGRITY_STOP_NO_INFERENCE`. Do not use outcomes or retry this seed.
- **M1098 / seed 20301826:** corrected wrapper unwrapping and synthetic activation test passed. Both seat-swapped games completed with legal full replay, public-only traces, reconciled clocks and no forfeits. Feasibility result **Mitsake 0–0–2**; no strength inference from two games. Macondo used **45.341 s / 43.785 s** cumulative actor wall; Mitsake used **1.997 s / 0.693 s**. In the two games, the profile recorded **one** uncancelled exact proof, **two** exact timeouts with static fallback, and **one** additional static fallback when the exact reserve left no search slice. Both actors stayed below 60 s.

One capped exact call's helper startup/return overhead consumed about **0.28 s** beyond the planned 15 s reserve, leaving 14.72 s. The full call stayed below the actor's remaining clock and caused no forfeit, but a future panel should prospectively reserve an additional outer-wall margin (e.g. 0.5 s) before invoking exact search. Do not edit M1098's criteria or rerun its seeds.

M1038 remains held. No engine default changed. M1097/M1098 runner artifacts depend on the untracked M1074 clock harness and shared dirty Macondo adapter files; no scoped commit was safe without pulling those dependencies and unrelated work into the index.

## Evidence and next

Runner: `mitsake/scripts/m1098_simming_phase_reserve_pair.py`. Preregistration and pilot/source freeze: `M1098_simming_phase_reserve_pair_preregistration.md`, `M1098_phase_pair_preflight.json`, `M1098_phase_pair_source_freeze.json`. Decision trace, game records, and audited summary: `M1098_phase_pair_turn_progress.jsonl`, `M1098_phase_pair_game_progress.jsonl`, `M1098_phase_pair_summary.json`. Seedless proof/fallback evidence: `M1097_simming_phase_reserve_stage3.json` and `M1097_simming_phase_reserve_seedless.json`. M1097 stop: `M1097_phase_pair_integrity_stop.json`.

Next strength step: if pursuing Macondo, prospectively register a larger W/D-primary panel only after freezing a 15.5 s effective reserve (15 s desired headroom plus measured helper-overhead allowance), then use the audited M1098 route on fresh seeds. Two feasibility losses are not a strength estimate and do not justify changing Mitsake.
