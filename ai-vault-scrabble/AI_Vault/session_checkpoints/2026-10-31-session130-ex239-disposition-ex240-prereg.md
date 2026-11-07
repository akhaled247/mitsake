# Session 130 checkpoint — EX-239 ambiguous; EX-240 preregistered

Date: 2026-10-31  
Initiative: `NWL23-MACONDO-ELITE`  
Formal ladder head: rung 13 `macondo-simming`, still **BLOCKED**.

## DONE packet: EX-239 disposition

EX-239 tested four within-candidate antithetic opponent-rack pairs per eight-trial depth-2 decision on the frozen EX-182 court. The 20-game confirm was **ambiguous**: mean **−22.0** (95% CI **−68.84..+24.84**), score rate **.30** (6–14). No promotion and no champion default change. The screen was +18.4 (CI −64.12..+100.92), not crushed. The hasty guardrail was −12.4 (CI −52.43..+27.63), diagnostic only.

The confirm recorded 12,972 antithetic pairs across 184 decisions. Mean pair covariance was +43.63 and mean pair correlation was **+.0394**, opposite the intended variance reduction. The confirm completed 28,551 full depth-2 trials, 3,681 depth-1 fallbacks, and hit the cap on 58/237 decisions (.2447). Mean search time was 889.69 ms per decision; panel wall time was 4,016.42 seconds.

Gates: baseline full pytest **446 passed, 1 skipped (439.87s)**; post-change focused Python tests **37/37**; release binding build succeeded; Rust unit tests **21/21**; post-change full pytest **447 passed, 1 skipped (395.68s)**. A first Cargo test attempt lacked the correct base `PYTHONHOME` and failed during Python initialization; with `PYTHONHOME=sys.base_prefix`, all native tests passed. No pytest ran during a panel. The worktree is dirty; no commit was made.

All same-seed timelines are complete: screen 129 turns, confirm 486, guardrail 116. Replay MAE was 141.40 (screen), 68.45 (confirm), and 45.20 (guardrail); signed replay-minus-panel means were −6.20, −44.65, and +2.80. Panel JSON remains authoritative. Among the five worst confirm replay losses, repeated high-scoring opponent turns included `IPOMoEA` 84 / `BURNINGS` 158, `BELTERS` 74 / `VANGUaRd` 70, `NaRtHEX` 98 / `INDULGER` 149, `SINOPIE` 74 / `ENLARGED` 83, and `WADDERs` 80 / `CUTTaGES` 140. These are high-score moves, not claimed bingos; traces do not record tile counts.

Evidence: [`EX-239_antithetic_rack_pairs_results.md`](../experiments/EX-239_antithetic_rack_pairs_results.md), three panel JSON files under `experiments/bench-external/`, and `EX-239-screen.jsonl`, `EX-239-confirm.jsonl`, `EX-239-guardrail.jsonl` under `experiments/traces/`. JSON revision `24f491e`; worktree dirty, so this revision does not include the implementation.

## EX-240 handoff under the owner-approved exploration policy

The next mechanism is a Rust complete-game determinization rollout, scored by actual terminal spread. It responds to the short horizon's missed scoring sequences and terminal effects; it is distinct from re-ranking legacy depth-2 values by the EX-223 fitted win-probability transform. Treatment will be compared with EX-182 control at the same **6000 ms** exploration budget. The policy permits integrated packages and up to 6000 ms per decision, but formal promotion remains frozen at EX-182 / 1200 ms. Quality floors remain intact.

Sources and provenance are in [`M-250_complete_game_rollout_survey.md`](../experiments/M-250_complete_game_rollout_survey.md). The preregistration is [`EX-240_complete_game_rollouts_preregistration.md`](../experiments/EX-240_complete_game_rollouts_preregistration.md). Fresh treatment/control screen, confirm, and guardrail seeds were registered in `docs/plan/benchmark-seeds.md` before preregistration. M-251 implements the package, runs focused/parity/release/full gates, then the registered panels and timelines. Exploration results cannot clear rung 13.
