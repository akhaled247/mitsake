# M628 results: shared-history action-value discovery

**Disposition:** feasibility/sensitivity failure for the preregistered state-discovery distribution. The mechanism question is inconclusive. No playing-strength or promotion claim.

## Frozen procedure and integrity

M628 used fresh NWL23 seeds 20270693–20270712 for development and 20270713–20270732 for held-out discovery. The runner, analyzer, source inputs, lexicon, seed split, world mutation, finite continuation, and development outputs were frozen before held-out collection in `M-628_implementation_freeze.json`. Held-out runner checks passed. All 20 held-out seeds are present; the collection completed in 265.2 seconds.

Focused correctness tests passed (`mitsake/tests/test_m628_shared_history_search.py`, 3 tests). An independent artifact audit verified the freeze/source/lexicon hashes, seed coverage, each analyzed row's unique rack count and action-matrix dimensions, and recomputed the exact shared-versus-worldwise gap and divergent-best-action count from every held-out value matrix. Audit result: PASS for all 3 analyzed groups.

## Results

| Split | Eligible groups | Seeds with divergent worldwise best actions | Zero-filled mean gap | Timed out | Diagnostic bootstrap 95% interval |
| --- | ---: | ---: | ---: | ---: | ---: |
| Development (20 seeds) | 2 | 2 | 0.1285 | 1 | [0.0000, 0.3632] |
| Held-out (20 seeds) | 3 | 2 | 0.2938 | 3 | [0.0000, 0.8063] |

Held-out analyzed rows:

| Seed | Worlds | Legal actions | Gap | Distinct worldwise best actions | Seconds |
| ---: | ---: | ---: | ---: | ---: | ---: |
| 20270717 | 8 | 118 | 1.500 | 3 | 16.95 |
| 20270729 | 8 | 82 | 4.375 | 3 | 12.05 |
| 20270731 | 5 | 142 | 0.000 | 1 | 18.40 |

The diagnostic bootstrap zero-fills seeds without an analyzed group. Three timeout seeds make it unavailable as the preregistered primary interval; it is shown only to describe the recorded cohort. The observed gaps are exact values of the frozen sampled-world, one-Greedy-reply continuation, not estimates of full-game points or competitive strength.

## Gate and interpretation

Held-out sensitivity was **3/20**, below the preregistered minimum of 10/20. Therefore the experiment failed its cohort feasibility gate. The material-divergence gate is not established: only 2 seeds had different worldwise best actions, and the observed gaps were below the registered 5-point mean threshold. Because sensitivity failed, the preregistered mechanism-falsification rule does not apply. Do not call the mechanism absent; the test distribution rarely produced a usable shared-history group and three seeds hit the 60-second cap.

The primary bottleneck observed here is acquisition of enough eligible multiworld groups under the conjunction of a reachable Greedy state, 2–64 legal plays, identical two-action public history, and complete legal-action evaluation. This is evidence about diagnostic feasibility, not a demonstrated weakness in Mitsake's production search. Do not change the selection conditions and reuse these seeds.

No M621 held-out data were accessed. No production code, engine default, champion, benchmark, threshold, or Macondo ladder status changed. The family streak is now Search structure/endgame solving = 1; M627 remains feasibility-only and does not count.

## Artifacts and reproduction

- Preregistration: `M-628_shared_history_search_preregistration.md`
- Implementation freeze: `M-628_implementation_freeze.json`
- Development data/analysis: `M-628_development_results.json`, `M-628_development_analysis.json`
- Held-out data/analysis: `M-628_heldout_results.json`, `M-628_heldout_analysis.json`
- Runner: `mitsake/scripts/m628_shared_history_search.py`
- Analyzer: `mitsake/scripts/m628_analyze_shared_history.py`
- Tests: `mitsake/tests/test_m628_shared_history_search.py`

From `mitsake/` with its pinned `.venv`:

```powershell
.\.venv\Scripts\python.exe -m pytest tests/test_m628_shared_history_search.py -q --tb=short
.\.venv\Scripts\python.exe scripts\m628_shared_history_search.py --split development
.\.venv\Scripts\python.exe scripts\m628_analyze_shared_history.py --split development
```

Held-out collection is frozen and already complete; do not rerun or replace its seeds. Analyze the archived bytes with `scripts\m628_analyze_shared_history.py --split heldout`.
