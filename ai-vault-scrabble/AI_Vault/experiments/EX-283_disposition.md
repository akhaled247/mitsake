---
title: EX-283 disposition
agent_load: default
---

# EX-283 disposition — root-work feasibility stop

Status: **closed before decision evaluation**. This was a local established-method integration screen, not an open-ended discovery experiment and not competitive-strength evidence.

## Result

The seedless preflight passed. The runner captured 24 legal source states from all 12 reserved local generation labels, with 12 early and 12 late positions across 12 independent game clusters. Candidate support was counted before any Mitsake search decision or Macondo call.

Across the cohort, requested width 12 produced 392 candidate roots in aggregate; width 24 produced 766, a root-count ratio of 1.9541. At the preregistered 16 versus 9 trials per root, expected root work was 6,272 versus 6,894, ratio **1.09917**. This exceeded the frozen [0.95, 1.05] work-match interval. The runner stopped at that gate. No arm search or Macondo action was evaluated; there are no agreement, strength, or compute-comparison results.

Conclusion: the feasibility schedule was too expensive on this support distribution. This does not falsify the broader-root mechanism. It does establish that the frozen 16/9 schedule was not work-matched. Do not reuse these positions or labels. The measured aggregate counts may inform a separately preregistered schedule on fresh local positions; no candidate outcomes were observed.

## Integrity and artifacts

- Source freeze was written before evaluation and records the runner, Rust extension, source inputs, NWL23 assets, helper binary, captured positions, root counts, runtime, platform, and command.
- `--preflight` passed with zero game seeds, search calls, or Macondo calls.
- All 24 captured states satisfied tile invariants during game generation; both candidate sets were nonempty.
- Retire local labels **2830101-2830112** in full. No official match seed, cloud transfer, or full game evaluation was used.
- Champion and production defaults are unchanged.

Artifacts: `EX-283_equal-work_root_support_preregistration.md`, `EX-283_data/positions.json`, `root_counts.json`, `source_freeze.json`, `results.json`, and `artifact_manifest.json`.

## Reproduction and next action

From `mitsake/`:

```powershell
& '.venv/Scripts/python.exe' scripts/ex283_equal_work_root_support.py --preflight
& '.venv/Scripts/python.exe' scripts/ex283_equal_work_root_support.py --execute
```

The second command is one-shot and now correctly refuses to overwrite its outputs. For a fresh screen, choose a new experiment ID and seed range. The observed 1.9541 support ratio suggests 8 treatment trials against 16 control trials as a feasibility schedule (expected root-work ratio 0.9771), but that is a new frozen hypothesis/configuration and must use independent positions. Continue the active root-support integration route; full competitive confirmation remains barred by the documented host and NWL23 processing-rights constraints.
