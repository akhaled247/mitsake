# M722 disposition: equal-call all-legal screening

**Date:** 2026-11-17. **Primary family:** Search structure (streak 1). **Disposition:** FAIL_STOP_INTEGRITY before decision-value evaluation. The action-support hypothesis is untested.

## Registered question

Does spending 4,800 discovery evaluations broadly across all legal moves select a better action than spending the same 4,800 calls on the top-12 equity shortlist, when both selected actions are compared on 128 independent common validation worlds?

## Completed gates

- A pre-value arithmetic audit found and documented that the preregistration's aggregate call sentence omitted one 4,800-call arm. Amendment 01 corrects total workload to **9,856 calls/root** (4,800 per arm plus 256 validation calls); no budget or statistical criterion changed.
- Pure allocation, tie-break, paired-validation, and serialization tests passed **10/10**. Runtime fixture 7220001 had 191 legal actions; all 9,856 native calls completed in 146.47s under the 180s cap, peak RSS 11.3 MiB. Python/native full-list order, legal-set, top-12, root immutability, shared discovery worlds, and disjoint validation streams passed on this fixture. No fixture values persisted.
- Freeze SHA `f1a70c6d965610b529a82ad5e4ac06a78fa0a017b2f33ddac3e46401356c7090`; 49 files frozen, native extension SHA `119d3f0f873db3d3ca53d4ddbc492d63c293a4cc6040dc3835630d34a4966e20`.
- Target reservation 7220201-7220500 was made only after Tier1 and runtime passed. Collector captured 20 public roots in 22 games; cohort SHA `848230d42d0b31abd139ee4325674e522fc0024f24c21bfa8c8913feb3360d0e`.

## Stopping failure

The one-shot target runner stopped on its first root, seed 7220201, turn 14, with 138 legal actions. Its combined Python/native full-legal list/order/top-12 parity check raised `ValueError` before result-shell construction and before any `native_diagnostic_depth2_trial_value` call. The exact failing subcondition was not separately instrumented. The target JSONL is empty (0 bytes), no target result JSON exists, and no decision values or selected actions were persisted.

The registration says any integrity failure retires the frame and bars retries on those seeds. Therefore retire used source games 7220201-7220222 and unused reserved seeds 7220223-7220500. Do not rerun, patch-and-retry, or inspect M722 values on this cohort. This is an implementation/parity failure, not evidence for or against broad action support.

## Artifacts and reproduction

- `M-722_protocol_failure.json` records the pre-value stop and frozen links.
- `M-722_seed_disposition.json` records the complete seed retirement.
- `M-722_runtime_probe.json`, `M-722_tier1_validation.json`, and `M-722_implementation_freeze.json` preserve the successful pre-reservation gates.
- `M-722_target_cohort.json` is public-only and retained as retired data; its values were not used.

The one-shot failing command was run from `mitsake/`:

```powershell
.venv\Scripts\python.exe scripts\m722_run.py
```

No Macondo ladder seeds were consumed. No strength, champion, default, or EX-182 claim/change follows.
