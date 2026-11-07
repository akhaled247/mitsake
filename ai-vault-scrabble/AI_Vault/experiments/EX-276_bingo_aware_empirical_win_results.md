# EX-276 — bingo-aware empirical WDL results

**Disposition:** ambiguous exploration screen; no confirm, guardrail, promotion, or default change. The treatment was not crushed, but failed the preregistered ±5% compute-match gate. The integrated package is rejected in its current form as an exploration court.

## Frozen hypothesis and court

Treatment combined `depth2_rack_sampling=board_bingo_stratified` with `depth2_objective=empirical_win_prob`, using exact hypergeometric post-stratification of bingo-capable and other racks. Control used uniform rack sampling and the spread objective. Both arms used Rust depth 2, 12 candidates, 64 requested trials, `equity_score_union`, a 6,000 ms cap, max-score replies, legacy utility/transition, and exact-endgame threshold 6. The preregistration and seeds were frozen before implementation; see [EX-276 preregistration](EX-276_bingo_aware_empirical_win_preregistration.md).

## Screen results

| Arm | Mean spread (95% CI) | W-D-L / score rate | Search ms/decision | Cap hits | Full / depth-1 fallback trials | Panel wall time |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Treatment | +35.4 (−57.05, +127.85) | 2-0-3 / 0.40 | 9,727.15 | 52/56 (0.9286) | 16,395 / 49,589 | 1,237.35 s |
| Control | −17.2 (−46.43, +12.03) | 2-0-3 / 0.40 | 5,593.49 | 24/58 (0.4138) | 52,383 / 11,041 | 1,930.29 s |

The paired treatment-minus-control spread deltas by seed were `−26, +202, −14, −31, +132`; mean **+52.6** (95% paired t CI **[−80.86, +186.06]**). This is diagnostic only: the treatment used **73.90% more search time per decision**, outside the preregistered ±5% gate. The screen is not crushed (treatment mean is above −40 and score rate above .15), but the compute mismatch makes a confirm and hasty guardrail ineligible. Retire conditional seeds `20266084-20266108` unused.

The treatment recorded 12,800 bingo-stratum trials and 1,513 support fallbacks. It hit the 6,000 ms rollout cap on 92.86% of decisions and averaged 9.73 seconds per search decision. Control averaged 5.59 seconds and hit the cap on 41.38% of decisions. The treatment therefore converted its extra compute into a positive but very uncertain paired screen point estimate; this panel does not establish a strength gain at matched compute.

## Replay and loss-path observations

Both arms were replayed with their matching objective and rack-sampling flags. Treatment replay wrote 120 turns across all five games; control wrote 118. Comparing live panel search moves to replay moves on common `(seed, game, turn, player)` keys:

- Treatment: 34/56 exact move matches; 22 differed.
- Control: 28/57 exact move matches; 29 differed.

Replay is a forensic reconstruction, not a deterministic reproduction of the time-limited live search. A control replay decision also required an unusually large Macondo subprocess (about 4.37 GB resident) and took roughly twelve wall-clock minutes before the fourth game was written; it completed all five games under the configured timeout.

Loss patterns from the live timelines:

1. **Treatment seed 20266079 (−37):** Macondo answered with `TATTLEs` (70), `TELEPOR` (72), and `NHaNCED` (76) by turns 3, 5, and 13. Mitsake had opened with `DELVER` for 24 and played `LEGUMIN` for 20; the large opponent bingo replies erased those early points.
2. **Treatment seed 20266081 (−8):** Macondo scored `ORGANUM` for 84, `DESpITE` for 77, and `ALASTOR` for 92. The package's bingo-stratified WDL estimate did not prevent repeated high-value bingo replies in this close loss.
3. **Treatment seed 20266082 (−74):** Mitsake scored three bingos (`FACTIOUS` 92, `DERISORY` 64, `MATELOTE` 70), while Macondo answered with `LATEENE` for 70 and `APELiNE` for 86. Bingo volume alone did not protect the lead or final spread.
4. **Control seed 20266080 (−59):** Macondo's `ENQuIRE` for 91 was the largest visible scoring swing in the loss; no corresponding treatment win claim can be made from the paired screen because the treatment used substantially more compute.
5. **Control seed 20266082 (−43):** Macondo's `VAPOrED` for 102 late in the game contributed to a 43-point loss despite several earlier scoring exchanges.

These short screens show the recurring bingo swing but do not localize a reliable causal treatment effect. Replay divergence and wall-clock nondeterminism further limit move-level attribution.

## Commands and provenance

Treatment screen:

```powershell
$env:SCRABBLE_ENGINE='rust'
$env:MACONDO_CGP_BOT_TIMEOUT_SIM='1200'
$env:PYTHONUNBUFFERED='1'
..\ai-vault-scrabble\.venv\Scripts\python.exe scripts\ex043_macondo_panel.py `
  --experiment-id EX-276 --macondo-opponent macondo-simming --base-seed 20266079 --games 5 `
  --search-rollout-depth 2 --search-rollout-depth-ms-cap 6000 --search-candidates 12 --search-trials 64 `
  --search-candidate-pool equity_score_union --depth2-objective empirical_win_prob `
  --depth2-rack-sampling board_bingo_stratified `
  --json-out ..\ai-vault-scrabble\AI_Vault\experiments\bench-external\EX-276_treatment_screen_20266079_5games.json --overwrite
```

Control used the same command and seed with `--depth2-objective spread --depth2-rack-sampling uniform`, writing `EX-276_control_screen_20266079_5games.json`. Both commands were run serially. Replay commands used `scripts\game_timeline_replay.py`, `--max-games 5 --rollout-depth 2 --trials 64 --candidates 12 --candidate-pool equity_score_union --ms-cap 6000 --overwrite`, with the matching two objective/rack-sampling flags for each arm.

Artifacts: treatment panel JSON and live JSONL at seed 20266079; control panel JSON and live JSONL at seed 20266079; replay JSONLs `traces/EX-276_treatment_screen_replay.jsonl` and `traces/EX-276_control_screen_replay.jsonl`. Panel JSON reports git revision `24f491e0f00b1419b2217c6eb2da1fdd974bd466`; the worktree was dirty, so this revision does not identify all uncommitted code. No files were committed. Focused correctness tests and the release build passed before the panel; full pytest was not run under the post-EX-239 policy. No quality floors were weakened.

## Decision

Reject this integrated package at its current implementation and compute profile. Do not retune it from the five-game outcomes. Keep the EX-182 promotion court and significant-win rule unchanged. Next, survey a distinct search mechanism that can expose bingo threats without the board-stratum support-generation cost; register fresh seeds and preregister the package before implementation. Rung 13 remains blocked.
