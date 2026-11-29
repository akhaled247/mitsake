# M861 results: POMCP history tree under noisy observations

**Disposition: Tier-1 finite-mechanism pass, synthetic only.** The history-only treatment selected the exact Bayesian root action in 16/16 seeds for each of the noisy, perfect, and null channels. The deliberately hidden-state-keyed determinization control selected SAMPLE in 16/16 noisy seeds. No Scrabble transfer or strength evidence is established.

## Execution integrity

- Freeze v03 hashes matched before execution; Python 3.13.14.
- Four focused tests passed. One test-plus-runner execution completed in **18.712 s** under the 30 s cap; test exit 0, runner exit 0. No retries.
- v01 failed a float/rational channel assertion before runner execution; v02 tests passed but the runner stopped on an unbound state variable before any trajectory. Both failures, outputs, amendments, and retired blocks are preserved. The successful v03 run used fresh labels 8612001-8612016. No gates or budgets changed.
- Independent rational enumeration returned exact values: noisy SAFE 18/25 vs SAMPLE 7/10; perfect SAFE 18/25 vs SAMPLE 9/10; null SAFE 18/25 vs SAMPLE 7/30. Treatment channels matched the independently specified rational laws within the frozen 1e-15 float representation tolerance. Treatment child keys contained observations only, with zero hidden-state keys in all 48 runs.

## Action outcomes

| Channel | Exact action | POMCP treatment | Hidden-state control | Treatment mean SAFE / SAMPLE |
|---|---:|---:|---:|---:|
| Noisy | SAFE | 16/16 SAFE | 16/16 SAMPLE | 0.72000 / 0.65136 (exact SAMPLE value 0.70000) |
| Perfect | SAMPLE | 16/16 SAMPLE | 16/16 SAMPLE | 0.72000 / 0.89509 (exact SAMPLE value 0.90000) |
| Null | SAFE | 16/16 SAFE | 16/16 SAMPLE | 0.72000 / 0.22179 (exact SAMPLE value 0.23333) |

All seven registered gates passed. This result supports the narrow claim that a sampled history tree with observation-only nodes can choose the correct action on this depth-two finite witness while a hidden-state-keyed control fuses strategies in the noisy case.

## Diagnostic anomaly and limits

The treatment's noisy SAMPLE-arm estimate averaged **0.65136**, below its exact **0.70000** value; root SAMPLE visits ranged from 768 to 4,770 despite a 20,000-trajectory budget. Null-channel SAMPLE visits were only 48-95 because SAFE quickly dominated, as expected for UCT. This indicates root under-exploration/value bias from nonstationary child learning. It did not change the registered action result, but it is a concrete failure mode for transfer: correct action selection here does not validate root-value calibration or robustness near close Scrabble decisions. Preserve it as a next hypothesis; do not tune these same streams.

The toy omits Scrabble legality, tile draws/refills, board effects, opponent policies, and long horizons. Do not port or promote this implementation. A future local NWL23 transfer needs its own validated generative simulator and fresh reachable positions, action legality across every particle, decision regret, and equal simulation/compute budgets. Champion and production defaults remain unchanged; M794 is still the latest valid competitive screen.

## Reproduction and artifacts

The exact commands and v03 hashes are in `M-861_pomcp_source_freeze_v03.md`. Full captured JSON, standard output/error, and execution metadata are under `children/M-861/`; `M-861_results.json` is the canonical UTF-8 runner record. v01/v02 failures remain preserved beside v03 outputs.
