# M-613 result: streaming alpha-beta move generation

**Date:** 2026-11-14. **Class:** exact-search mechanism diagnostic; no playing-strength claim.

## Disposition

The correctness fixtures passed, and the streaming arm reduced aggregate generated legal actions by 35.10% versus the generator-order materialized control. However, none of the 48 timed searches completed an exact root result. The registered runtime comparison among completed branches is therefore unavailable, and this experiment does not establish that streaming makes a 12-tile exact tail solvable within six seconds. Record the mechanism signal as promising but not fully validated for useful exact-search throughput. No default, champion, or strength claim changes.

## Frozen run and correctness

- All 8 frozen M557 retry1 states were run in arms A/B/C twice each (48 calls total), each with a 6,000ms budget and no benchmark seeds.
- Rust suite: 86 passed, 0 failed. New fixtures verified complete streamed generation matches the materialized move identities and order; intentional callback stopping emits one legal play and marks generation incomplete; A, B, and C complete the small exact fixture with the same oracle minimax value and a legal selected root action.
- All 48 development searches remained incomplete; A/B/C completed 0/16 each. No exact score/action parity comparison was available on those branches. C recorded 361,020 alpha-beta cutoff nodes and 13 move-generation deadline interruptions. Source audit confirms a deadline or incomplete child returns `None` before the node writes a transposition entry.
- The test's selected-action legality check plus the solver's root update logic ties the retained action to the incumbent value; the independent oracle equality was checked at the root. There is no separate per-action oracle table in this experiment.

## Mechanism measurements

| Arm | Generated actions | Search nodes | Alpha-beta cutoffs | Completed roots | Median elapsed |
|---|---:|---:|---:|---:|---:|
| A: materialized, history order | 3,542,163 | 760,651 | 369,613 | 0/16 | 6,000.25ms |
| B: materialized, GADDAG order | 3,190,706 | 748,782 | 393,776 | 0/16 | 6,000.33ms |
| C: streamed, GADDAG order | 2,070,622 | 839,675 | 453,705 | 0/16 | 6,000.09ms |

C generated 1,120,084 fewer actions than B (35.10% aggregate reduction), satisfying the preregistered action-count mechanism threshold. Across 16 paired state/repetition comparisons, the median reduction was 34.77%; the minimum was 10.28%. These are descriptive mechanism counts, not independent observations for a playing-strength estimate. C's higher node count shows the action savings did not translate into a completed root under this budget. The preregistered runtime gate (“not more than 10% slower on branches where both complete”) cannot be evaluated because no branch completed; the similar medians above are deadline-censored and do not count as a runtime pass.

## Interpretation and next work

The callback and GADDAG traversal safely stop after valid cutoffs, and the small exact fixture preserves minimax value. On these hard 12-tile states, streaming materially reduces generated siblings but does not overcome the exact solver's completion limit. The available evidence points to a remaining search-tree cost (C expanded more nodes) and/or move-order quality as the next diagnostic target; it does not justify a broader strength evaluation or production integration yet. Do not rerun or retune on these eight opened states.

Before new implementation or data collection, select the next hypothesis under `docs/spec/RESEARCH-DIVERSITY-POLICY.md`, record its primary family and a three-family slate if the guardrail requires one, and use fresh positions for any follow-up endgame evaluation. M-613 advances the Search structure and endgame solving family streak to 1; the next experiment must update the streak at disposition.

## Reproduction

From `mitsake/`:

```powershell
$env:PYTHONHOME='C:\Program Files\WindowsApps\PythonSoftwareFoundation.Python.3.13_3.13.3824.0_x64__qbz5n2kfra8p0'
cargo test --manifest-path scrabble_native/Cargo.toml
.\.venv\Scripts\python.exe scripts/m613_streaming_alpha_beta.py
```

The full raw per-call output is `M-613_streaming_alpha_beta_results.json`; pre-implementation and implementation freezes are preserved separately. The result run used the release extension built by `.\.venv\Scripts\python.exe -m maturin develop --release --manifest-path scrabble_native/Cargo.toml`.
