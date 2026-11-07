# M-282 survey — selective search at lead-flip replies

**Date:** 2026-11-04. **Route:** EX-264 live exposure audit → EX-265 treatment/control exploration.

## Evidence from live play

EX-264 recorded 251 actual following Macondo replies across 20 complete games. Sixty-nine replies (27.5%) changed the search-side spread from nonnegative to negative or vice versa. The same-seed replay matched only 23.6% of live move notations, so the mechanism is selected from actual transitions, not replay-derived action labels. The panel was observational and is not used to tune a coefficient or cutoff.

## External mechanism

Chess game-tree search uses selective extensions to spend additional search where a fixed horizon is likely to leave an unstable position. The primary sources describe variable-depth search extensions and the general method of selectively deepening lines identified as important: Marsland and Campbell, [“Searching to Variable Depth in Computer Chess” (IJCAI 1983)](https://ijcai.org/proceedings/1983/183); Anantharaman, Campbell, and Hsu, [“Singular Extensions: Adding Selectivity to Brute-Force Searching” (1990)](https://doi.org/10.1016/0004-3702(90)90073-9).

**Transfer inference:** in Scrabble, a reply that crosses the current score lead is a measurable unstable outcome. EX-265 will selectively extend that sampled line by one additional full turn cycle (our response and the opponent's next reply), preserving the existing rollout value and tile transition. This should estimate whether Mitsake can recover after the reply before ranking the root move.

## Novelty boundary

- EX-231 extended after a seven-tile bingo and was ambiguous. EX-261 extended when a candidate board exposed a predicted bingo and its screen was crushed. Those bingo-triggered mechanisms are closed.
- EX-213's fixed depth-4 search was crushed; EX-265 keeps depth 2 as the default trial path and extends only a sampled line when the actual score spread crosses zero.
- The trigger is not a score threshold learned from EX-264 and does not use the 70-point descriptive subgroup. There is no fitted opponent policy, learned coefficient, rack posterior, or change to `search_depth2_objective`.
- No Macondo/Quackle source or data is copied. The transfer is an original domain adaptation of selective deepening.

## Decision

Test one intervention: after a simulated opponent reply at the ordinary depth-2 horizon, if it changes the search-side lead sign, extend the line from two plies to four. The continuation uses existing sampled racks, legacy tile-transition behavior, existing max-score reply selection, and existing leaf evaluation. Keep all other court options fixed. The 6,000 ms cap bounds extra work. Record extension count, actual search milliseconds, cap hits, and depth-1 fallback frequency.

Fresh EX-265 screens, confirms, and guardrail were registered first in [`benchmark-seeds.md`](../../../docs/plan/benchmark-seeds.md): treatment screen `20265511–20265515`, control screen `20265516–20265520`, treatment confirm `20265521–20265540`, control confirm `20265541–20265560`, guardrail `20265561–20265565`.
