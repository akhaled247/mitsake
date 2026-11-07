# EX-273 — fixed-budget Top-Two Thompson root allocation results

**Disposition:** exploration comparison incomplete for strength inference; compute match failed. No confirm, guardrail, or promotion.  
**Rung:** 13 remains blocked.  
**Source:** Russo, *Simple Bayesian Algorithms for Best Arm Identification* (COLT 2016), Research Index R-51.  
**Code revision:** `24f491e`; the worktree was dirty, so this revision does not contain the experiment implementation by itself.

## Screen results

| Arm | Seeds | W-D-L | Mean spread | 95% CI | Score rate | Cap-hit fraction | Mean search time/decision |
|---|---|---:|---:|---:|---:|---:|---:|
| Treatment: 24 roots, Top-Two Thompson, 768-job budget | 20265964–20265968 | 1–0–4 | +5.4 | [−62.2, +73.0] | 0.20 | 0.0317 | 2,250.043 ms |
| Control: fixed 12×64, 768-job budget | 20265964–20265968 | 2–0–3 | +8.8 | [−36.3, +53.9] | 0.40 | 0.0492 | 2,880.912 ms |

Paired treatment-minus-control spreads by seed were −113, +7, −43, +161, and −29. The paired mean was **−3.4 points (95% t CI [−129.7, +122.9])**. This five-game estimate is only descriptive.

Both panels completed without decision deadline overruns. Mean search time differed by 21.9% relative to control (treatment used less compute), outside the registered ±5% match gate. Rollout full-plus-fallback job totals were 46,848 treatment and 44,544 control; the arms also differed in decision counts (63 and 61), so the preregistered equal-total-job check failed. Since actual play trajectories diverged, these aggregate totals are not directly comparable as paired work. The matched-compute comparison is therefore invalid; no 20-game exploration confirm was run. Conditional seeds `20265969–20265993` remain unused and are retired under the preregistration. Next fresh seed: `20265994`.

## Reproduction and replay

Both arms used the Rust engine, `macondo-simming`, depth 2, 6,000 ms cap, `equity_score_union`, spread objective, uniform opponent racks, legacy transition/utility, max-score reply, endgame threshold 6, four native workers, and the EX-182 score-sacrifice guard. Treatment used 24 requested candidates, 32 trials, and `top_two_thompson`; control used 12 candidates, 64 trials, and `fixed`. Each panel was run serially on the same seed block. Panel wall time was 1,461.1 seconds treatment and 841.6 seconds control.

Exact panel commands (from `mitsake/`, environment: `SCRABBLE_ENGINE=rust`, `MACONDO_CGP_BOT_TIMEOUT_SIM=1200`, `PYTHONUNBUFFERED=1`):

```powershell
python scripts/ex043_macondo_panel.py --experiment-id EX-273 --macondo-opponent macondo-simming --base-seed 20265964 --games 5 --search-rollout-depth 2 --search-rollout-depth-ms-cap 6000 --search-candidates 24 --search-trials 32 --search-candidate-pool equity_score_union --search-parallel-rollouts --search-parallel-root-policy top_two_thompson --json-out ..\ai-vault-scrabble\AI_Vault\experiments\bench-external\EX-273_treatment_scrun_20265964_5games.json --turn-jsonl-out ..\ai-vault-scrabble\AI_Vault\experiments\bench-external\EX-273_treatment_scrun_20265964_5games.jsonl --overwrite
python scripts/ex043_macondo_panel.py --experiment-id EX-273 --macondo-opponent macondo-simming --base-seed 20265964 --games 5 --search-rollout-depth 2 --search-rollout-depth-ms-cap 6000 --search-candidates 12 --search-trials 64 --search-candidate-pool equity_score_union --search-parallel-rollouts --search-parallel-root-policy fixed --json-out ..\ai-vault-scrabble\AI_Vault\experiments\bench-external\EX-273_control_scrun_20265964_5games.json --turn-jsonl-out ..\ai-vault-scrabble\AI_Vault\experiments\bench-external\EX-273_control_scrun_20265964_5games.jsonl --overwrite
```

Same-flag timeline replays completed for all ten games. Treatment panel/replay: 126 panel turns, 131 replay turns, 126 comparable, 64 move-choice divergences; first at seed 20265964 turn 5 (`11B MEgALIT 79` vs `11B MEgALITH 79`). Control: 122 panel turns, 113 replay turns, 113 comparable, 63 move-choice divergences; first at seed 20265964 turn 3 (`11K PIU 21` vs `11K PILAU 25`). This confirms substantial replay nondeterminism under the time-budgeted opponent/search setup. Full turn data is in the JSONL artifacts below.

The aggregate panel JSON does not expose scheduler seed, per-root visits, or in-flight bounds, despite those being required in the preregistered telemetry plan. Scheduler correctness was checked in the focused Rust test; missing panel instrumentation is an observability gap for a future adaptive-allocation experiment.

## Artifacts and decision

- Treatment panel: `bench-external/EX-273_treatment_scrun_20265964_5games.json`
- Control panel: `bench-external/EX-273_control_scrun_20265964_5games.json`
- Treatment actual turns: `bench-external/EX-273_treatment_scrun_20265964_5games.jsonl`
- Control actual turns: `bench-external/EX-273_control_scrun_20265964_5games.jsonl`
- Treatment replay: `bench-external/EX-273_treatment_replay_20265964_5games.jsonl`
- Control replay: `bench-external/EX-273_control_replay_20265964_5games.jsonl`

The package is not adopted. The treatment screen was not crushed, but it did not demonstrate a positive paired difference and failed the compute-match gate. The top-two scheduler remains an unproven mechanism; do not retune it on these seeds. Formal promotion remains frozen to a separately preregistered EX-182 significant-win confirm.
