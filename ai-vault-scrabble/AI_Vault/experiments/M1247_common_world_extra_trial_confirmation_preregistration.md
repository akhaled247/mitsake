# M1247 common-world extra-trial confirmation

Registered before implementation changes, source freeze, seed invocation, view inspection, action selection, or holdout generation. This is a development screen for actual complete-game decisions; it cannot change champion defaults. M1125 is a pilot only and its views/worlds are excluded from M1247.

## Question and falsifiable hypothesis

Does the direct native common-world depth-one sampler, spending its measured time savings on one extra trial per root, improve complete-game match points over four independent trials per root under the same fixed decision budget?

M1124 measured equal-work search-wall geomean 0.8104 on eight views. M1125 then changed 4/8 actions, had common/independent search-wall ratio 0.8583, paired match-point delta +0.02246 with cluster-bootstrap 95% CI [+0.00195,+0.04980], and spread delta +3.58 with CI [−1.17,+9.43]. It missed the registered +0.025 match-point bar. This motivates a fresh confirmatory cohort; none of those clusters, actions, worlds, or outcomes are reused. The hypothesis is rejected if the new cohort fails any pre-holdout or full-game gate below.

## Fresh public-view cohort

Generate 24 independent seed clusters, exactly `20302611–20302634`, using the current champion SearchAgent against Macondo Zig v1.0.8 `go auto`. Run two seat-swapped games per seed (48 games total), preserving initial agent racks and bag order across each pair. CPU only; one SearchAgent worker and one Macondo worker; NWL23. Both engines receive equal 2,000 ms actor-wall decisions, with cooperative SearchAgent move generation and the existing 20 ms SIU stop reserve. A generation run is intact only if all 48 games are terminal, legal, and mapped to the 24 exact seed pairs, with all decisions at or below 2,200 ms. Stop on the first error; preserve artifacts, retire the whole block, and do not replace a seed.

Do not inspect game W-D-L, spread, summaries, or per-game stdout during view collection. From the durable turn stream, select the earliest chronological SearchAgent `completed_decision` with `turn_index <= 3` for each seed cluster, using the lower `game_index` if both seat-swapped games qualify. Freeze exactly one public view per cluster, its six native equity-ranked legal root actions, both selected actions, completed trial counts, wall times, and source/asset hashes before generating any holdout world. No hidden rack or future state may enter the frozen view.

## Frozen action comparison and complete-game holdout

On each of the 24 frozen views, compare the current native depth-one search with six roots and four independent trials per root against the same six roots and five common-world trials per root. Both use the existing direct native `pair_trial_samples=True` path only for the common-world arm, one worker, 1,200 ms end-to-end root-decision deadline, same lexicon, utility, reply evaluation, exact-endgame settings, and candidate identities. No other parameter or source change is allowed after the source freeze.

After all 24 actions are frozen, generate 32 independent hidden rack/bag worlds per view. Pair each world across the two selected root actions and finish both games with the same unchanged six-root/four-trial champion continuation. Persist each terminal result, charged decision wall, and public trace digest. The holdout comprises 768 paired worlds / 1,536 complete games. A timeout, fallback, illegal action, root mismatch, incomplete game, missing trace digest, or seed/world mapping error invalidates the screen. Do not replace any view or world.

## Gates

Before holdout, require all 24 views, exactly six identical legal roots per arm/view, 24 completed control trials and 30 completed treatment trials per view, no fallback/timeout, at least 12/24 changed selected actions, and common-world/independent search-wall geometric mean ratio at most 1.05.

Advance only if every integrity gate passes, mean paired match-point delta (win 1, draw 0.5, loss 0) is at least +0.025, the 20,000-resample cluster-bootstrap two-sided 95% interval lower bound is above zero, and mean spread delta is nonnegative. Bootstrap seed: `124703001`. Report absolute arm W-D-L/match points, spread and its cluster interval, search and full-game wall distributions, completed work, action changes, and uncertainty. These are development-screen criteria only. A pass authorizes a separately preregistered external strength panel; it does not authorize promotion. No post-result gate changes.

## Integrity, seeds, and failure disposition

Freeze the panel, M1247 runner, common-world implementation, native extension, tests, lexicon, Macondo Zig binary/data, and local runtime dependencies before invoking any seed. Verify all output paths are absent. Reserve `20302611–20302634` as `RESERVED_NOT_INVOKED`, then mark it `INVOKED_RETIRED` immediately before the first view-generation game. Mark it `CONSUMED` only after all 48 view-generation games, the frozen action manifest, all 1,536 holdout games, independent audit, and summary succeed. Any failure or interruption leaves it `INVOKED_RETIRED` permanently. Never resume, replay, overwrite, or substitute seeds.

The view-generation panel and holdout summary are separate durable stages. If SIU fails to return a move within the registered clock/grace, terminate the run, retain the error record, and make no strength inference; no game/turn retry is allowed. Until both view-generation integrity and the independent holdout audit pass, status checks may report only durable record counts, error types, runner stages, and process liveness. Do not print or inspect outcome-bearing panel JSON, per-game stdout, turn outcomes, or summary fields.

Artifacts are rooted at `M1247_*` in this directory. Source freeze, seed registration, and output-collision preflight are required before invocation.
