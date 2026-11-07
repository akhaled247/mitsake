# Session 119 — EX-229 ambiguous; continue ladder loop

## Current ladder state

Rung 13 `macondo-simming` remains uncleared. Do not pause the mission or commit. Continue with M-237: external survey, fresh registered seeds, preregister one mechanism, then the full gate/panel/timeline loop.

## EX-228 and EX-229 disposition

EX-228 root PUCT was implementation-invalid: `equity_score_union` returned 14–16 candidates, so the implementation exceeded its registered 96 visits per decision. Its screen, confirm, and guardrail seeds `20264081–20264105` are consumed. Results are documented in `experiments/EX-228_root_puct_allocation_results.md`.

EX-229 corrected this by truncating the root to 12 and limiting allocation to 96 visits. Fresh blocks were registered before implementation: SC-RUN `20264106–20264110`; confirm `20264106–20264125`; guardrail `20264126–20264130`. Result: confirm mean −24.2, 95% CI −80.17..+31.77, score rate .40, ambiguous. No promotion. Screen mean −10.8, 95% CI −85.16..+63.56; guardrail +15.4, 95% CI −56.29..+87.09.

Artifacts:

- `experiments/EX-229_root_puct_budget_correction_preregistration.md`
- `experiments/EX-229_root_puct_budget_correction_results.md`
- Panel JSONs in `experiments/bench-external/EX-229_*`
- Timelines in `experiments/traces/EX-229-{screen,confirm,guardrail}-timeline.jsonl`
- EX-229 confirm replay completed at 470 turns. Visit audit: 226 decisions, max roots 12, max visits 96, zero violations.

Gates: pre-change pytest 437 passed/1 skipped; release maturin build succeeded; Rust tests 11 passed; focused tests 35 passed; post-change pytest 437 passed/1 skipped in 384.84s. JSON panels report `24f491e0f00b1419b2217c6eb2da1fdd974bd466`; tree was dirty and the revision does not contain this implementation.

## Next

M-237 is the next active slice. Continue down the owner-directed research ladder to word games, then hidden-information/puzzle games. Survey the next untried mechanism, add fresh seeds beginning at `20264131` to `docs/plan/benchmark-seeds.md`, preregister before code, and continue the mission. Keep the PUCT correction in place only as opt-in; it did not clear rung 13.
