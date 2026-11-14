# M546 independent cohort failure record

**Status:** preregistered collection gate failed; block retired, no inference states analyzed.

The 10-game collection stopped after four terminal games and a partial fifth game (122 turn records total). The Macondo v0.13.9 helper logged `context deadline exceeded` in `endGameBest`, then panicked at `moves[0]` with an index-out-of-range error. No aggregate panel JSON was written, so the preregistered 10/10 collection and replay gate failed.

The precollection freeze succeeded and all 69 source/input hashes matched at failure. Per preregistration, retire all seeds 20269708-20269717 without retry or replacement; do not select or analyze partial states. The next seed is 20269718.

This is a Macondo deadline/fallback failure, not an inference result or strength observation. Before another cohort, preregister a larger Macondo decision allowance (6s) while holding engine/opponent code and other settings fixed, then run one new block under the same fail-fast freeze procedure.
