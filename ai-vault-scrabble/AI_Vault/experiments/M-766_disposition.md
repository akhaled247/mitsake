# M766 disposition: per-root rollout workload diagnostic

**Status:** complete as a mechanism diagnostic; no strength claim.

## Result

All 24 preregistered NWL23 ply-20 states passed root, schedule, full-evaluation, worker, and elapsed-sample integrity after applying the preregistered sorted visit-count rule. Root task elapsed varied moderately (median within-state coefficient of variation 0.166), but paired visit allocation was not positively related to per-root cost (median Pearson correlation -0.025; positive in 10/24 states). Reusing pooled per-root means to estimate work under each schedule gave a paired/uniform geometric ratio of 0.990; paired estimated more task work in only 10/24 states. Mean estimated paired-minus-uniform work was -4.81 million ns.

Observed summed worker-task elapsed had a paired/uniform geometric ratio of 0.976 and was larger for paired in 12/24 states. In the same single-call-per-state comparisons, decision wall had ratio 1.086 (paired larger in 18/24) and process CPU had ratio 1.307 (paired larger in 14/24; median ratio 1.096). Task elapsed is a worker occupancy proxy that includes descheduling, not CPU time. These secondary metrics are descriptive and noisy; they do not explain the higher paired wall/CPU with per-root cost concentration.

**Conclusion:** the registered explanation that paired halving's survivor schedule raises workload by concentrating visits on expensive roots is not supported. Do not implement cost-aware allocation on this rationale. The residual wall/CPU cost appears outside the measured summed per-root task work or reflects timing/scheduling noise; this study does not identify its cause.

## Integrity correction

M765 was aborted before artifact output because its collector crashed on an empty trace and did not durably capture the processed-state boundary. Its full local diagnostic seed block 950000-950023 is retired. M766 used fresh seeds 960000-960023 and produced all raw cells. The M766 collector initially compared paired visits in candidate order with a sorted schedule and therefore marked every cell invalid even though its recorded visit multiset matched the preregistration. The unchanged collector output is preserved as `M-766_collector_output.json`; `mitsake/scripts/m766_analyze.py` reapplies the preregistered sorted-multiset predicate without modifying observations. This corrects an implementation error in validation, not the evaluation criterion.

## Reproduction and artifacts

From `mitsake/`:

```powershell
.\.venv\Scripts\python.exe scripts/m766_root_workload.py --out ..\ai-vault-scrabble\AI_Vault\experiments\M-766_collector_output.json
.\.venv\Scripts\python.exe scripts/m766_analyze.py
```

The first command reproduces the frozen engine calls and raw cells; the second applies the frozen integrity criteria. Source hashes are in `M-766_source_freeze.json`. A freeze-script error hashed the Python package `__init__.py` under the native-extension field; the exact M766 `.pyd` was later overwritten by the M767 build before its digest could be recovered. The source/build inputs remain recorded, but do not claim an M766 binary hash. Raw per-root observations and corrected summaries are in `M-766_measurements.json`. Seeds 960000-960023 are retired local diagnostic seeds; the next official Macondo panel seed remains 20297208.

## Next engineering direction

M766 does not justify another allocator variation. Historical evidence also shows that Stop99-lite wide-root search (EX-214) failed its confirm under clock stress, so do not repeat it unchanged. Route M767 to a fresh persistent-worker implementation for paired halving. Source inspection shows each elimination phase currently creates and joins a new scoped worker set; uniform allocation creates one set. M766 found paired wall/CPU higher while summed root-task work was not higher. Hypothesis: repeated stage-level worker startup/synchronization accounts for some overhead. Preserve the per-stage implementation as control; test identical schedules/actions and measure wall/process CPU before any default change. M-346 shadow-bound already failed its frozen wall gate and is explicitly not repeated.
