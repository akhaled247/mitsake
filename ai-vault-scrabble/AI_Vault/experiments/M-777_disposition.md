# M777 disposition: stopped on an unsupported treatment configuration

**Status:** protocol/integration failure before comparative evaluation. No strength inference. No aggregate run. No champion, default, or promotion change.

## Frozen claim and stop

M777 preregistered a one-factor transfer of `empirical_win_prob` to the M752 parallel-rollout package. Seed 20297336 was invoked after the 169-entry source freeze verified. Its spread control completed both seat-swapped games and passed its arm integrity checks. The empirical-W/D/L arm exited before producing a panel, turn trace, or helper trace. The cluster failed and the preregistered first-integrity-stop rule retired all remaining seeds 20297337-20297363. Do not run the aggregator: zero of the required 24 valid paired clusters exist.

## Cause

The candidate configuration is explicitly rejected by both the Python `SearchAgent` guard (`agents.py`, the `search_parallel_rollouts` validation) and the native Rust search validation in `scrabble_native/src/search.rs`: parallel rollouts require `depth2_objective=spread`. Therefore the hypothesis was not evaluated. The arm failure is an experiment-construction error, not evidence for or against empirical W/D/L utility.

M623 did test the same objective against spread under the serial EX-182 court. It found a +37.45 points/game paired mean but a 95% CI of [-12.61,+87.51], so the registered gate was inconclusive. M623 does not establish transfer to M752. The earlier claim that the objective was compatible with the parallel M752 package was incorrect.

The captured spread-control game outcomes are not analyzed or included in any inferential result. The treatment did not run, pairing fingerprints could not be compared, and the registered sample minimum was not reached. The artifacts remain preserved for protocol diagnosis only.

## Seed and artifact disposition

- Official block 20297336-20297363 is retired in full; seed 20297336 was attempted once, and 27 seeds were uninvoked.
- Next fresh official seed: 20297364.
- Preserve preregistration, amendment, source freeze, collector/progress records, and both arm folders. No retries, replacements, or M777 aggregate.
- Source freeze covers 169 files and matched immediately before collection. The collection stopped after one cluster in 292.53 seconds.
- The opt-in objective and production defaults were not changed.

## Follow-up

Before any further official strength panel, run a seedless implementation audit on fixed local positions to determine whether empirical W/D/L can be supported safely by the parallel evaluator or whether it must remain serial. Inspect every restriction and aggregation path, then validate candidate ranking against the existing serial implementation on identical pre-sampled trial returns. If parity is not exact, keep the guard and test a separately specified serial package only after fresh preregistration. Do not reuse the retired M777 block or reinterpret its control games.

## Reproduction and audit

The source-freeze check and runner commands are recorded in `M-777_source_freeze.json` and `M-777_collection_progress.jsonl`. The failure is reproducible from the frozen treatment flags; the captured traceback is in `M-777_data/20297336/empirical_win_prob/stderr.log`. The aggregator was intentionally not invoked.
