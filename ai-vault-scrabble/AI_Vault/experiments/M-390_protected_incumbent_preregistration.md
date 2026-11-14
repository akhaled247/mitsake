# M-390 ? protected incumbent with bounded challenger scouting

## Hypothesis

M-389 did not show that splitting a fixed 96-call budget across 48 moves improves regret. Its wide arm observed higher regret, with an inconclusive interval; the noisy 48-way holdout oracle was outside the 12-move core on only a small fraction of roots. M-390 tests a different allocation: preserve a best-so-far incumbent from the 12 core moves while sampling a small, predeclared challenger set just outside the cutoff. This draws on the protected-incumbent hypothesis retained as HY-M383C, adapted to equal-budget paired evaluation.

## Frozen procedure

Use the same first 40 eligible M-386 public roots in frozen order and only the public trace plus M-310 integrity audit. Build the first 48 `equity_score_union` candidates. Core is ranks 1?12; challengers are ranks 13?20. Compare two methods, both exactly 96 calls: the narrow12 paired-sequential baseline with `(12,6,3,2)` active and `(2,4,8,12)` rounds; and protected scouting as follows:

1. Give each of 12 core moves four paired-world samples (48 calls); retain the best core move as protected incumbent.
2. Give each of eight challengers three paired-world samples (24 calls); retain the best three challengers.
3. Evaluate the incumbent and three challengers on six new shared worlds (24 calls), selecting by final-stage means. The incumbent is guaranteed a finalist place.

Score all 48 candidates on a separate 64-world shared holdout. Primary is protected minus narrow mean simple regret against the same finite 48-candidate holdout oracle. Bootstrap roots 10,000 times, seed `3900001`. Signal rule: mean ? ?1 and the 95% upper endpoint < 0.

## Integrity and limits

Require 30 complete roots; root cap 120 seconds and whole-run cap two hours. No retries/replacements. Require exact 96 calls/arm, 64 holdout worlds, finite values, exact Python/Rust candidate order, 48 unique legal moves, independent discovery/holdout streams, and frozen input hashes. Timeouts remain recorded.

No panel results, game outcomes, opponent hidden racks, future draws, or M-389 results are inputs. M-386 public roots are reused development states. The 64-world holdout has limited precision, and the finite 48-candidate oracle is not a game-theoretic truth. This cannot establish playing strength; a positive result requires fresh-position confirmation and then a separate online screen. No seeds/default/champion/EX-182 changes.

## Freeze

Freeze the runner, tests, M-388 helper and native evaluator sources, NWL23, release extension, exact trace/audit hashes, and this protocol before evaluator calls.
