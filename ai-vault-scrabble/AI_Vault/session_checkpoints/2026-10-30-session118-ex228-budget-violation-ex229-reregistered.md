# Session 118 — EX-228 budget violation; EX-229 registered

## Mission state

Rung 13 `macondo-simming` is still uncleared. Continue the mandated strength loop; do not stop on this checkpoint.

## EX-228 findings

The PUCT implementation was wired and passed its gates (pre-change pytest 435 passed/1 skipped; post-change pytest 437 passed/1 skipped; Rust 11 passed; focused Rust-backed depth-2 tests 35 passed; release maturin build succeeded). Panels ran on the preregistered seeds. However, `equity_score_union` returns more than 12 candidates, and PUCT allocated `ranked.len()*8` visits. Screen timelines show 112 and 117 visits in individual decisions, violating the preregistered maximum of 96. EX-228 is implementation-invalid; its observed confirm mean −41.45 (95% CI −76.30..−6.60), score rate .20 is diagnostic only and cannot be used as a rung result. All panel blocks are consumed.

Artifacts:

- `experiments/EX-228_root_puct_allocation_preregistration.md`
- `experiments/EX-228_root_puct_allocation_results.md`
- Screen/confirm/guardrail JSON in `experiments/bench-external/EX-228_*`
- Screen timeline `experiments/traces/EX-228-screen-timeline.jsonl` (complete, 114 turns)
- Guardrail timeline `experiments/traces/EX-228-guardrail-timeline.jsonl` (complete, 117 turns)
- Confirm timeline `experiments/traces/EX-228-confirm-timeline.jsonl` (currently in progress; check active tool session/process before restarting; it incrementally flushes after each completed game)

## Active process

Unified exec session `30551` runs the 20-game EX-228 confirm timeline replay from `EX-228_confirm_20264081_20games.json`, with PUCT override, `--max-games 20`, output path above. Do not run another Macondo operation until this is complete. Current timeline file has 286 lines (about 7 complete games); poll session via `tools.write_stdin({session_id:30551, ...})`. This is replay evidence for an invalid panel, but the registered process should be allowed to finish and the JSONL retained.

## EX-229 correction registered

Before implementation, seeds were added to `docs/plan/benchmark-seeds.md` and preregistration written to `experiments/EX-229_root_puct_budget_correction_preregistration.md`:

- Screen `20264106–20264110`
- Eligible 20-game confirm `20264106–20264125`
- Hasty guardrail `20264126–20264130`

Correction is narrowly frozen: truncate ranked `equity_score_union` to the first 12 before priors/rollouts; hard budget `min(96, root_count*8)`; preserve PUCT c=25, prior temperature 20, and EX-228's other court settings. Assert/replay telemetry verifies each decision's visit sum ≤96. Then run pre-change pytest, implementation, release build, focused tests, post-change full pytest; only after gates run EX-229 screen/guardrail and eligible confirm. Do not use EX-228 seeds again.

## Current code / git

HEAD remains `24f491e`; tree dirty and includes prior uncommitted EX-224–227 work plus EX-228 implementation. Do not commit. The EX-228 PUCT implementation still needs the 12-root truncation; do not change code until its confirm timeline is complete.
