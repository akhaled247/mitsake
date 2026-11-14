# M581 preregistration: cooperative cutoff and empty-root fallback

**Status:** preregistered before held-out collection. **Type:** deterministic local correctness diagnostic; no strength claim.

## Question

If the cooperative GADDAG deadline expires before any root play is found, `native_search_choose_depth2` returns `None` and `SearchAgent.choose` falls back to an exchange/pass. Does this occur on legal positions with available root plays under the 1 ms diagnostic cap?

## Frozen held-out state selection

Use the M335 local trace and M341 profile. Exclude all eight states used in M576/M577/M580. Among remaining eligible states, sort by independently reconstructed Python legal-root-play count descending, tie-break by state key ascending, and select the first eight. Freeze the selected keys and input hashes before collection. The M580 top-eight observations are excluded from this test.

## Procedure

- Compare cooperative movegen off/on once per held-out state, alternating arm order.
- SearchAgent configuration: 12 candidates, 8 trials, depth 2, 1 ms native cap, 6,000 ms total decision deadline, zero reserve, equity/score union pool, uniform opponent model; `consider_exchanges=false`.
- Warm each arm once; reset RNG identically for its measured call.
- Independently enumerate legal root plays and legal exchanges under the actual bag count.
- Record returned move kind, action legality, cooperative interruption, cap hit, full decision time, and search stats. A fallback event is specifically an exchange/pass returned while at least one legal root play exists; no move scores or competitive outcomes are analyzed.

## Gates and interpretation

Require eight complete states, all control choices to be legal plays, all returned actions legal under the rules, and no Python/native exceptions. If the gate fails, withhold the registered prevalence count.

Demonstrate the mechanism if a treatment returns exchange/pass despite legal root plays and the movegen deadline is recorded interrupted. Report count and state IDs. This establishes a deadline-path fallback behavior only; it does not estimate frequency in ordinary play or strength impact. No defaults or source code change.

