# M942 preregistration: bagless outplay value on fresh reachable positions

## Question and limits

In fresh NWL23 Greedy-vs-Greedy trajectories, how often does the M936 exact terminal branch change the depth-two engine's selected legal play when the bag is empty and an immediate outplay is available? Does the corrected evaluator's value shift match the terminal settlement rule across all legal root actions?

This is a paired position-level diagnostic, not a competitive match, strength estimate, or promotion study. It uses the opponent's actual rack as a common fixed world to validate the terminal-value mechanics. It cannot estimate playing strength under hidden-rack uncertainty or establish total-game runtime benefits.

## Frozen arms and common conditions

- Control: frozen pre-M936 native extension SHA-256 `51da85e6f92cd3ada77a3066caac47addfd4fe13a0e5ed5530512c4537177894`.
- Treatment: release native extension with M936 terminal branch SHA-256 `cf1b3a3eae43e0842eefa1987e35e9f933492aab827f38227944626a5ea3be15`.
- Same Python source, NWL23 lexicon, Rust diagnostic entry point, machine, game generator, and settings. The same 100 deterministic seeds `9421001-9421100` generate each arm's Greedy-vs-Greedy trajectories. The Python game generator is independent of the selected native extension.
- At each eligible public decision (empty bag, combined rack size >6), enumerate all legal plays. If at least one play empties the actor rack, evaluate all legal plays against the actual opponent rack as the single shared depth-two world, using `legal_state`, WESPA double, and the seed/ply-derived evaluator seed.
- Stop an arm at 1,800 seconds; incomplete arms are not analyzed. No seed replacement or retries.

## Outcomes and safeguards

Primary descriptive endpoint: paired change in the fraction of analyzed reachable outplay states where the maximum-valued legal action is an immediate outplay. Report the seed-cluster mean and two-sided 95% Student-t interval, with each self-play seed as the cluster. Also report best-action disagreement, candidate counts, per-candidate terminal value shifts, exact expected-shift rate (`+2 × opponent rack face value` for outplays), and non-outplay unchanged rate.

Integrity safeguards: both arms must complete all 100 games; their sorted state hashes, legal-action hashes, and candidate classifications must match; at least 20 outplay states must be paired; every treatment value on an outplay must equal root move score plus twice the opponent rack face value within `1e-6`; non-outplay values must be unchanged within `1e-6`. If a safeguard fails, stop before interpreting the action-selection comparison and report the failure. The runtime ratio is descriptive only because this diagnostic includes identical game generation plus native evaluation and does not isolate or optimize the production search workload.

No production defaults, champion, or strength-ladder status can change based on M942. A future strength claim requires a new fresh-seed, matched-budget game comparison.
