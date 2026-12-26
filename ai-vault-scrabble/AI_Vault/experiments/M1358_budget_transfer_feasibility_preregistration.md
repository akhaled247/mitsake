# M1358 preregistration — bounded early/midgame budget transfer feasibility

## Question

Does increasing the depth-two cap from 1,200 to 1,800 ms on fresh early/midgame roots complete enough additional full-depth work to change decisions and improve independently continued W/D/L? M1357 establishes a possible source of time in bag-empty roots, but its six-root terminal sample is too small to justify transferring time into games. This is a feasibility screen, not a strength panel.

## Cohort and policies

Use 20 fresh, outcome-blind public roots from distinct locally generated games and fresh seeds 13580101–13580180. Exclude all M1350–M1357 roots, worlds and seeds. Admit nonterminal roots with bag count at least 15 and combined rack tiles above the exact-dispatch threshold. Freeze the first 20 eligible roots by seed/game order before comparing policies. If fewer than 20 are available, stop without outcome inference.

Compare identical depth-two `equity4_score8_capfill` support, score guard, legacy utility, max-score replies, exact threshold 6, independent native sampling, and total decision deadline 2,000 ms with 20 ms reserve. Control cap 1,200 ms; candidate cap 1,800 ms. Use the same public root and deterministic root seed per pair, counterbalance invocation order, and record actual full-depth calls, fallback calls, cap hits, action, wall and CPU. Require every decision <=2,050 ms and preserve all incomplete/failed rows.

## Falsification and advancement

Advance to separate fresh fixed-action terminal continuations only if at least four roots change action, the candidate completes at least 20% more full depth-two calls in aggregate, and median additional wall is 300–700 ms (consistent with a bounded partial transfer). Continue changed actions and controls against pinned local Macondo Zig v1.0.8 `go auto`, equal 2,000 ms per-decision clocks, using independent fresh continuation seeds and public-consistent rack draws. Replay all games before opening outcome fields. Count unchanged roots as exact zero; W/D/L match points are primary and spread secondary. Any negative W/D/L transition, mean MP below zero, lower 95% root-cluster bootstrap bound below zero, clock failure, or replay failure closes the transfer route without an external panel. Passing the screen authorizes only a separately preregistered game-total budget ledger and fresh paired-game test against champion and untransferred capfill; it does not authorize a default change.

No official benchmark seeds. No outcomes are inspected during cohort selection. No threshold is changed after results.
