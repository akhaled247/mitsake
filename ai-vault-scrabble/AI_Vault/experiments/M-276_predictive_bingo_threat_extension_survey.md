# M-276 — predictive bingo-threat extension

## EX-260 audit and mechanism gap

EX-260's UCB-V treatment lost to Macondo (−48.75, 95% CI −88.96..−8.54); the uniform-allocation control was also negative but ambiguous (−22.95, −61.37..+15.47). The treatment-control difference was −25.8 (approx. Welch CI −81.41..+29.81). Both arms had adequate draw-conditioned particle completion and similar compute, so root allocation did not solve the rung gap. UCB-V remains off.

The confirms' mirrored timelines show high-scoring opponent replies in severe losses, including opening-phase events, but also substantial live/replay divergence. The timeline records scores and notation, not a definitive bingo tile count, so these observations motivate a threat-search mechanism without treating the reconstructed moves as ground truth.

## Primary research

Richards and Amir's primary Scrabble paper, [*Opponent Modeling in Scrabble* (IJCAI 2007)](https://ijcai.org/proceedings/2007/239), builds a probability model over hidden opponent racks and legal plays. It explicitly identifies whether an opponent can bingo, or could bingo if the agent made a particular move, as strategically relevant. This points to **action-conditioned threat exposure**: a candidate changes the board and can expose or close future bingo lanes.

Beal's [*A Generalised Quiescence Search Algorithm* (Artificial Intelligence, 1990)](https://doi.org/10.1016/0004-3702(90)90072-8) motivates selective search extension when a tactical position remains unsettled rather than extending every line to a fixed depth.

## Local prior work and novelty boundary

- EX-226 tested bingo-stratified hidden-rack sampling and was crushed.
- EX-231 extended after an actual sampled opponent bingo; its 1,200ms confirm was ambiguous. It did not search a line when a sampled refilled rack *could* bingo on the board after the opponent reply.
- EX-234 evaluated board-conditioned bingo probability; it did not use candidate-specific threat detection to choose a tactical search extension.
- EX-237 RAVE, EX-259 draw-conditioned rack proposals, and EX-260 UCB-V did not clear rung 13.

M-276 therefore proposes a different search trigger: after the simulated root play and opponent reply/refill, test the opponent's now-known sampled rack against the resulting board. If a legal seven-tile bingo is available, extend that rollout through our next move and the opponent's next reply. This tests whether the root move leaves a live bingo threat that a fixed two-ply line misses, and whether our intervening move can close it. The full rack is visible only inside a sampled legal world; no hidden information is exposed to the production player.

## Proposed preregistered package

One intervention: `predictive_bingo_threat_extension`, triggered only by a legal seven-tile opponent play available from the sampled opponent rack after its reply/refill. Extend at most once from depth 2 to depth 4. Recompute legal bingos after our intervening move; the opponent then selects its normal max-score legal response. Preserve the sampled world, legal transitions, root evaluator, and all non-triggered lines. No change to bingo prior, posterior likelihood, reward coefficient, root allocator, or champion default.

Use Rust, the fixed EX-259 draw-conditioned rack model, 128 particles, the fixed EX-222 likelihood, 12 root candidates and 48 requested trials. Both treatment and matched control get a 6,000ms decision cap; only treatment enables the tactical extension. The larger compute allowance is allowed by the post-EX-239 exploration policy and is matched across arms. Measure extension activation, extended trials, bingo availability before/after our intervening move, cap/fallback behavior, legal state transitions, per-decision compute, and particle completion. A 5-game screen is capped at 2 hours per arm; only if eligible, 20-game confirms run serially within a combined 4-hour cap. The standard EX-182 promotion court remains frozen.

## Risks and stopping rules

The main risks are expensive legal bingo generation, excessive extension frequency, and tactical lines that differ from live outcomes because of Macondo nondeterminism. Keep the extension to one cycle, cap total search time at 6,000ms, record incomplete/fallback trials, and require at least 90% full particle completion. Stop for correctness/fidelity failure, mean spread ≤−40, or score rate ≤.15 on the complete registered screen. A screen cannot clear a rung. No coefficient tuning or promotion-seed use follows these exploration panels.

## Provenance

The opponent-rack and move-threat motivation comes from Richards and Amir; selective tactical extension comes from Beal. The sampled-rack trigger, board-state timing, single extension cycle, and Mitsake integration are original. No upstream code, GPL source, or game data table is copied.
