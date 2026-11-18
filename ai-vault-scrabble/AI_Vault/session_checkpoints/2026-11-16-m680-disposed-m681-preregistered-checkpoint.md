# Checkpoint: M680 disposed, M681 preregistered

**Date:** 2026-11-16. Repository root `C:\GitHub\scrabble`. This is the authoritative continuation point.

## Champion and promotion status

- Global champion/default remains guarded legacy Rust depth-1, 6 candidates x 4 trials.
- No M679/M680 result changes production, defaults, champion, EX-182, or ladder status.
- There is no new verified competitive-strength result. M680's rack-prediction claim is unadjudicated.
- Next unused Macondo seed is **20296418**. M680's failed block 20296238-20296417 is retired with no replacement.

## Completed evidence

### M679 shared super-rack likelihood

- Exact move identity/count and action-probability parity passed fixture tests; local 27-state cohort had zero count mismatches and maximum probability delta 4.17e-17.
- Paired local median latency ratio 0.3473; shared faster on 27/27; max 183.25ms. This is likelihood compute evidence only.
- Artifacts: `experiments/M-679_disposition.md`, `M-679_local_runtime.json`, `M-679_runtime_freeze.json`, preregistration.
- Local seeds 6790001-6790020 retired.

### M680 exact composition repair and failed collection

- Correct old-rack prior for full pre-play unseen pool `U`, played multiset `p`, and residual rack `r` is proportional to `product_t C(U[t], p[t]+r[t])`. M676/M680 v1's residual-pool-only subset prior is incorrect; do not cite its math as exact. M676 collected no labels.
- Amendment 01 repaired the prior before any M680 external seed reservation. The independent oracle enumerates complete old racks and explicit refill subsets; analytic expected composition matches within 1e-12. Seven focused tests passed: M676 exact-helper tests, M679 shared likelihood tests, and M680 oracle tests.
- The initial v1 local timing output is superseded/invalid as corrected-candidate feasibility evidence. Seeds 6800001-6800040 retired.
- Corrected local run: 35 valid states from seeds 6800101-6800140; median 38.08ms, p95 138.00ms, max 1,554.22ms; 34/35 <=1.2s and all <=2s. Seeds retired. JSON: `experiments/M-680_corrected_local_runtime.json`; freeze v2: `experiments/M-680_runtime_freeze_v2.json`.
- Source/runtime/Macondo/NWL23 freeze: `experiments/M-680_implementation_freeze.json`, SHA-256 `977e2b1da399965f3442dc0f3f73f9f592a1cda9ba3de0813eec0eb0b91f9e88`.
- Fresh one-shot 180-game Macondo run failed after 927.87s when the pinned helper panicked with `index out of range [0] with length 0`. No panel completion, replay, predictions, or scoring. Manifest status INCOMPLETE. Partial turn stream is label-bearing and **sealed: do not read, replay, score, repair, or reuse**. Stream hash `884bad0702c570584b37bfd20b84ac64845e3c52f575676250a8cc4fcdaa423e` (861,774 bytes); log hash `0b71c77509889fb798ee301a4b345e04dd88cabad722ee2fbd6ad318e3af4613`; manifest hash `47e206fa24e44bc56e597f4b9eed1880e026320b1e22f5e95a3b4235aad6202d`.
- M680 seeds 20296238-20296417 are spent/retired. No Macondo retry, replacement, or pooling is permitted under the frozen one-attempt protocol.
- Full disposition and slate: `experiments/M-680_disposition.md` and `M-680_post_disposition_three_family_slate.md`.

## Research diversity and active hypothesis

Research Diversity Policy was read and applied. M676 was Belief streak 1; M677-M679 were infrastructure-only; M680 advances substantive Belief streak to 2 despite the external collection failure. Therefore the next substantive experiment must be in a different family. The three-family slate selected **M681 Search structure**, and its preregistration is filed at `experiments/M-681_public_information_root_search_preregistration.md`.

M681 compares an exact root policy constrained to shared public information, with observation-conditioned continuation, against a frozen top-static-equity baseline on fresh legal low-bag NWL23 states. Exact selected-policy values are checked by an independent physical-tile-subset oracle. Diagnostic only; no strength or promotion claim. M680 partial data and M675 heldout roots/values are prohibited. M681's seeds 6810201-6810240 are not yet reserved or used.

## Exact continuation

1. Read the M681 preregistration and verify the frozen current constraints/diversity policy before implementation.
2. Inspect M675 solver and oracle code only as implementation reference; preserve M675 results unchanged and collect fresh M681 local states.
3. Implement Tier 1 toy-tree/information-set grouping and independent full physical-tile-subset oracle tests. Verify the top-equity baseline uses only the acting player's rack and public state.
4. Build the fresh state collector and exact search; keep states free of opponent-rack/bag-order data. Run focused correctness tests.
5. Freeze all relevant source, lexicon, native binary, seed schedule, and oracle. Only then reserve local seeds 6810201-6810240 in the seed ledger.
6. Run the preregistered development feasibility, seal heldout, freeze analysis, then evaluate heldout once under 250k expansion / 60s per policy-root / 2GiB caps. If coverage or oracle parity fails, classify as infeasible/invalid; do not loosen gates.
7. Update registry, session log, family streak, seed ledger, decision record, and checkpoint. The next experiment after M681 requires a new three-family slate.

## Commands already verified

From `mitsake/`:

```powershell
.\.venv\Scripts\python.exe -m pytest tests\test_m676_exact_rack_belief.py tests\test_m679_shared_superrack.py tests\test_m680_exact_composition.py -q
.\.venv\Scripts\python.exe scripts\m680_runtime_local.py
```

The test command passed before the corrected local freeze. Do not rerun the non-idempotent M680 local command: its seeds/artifact are retired. The first command may be used as context for the mathematical helper but M681 must add its own independent tests/oracle.

## Owner action / blocker

No owner action is currently required. The pinned Macondo helper failure is documented; the active M681 diagnostic is local and independent of that helper. No AI subagents or external model inference were used.
