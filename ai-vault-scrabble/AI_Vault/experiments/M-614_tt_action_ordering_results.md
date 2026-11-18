# M-614 result: transposition-table best-action ordering

**Date:** 2026-11-14. **Class:** exact-search mechanism diagnostic; no playing-strength claim.

## Disposition

The preregistered development gate failed. Do not run or inspect the held-out search cohort. No production default, champion, ladder setting, or strength claim changes. Retire these eight development states for tuning.

## Correctness and frozen run

- The treatment, runner, analyzer, source files, cohort, and release extension were frozen before any exact-search outcome. Treatment freeze SHA-256: `f1ed52c0f16f981dc7454f2e88c6af854f20dcc54ca4bbf914ca668f2a534d30`.
- Rust suite: 86 passed, 0 failed. The exact fixture compared baseline and TT-ordering arms against the recursive oracle; both completed at the same root value and returned a legal action.
- All 32 preregistered development calls ran with one thread and 6,000ms per call. The same eight NWL23 self-play states were used twice per arm, with A/B order rotated. One state completed both repetitions in both arms at the same exact value (-47) and same node count (647); the other seven states did not complete in either arm.
- Held-out states were not searched. The run used local position-generation seeds only; no competitive panel seeds or Macondo outcomes were used.

## Frozen gate

| Measure | Result | Requirement | Pass |
|---|---:|---:|---|
| Exact root completions, A vs B | 2/16 vs 2/16 | B at least +2 | No |
| Median nodes among 14 paired incomplete calls, A vs B | 35,233 vs 33,971.5 | B/A >=1.15 | No (0.9642) |
| Median elapsed ratio B/A | 1.000003 | <=1.10 | Yes |
| Legal TT-action promotions in B | 631 | at least 1 | Yes |

The action cache operated and promoted only actions found in the complete legal list, but its observed fixed-budget node throughput did not improve enough to pass the registered threshold. A/B produced the same two exact completions, and those completions had identical values and nodes. These data do not support the hypothesis on this development cohort.

## Interpretation and next work

The result falsifies the registered useful-throughput claim for this implementation and self-play cohort; it does not prove TT hash moves are generally ineffective. The measured node ratio was slightly below parity, while elapsed times were deadline-censored on most states. The cache's legal promotions establish mechanism operation, not benefit. Do not retune on these states, alter the threshold, or open held-out results.

M614 is the second consecutive substantive Search structure/endgame experiment after M613. Under `docs/spec/RESEARCH-DIVERSITY-POLICY.md`, the next substantive experiment must use a different primary family. A three-family slate and selected next hypothesis are recorded in `M-614_post_disposition_research_slate.md`.

## Artifacts and reproduction

- Raw development rows: `M-614_development_results.json`
- Frozen gate analysis: `M-614_development_analysis.json`
- Cohort integrity and split: `M-614_position_integrity.json`, `M-614_position_freeze.json`
- Treatment and runner freeze: `M-614_treatment_freeze.json`
- Preregistration and source audit: `M-614_tt_action_ordering_preregistration.md`, `M-613_external_search_audit.md`

From `mitsake/`:

```powershell
$env:PYTHONHOME='C:\Program Files\WindowsApps\PythonSoftwareFoundation.Python.3.13_3.13.3824.0_x64__qbz5n2kfra8p0'
cargo test --manifest-path scrabble_native/Cargo.toml
.\.venv\Scripts\python.exe -m maturin develop --release --manifest-path scrabble_native/Cargo.toml
.\.venv\Scripts\python.exe scripts/m614_tt_action_ordering.py
.\.venv\Scripts\python.exe scripts/m614_analyze_development.py
```

Reproduction is archival only. The analysis already failed the gate; do not rerun it as a tuning loop or search the held-out split.
