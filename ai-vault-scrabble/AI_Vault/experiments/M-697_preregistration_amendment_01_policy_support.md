# M697 preregistration amendment 01: distinguishable style support

**Date:** 2026-11-17. **Timing:** before implementation, seed reservation, or state generation. **Status:** supersedes the policy-type definition in the original preregistration; all remaining protocol and gates are unchanged.

## Reason for correction

First-principles inspection found an identification defect: the original M697 policy types were fixed T4 and the M632 T6/T4 phase map, while the registered data states have bag counts 1-3. In this entire cohort, both models use T4. Their likelihood columns would be identical, so style is unidentifiable and the proposed comparison cannot test joint style/rack inference. No implementation or data was used under that mistaken specification.

## Amended policy types

Use two distinguishable, frozen equity-softmax policies at every registered state: **T4** and **T8**, with equal prior probability. These are two of M615's already-frozen action models; M697 reuses only their public mathematical definitions, not M615's action data, posterior states, or outcomes. Both have full legal action support. The primary baseline remains fixed T4. Because M697's novel factor is the joint update over hidden rack and policy type, this is not a repeat of M615's aggregate action prediction.

No data-derived parameter, model selection, or new threshold is introduced. Both styles now differ at bag counts 1-3. The original preregistration, this amendment, scorer, tests, and source freeze must all be hash-bound before the source-game seed blocks are used. If exact support/runtime fails, classify feasibility; do not broaden the state range or change policy support after observing M697 results.
