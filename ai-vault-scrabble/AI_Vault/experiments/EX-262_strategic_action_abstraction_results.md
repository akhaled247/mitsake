# EX-262 results — strategic action abstraction

**Disposition:** INCONCLUSIVE / NO ADOPTION. The feature remains default-off. Rung 13 remains blocked on the frozen EX-182 significant-win rule.

## Design and execution

EX-262 compared a feature-diverse action abstraction with the current `equity_score_union` candidate pool. Both arms used Rust, `macondo-simming`, depth 2, 48 requested trials, 12 configured candidates, a 6,000 ms decision cap, uniform rack sampling/allocation, spread objective, max-score replies, legacy transitions, and exact endgame threshold 6. The treatment could retain up to 24 roots by design; selected-root counts were not emitted by the panel telemetry.

All registered screens and confirms completed without truncation. Treatment and control ran serially. Screen wall time was 769.6 s and 864.4 s. The two 20-game confirms used 6,570.8 s + 5,376.9 s = **11,947.7 s (3 h 19 min 8 s)**, within the preregistered four-hour combined cap. The conditional hasty guardrail did not run because the confirms supplied no reason to pursue adoption; seeds `20265481–20265485` are retired unused.

Panels ran at git revision `24f491e0f00b1419b2217c6eb2da1fdd974bd466` with a dirty worktree. The JSON revision therefore identifies HEAD, not a clean snapshot of the EX-262 implementation. No files were committed.

## Outcomes

| Arm | Games | W-D-L | Mean spread | 95% CI | Score rate | Mean search / decision | Depth-2 cap-hit fraction |
|---|---:|---:|---:|---:|---:|---:|---:|
| Treatment: `strategic_action_abstraction` | 20 | 6-0-14 | −26.35 | −71.74 to +19.04 | .30 | 7,074.660 ms | .7029 |
| Control: `equity_score_union` | 20 | 12-0-8 | +16.25 | −30.06 to +62.56 | .60 | 5,494.358 ms | .4333 |

Treatment minus control was **−42.60 spread points** (approximate independent-arm Welch 95% CI **−109.6 to +24.4**; SE 33.08). This is not a significant treatment loss under the preregistered rule, but it provides no evidence of a gain. The screen separation reversed: treatment +54.8 (95% CI −40.92 to +150.52), control −83.8 (−193.92 to +26.32), screen difference +138.6 (approximate 95% CI −7.30 to +284.50).

The registered compute match did not hold in the confirm. Treatment averaged 7,074.660 ms per search decision, 17.9% above the nominal 6,000 ms cap and 28.8% above control's 5,494.358 ms. Treatment also hit the depth-2 cap on 70.29% of decisions versus 43.33% for control. The high-cap exploration court is not the official 1,200 ms promotion court and cannot clear a rung. Do not interpret the treatment-control contrast as a clean equal-compute estimate; the measured overrun is a fidelity limitation and a likely consequence of candidate-abstraction overhead plus non-preemptive rollout work.

Treatment completed 174,642 full depth-2 trials and 88,206 depth-1 fallbacks over 239 search decisions. Control completed 155,868 full trials and 35,700 fallbacks over 240 decisions. Both panels report the configured 48 trials; candidate coverage, selected-root counts, and root-visit vectors were not exposed in the aggregate JSON. Exact endgame solves were 9 treatment / 13 control. Total panel wall times were 6,570.8 s treatment and 5,376.9 s control.

## Replay and loss-pattern audit

Same-seed replay completed for all games: treatment **478 turns / 20 games**, control **473 turns / 20 games**. Replay final-spread absolute error against the live panel was **73.00 points/game** for treatment and **65.05** for control. Replay sign disagreed with live outcome in **5/20 treatment** and **3/20 control** games. Treat move-level patterns below as replay diagnostics only; they cannot establish what caused the live-game losses.

- Treatment seed `20265448` lost by 212 live points; replay ended −167. Its replay's sharpest one-ply drop was 131 points at `A8 TEASELER` (score 131, turn 6). The replay still understated the live loss by 45 points.
- Treatment seed `20265459` lost by 182 live points; replay ended −55, understating the live loss by 127. Replay's largest one-ply drop was 80 points at `H8 ARRANGES` (turn 5).
- Treatment seed `20265451` lost by 112 live points, while replay ended +21, reversing the result sign by 133 points. Replay's sharpest drop was 71 points at `14B gREENIE` (turn 7).
- Treatment seed `20265445` lost by 103 live points, while replay ended +98, reversing the result sign by 201 points. Replay's sharpest drop was 76 points at `11H INFAMIES` (turn 17).
- Treatment seed `20265460` lost by 122 live points; replay ended −34, understating the live loss by 88. The replay minimum was −127 at `C1 TAX` (turn 16).

The repeated high-scoring eight-letter opponent plays in replay are consistent with the existing bingo-exposure concern, but live/replay divergence is too large to assign them causal responsibility. The next package should record actual chosen plays and actual opponent replies in the panel run before calibrating an exposure penalty.

## Decision and seed disposition

Classify EX-262 as **ambiguous / no promotion**. Do not tune the feature scaling, candidate discovery pool, or distance rule on these seeds, and do not enable the feature by default. Rung 13 remains blocked; any future promotion attempt must be a new, preregistered significant-win confirm on the frozen EX-182 court (mean at least +8 and 95% CI lower bound above 0).

Seeds `20265431–20265480` were run and are consumed. Conditional guardrail seeds `20265481–20265485` were not run and are retired. Next fresh seed: `20265486`.

### Reproduction commands

Both panel arms used `SCRABBLE_ENGINE=rust`, `MACONDO_CGP_BOT_TIMEOUT_SIM=1200`, and `PYTHONUNBUFFERED=1`:

```powershell
python scripts/ex043_macondo_panel.py --experiment-id EX-262 --macondo-opponent macondo-simming --base-seed 20265431 --games 5 --search-rollout-depth 2 --search-rollout-depth-ms-cap 6000 --search-candidates 12 --search-trials 48 --search-candidate-pool strategic_action_abstraction --json-out ..\ai-vault-scrabble\AI_Vault\experiments\bench-external\EX-262_treatment_screen_20265431_5games.json --overwrite
python scripts/ex043_macondo_panel.py --experiment-id EX-262-control --macondo-opponent macondo-simming --base-seed 20265436 --games 5 --search-rollout-depth 2 --search-rollout-depth-ms-cap 6000 --search-candidates 12 --search-trials 48 --search-candidate-pool equity_score_union --json-out ..\ai-vault-scrabble\AI_Vault\experiments\bench-external\EX-262_control_screen_20265436_5games.json --overwrite
python scripts/ex043_macondo_panel.py --experiment-id EX-262 --macondo-opponent macondo-simming --base-seed 20265441 --games 20 --search-rollout-depth 2 --search-rollout-depth-ms-cap 6000 --search-candidates 12 --search-trials 48 --search-candidate-pool strategic_action_abstraction --json-out ..\ai-vault-scrabble\AI_Vault\experiments\bench-external\EX-262_treatment_confirm_20265441_20games.json --overwrite
python scripts/ex043_macondo_panel.py --experiment-id EX-262-control --macondo-opponent macondo-simming --base-seed 20265461 --games 20 --search-rollout-depth 2 --search-rollout-depth-ms-cap 6000 --search-candidates 12 --search-trials 48 --search-candidate-pool equity_score_union --json-out ..\ai-vault-scrabble\AI_Vault\experiments\bench-external\EX-262_control_confirm_20265461_20games.json --overwrite
```

Timeline replay commands mirrored each arm's candidate pool and used the panel JSON, `--max-games 20`, depth 2, 48 trials, 12 configured candidates, 6,000 ms, threshold 6, spread objective, and uniform opponent-rack model. Full replay JSONL is in `experiments/traces/EX-262-{treatment,control}-confirm.jsonl`.
