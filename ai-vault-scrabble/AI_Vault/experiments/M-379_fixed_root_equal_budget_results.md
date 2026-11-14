# M-379 screen disposition — telemetry lost by merge harness

## Collection and integrity

The fixed-root control panel completed all five registered screen games on seeds `20266744-20266748` in 1,133.988 seconds. It recorded 2–3 W–L and mean spread +34.4 (descriptive only). M-310 passed all five games and 54/54 unseen-multiset checks, with zero privacy violations and no exclusions.

The panel JSON `games_detail` omitted `depth2_decision_budget_records` for every game (0 records across 54 search turns). Source tracing found that `play_search_vs_macondo` includes the new records, but `scripts/run_bench_external.py::merge_external_scores` copies only keys listed in `_SEARCH_DIAG_KEYS`; the new per-decision field was not on that list. Therefore the exact-root/evaluation correctness gate cannot be audited from the frozen artifact. The frozen analyzer correctly rejects the missing telemetry. Treatment was not run, and there is no paired effect estimate.

This is a harness evidence failure, not a falsification or support of the allocation-strength hypothesis. Do not infer strength from the control result. Do not reconstruct or silently patch this frozen cohort. Retire remaining screen seeds `20266745-20266748` for treatment and conditional confirm seeds `20266749-20266768`; no retries or replacements.

## Follow-up

Register a new experiment with fresh seeds before changing code. Add `depth2_decision_budget_records` to the merge whitelist and a `merge_external_scores` regression test that asserts records survive into `games_detail`. Before collection, smoke the full panel merge path with one synthetic row, then rerun the M-379 analyzer against synthetic panel schema. Reuse the already tested fixed-root algorithm only after the new source freeze and quality floor pass. Next fresh seed: `20266769`.

## Artifacts

- Frozen protocol and code fingerprints: `M-379_fixed_root_equal_budget_preregistration.md` and `.json`.
- Control panel: `bench-external/M-379_screen_control_20266744_5games.json`.
- Trace: `traces/M-379_screen_control_20266744.jsonl`.
- Audit: `M-310_live_data_audit_20266744_M379_screen_control.json`.
- No M-379 treatment panel or paired analysis exists.
