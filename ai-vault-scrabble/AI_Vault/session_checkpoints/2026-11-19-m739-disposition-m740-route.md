# 2026-11-19 M739 disposition / M740 route

## Current authority

Continue the NWL23-MACONDO-ELITE objective. Champion `champion-guarded-legacy-depth1`, production defaults, official Macondo ladder and promotion gates are unchanged. Preserve all preexisting dirty work; no commits/pushes. The diversity route is Search structure streak 2 -> Opponent action/reply streak 1 (M739) -> Root candidate generation/action support streak 1 (M740).

## M739 disposition

The preregistered pooled six-feature conditional-logit model failed the development gate. Collection integrity passed: 20 complete games/profile, 227 HASTY and 221 SIMMING legal choices, no rack leakage, legal replay/tile conservation passed, and the four cross-fit folds are game-disjoint. Gain versus training-selected fixed equity-softmax: pooled -0.45495 nats/choice, descriptive stratified game-cluster 95% CI [-0.55699,-0.35904]; HASTY -0.76138, SIMMING -0.14852. Conditional model worsened Brier score in both profiles. Confirmation was not collected; no strength inference.

Retire used seeds 20297000-20297039 and unreserved/uninvoked confirmation proposal 20297040-20297079, without replacement. Next fresh Macondo seed is 20297080. Never tune on M739 action labels or refit the model on them. Full report: `experiments/M-739_disposition.md`; machine record: `M-739_development_analysis.json`; independent linkage audit: `M-739_disposition_integrity_audit.json`.

## M740 selected

Three-family slate selects a new Root candidate-generation experiment: fresh MAP-Elites discovery of high exact champion-action regret across public low-bag roots, versus descriptor-matched random controls. M738's archive mechanism was never evaluated because a collector quota bug retired its full frame before cohort persistence/scoring. M740 is not a replacement for M738: use a new ID and all-new local source seeds; do not read/use M738 event trace, roots, pilot or values. Do not use M739 labels.

First preregister the collector invariant `capture only if current stratum count < quota`, include a unit fixture that offers >quota eligible roots to one stratum and proves count never exceeds the cap, and require the collector stop immediately once all quotas are met. Freeze exact quotas, descriptor bins, matched controls, development/heldout partition, exact-oracle cap, independent physical-index parity, and archive-before-value audit. Then implement Tier1/Tier2 and source freeze before reserving a fresh local frame beginning 7400201. No Macondo targets are needed for this diagnostic.

## Continuation

1. Read only M740 design materials and M738 code/spec as implementation reference; do not read M738 trace data.
2. Preregister before M740 changes/seeds; add primary family and source lineage.
3. Test quota overflow, early-stop, descriptor/archive determinism, public-state integrity, exact regret and independent oracle parity.
4. Use a fresh local source frame only after all gates/freeze/collision audit. No replacement if any frame is invoked and fails.
5. Update `AGENT_CURRENT.md`, todo/plan routing, vault registry/logs, then continue the research cycle.

## Reproduction of completed work

From `mitsake/`:

```powershell
.\.venv\Scripts\python.exe -m pytest --tb=line --override-ini addopts= -q tests/test_m739_conditional_reply.py
.\.venv\Scripts\python.exe scripts/m739_tier2_synthetic.py --output ..\ai-vault-scrabble\AI_Vault\experiments\M-739_tier2_synthetic_results_v03.json
.\.venv\Scripts\python.exe scripts/m739_score.py development
```

Those commands are archival only; the seed frame is retired and outputs already exist. Do not rerun collection or scoring.
