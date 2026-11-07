# EX-256 results — implicit minimax heuristic backup

**Disposition:** incomplete two-game early-stop exploration; clearly harmful live partial result, no control, confirm, guardrail, rung clear, or formal screen classification. EX-256 is rejected as a strength package on this evidence; the partial panel is not a formal `crushed` screen because fewer than five games completed.

**Preregistration:** [EX-256](EX-256_implicit_minimax_backup_preregistration.md).  
**Survey:** [M-271](M-271_implicit_minimax_backup_survey.md).  
**Policy:** post-EX-239 [exploration lane](../../../docs/spec/RESEARCH-EXPLORATION-POLICY.md).

## Implementation and quality gates

The implementation was on dirty worktree HEAD `24f491e`; that hash does not contain the changes. Native tests cover legal replies, tile conservation, chance aggregation, minimax backup, fixed blend, duplicate/no-reply paths, interruption, and coverage fallback. Rust release tests passed 45/45 serially; `maturin develop --release` succeeded. Full pytest passed 473 tests, 1 skipped before the partial panel. A follow-up timeline-telemetry fix added the implicit-minimax channel fields; focused tests passed 11/11 and the full suite passed **474 passed, 1 skipped in 398.33 seconds**.

## Live partial screen

The treatment launched on seeds `20265011` onward with the frozen EX-256 exploration court: Rust, NWL23, macondo-simming, depth 2, 6,000 ms/decision, 12 candidates, 64 trials, `equity_score_union`, uniform racks, max-score reply, legacy rollout utility, exact threshold 6, flat clock, and `imm_backup` objective.

| Completed seed | Live spread | Game wall time | Result |
|---:|---:|---:|---|
| 20265011 | -22 | 152.1 s | loss |
| 20265012 | -170 | 1,027.7 s | loss |
| **Partial total** | **mean -96** | **1,179.8 s** | **0-2** |

This is an early-stopped, selected partial. The ordinary two-sided t interval would be -1,036.3 to +844.3 (n=2, df=1); that interval is not inferentially valid after outcome-based stopping and is shown only to communicate the extreme uncertainty. No formal confidence interval or screen decision is assigned. The exploration policy's harmful-result stop was applied after the second loss; the remaining treatment screen seeds and all reserved EX-256 blocks are retired and cannot be recycled.

The runner did not finish its five-game request and produced no official panel JSON. `bench-external/EX-256_treatment_partial_manifest.json` is a replay manifest, not panel output. No control, confirm, or guardrail was run. No claim is made about their outcomes or the preregistered treatment activation gate.

## Same-seed replay

Replay command, after adding and testing the missing EX-256 timeline fields:

```text
python scripts/game_timeline_replay.py --panel-json ../ai-vault-scrabble/AI_Vault/experiments/bench-external/EX-256_treatment_partial_manifest.json --timeline-id EX-256-treatment-partial --jsonl-out ../ai-vault-scrabble/AI_Vault/experiments/traces/EX-256-treatment-partial.jsonl --max-games 2 --rollout-depth 2 --trials 64 --candidates 12 --ms-cap 6000 --exact-endgame-tile-threshold 6 --depth2-objective imm_backup --depth2-transition legacy --depth2-rack-sampling uniform --search-clock-policy flat --search-depth2-allocator uniform --opponent-rack-model uniform --overwrite
```

Replay spreads were -41 (seed `20265011`) and +52 (`20265012`), versus live -22 and -170. Both games diverged materially; the live outcomes remain authoritative. The replay showed the heuristic channel active in 11/13 and 6/11 search decisions respectively, with fallback in 2 and 5 decisions. These replay-only rates cannot establish live activation fidelity. Cap hits were 11/13 and 10/11 search decisions. The channel means, candidate coverage, activation and fallback flags are present in the JSONL trace.

- Partial manifest: `bench-external/EX-256_treatment_partial_manifest.json`.
- Replay trace: `traces/EX-256-treatment-partial.jsonl`.
- No live panel JSON exists; do not synthesize one from replay data.

## Decision and next step

The observed live mean is strongly negative (-96) after only two games, with 0/2 wins and an unusually long second game. Stop EX-256 within the approved exploration lane. Do not run its matched control or any confirm: the preregistered continuation condition is not met. Keep rung 13 **BLOCKED**. Next: M-272 surveys a new mechanism and explicitly considers the owner-approved post-EX-239 exploration options (integrated package hypotheses and up to 6,000 ms/decision); register only fresh seeds before EX-257 preregistration. The official promotion court and quality floors remain unchanged.