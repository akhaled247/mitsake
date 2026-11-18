# M675 disposition: exact observation-consistency diagnostic

**Date:** 2026-11-16. **Primary family:** Search structure and endgame solving (streak 1); **secondary:** Belief-state/hidden-information modeling. **Result:** bounded mechanism supported on the preregistered selected roots; no strength inference.

## Design and integrity

M675 compared a clairvoyant root policy, allowed to condition on the full hidden world, with an exact observation-consistent root best response against the same frozen GreedyAgent opponent. Both arms used exact without-replacement draws, complete legal moves, two root decisions, and final score spread. The test isolates the information advantage of conditioning on hidden rack/bag state; it is not an equilibrium solver or production-agent comparison.

The public reachable NWL23 cohort contains 60 rows from 40 fresh local random-vs-random source games: 29 development rows across 20 games and 31 heldout rows across 20 games. Rows preserve only public state, acting rack, unseen multiset, and public history; no hidden rack or bag order was written. Public legality, tile conservation, exact support, and legal root-move audits passed. The five roots in each split were selected prospectively by the registered public-only complexity ranking `hidden_world_count * legal_play_count`; heldout values were sealed until the development and independent-oracle freeze.

Collection took 58.1s. Every selected exact tree completed under the frozen per-tree caps of 250,000 expansions, 60s, and 2 GiB RSS. Development evaluation took 216.7s, heldout 140.9s, and the separate development oracle audit 453.4s. The independent verifier enumerates physical tile-index subsets and explicitly expands the two root decisions; all five development values matched the primary belief-state dynamic program exactly for both policies. It shares the engine's `Game.apply`, move generator, and frozen GreedyAgent, so it independently checks probability enumeration and search decomposition, not the rules engine itself.

Collection source freeze SHA: `b642cdfd107028618ad4fb1a8ed9fe611ce7b5e6ac59764b641cde7e9edaebd6`. Corrected analysis source freeze v7 SHA: `c69b01c0375414ccac181c04a0998f039e4a20cb0ffb480fefd01a9e2b999248`. Public cohort file SHA: `43e00bf8acda69ca01a71d3769b520907d0368e701c7dd666a6748c750e6e95a`; cohort/selection freeze SHA: `7ad6d83e5e89a3a1ecbe5a4e7e2d283f33b31f0f90170f2a402005326ea74300`.

## Exact values

Values below are spread points; gap is clairvoyant minus observation-consistent.

| Split | Root (seed, turn) | Hidden worlds | Legal plays | Consistent | Clairvoyant | Gap |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| Development | 6750208, 36 | 5 | 51 | 3.50 | 3.75 | 0.25 |
| Development | 6750202, 37 | 8 | 34 | 19.375 | 31.00 | 11.625 |
| Development | 6750217, 40 | 6 | 93 | 132.75 | 147.00 | 14.25 |
| Development | 6750212, 36 | 6 | 113 | 72.25 | 75.50 | 3.25 |
| Development | 6750212, 35 | 29 | 30 | -15.667 | -9.333 | 6.333 |
| Heldout | 6750226, 35 | 8 | 23 | 43.125 | 50.375 | 7.25 |
| Heldout | 6750234, 34 | 4 | 72 | 65.625 | 65.625 | 0 |
| Heldout | 6750224, 35 | 5 | 87 | -11.00 | -6.875 | 4.125 |
| Heldout | 6750227, 36 | 4 | 118 | 22.00 | 24.00 | 2 |
| Heldout | 6750225, 39 | 6 | 85 | 130.375 | 146.50 | 16.125 |

Development mean gap: +7.142 points, descriptive. Heldout mean gap: **+5.900 points**; four of five heldout roots had a positive gap and one had zero. The registered local falsification condition (all heldout values and actions coincide) did not occur. This supports strategy fusion as a real effect in these exact finite-horizon Scrabble trees. Because roots were selected for low public complexity, there were only five per split, the horizon is two root decisions, and the opponent is fixed to GreedyAgent, these data do not estimate the frequency or average magnitude in ordinary competitive games.

## Disposition and limits

**Mechanism supported in the tested setup; generality untested.** The results establish that hidden-rack determinization can assign a positive value to root decisions that are unavailable to a player who cannot distinguish those worlds, even with a nonempty bag and legal Scrabble states. A zero gap on one heldout root is a useful boundary case. Do not interpret the clairvoyant values as achievable play, and do not infer that the production depth-2 engine incurs this exact regret: the opponent, horizon, and state selection are diagnostic controls.

Seeds 6750201-6750240 are retired; preliminary state-probe seeds 6750011-6750013 are retired. The first failed instrumentation attempt touched seed 6750001 before the callback error; retire the full attempted block 6750001-6750003 as well. No Macondo benchmark seeds were consumed; next fresh Macondo seed remains 20296238. No competitive-strength panel, production/default/champion/EX-182 change, or promotion.

The frozen exact outputs, analysis JSON, and development oracle audit are the reproduction artifacts; inspect their recorded rational values and hashes directly. Do not rerun collection, exact search, or the non-idempotent development-freeze command on retired seeds. The collection-source freeze was verified before collection; later explicitly versioned analysis freezes preserve subsequent correctness repairs. Raw/public results, every preregistration amendment, all source-freeze versions, and the independent oracle audit are alongside this disposition.
