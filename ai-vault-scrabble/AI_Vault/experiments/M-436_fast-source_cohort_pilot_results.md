# M436 fast-source high-branching cohort pilot

## Result

The frozen Macondo-hasty source produced 15 complete NWL23 games and 179 public decision rows in 425.066 seconds. All three five-game batches completed under the 900-second batch cap; the supervised run remained under the 3,600-second total cap. The integrity/privacy audit passed.

The public filter found 11 rows with an empty bag and combined racks of at most six tiles, but none had a candidate slate of at least 16. Thus **0 of 15 training game groups** met the preregistered M433 high-branching stratum. The source-rate pilot fails its feasibility criterion. Per preregistration, stop this Macondo-hasty source line; do not collect a validation cohort from it.

This is a feasibility result only. Candidate values, selected actions, and continuation outcomes were not analyzed. It neither supports nor falsifies the M431 anytime-incumbent mechanism. M431 remains opt-in/default-off; champion, EX-182, and promotion gates are unchanged. No test split was accessed.

## Reproduction

From repository root, the frozen collection and public-only audit commands were:

```powershell
.\mitsake\.venv\Scripts\python.exe mitsake\scripts\m436_supervised_collection.py
.\mitsake\.venv\Scripts\python.exe mitsake\scripts\m436_fast_source_public_audit.py
```

The freeze records 22 input hashes and byte counts in `M-436_implementation_freeze.json`. Aggregate and batch manifests, traces, and the public eligibility audit are stored beside this report.
