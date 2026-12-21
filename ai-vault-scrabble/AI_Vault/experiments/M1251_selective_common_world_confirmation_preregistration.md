# M1251 selective common-world confirmation at the matched decision clock

## Reason for this fresh protocol

M1250's seedless smoke stopped because one no-change control fixture exceeded its 1,200 ms action-freeze cap during root generation; no official M1250 seed was invoked. M1251 keeps M1250's selective sampling method, work gates, match-point/spread thresholds, and 2,200 ms actor ceiling, while setting both action-freeze arms to the same 2,000 ms decision budget used by Macondo in the competitive panel. This is a new protocol with fresh smoke positions and a fresh official cohort, not a retune of M1250's failed smoke.

## Question and hypothesis

Does four common-world trials on all six roots plus one extra common trial on the top three roots improve complete-game match points over four independent trials per root under the matched 2,000 ms decision budget?

The treatment evaluates the same four common opponent racks against all six roots, ranks the roots by four-trial mean with original equity rank as the stable tie-break, then evaluates one fifth common rack only against the top three roots. The three refinements share that rack, for 27 total reply evaluations. Control remains four independent trials for each of six roots, 24 evaluations. Root pool, lexicon, utility, reply policy, exact-endgame settings, workers, and actor clocks are fixed.

Common random numbers induce covariance in candidate estimates. Ranking-and-selection methods can use that dependence when deciding where to allocate additional samples ([Görder and Kolonko, 2014](https://arxiv.org/abs/1410.6782)); M1251 tests whether this specific rule improves Scrabble decisions.

## Seedless smoke gate

Before official seed invocation, run once on 12 fresh deterministic four-ply Greedy positions from test seeds `12500112–12500123`. Use the exact six-root/four-base-trial settings and 2,000 ms decision budget. Compare four independent trials/root with the selective common-world treatment. Persist action notation, wall, legality, completed work, fallback, and deadline status; no complete games or outcomes. Require 12/12 legal actions, exactly 24/27 completed evaluations, zero fallbacks/overruns, and treatment/control search-wall geometric mean at most 1.05. Any smoke failure stops M1251 before official seed invocation; criteria will not be changed after this smoke.

## Fresh public-view cohort

Generate exactly 24 independent clusters, seeds `20302683–20302706`, with the current champion SearchAgent against Macondo Zig v1.0.8 `go auto`. Run 48 games as adjacent seat-swapped pairs, preserving initial racks and bag order. CPU only, one worker per engine, NWL23. Both actors get 2,000 ms per decision with cooperative Mitsake move generation and the existing 20 ms SIU stop reserve. Require all 48 terminal legal games, exact seed-pair mapping, and every decision at or below 2,200 ms. Stop and preserve artifacts on any error; never replay or replace a seed.

Keep W-D-L, spread, summaries, per-game stdout, and outcome-bearing progress sealed during collection. After the outcome-excluding generation audit passes, freeze the earliest SearchAgent `completed_decision` with `turn_index <= 3` per seed, ordered by lower `game_index` first. EX-043 actor identity is `agent_id == "search"`. Freeze the public view, six identical legal equity-ranked roots, actions, work counts, decision wall, and source/asset hashes before creating holdout worlds.

## Preholdout gates and holdout

Require 24 views; six identical legal roots per arm/view; 24 completed control and 27 treatment reply evaluations per view; no fallback/timeout; at least 12/24 changed actions; and treatment/control search-wall geometric mean at most 1.05. Any failed gate stops before holdout.

If these gates pass, create 32 independent hidden-rack/bag worlds per view, pair each world across the two frozen root actions, and continue both with the unchanged six-root/four-trial champion: 768 paired worlds / 1,536 complete games. Persist terminal results, charged decision wall, and public trace digest. Any timeout, illegal action, root mismatch, incomplete game, absent digest, or mapping error invalidates the screen; no replacements.

Advance only if mean paired match-point delta is at least +0.025, the 20,000-resample cluster-bootstrap two-sided 95% CI lower bound exceeds zero, and mean spread delta is nonnegative. Bootstrap seed `125103001`. Report W-D-L, match points, spread/cluster CI, game-total thinking time, completed work, action changes, and uncertainty. No champion default change; success permits only a separately preregistered external strength panel.

## Freeze and seed policy

Freeze the panel/runner, M1251 implementation, native extension, tests, NWL23 assets, Macondo Zig binary/data, and dependencies before invoking any official seed. Verify every `M1251_*` output path absent. Reserve `20302683–20302706` as `RESERVED_NOT_INVOKED`; mark `INVOKED_RETIRED` immediately before the first view-generation game. Mark `CONSUMED` only after generation, action freeze, all holdout games, independent audits, and summary pass. Any invoked failure permanently retires this block. No resumption or seed reuse.

Artifacts use prefix `M1251_*` under `ai-vault-scrabble/AI_Vault/experiments/`.
