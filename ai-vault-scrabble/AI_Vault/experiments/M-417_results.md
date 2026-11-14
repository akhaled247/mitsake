# M-417 results: project-owned spatial corpus

**Disposition: collection and train/validation audit passed; corpus available for preregistered offline research. No strength or deployment inference.**

The frozen collector completed 18 five-game batches (90 games) in 18,120.265 seconds, under the 28,800-second whole-run cap. No retries were used. The audit opened training and validation only and passed source/runtime hashes, registered-seed and manifest checks, schema/privacy checks, row/action alignment, own-rack legality, and group separation. The test split was not opened during this audit.

| Split | Games | Decisions | Candidate actions | Valid spatial transitions | Added cells |
|---|---:|---:|---:|---:|---:|
| Training | 60 | 708 | 12,369 | 647 | 2,660 |
| Validation | 15 | 179 | 3,157 | 161 | 686 |
| **Total audited** | **75** | **887** | **15,526** | **808** | **3,346** |

Six teacher actions were outside the recorded candidate pool (two training, four validation); these are excluded where the analysis requires in-pool teacher-action alignment. Fourteen valid transitions had no newly occupied cells (pass/exchange); 794 transitions contain actual placement additions. The audit found 3,617 reconstructable teacher-placement cells.

Three decisions exceeded the nominal 6,000 ms budget: training 9,503.563 and 10,850.530 ms; validation 14,698.935 ms. Each reported zero depth-2 trials and no cap hit. M420 replay directly measured one exact solve per state, with medians 9.282, 10.527, and 14.117 seconds; full decision medians were 9,363.4, 10,627.9, and 14,120.6 ms. Native depth-2 was not called, and post-exact Python root generation took 87.3, 105.1, and 3.6 ms. All three states had bag count zero and opponent-rack sizes 2, 2, and 5, inside the exact-endgame threshold of six. The exact solver runs before the capped depth-2 branch and directly accounts for nearly all elapsed time. This is a deadline-containment gap in exact solving, not root-generation time excluded from the rollout cap. See M420 report.
## Reproduction and artifacts

- Frozen collector: `mitsake/.venv/Scripts/python.exe mitsake/scripts/m417_teacher_data_corpus.py --all` (do not rerun; seed block spent).
- Train/validation audit: `mitsake/.venv/Scripts/python.exe mitsake/scripts/m417_train_validation_audit.py`
- Audit: `M-417_train_validation_audit.json`
- Collection manifest remains restricted; do not inspect it outside a separately frozen analysis procedure. The test split has since been opened exactly once by M-419 and is retired.
- Collection status: 18 batches, 18,120.265 seconds, complete.
