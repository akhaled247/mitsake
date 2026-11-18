# M677 disposition: exact streaming-likelihood parity and feasibility

**Date:** 2026-11-16. **Class:** runtime/correctness infrastructure; no substantive family-streak change. **Result:** exact parity confirmed and the registered absolute runtime gates passed; a speed advantage over the materializing implementation was not demonstrated.

## Integrity and parity

The one-shot M677 local cohort contains 20 fresh NWL23 RandomAgent games, seeds 6770001–6770020. Eighteen games contained eligible public transitions; 26 states were compared. All source games terminated, and the predictor persisted no hidden racks, bag order, or move scores. The v3 freeze, extension hash, seed range, and local output are in the experiment artifacts. Two prelaunch corrections were detected before any seed started: the runner's freeze-list key and then its freeze path. The two prior snapshots are preserved, and amendment records document each; no seeds were touched until v3 was frozen and verified.

Across all 26 states and every candidate old rack, legal-move counts matched exactly. Maximum action-probability difference was **1.67e-16**; maximum exact posterior total-variation distance was **4.13e-16**. There were zero parity failures.

## Runtime

The full streaming exact update (public transition reconstruction, candidate support, action likelihood, and posterior aggregation) had median **163.12ms**, p95 **1,412.89ms**, and maximum **1,412.89ms**. It met the preregistered gates: 25/26 (96.2%) <=1,200ms, and all 26 <=2,000ms.

The paired raw action-likelihood timing does **not** show an improvement over materializing move generation: median streaming/materializing ratio was **0.999**, and streaming was faster on only 13/26 states. Median streaming likelihood was 150.62ms versus 129.57ms materializing; one state took 1,408.06ms streaming versus 24.95ms materializing. The local absolute runtime gate passed, but the proposed causal speedup is unsupported and has a substantial adverse tail. M677 therefore validates mathematical parity and sampled absolute feasibility, not the claim that the streaming reducer rescues M676's slow-tail states.

## Disposition

Retire local seeds **6770001–6770020**. No Macondo seeds or labels were used; next fresh Macondo seed remains **20296238**. M676 remains infeasible under its registered exact likelihood and its predictive claim is untested. M677 does not authorize a Macondo rack-prediction cohort, strength evaluation, production integration, or promotion.

The next research direction should remove repeated per-rack full move generation structurally. The three-family slate selects a shared rack-support GADDAG traversal test as M678; it is a new algorithm, not a rename or parameter variation of M677's streaming reducer.
