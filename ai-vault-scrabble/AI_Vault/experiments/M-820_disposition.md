# M820 disposition: bagless candidate-width screen did not launch

**Status: implementation-guard stop; candidate-support hypothesis remains untested.** No decision outcome or Macondo reference action was produced.

## Integrity stop

M820 captured eight legal development positions from local seeds 8200101-8200109 and froze them before evaluation. The first Mitsake arm failed during `SearchAgent` construction: the existing M808 bagless configuration guard requires exactly 12 candidates, so the preregistered 24-candidate treatment was rejected before any search or Macondo invocation. The runner recorded zero completed decision rows, one guard error, and no action agreement. Do not interpret this as a negative candidate-width result.

Retire all attempted local seeds 8200101-8200109; do not reuse the captured states. The remaining listed seeds were unattempted. No Macondo helper, official seed, full game, cloud transfer, or production decision occurred. The frozen M820 artifacts remain immutable under `external_runs/M820/`.

## Correction and continuation

The registered candidate-width treatment cannot be constructed under the current strict M808 guard. The routine implementation repair is to allow a separately explicit 24-candidate value only inside the existing opt-in bagless route, preserving 12 as its default and rejecting other widths. Add focused config tests before registering a fresh-cohort replication under M821 with new local seeds. No M820 positions or outcomes may enter that test. This is an implementation repair, not evidence for or against the M820 hypothesis.

## Reproduction

From `mitsake/`, `.\.venv\Scripts\python.exe scripts\m820_bagless_candidate_support_screen.py --preflight` passed infrastructure checks. The one-shot execution then stopped at the frozen configuration guard before any move search. See `external_runs/M820/m820_bagless_candidate_support_results.json` and the progress record.
