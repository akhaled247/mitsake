# M746 preregistration amendment 02: module entrypoint repair

**Date:** 2026-11-20. The first launch of the frozen suite runner used direct script-path invocation. Python placed `mitsake/scripts` rather than `mitsake` on `sys.path`, and import of `scrabble_engine` failed before `main()` ran. No generated case, proxy, payoff, action, or regret was produced; no results artifact was written.

Change only the reproduction command to module invocation from `mitsake/`: `.venv/Scripts/python.exe -m scripts.m746_run_tier1`. This is an entrypoint repair, with no source algorithm, hypothesis, sample, metric, threshold, or budget change. Preserve the failed launch output and original source freeze. Freeze the corrected invocation and preregistration hash in a new source freeze before the one-shot suite run.
