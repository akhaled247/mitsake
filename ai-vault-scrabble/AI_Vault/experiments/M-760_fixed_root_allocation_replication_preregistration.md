# M760 preregistration: fixed-root allocation replication

**Status:** preregistered before fresh seed invocation. This is a development replication of the frozen M759 comparison, not a promotion confirmation.

## Question and hypothesis

M759 isolated the allocators with equal root support and exactly 96 scheduled depth-2 evaluations per active decision. Integrity passed, but two seed-cluster deltas (+72, -28) were heterogeneous and the mean (+22) is too uncertain to support a strength or time claim. M760 asks whether the paired sequential-halving mechanism has a repeatable positive whole-game spread effect under the same fixed-support, compute-matched procedure.

Hypothesis: on the shared first 12 `equity_score_union` roots, paired shared-world staged allocation improves paired whole-game spread versus uniform allocation at the same 96 evaluations per active decision, without increasing Mitsake decision wall. A null or negative average, strong sign instability, protocol failure, or material decision-time penalty falsifies or weakens the hypothesis.

## Frozen treatment and evaluation

No algorithm, production code, defaults, evaluator, root ranking, trial budget, opponent setting, or test distribution changes from M759. Control is `parallel_uniform_fixed12`; treatment is `parallel_paired_sequential_halving`. Both use 16 workers, 8 trials/root (96 scheduled evaluations), first 12 ranked union roots, depth 2, score/max-score legacy transition, spread objective, 6000 ms cap, NWL23, and pinned Macondo v0.13.9 SIMMING. Fewer than 12 roots means symmetric zero-work fail-closed behavior.

Use eight fresh official seeds 20297200?20297207, two seat-swapped games per arm/seed (32 games total). One-shot order is uniform then paired for each seed, in ascending seed order. Each arm-seed cell runs in its own collector process with no retries, replacements, or interim result peeks. Preserve initial racks and bag; later trajectories may diverge.

Primary statistic: for each seed, treatment minus control mean spread across its two seat-swapped games; report all eight paired differences, their mean, sample SD, and a two-sided 95% t interval as descriptive development uncertainty only. Do not treat this interval as independent confirmation or promotion evidence. Secondary outputs: W/D/L, active and inactive allocation decisions, evaluation/fallback totals, CPU, full decision wall, total game thinking wall, cap hits, worker counts, and trace integrity.

## Integrity and falsification gates

Before interpreting competitive outcomes, require all 16 cells to complete exactly two games without truncation; valid recursive Mitsake and Macondo helper CPU coverage; matched initial rack/bag fingerprints between arms for each seed; identical first-search opening root IDs; exactly 12 roots and 96 scheduled evaluations on active decisions; symmetric zero work below 12 roots; full plus fallback equals scheduled work; all 16 worker counters reconcile; and no illegal action. Any violation makes M760 invalid for allocator inference. Do not selectively rerun cells.

If the mean paired difference is nonpositive, signs are materially unstable, or time worsens, retain the negative/mixed result and investigate mechanisms before any further strength panel. If positive with acceptable time and clean integrity, use it only to justify a separately preregistered, independently powered confirmation on fresh seeds. No threshold changes, tuning on M760, promotion, or default change.

## Source freeze and reproduction

The M759 implementation and panel source remain frozen; only M760-specific runner/audit/aggregate wrappers identify the new experiment and fresh seeds. Record hashes, native extension and Macondo binaries/data, host, and test state in `M-760_source_freeze.json` before invocation. Run the ordered one-shot block via `mitsake/.venv/Scripts/python.exe mitsake/scripts/m760_run_panel.py`; it records each cell as invoked before launching and supports `--resume` for never-invoked cells only. Audit with `mitsake/.venv/Scripts/python.exe scripts/m760_integrity_audit.py`, and aggregate only after audit pass with `scripts/m760_aggregate.py`.
