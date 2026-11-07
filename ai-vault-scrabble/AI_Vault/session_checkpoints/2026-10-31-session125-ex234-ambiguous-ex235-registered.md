# Session 125 — EX-234 ambiguous; EX-235 registered

Date: 2026-10-31 (America/Chicago)  
Initiative: `NWL23-MACONDO-ELITE`  
Ladder head: rung 13 `macondo-simming`, still blocked  
Working tree: dirty; no commit made

## EX-234 disposition

EX-234 tested exact board-conditioned bingo-rack stratification on the frozen EX-182 court. The mechanism did not clear rung 13:

- Screen, seeds 20264231–20264235: mean **−31.6**, 95% CI **[−114.63, +51.43]**, score rate .40 (2–3), not crushed.
- Confirm, seeds 20264231–20264250: mean **−29.8**, 95% CI **[−64.50, +4.90]**, score rate .25 (5–15), **ambiguous**.
- Hasty guardrail, seeds 20264251–20264255: mean **−50.4**, 95% CI **[−89.80, −11.00]**, score rate .20 (1–4), diagnostic only.
- Confirm diagnostics: 238 search decisions, 208 cap hits (.8739), 4,148 complete depth-2 trials, 28,100 depth-1 fallbacks, 6,675 support fallbacks, 2,928 bingo-stratum samples, 13 exact solves / 8,722 nodes / .613 s.
- The confirm same-seed replay has 474 turns across all 20 seeds. Replay diverged substantially on several games; panel JSON is authoritative. Screen and guardrail timelines are complete too.
- Pre-change pytest was 442 passed, 1 skipped. Release build succeeded; Rust tests 15/15 and focused depth-2 tests 20/20 passed. Required post-change pytest: **444 passed, 1 skipped in 382.40s**.
- Board classification consumes the 1.2-second cap: opening smoke produced 0 full depth-2 trials and 160 depth-1 fallbacks; a 60-second diagnostic took 48.585 seconds for 20 candidate boards. The mechanism is too slow to provide a stable comparison on the registered court.

Results and provenance: [`EX-234_board_conditioned_bingo_threat_results.md`](../experiments/EX-234_board_conditioned_bingo_threat_results.md). Reproduction panels are in `experiments/bench-external/EX-234_*.json`; timelines are in `experiments/traces/EX-234-*-timeline.jsonl`.

## Next preregistered mechanism

M-244 / EX-235 transfers chess alpha-beta transposition-table bound semantics to Mitsake's exact endgame solver. Source survey: [`M-244_chess_transposition_bounds_survey.md`](../experiments/M-244_chess_transposition_bounds_survey.md). Preregistration: [`EX-235_bound_aware_endgame_tt_preregistration.md`](../experiments/EX-235_bound_aware_endgame_tt_preregistration.md).

Fresh seed ranges registered before preregistration/code:

- Screen 20264256–20264260.
- Confirm 20264256–20264275 if eligible.
- Hasty guardrail 20264276–20264280.

Pre-change state is the green EX-234 tree: full pytest 444 passed, 1 skipped; Rust release build passed. Next work: typed exact/lower/upper TT entries, tiny-state reference minimax and bound-probe tests, Rust suite/release/focused/full pytest, then the EX-235 panel. Do not alter the six-tile exact-endgame threshold or panel quality floors.

## Repository state

Git HEAD reported by EX-234 panel JSON: `24f491e0f00b1419b2217c6eb2da1fdd974bd466`. The workspace contains many uncommitted experiment artifacts and engine changes from EX-224 through EX-235; this revision does not contain EX-234. Nothing was reverted or committed.
