# M1317 first-disagreement suffix diagnostic

**Disposition: DESCRIPTIVE ONLY; no W/D advance signal.** After both M1315 arms passed their outcome-blind audits, the analysis selected each game’s earliest exact shared SearchAgent public view where recorded rollout and static actions differed. Only after that outcome-blind selection did it attach the terminal result of each arm’s continuing game suffix. It did not use Macondo rack data; those private racks are absent from the panel turn records.

There was a first disagreement in **52/64 games**, spanning all **32 paired seed clusters**. The first disagreement occurred in the opening phase (bag 45–80) in 42 games, middle phase (20–44) in 7, and late phase (7–19) in 3. Across these selected game suffixes, rollout and static each won 21 games, with no draws; mean terminal match-point delta was zero. At cluster level, rollout favored 7 clusters, static favored 7, and 18 tied; the descriptive paired-cluster bootstrap 95% CI was **[-0.172,+0.172]**. Mean spread delta was **+10.96** for rollout.

This is not an independent strength result: it reuses M1315 games, and each selected suffix can contain later policy divergences. It shows no terminal W/D edge concentrated in the first rollout/static disagreement. The M1316 constrained selector remains rejected by its separate held-out one-ply value test.

Evidence: `M1317_first_disagreement_suffix.json`, `M1317_first_disagreement_suffix_summary.json`, `m1317_first_disagreement_suffix.py`, and M1315 audited panel/turn files.

Next route: M1318 portable leave-value feasibility. Estimate the reachable leave census and test current local leave values against independent terminal continuation values on fresh development racks before training or wiring any replacement. Keep restricted KLV2 data local; do not bundle or transfer it.
