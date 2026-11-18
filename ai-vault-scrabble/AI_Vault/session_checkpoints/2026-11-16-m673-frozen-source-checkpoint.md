# M673 frozen-source checkpoint (2026-11-16)

## Status

M673's ambiguity-aware minimax-regret diagnostic is preregistered. Amendment 02 supersedes the earlier model set with native `{max_score, score_top3_uniform, equity_softmax_all}` reply policies. Amendment 03 freezes four-process root-level execution; its parity and throughput gates passed (exact serial/parallel matrices and actions, 1.730x wall speedup on the four-root scaled fixture). Amendment 04 freezes public-root collection, profile stratification, split, and seed plan.

Source/implementation freeze: `experiments/M-673_implementation_freeze.json`, SHA-256 `0ac34033a885ffcfc6556c2399bbc4e487b492504b00351f93de8dc6b9f4338d`. It covers 39 code, test, binary, and lexicon files. Verification passed. Focused validation: **23 passed**, including minimax-regret exact fixtures, native policy dispatch, no-refill Python/Rust max-score parity, tile-invariant root extraction, deterministic 5/5 split, analyzer falsification checks, and serial/four-process parity. The Rust extension was built in release mode before freeze.

No Macondo positions, source games, or outcomes have been collected or inspected. No champion/default/EX-182 change.

## Reserved source games

- HASTY: seeds 20296178-20296187.
- SIMMING: seeds 20296188-20296197.
- ELITE: seeds 20296198-20296207.
- Next fresh external seed after this reservation: 20296208.

These 30 seeds produce source trajectories only, not a competitive panel. Each profile contributes ten games, alternating seats. Capture Mitsake's acting rack only; do not capture Macondo racks or open panel results. Collection wall cap is 45 minutes, one attempt; any runner/integrity failure retires the full block without replacement.

## Exact continuation

From `C:\GitHub\scrabble\mitsake`, run:

```powershell
.\.venv\Scripts\python.exe scripts/m673_run_collection.py
```

The runner first verifies the source freeze, executes the three frozen profile panels, and parses only turn JSONL to select one legal public root/game. Check `M-673_collection_manifest.json` and `M-673_position_cohort.json`; do not inspect any panel scores/results. Require `COHORT_COMPLETE_OUTCOMES_UNOPENED`, 30 roots, and 15/15 development/held-out split. Then freeze the cohort:

```powershell
.\.venv\Scripts\python.exe scripts/m673_freeze.py cohort
```

Run only the development split under the aggregate three-hour cap:

```powershell
.\.venv\Scripts\python.exe scripts/m673_run_evaluation.py development
```

This evaluates the 15 development roots with four workers, analyzes only development outputs, and freezes the development results. Do not run held-out evaluation until the supervisor reports `DEVELOPMENT_FROZEN_HELDOUT_READY`; after that, `scripts/m673_run_evaluation.py heldout` verifies the freeze before opening those utility values.

## Artifacts and limits

Implementation: `mitsake/scrabble_engine/robust_reply_policy.py`, `robust_reply_diagnostic.py`, `robust_reply_collection.py`, `robust_reply_experiment.py`; runners/freezer/analyzer under `mitsake/scripts/m673_*.py`.

Pre-data records: M673 preregistration and amendments 01-04; `M-673_native_adapter_tier1_runtime.md`; `M-673_runtime_pilot.json`; `M-673_parallel_adapter_probe.json`.

The serial workload estimate is 2.318h for 30 roots and fixture trajectories were heterogeneous. The fixed four-worker pilot passed at 1.730x wall throughput but used more aggregate CPU. The evaluation supervisor enforces the frozen three-hour total wall cap. A cap hit is an incomplete feasibility failure; do not analyze partial utility matrices or rerun.
