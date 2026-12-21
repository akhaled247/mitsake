# M1250 selective common-world extra-trial confirmation

## Question and hypothesis

Does spending one extra shared-rack reply evaluation on only the three highest-mean roots, after four common-world trials on all six roots, improve complete-game match points over four independent trials per root under a fixed decision budget?

The registered treatment starts with four common opponent racks evaluated against all six roots (24 reply evaluations). It ranks roots by mean after those four trials, breaking ties by the original equity-ranked candidate order, then applies a fifth common rack to the top three roots only (27 total evaluations). The extra rack is identical for those three roots. Control remains four independent trials per root (24 evaluations). Root count, lexicon, utility, reply policy, exact-endgame settings, and decision clocks stay fixed.

The rationale is sequential ranking-and-selection with correlated observations: shared random inputs can reduce uncertainty in pairwise differences, and additional simulation effort can be concentrated on contenders. Prior work explicitly models dependence under common random numbers rather than assuming independent alternatives ([Görder and Kolonko, 2014](https://arxiv.org/abs/1410.6782)). That literature motivates the allocation design but is not evidence of Scrabble strength.

## Fresh public-view cohort

Generate exactly 24 independent clusters, seeds `20302659–20302682`, with the current champion SearchAgent against Macondo Zig v1.0.8 `go auto`. Run 48 games as adjacent seat-swapped pairs, preserving initial racks and bag order. CPU only, one worker per engine, NWL23. Both actors receive 2,000 ms per decision, with cooperative Mitsake move generation and the existing 20 ms SIU stop reserve. Require all 48 terminal legal games, exact seed-pair mapping, and every decision within 2,200 ms. Stop and preserve artifacts on any error; never replay or replace a seed.

Do not inspect W-D-L, spread, panel summaries, per-game stdout, or outcome-bearing progress during collection. After the outcome-excluding generation audit passes, freeze the earliest SearchAgent `completed_decision` with `turn_index <= 3` for each seed, ordered by lower `game_index` first. EX-043 identifies the actor with `agent_id == "search"`. Freeze the public view, six identical legal equity-ranked roots, actions, work counts, search wall, and source/asset hashes before any holdout worlds are created.

## Preholdout gates and holdout

Require 24 frozen views; six identical legal roots for each arm/view; 24 completed control evaluations and 27 treatment evaluations per view; no fallback or timeout; at least 12/24 changed actions; and treatment/control search-wall geometric mean at most 1.05. Any failed gate stops before holdout. Criteria do not change after observing action or timing results.

If all preholdout gates pass, create 32 independent hidden-rack/bag worlds per view, pair each world across the two root actions, and continue each with the unchanged six-root/four-trial champion. Persist terminal results, charged decision wall, and public trace digest: 768 paired worlds / 1,536 complete games. Invalid action, timeout, root mismatch, incomplete game, absent digest, or seed/world mapping error invalidates the screen; no replacement worlds.

Advance only if mean paired match-point delta is at least +0.025, the 20,000-resample cluster-bootstrap two-sided 95% CI lower bound is above zero, and mean spread delta is nonnegative. Bootstrap seed is `125003001`. Report W-D-L, match points, spread and cluster interval, per-arm and game-total thinking time, completed work, action changes, and uncertainty. No champion default change; a pass permits only a separately preregistered external strength panel.

Before invoking the official cohort, run one diagnostic smoke on 12 four-ply Greedy positions generated from deterministic test seeds `12500100–12500111`. Compare four independent trials/root against the selective treatment using the same root width, clocks, lexicon, and engine settings as the action freeze. Persist each arm's wall, action identity, legality, completed work, fallback, and deadline status; do not play games or inspect outcomes. Require 12/12 legal actions, exactly 24/27 completed root evaluations per arm, zero fallbacks/overruns, and treatment/control search-wall geometric mean at most 1.05. A smoke failure blocks the official seed invocation and is resolved before a new preregistered route.

## Freeze and seed policy

Freeze the M1250 panel/runner, selective-trial implementation, native extension, relevant tests, NWL23 assets, Macondo Zig binary/data, and dependencies before invoking any seed. Verify every `M1250_*` output path absent. Reserve the block `20302659–20302682` as `RESERVED_NOT_INVOKED`; mark it `INVOKED_RETIRED` immediately before the first view-generation game. Mark `CONSUMED` only after generation, action freeze, all 1,536 holdout games, independent audits, and summary pass. Any failure permanently retires the block. Do not resume or reuse it.

Artifacts use prefix `M1250_*` under `ai-vault-scrabble/AI_Vault/experiments/`.
