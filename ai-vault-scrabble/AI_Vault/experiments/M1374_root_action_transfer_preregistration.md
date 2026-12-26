# M1374 — frozen WDL afterstate action transfer

Registered before smoke, pilot, or main seed invocation. This is a local root-action development screen, not a competitive match, production integration, or champion-adoption test.

## Question

Does the frozen M1373 outcome-conditioned WDL value model select better root actions than the unchanged M1122 policy from the same legal candidate pool, when each root action is evaluated by paired terminal continuations under the unchanged M1122 policy?

## Frozen model and policy

- Use only the frozen M1373 `candidate.pt` model and its exact feature pipeline. Verify the M1373 recorded SHA-256 before each run. No training, calibration, or threshold tuning.
- At each root, call the frozen M1122 native static-equity generator with `k=8`; use the first `k_style` candidates where the M1122 per-game style selects `k_style` from 2, 4, or 8.
- Baseline chooses the unchanged M1122 root action using its fixed per-game style and deterministic RNG.
- Candidate evaluates each pool action by forming its post-action state, sampling eight common refill-rack worlds from the public unseen-tile multiset, running the frozen model on each post-action state, and averaging actor-relative `P(win) + 0.5*P(draw)`. The highest estimate wins; ties preserve the original M1122 static-equity order.
- The candidate sees only the public board, acting rack, scores, bag count, lexicon legality, and model features. It must not read the hidden opponent rack, hidden bag order, terminal result, or future moves. Simulation branches may use the game engine's private state only after both root actions are locked.
- Root is the first eligible decision in plies 12–32 with bag count at least 12 and at least two legal plays. One root maximum per game seed. Candidate and baseline support is identical.

## Seed blocks

- Activation smoke: seed `137419999`.
- Outcome-blind feasibility pilot: seeds `137410000`–`137410023` (24 games).
- Paired terminal confirmation: seeds `137420000`–`137420095` (96 games), invoked only if the pilot passes.
- Blocks are disjoint from M1373 and one another. They are local development game seeds, not official benchmark seeds. No benchmark seed registry row is consumed. The seed-to-style mapping is `(seed - block_start) mod 3`.

## Pilot gate

The pilot records root eligibility, legal-choice validity, action-change rate, and full candidate-decision wall latency. It opens no terminal outcomes and does not continue any root branch.

Advance to the 96-root screen only if at least 20 pilot roots are eligible, at least 2 of 24 candidate choices differ from baseline, every choice is legal, p95 candidate decision latency is at most 2,000 ms, and maximum latency is at most 2,050 ms. Any model/hash, feature, privacy, or legality audit failure stops the experiment.

## Paired terminal continuation

For each eligible confirmation root, lock both root actions before continuation. Fork the exact same simulator state into baseline and candidate branches, apply the respective root actions, and finish both games with the unchanged M1122 continuation policy and the same continuation RNG stream. The root decision itself is public-information only; hidden tiles are available only to the simulator after choice lock. A no-change root contributes a zero paired difference.

Primary outcome is paired match-point delta from the root actor's perspective, candidate minus baseline (`1` win, `0.5` draw, `0` loss), averaged across root seed clusters. Supporting outcome is paired terminal spread delta. Use a 20,000-replicate percentile bootstrap over root clusters with analysis seed `137430001`.

## Advance rule and limits

Advance only if at least 80 of 96 roots are eligible, at least 5% of eligible roots change action, all candidate actions are legal, candidate decision p95 is at most 2,000 ms with no decision above 2,050 ms, and mean paired match-point delta is at least `+0.05` per root with a 95% interval lower bound greater than zero. Report every eligible root, changed-action count, terminal outcomes, spread, and latency. Missing roots remain disclosed; no post-result exclusions.

A pass permits a separately registered comparison against the current serious external opponent under matched rules and fair game-total CPU budgets. It does not establish strength, justify production integration, or authorize a champion-default change. A miss closes this model-policy package. Local NWL23 material remains in the repository and is never sent to OpenCode or other external services.
