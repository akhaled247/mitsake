# M710 post-disposition three-family slate

**Date:** 2026-11-17. M710 is complete as an infrastructure-only exact parity/latency study. The Search-structure family streak remains 1 from M709.

| Candidate | Primary family | Evidence and mechanism | Expected information / potential | Cost and uncertainty |
| --- | --- | --- | --- | --- |
| **M711: fresh one-reply root ranking with exact max-reply batching** | Search structure and endgame solving | M709's exact one-reply policy completed all development roots and 3/5 heldout roots before an expansion-cap failure. M710 then showed the exact max-only batch API matches exhaustive lists and cuts median latency to 17.5% on 20 fresh boards. Apply that exact primitive to a fresh public root cohort. | High information: resolves whether M709's heldout infeasibility was mainly reply materialization/bridge overhead and retests the bounded decision mechanism independently. | Medium implementation; uncertain general decision value, and low-complexity roots remain a narrow diagnostic. |
| Frozen-profile softmax reply expectation instead of greedy max-score reply | Opponent action or reply policy | M704's profile models predicted Macondo action likelihood better than shared T4/T4, but M706's depth-2 integration failed the wall gate. Use exact max-only batching for legal support and evaluate the profile-weighted expected reply score on new roots. | Potentially more realistic counterplay than worst-case max score. | High uncertainty; requires full reply score distributions and more compute. Prediction does not imply strength. |
| Progressive root-action elimination with public-world value bounds | Compute allocation, sampling, and metareasoning | M709 incurred up to 100k reply expansions and timed out one heldout root; exact paired values may support confidence/range-based action elimination. | Could focus response work on ambiguous candidates and generalize beyond tiny-bag positions. | High implementation and bound-tightness uncertainty; prior VOC/BAI variants failed their registered gates. |

## Selection

Select **M711 fresh one-reply root ranking with exact max-reply batching**. This is a substantive Search-structure experiment, with a fresh cohort and no reuse of M709 positions or opened heldout values. It will complete the current family streak at two; the next substantive hypothesis must use a different family. No production/default/champion/EX-182 change.
