# EX-229 results: corrected root PUCT budget

## Decision

**Ambiguous; rung 13 remains uncleared.** The 20-game confirm mean was −24.2 (95% CI −80.17 to +31.77), score rate .40 (8–12). The interval crosses zero and the mean does not meet the significant-win bar. Continue to a new mechanism after this disposition.

## Panels

| Panel | Seeds | Games | Mean spread | 95% CI | Score rate | Classification |
|---|---|---:|---:|---:|---:|---|
| SC-RUN | 20264106–20264110 | 5 | −10.8 | −85.16 to +63.56 | .30 | Not crushed; eligible confirm |
| Confirm | 20264106–20264125 | 20 | −24.2 | −80.17 to +31.77 | .40 | Ambiguous; no promotion |
| Hasty guardrail | 20264126–20264130 | 5 | +15.4 | −56.29 to +87.09 | .60 | Diagnostic only |

SC-RUN spreads: −34, −44, +126, 0, −102. Confirm spreads: −34, +75, +64, +4, −102, −112, +108, −67, −359, −100, −71, −163, −66, +46, +213, −87, −3, +182, +59, −71. Guardrail spreads: −67, −66, +17, +87, +106.

## Court and telemetry

- Rust; depth 2; 1,200 ms; `search_candidates=12`; `search_trials=8`; `equity_score_union`; `search_depth2_allocator=puct_root`; uniform opponent rack; legacy transitions; spread objective; max-score reply; exact threshold 6; score-sacrifice guard on.
- SC-RUN: 61 search decisions, 3 cap hits (.0492), 5,493 completed trials, 3 fallbacks; mean search 579.728 ms/decision; 3 exact solves, 674 nodes.
- Confirm: 229 decisions, 41 cap hits (.1790), 20,794 completed trials, 41 fallbacks; mean search 694.487 ms/decision; 2 exact solves, 1,096 nodes.
- Guardrail: 63 decisions, 9 cap hits (.1429), 5,374 completed trials, 9 fallbacks; mean search 770.008 ms/decision; 5 exact solves, 306,122 nodes.
- The completed EX-229 confirm timeline has 470 turns. Visit-cap audit: 226 search decisions with visit telemetry; maximum roots 12, maximum visits 96, zero violations; mean visits 91.45. This verifies the EX-229 budget correction.
- JSON git revision: `24f491e0f00b1419b2217c6eb2da1fdd974bd466`; the worktree was dirty, so this revision does not include the implementation.

## Timeline artifacts and replay

- `traces/EX-229-screen-timeline.jsonl` — 116 turns, 5 games.
- `traces/EX-229-confirm-timeline.jsonl` — 470 turns, 20 games.
- `traces/EX-229-guardrail-timeline.jsonl` — 120 turns, 5 games.
- Panel JSON: `bench-external/EX-229_scrun_20264106_5games.json`, `bench-external/EX-229_confirm_20264106_20games.json`, `bench-external/EX-229_guardrail_20264126_5games.json`.
- Timelines are deterministic replays only to the extent shown in their data; the strength panel remains authoritative for aggregate scores.

## Engineering gates

- EX-229 pre-change pytest: 437 passed, 1 skipped.
- Release maturin build succeeded; Rust tests 11 passed.
- Focused Rust-backed depth-2 tests: 35 passed.
- EX-229 post-change full pytest: 437 passed, 1 skipped in 384.84s.
- EX-228's 12-root/96-visit violation is corrected and directly audited. EX-229 does not clear rung 13; do not reuse any of its seeds.
