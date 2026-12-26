# M1412 preregistration — low-score-first bounded endgame roots

## Question

Can low-score-first exact root ordering complete more W/D/L proofs than the production rack-out-first, then high-score ordering? M1409 rejected high-score-only order; M1409 also established the current rack-out-first baseline on the same bounded solver. This test changes ordering alone; all legal root actions remain searched.

## Fresh cohort and protocol

Use 300 fresh M1122-style local games, seeds 141210001–141210300. At each first unfinished bag-empty root with 7–14 combined rack tiles, call both root-order modes under separate 100 ms caps: candidate mode 3 (low score first), control mode 2 (rack-out, tiles played, then high score). Alternate invocation order by seed parity. The native solver's default remains mode 2. Preserve every incomplete result as unknown; no retries. Use one identical root state, lexicon, rack limit 14, evaluator, search and cap for both arms.

Smoke on the first eligible root in 141219999–141220098. Freeze runner, source, extension, and local lexicon before smoke/main. Both results must retain a legal fallback; any shared complete outcomes must agree; neither solver may exceed 110 ms.

## Advance gate

Advance only if at least 20 roots are eligible, low-score-first completion exceeds rack-out-first by at least 10 absolute percentage points, and all shared completed categories agree. This is proof-search efficiency evidence only. Passing permits a separate opt-in integration evaluation; it cannot change production defaults or support a strength claim.

## Integrity

Fresh seeds are disjoint from M1407–M1411. No official match seeds or hidden rack/bag assignments are used or stored. Root order changes no legal support. Outcomes are not read to choose roots or tune parameters.
