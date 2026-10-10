# Decision log

Supersede a decision by adding a new id that points at the old one. Do not rewrite the old entry.

| ID | Decision | Rejected | Revisit |
| --- | --- | --- | --- |
| D-001 | Python 3.13 standard library for the engine. Details in `STACK_DECISION.md` | Rust, C++, Go, and a mixed stack, for this milestone | Profile shows we cannot reach ~50 replies/s after a Python pass, and a compiler is available |
| D-002 | Development lexicon is ENABLE. CSW24 is not vendored | Downloading or scraping Collins | A local path the user is allowed to use. Results must name the file |
| D-003 | First generator is an anchor-limited trie, checked against an independent enumerator | GADDAG or a minimized DAWG before the tests existed | Simulations need more than ~10 replies/s and a profile says the walk is the cost |
| D-004 | Default going-out rule is WESPA §5.1.4(a)(i), double the rack. `transfer` selects (ii). Six zero scores deduct both racks. Exchange requires 7 in the bag | North-American "both players pass twice" and exchange-with-one-tile | A tournament config file if we add a clock |
| D-005 | The engine rejects illegal words. It does not implement a challenge | Allowing phonies to stay if unchallenged, which WESPA permits | A separate challenge mode for human play. Engine-vs-engine stays adjudicated |
| D-006 | No clock and no overtime penalty in 0.1.0 | A fake clock that nothing reads | When matches are timed against another engine |
| D-007 | Heuristic constants in `evaluate.py` stay frozen after HY-001 | Editing them to fit the 30 games | A new preregistered sample, or a model trained on other games and tested on a locked set |

Argument worth keeping: the domain notes wanted a GADDAG immediately because Quackle and Macondo use one. The skeptic's point was that an unchecked fast generator is worse than a checked slower one. The enumerator tests passed, and 40 ms is enough to play baseline games, so D-003 stands. It should fall once simulation, not correctness, is the bottleneck.
