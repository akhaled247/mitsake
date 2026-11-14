# M469 result: warm-runtime reserve effect is promising but inconclusive

## Disposition

**Inconclusive under the preregistered exposure rule.** With the native bridge and NWL23 trie warmed before timing, the 300 ms reserve kept all 16 treatment decisions below the 1,200 ms deadline (maximum 946.383 ms). The 0 ms control had only 2/16 overruns, both repetitions of the opening state, below the required three control overruns. The cohort therefore did not reproduce enough deadline failures to pass the mechanism check.

## Measurements

Eight deterministic states from seed `20268131`, two repeats per state/arm (16 decisions per arm). Native warmup took 1,473.663 ms, reported separately. Control overrun count was 2/16, maximum wall time 1,221.312 ms, median 594.255 ms. Treatment (300 ms reserve) overrun count was 0/16, maximum 946.383 ms, median 589.470 ms. The reserve lowered the effective native cap from about 1,188 ms to 900 ms. No exact endgame solve was eligible in this early-game cohort.

Both control overruns occurred on the first opening position, whose two treatment evaluations were below the limit. The other seven states produced no control overrun. This indicates strong state dependence and limited exposure; the treatment's zero overruns are encouraging feasibility evidence but are not enough to validate the reserve across representative hard states.

## Artifacts

- [Preregistration](M-469_warm_deadline_feasibility_preregistration.md)
- [Implementation freeze](M-469_implementation_freeze.json)
- [Runner](../../../mitsake/scripts/m469_warm_deadline_feasibility.py)
- [Raw timing rows](M-469_warm_timing.json)
- [Seed reservation](M-469_seed_reservation.md)

## Next experiment

Expand the same frozen 0 vs 300 ms comparison to four fresh deterministic greedy trajectories, preserving the warmed runtime, two repeats per state, alternating pair order, and 1,200 ms wall gate. Require a stronger control exposure count and zero treatment overruns. This remains a timing-only diagnostic.
