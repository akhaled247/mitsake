# M916 preregistration: adaptive six-ply late-game screen

**Status:** protocol frozen before fresh outcomes; exploratory only. No ladder, champion, or default promotion is permitted from M916.

## Question

Does Mitsake's existing opt-in adaptive depth-six continuation for 9–14 unseen tiles improve early-screen results against pinned Macondo SIMMING over fixed depth two, at equal Mitsake settings and worker count? Macondo v0.13.9 `ai/bot/elite.go` uses phase-dependent continuation depth and `Stop99`; its default continuation is based on unseen count up through 14. Mitsake's six-ply treatment is a selective, bounded approximation, not a port or parity claim. No Macondo code is copied.

M915 was stopped before outcome inspection when its integrity predicate expected the wrong panel label for the Macondo agent. This corrected fresh protocol checks `agent_a="search"`, `agent_b="macondo"`, and `opponent_bot="macondo-simming"` as distinct metadata fields. All M915 seeds are retired and no M915 outcome was analyzed.

## Frozen arms

- Control: Rust depth two everywhere.
- Treatment: same Rust configuration, except depth six when `9 <= bag_count + opponent_rack_size <= 14`, depth two otherwise.
- Both: NWL23 (196,601 words), WESPA standard rules/double going-out adjustment; pinned Macondo v0.13.9 SIMMING_BOT; four Mitsake search workers and four Macondo simulation threads; 12 `equity_score_union` width per ranking (maximum 24 roots); eight uniform root trials; max-score reply; legacy rollout utility/transition; uniform rack model/allocation; exact endgame threshold six; 6,000ms rollout cap; no total-decision deadline. Same cloud instance, binaries, panel harness, helper settings and environment.
- Five fresh paired seed clusters, one complete game per arm and cluster (five games/arm; ten games total). The same seed, search seat and initial tile deal are used in each pair; arm execution order alternates by seed. This screen does not seat-swap. Confirmation, if justified, will use fresh seeds and seat swaps.

## Outcomes and frozen decisions

Seed-cluster paired game spread is the unit for the treatment-minus-control mean and two-sided 95% Student-t interval. Report arm absolute spread and score rate; paired/geometric thinking wall-time ratio with one-sided 95% t upper bound on log ratios; per-game and per-decision wall distributions; Mitsake process CPU; Macondo helper wall and CPU; full-game wall; depth activation, complete/fallback trials, cap hits; W-D-L; and all integrity checks. The same initial state and first root-list parity are checked per cluster. Divergent trajectories are not treated as equal draw streams.

This five-game screen is only a feasibility/harm screen. A treatment with mean spread <= -40 or score rate <= .15 is stopped as crushed. A screen that is not crushed and passes integrity may justify a separately preregistered 20-game exploration confirmation (ten games per arm, seat-swapped clusters), capped at four hours combined. There is no strength-superiority or efficiency claim from M916; do not tune confirmation from its outcomes. Formal EX-182 promotion criteria remain distinct.

Stop after the first runtime or integrity failure. No retry, replacement, seed pooling, or outcome analysis of incomplete collection. The progress log contains integrity metadata only; panel outcomes are analyzed only after all five clusters pass. Maximum one hour per game-arm invocation and two hours total. A capped/incomplete panel has no strategic inference.

## Seed authority and reproducibility

Fresh seeds **20297701–20297705** are reserved here and are not used by M912–M914. Before any game, record source/native/helper/lexicon hashes and cloud hardware, run focused legality/depth-dispatch checks, release build, exact CLI preflight and the existing six-position seedless depth-dispatch pilot. Freeze analysis code before collection. Preserve all raw panels, turns, process records and helper traces. No NWL23 asset is copied outside the authorized local repository scope.

