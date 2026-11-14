# M450 results: held-out exact-complexity descriptors

## Outcome

All 15 fresh seeds `20267585-20267599` completed in three five-game batches. Collection took 283.885 seconds and recorded 702 public decision rows. The public audit found 53 exact-eligible rows, including 19 high-branch rows across 13/15 game groups, clearing the preregistered eight-group gate. The frozen analysis completed all 19 positions in 43.049 seconds. M447 validation and all test splits remained closed.

The primary prediction **failed**. Reply-count sum had Spearman rho **0.460** with exact node count, slightly below slate width at **0.467**; the preregistered difference was -0.007, short of the +0.10 criterion.

| Descriptor | Spearman vs exact nodes |
|---|---:|
| Ranked candidate slate width | 0.467 |
| Full legal root move count | 0.482 |
| Summed opponent replies across legal root plays | 0.460 |
| Maximum opponent replies after one root play | 0.162 |
| Median opponent replies after one root play | 0.119 |
| Combined rack tiles remaining | 0.572 |
| Board tile count | -0.572 |
| Score spread | -0.597 |

The most expensive state had 63,045 nodes and 1.835 seconds at seed 20267593, turn 36, with only 110 root plays and a 1,064 reply sum. Another state had 46,934 replies summed across 399 root plays but only 786 nodes. A second costly state used 18,666 nodes with 16,971 replies; runtime and nodes do not follow one-ply width consistently. Leave-one-game-out correlations also vary, and the cohort has only 13 groups.

## Interpretation

M449's reply-sum advantage did not generalize. Do not use it as a timeout predictor or choose a threshold from either cohort. The data are consistent with rack size, board geometry, and score context mattering, but the correlations are descriptive and confounded. In particular, alpha-beta pruning and transposition-table behavior can make the explored node count depend strongly on move ordering, so legal branching alone is an incomplete mechanism. M431 remains opt-in/default-off; no champion, policy, or evaluation gate changed.

## Audit execution note

The frozen public auditor completed all checks and wrote a `status: PASS` artifact with 13 qualifying groups and the required privacy/seed/hash fields. It then exited with a `KeyError` in its final console summary because that print statement expected a training split, while M450 intentionally contains validation only. The error occurred after writing the audit result and did not affect its checks or output. Preserve this as a minor reproducibility defect; the JSON artifact and trace hashes are the audit record.

## Reproduction

```powershell
cd C:\GitHub\scrabble
mitsake\.venv\Scripts\python.exe mitsake\scripts\m450_generator_supervisor.py --preflight
mitsake\.venv\Scripts\python.exe mitsake\scripts\m450_generator_supervisor.py
mitsake\.venv\Scripts\python.exe mitsake\scripts\m450_public_audit.py
mitsake\.venv\Scripts\python.exe mitsake\scripts\m450_heldout_complexity_analysis.py --preflight
mitsake\.venv\Scripts\python.exe mitsake\scripts\m450_heldout_complexity_analysis.py
```

The final two commands reproduce the frozen analysis from preserved traces/audit. Collection commands refuse to overwrite existing output.
