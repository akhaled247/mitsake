# M-326 results: compact denominator screen

**Disposition: the measured positive likelihood deltas are invalid as normalized policy evidence. Do not run root-action or strength confirmation from M326.** The first preregistered formula added the observed action's exact weight to the top-K denominator whenever that action fell outside the K highest-equity moves. That makes the denominator depend on the action being queried, so the resulting probabilities do not define one common categorical distribution over legal moves. Adversarial review caught this after the exploratory run. Preserve the artifact as an evaluation-method failure.

The full run evaluated all 218 recorded replies over 20 games, with 64 common conditional rack draws per reply. It completed without code/runtime errors in 203.2 seconds. The query-conditioned formula showed positive log-likelihood deltas versus the exact model at all K values, but the direction is explained by omitting tail mass from the denominator and selectively adding the observed move. These deltas cannot be interpreted as improved opponent modeling.

| K | Apparent mean delta vs exact τ=3 | Bootstrap CI | Observed move in top-K, averaged over sampled racks | Median / p90 native call ms |
|---:|---:|---:|---:|---:|
| 32 | +0.0567 | [+0.0462, +0.0686] | 89.1% | 166.8 / 558.1 |
| 64 | +0.0236 | [+0.0184, +0.0302] | 93.3% | 170.6 / 542.3 |
| 128 | +0.0075 | [+0.0053, +0.0103] | 96.0% | 176.6 / 574.7 |

The latency screen was also not comparable to one exact call: each K separately regenerated and scored all legal actions. The values are useful only as exploratory per-K timing. No strength action was taken, no benchmark seed was consumed, and the new API remains opt-in.

## Failure lesson and correction

A likelihood denominator must be shared across every candidate action in a state. An exact numerator combined with a denominator that conditionally adds only the observed action creates a query-dependent pseudo-likelihood. M327 will test a different, explicitly defined policy: a categorical softmax over the top-K static-equity action set, with probability zero for actions outside that set. That can be evaluated as an opponent policy, but it is not an approximation to the all-legal policy; all observed actions outside the set count against it.

## Artifacts

- Preregistration: [`M-326_compact-softmax-denominator_preregistration.md`](M-326_compact-softmax-denominator_preregistration.md)
- Raw exploratory artifact: [`M-326_compact_denominator.json`](M-326_compact_denominator.json)
- Runner: `mitsake/scripts/m326_topk_denominator_audit.py`
- The opt-in native API is implemented in `scrabble_native` and exposed through `native_softmax_action_probabilities_topk`; production inference continues using the existing exact all-legal path.
