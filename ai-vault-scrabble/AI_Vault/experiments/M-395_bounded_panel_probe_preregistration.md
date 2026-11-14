# M-395 ? bounded public-position collector feasibility probe

## Question and prediction

Test whether one unchanged M-394/M-357 observation game can run under a hard process-tree watchdog. The wrapper will enforce a 1,200-second game cap, kill and reap the collector plus descendants within five seconds, run Python unbuffered so completion is visible, and journal child output and trace growth.

## Frozen probe

Reserve seed `20266939` for exactly one game against `macondo-simming` with the M-394 settings (48 trials, 12 candidates, depth 2, 6,000 ms cap, legacy transition, uniform rack sampling, flat clock, uniform allocator, exact endgame threshold 6, acting search rack captured). This tests collector feasibility only. No panel scores, winner, hidden rack or future draws may be inspected. Do not run M-310 or any root analysis.

Timeout is 1,200 seconds, kill/reap bound five seconds, and whole probe cap 1,500 seconds. No retries or replacements; seed is retired after either completion or timeout. A completed game requires exit code 0, a `game 1/1` completion line, and a nonempty trace. A timeout is a watchdog pass only if the complete process tree is confirmed reaped within five seconds and the journal documents the bound. Any surviving child or artifact/journal error fails.

If the watchdog passes, preregister a new full fresh-position cohort with the same per-game watchdog. If this game times out, do not repeat it; redesign before reserving more seeds. This is runtime feasibility evidence only, not algorithm or strength evidence.
