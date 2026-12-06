# M866 Linux single-cluster feasibility screen preregistration

Registered before game invocation. Feasibility only, not a strength result or promotion experiment.

## Question and protocol

Test whether the Linux collector can complete one matched four-game cluster on the active cloud host using the frozen M794 control and M796 six-ply treatment against pinned Macondo v0.13.9 SIMMING_BOT.

- Fresh cluster seed 20297486. M865 seed 20297485 is retired and excluded.
- Each arm plays two seat-swapped games on the same seed with agent racks preserved.
- Both arms use NWL23, standard WESPA rules, 12 candidates, 16 trials, depth-two rollout, 6,000ms rollout cap, equity_score_union, parallel rollouts, legacy_fixed root policy, spread objective, and exact endgame threshold six.
- Treatment additionally enables six-ply adaptive late-game depth. Control leaves it disabled.
- Opponent is Macondo v0.13.9 SIMMING_BOT with 16 simulation threads. Mitsake uses the Rust engine and 16 workers.
- Run control then treatment. One 1,900 second arm watchdog. First incomplete game, helper failure, illegal action, timeout, or configuration/hash mismatch stops collection. Preserve partial artifacts, retire seed, and do not inspect comparative outcomes following an integrity stop.
- Record raw spreads, end reasons, decision/game wall time, CPU, depth counts, fallback/cap counts, helper telemetry and source/assets hashes.

One cluster is insufficient for strength or efficiency inference. Report only feasibility and raw descriptive results. No promotion or default changes. A larger matched comparison requires a new preregistration with fresh seeds and uncertainty-based gates.

## Seed ledger

Seed 20297486 is reserved solely for M866, one paired seat-swap cluster, four games total.
