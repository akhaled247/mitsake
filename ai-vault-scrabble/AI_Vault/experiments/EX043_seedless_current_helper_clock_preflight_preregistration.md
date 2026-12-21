# EX043 seedless current helper timer preflight

Registered before these helper invocations. Goal: establish whether the currently built pinned Macondo CGP helper emits complete BestPlay telemetry for a legal ordinary move, a bag-empty/endgame turn, and a legal pass from archived public states. No game seed, match, or hidden rack is used.

Freeze Go runtime from `go version -m`; preserve the original monotonic Go timer. Each call must return exactly one METRICS_JSON duration and one legal action, with no fallback/context error. Treat duration `d` as `[max(0,d-100ns),d+100ns)`; never substitute outer helper wall. Require all deltas nonnegative and divisible by 100 ns, full record reconciliation, and positive sum of lower bounds before this clock route can qualify for any future panel. These are feasibility checks only.

Fixed inputs: ordinary = M996 baseline seed 20301075 turn 0; bag-empty play = first eligible M996 baseline search event with bag 0 and play; pass = first M996 baseline search pass. Public view/rack only; no hidden rack. Macondo v0.13.8 and helper selected explicitly through `MACONDO_CGP_BOT_EXE`. No criteria change after results; failure blocks new games pending a new protocol.
