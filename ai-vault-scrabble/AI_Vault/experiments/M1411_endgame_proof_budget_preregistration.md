# M1411 preregistration — increase bounded proof budget on fresh late roots

## Question

Does increasing each bounded root/production-action W/D/L proof from 100 ms to 250 ms uncover enough additional exact production regrets to justify an opt-in endgame integration screen? M1407 found three strict regrets in 62 jointly completed proofs, with proof coverage limiting interpretation. M1408–M1409 show root order is consequential, so this keeps the production rack-out-first order unchanged and tests only additional proof work.

## Cohort and method

Generate 300 fresh deterministic M1122-style local games with seeds 141110001–141110300. At each first unfinished bag-empty state with 7–14 combined rack tiles, run the unchanged production SearchAgent (`candidates=6`, `trials=4`, depth 1, 2,000 ms actor cap) and record its chosen move. Run the existing rack-out-first bounded exact root solver and fixed-action outcome proof on the identical state, each with a 250 ms cap and max rack size 14. Alternate proof invocation order by seed parity. Incomplete proofs remain unknown; do not retry. No hidden rack or bag assignments are used or persisted.

Smoke on the first eligible root in 141119999–141120098. Freeze sources, release extension, lexicon and protocol before smoke/main. Require a legal production choice within 2,050 ms, legal solver fallback, no category contradiction when both proofs complete, and no proof call above 275 ms.

## Advance gate

Report paired proof coverage, strict W/D/L regrets, category ties, contradictions, proof completion by combined rack size, and actual production decision time. Advance only if at least 20 paired exact proofs exist, at least five production moves are strictly worse than the exact root category, contradictions are zero, and all production choices stay within 2,050 ms. Passing permits only a separately preregistered opt-in integration and fresh serious-opponent evaluation. It does not authorize a production default or a strength claim.

## Integrity

Main seeds are disjoint from M1407–M1410. Deterministic local prefix generation, lexicon, action selection and solver order are frozen before invocation. Record all rows and preserve incomplete outcomes as unknown. No official match seeds or champion changes.
