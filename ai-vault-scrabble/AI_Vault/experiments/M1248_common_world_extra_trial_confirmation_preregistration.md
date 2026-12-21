# M1248 common-world extra-trial confirmation

Prospectively registered as a fresh confirmation after M1247 stopped before action selection because its archived-trace selector expected a field absent from EX-043 turn telemetry. M1247 outcomes remain unopened and excluded. This protocol keeps M1247's hypothesis and thresholds unchanged; M1248 uses new seed clusters and a selector based on `agent_id == "search"` without the inapplicable archived `arm` field.

## Question and hypothesis

Does the direct native common-world depth-one sampler, spending its measured time savings on one extra trial per root, improve complete-game match points over four independent trials per root under the same fixed decision budget?

The motivating independent pilot M1125 changed 4/8 actions and measured paired match-point delta +0.02246 (cluster-bootstrap 95% CI [+0.00195,+0.04980]) and mean spread delta +3.58 (CI [−1.17,+9.43]); it missed the preregistered +0.025 advancement bar. M1248 uses none of M1125's or M1247's seeds, views, actions, or holdout worlds. M1247 had no action or holdout results and contributes no outcomes.

## Fresh public-view cohort

Generate 24 independent clusters, exactly seeds `20302635–20302658`, with current champion SearchAgent against Macondo Zig v1.0.8 `go auto`; run 48 games as adjacent seat-swapped pairs, preserving initial racks and bag order. CPU only, one worker per engine, NWL23. Both actors receive 2,000 ms decisions with cooperative SearchAgent move generation and the existing 20 ms SIU stop reserve. Require all 48 terminal legal games, exact seed-pair mapping, and every decision at or below 2,200 ms. Stop and preserve artifacts on any error; never replay or replace a seed.

Do not inspect W-D-L, spread, summaries, or per-game stdout during collection. From the durable turn stream choose the earliest SearchAgent `completed_decision` with `turn_index <= 3` for each seed, ordered by lower `game_index` first. EX-043 marks the actor with `agent_id == "search"`; do not require an `arm` property. Freeze one public view per seed, six native equity-ranked legal roots, each arm's selected action and completed work, wall times, and source/asset hashes before creating any holdout world. Public view may contain the acting player's rack and unseen tile multiset but no opponent rack or future state.

## Action comparison and holdout

On every frozen view compare six roots and four independent trials per root against the same six roots and five common-world trials per root. One worker, 1,200 ms end-to-end root-decision deadline, same lexicon, utility, reply evaluation, exact-endgame settings, and candidate identities; only the registered `pair_trial_samples=True` common-world arm differs. Do not change other source or parameters after freeze.

After freezing all 24 actions, create 32 independent hidden-rack/bag worlds per view, pair each world across the two root actions, and finish both games with the unchanged six-root/four-trial champion continuation. Persist terminal results, charged decision wall, and public trace digest: 768 paired worlds / 1,536 complete games. Any timeout, fallback, illegal action, root mismatch, incomplete game, absent digest, or seed/world mapping error invalidates the screen. No replacements.

## Fixed gates

Before holdout require 24 views, six identical legal roots per arm/view, 24 completed control and 30 completed treatment trials per view, no fallback/timeout, at least 12/24 changed actions, and common-world/independent search-wall geometric mean ratio at most 1.05.

Advance only when all integrity checks pass, mean paired match-point delta is at least +0.025, the 20,000-resample cluster-bootstrap two-sided 95% CI lower bound is above zero, and mean spread delta is nonnegative. Bootstrap seed `124803001`. Report arm W-D-L, match points, spread and cluster interval, search and full-game wall distributions, completed work, action changes, and uncertainty. This development screen cannot promote a champion default; a pass only permits a separately preregistered external strength panel. Do not change criteria after results.

## Freeze, seed, and failure policy

Freeze panel, M1248 runner, common-world implementation, native extension, tests, NWL23 lexicon, Macondo Zig binary/data, and local dependencies before seed invocation. Verify every M1248 output path absent. Reserve `20302635–20302658` as `RESERVED_NOT_INVOKED`; immediately before the first game mark the block `INVOKED_RETIRED`. Mark `CONSUMED` only after all 48 generation games, action freeze, 1,536 holdout games, independent audits, and summary pass. Any failure leaves the block permanently retired. Never resume or reuse it.

View generation and holdout are separate durable stages. If SIU misses its registered response clock/grace, preserve the error and make no strength inference. Until generation and holdout audits pass, status checks may report process state, counts, and error types only. Do not inspect outcome-bearing panel JSON, per-game stdout, turn outcomes, or summaries.

Artifacts use prefix `M1248_*` under `ai-vault-scrabble/AI_Vault/experiments/`.
