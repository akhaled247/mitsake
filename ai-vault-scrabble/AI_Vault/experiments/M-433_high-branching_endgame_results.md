# M-433 results: fresh high-branching endgame feasibility

## Disposition

**Validation feasibility failed; no treatment statistic was computed.** The frozen collector completed all 20 games (five training, fifteen validation) in 2,851.555 seconds, writing 248 public decision rows. All four batches completed within their 3,600-second batch and 14,400-second total caps. The public-only audit passed seed coverage, split separation, trace integrity, and its prohibited-field checks; no test split was opened.

The preregistered public filter found three training rows across three game groups and two validation rows across two groups. The validation gate required at least five game groups. Therefore no validation move choices, selected actions, continuation values, or candidate outcomes were inspected, and no baseline/treatment comparison was run.

## Interpretation

This is a feasibility result, not evidence for or against the M431 incumbent mechanism. M432 had zero validation rows at the exact endgame threshold; M433's slate-size stratum produced two qualifying validation groups, still below the frozen minimum. The public audit indicates that eligibility is sparse at the intersection of an empty bag, at most six combined rack tiles, and at least 16 legal candidates. Future replication should increase the number of fresh game groups or use a separately preregistered position-sampling method with independently verified legal histories. Do not relax M433's cohort after observing its validation eligibility.

The feature remains opt-in and disabled by default. Champion, EX-182, and promotion status are unchanged. Seeds 20267265–20267284 are consumed; no retries or replacements.

## Artifacts and reproduction

- Preregistration: `M-433_high-branching_endgame_incumbent_preregistration.md`
- Pre-collection freeze: `M-433_implementation_freeze.json`
- Collection manifests: `M-433_collection_manifest.json` and the four batch manifests
- Public-only eligibility audit: `M-433_public_audit.json`
- Traces: `traces/M-433_training-01.jsonl` and `traces/M-433_validation-{01,02,03}.jsonl`
- Collector: `mitsake/scripts/m433_high_branching_endgame_corpus.py`
- Audit: `mitsake/scripts/m433_high_branching_public_audit.py`
- Reproduction commands from repository root:

  ```powershell
  .\mitsake\.venv\Scripts\python.exe mitsake\scripts\m433_high_branching_endgame_corpus.py --all
  .\mitsake\.venv\Scripts\python.exe mitsake\scripts\m433_high_branching_public_audit.py
  ```

- Audit result: `PASS`; 3 training high-branch rows / 3 groups; 2 validation high-branch rows / 2 groups; `test_paths_opened=false`.
- Collection elapsed: 2,851.555 seconds. No strength panel or rung inference was run.
