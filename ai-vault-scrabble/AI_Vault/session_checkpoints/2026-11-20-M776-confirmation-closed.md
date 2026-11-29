# M776 confirmation closed

## Current verified state

- M752 remains the opt-in frozen treatment; no production default or champion changed.
- M776 completed 32/32 fresh seed clusters and 64/64 seat-swapped NWL23 games against pinned Macondo v0.13.9 SIMMING.
- Collection integrity passed for all clusters. Before outcome aggregation, 163/163 source-freeze hashes matched.
- The frozen aggregator ran once and wrote `AI_Vault/experiments/M-776_aggregate.json`.
- Strength: -23.796875 points/game, 95% t CI [-49.5885,+1.9948], W/D/L 23/0/41. Strength gate failed.
- Decision-wall efficiency: raw geometric ratio 0.03433, one-sided 95% upper ratio 0.04013; conservative adjusted geometric ratio 0.03435, adjusted one-sided log upper -3.2151. Both efficiency gates passed.
- Secondary process-CPU geometric ratio 0.01223; mean CPU per cluster was 40.64s Mitsake and 3575.62s Macondo. Same worker count did not match compute. No general-strength superiority claim.
- M776 seeds 20297304-20297335 are consumed. Next fresh official seed: 20297336.

## Artifacts

- Preregistration: `AI_Vault/experiments/M-776_direct_telemetry_strength_efficiency_preregistration.md`
- Amendments: `M-776_amendment01.json`, `M-776_amendment02.json`
- Freeze: `M-776_source_freeze.json`
- Integrity-only progress: `M-776_collection_progress.jsonl`
- Game data: `M-776_data/20297304/` through `M-776_data/20297335/`
- Aggregate: `M-776_aggregate.json`
- Disposition: `M-776_disposition.md`
- Reproduction (from `C:\GitHub\scrabble\mitsake`):
  `\.venv\Scripts\python.exe scripts\m776_run_all.py --execute` (already completed)
  `\.venv\Scripts\python.exe scripts\m776_aggregate.py` (one-shot analysis already completed; do not rerun)

## Continuation

Preregister M777 as a compute-matched budget frontier. Use a frozen M752 baseline and at least one substantively higher-budget treatment, explicit per-game process-CPU caps and accounting, a mechanism check for actual budget use and changed move selection, and fresh development/confirmation seeds. Retain the existing strength gates. M776 is development evidence only and cannot be M777 confirmation data. If higher budget fails to improve move quality/strength, test a structural hidden-rack/belief-state or candidate-selection mechanism instead of further blind budget scaling.

No blocker requires owner input. No commits or pushes were made.
