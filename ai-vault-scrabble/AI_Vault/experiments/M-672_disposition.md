# M672 disposition: champion-relative E4+S8 panel

**Date:** 2026-11-16  
**Status:** `INCONCLUSIVE_CONFIRMATION`  
**Primary family:** Root candidate generation/action support. This is the protocol-corrected continuation of M671 under the preregistered diversity-policy exception.

## Integrity and frozen procedure

The 5-pair screen (20296153-20296157) and conditional 20-pair confirmation (20296158-20296177) both completed once under the frozen 55-file implementation/runtime bundle. All arm configurations, exact seeds, terminal coverage, hashes, return codes, and console checks passed. Neither stage exceeded its wall cap; there were no reported decision deadline overruns. The screen used 454.367s combined and confirmation 1,799.404s combined. No retries, replacements, pooling, or source changes.

The screen paired deltas were [-112,+50,+169,+157,+25], mean +57.8; four positive and one negative. The preregistered futility rule did not fire. These five outcomes were used only for the futility/activation gate, not pooled into confirmation. Treatment and control mean decision times were 505.327ms and 130.536ms.

## Confirmation result

On the 20 fresh confirmation pairs, treatment-minus-champion mean spread was **-1.4 points**; paired two-sided t 95% CI (df=19) **[-76.034,+73.234]**. Fourteen pairs favored treatment, five favored control, and one tied. Both arms had 14 wins, 0 draws, 6 losses; mean spreads were 68.7 treatment and 70.1 control. Mean search decision times were 712.884ms treatment and 155.604ms control; zero deadline overruns in either arm. Combined stage wall was 1,799.404s.

Integrity passed, but the adoption criterion (mean >=+8 and lower CI >0) failed. The upper confidence endpoint remains positive, so classify as **inconclusive**, not evidence against. This gives no supported improvement or strength-superiority claim. It is not formal EX-182 because the control was the registered production champion rather than frozen `equity_score_union`; it also tests only one Macondo configuration.

## Decision

Do not promote or change any default/champion. Keep M595 rung clearance distinct; do not pool M595/M596/M598/M599 or screen outcomes into the confirmation statistic. The current frozen E4+S8 package remains unadopted. Mark screen seeds 20296153-20296157 and confirmation seeds 20296158-20296177 spent and retired; next fresh external seed is **20296178**. No M671/M672 block may be rerun or reused.

M672 is one substantive Root candidate generation/action support experiment for the family-streak rule; the invalid M671 launch tested no playing mechanism. The current family streak is Root candidate generation/action support = 1 (following Search/endgame = 1). The next hypothesis selection should use a new three-family slate and should avoid retuning E4+S8 on these outcomes. No defaults/champion/EX-182 change.

Raw panels, turn logs, console logs, run manifests, frozen analyzer output, and hashes remain alongside this disposition. See `M-672_confirmation_results.json`, `M-672_confirm_integrity_audit.json`, and `M-672_screen_results_summary.md`.
