# M1340 preregistration — completed exact incumbent with W/D/L censor bounds

## Question and cohort

Does the existing threshold-8 exact search with completed-root-action preservation recover terminal match points over the current threshold-6 champion on fresh bag-empty public states with 7–8 total rack tiles? This directly tests the activated M1337 policy package using a cheaper W/D/L reference, and does not reopen or pool M1337 values.

Generate deterministic max-score self-play games with seeds 13400001–13400128 using local NWL23. For each seed, take the first player-0 public state with bag count zero and 7–8 total rack tiles. Select the first 24 eligible roots in ascending seed order; require at least 20, otherwise report feasibility only and make no value claim. Each seed is one independent root cluster. Selection uses public eligibility only, not actions, proof completion, or outcomes. All roots are newly generated and disjoint from M1332/M1336/M1337.

## Arms and matched decision clock

- Champion: Rust SearchAgent, 6 candidates × 4 trials, depth 1, exact threshold 6, current score guard.
- Candidate: identical SearchAgent settings, exact threshold 8, with `exact_endgame_keep_completed_action=True`.

Both use the same root seed, 2,000 ms decision ceiling, 20 ms reserve, cooperative move-generation deadline and pinned local engine/lexicon. Record action, exact completion, fallback, completed-root incumbents, nodes, native time and full decision wall. No defaults or thresholds are changed.

## Independent fixed-action W/D/L certificates

On each changed root, apply each arm's selected action separately to the same reconstructed bag-empty public state. Prove the resulting fixed-state W/D/L category using existing native `prove_endgame_outcome_bounded`, root player perspective, threshold 8, and a 10,000 ms cap per distinct action. Settle immediate terminal states directly under existing WESPA rules. Identical selected actions have exact paired delta zero and need no proof. A completed certificate maps to MP [1,1], [0.5,0.5], or [0,0]. Every timeout or incomplete proof stays [0,1]. For candidate minus champion use [candidate.lower − champion.upper, candidate.upper − champion.lower]. Keep every root, including unchanged and unresolved roots, in the denominator.

For population uncertainty, resample independent seed clusters 20,000 times (seed 13400101), bootstrapping the per-root lower endpoints and upper endpoints separately. Report the conservative bootstrap interval formed from the 2.5th percentile of lower-endpoint means and the 97.5th percentile of upper-endpoint means. Do not impute a timeout or use partial spread as a category.

## Advance rule

Advance only if at least 20 roots are available, the candidate changes at least 4 actions, at least one changed action has a strictly proven positive W/D/L transition, and the conservative cluster interval lower endpoint for all-root candidate-minus-champion MP is above zero. Also report proven harmful transitions, all timeouts, actual decision times, and completion counts. If unresolved pairs keep the lower bound at or below zero, close without further exact-spread work or strength inference. A pass only justifies a fresh registered Macondo comparison with unchanged fair-clock/adoption gates.

## Integrity

Freeze runner, this preregistration, relevant engine sources, native extension, and local lexicon before execution. Store only action hashes and numeric records; no racks, boards, words, or move identities. The development seeds are not official match seeds. No M1337 terminal values or outcome fields are read.
