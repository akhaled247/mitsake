# M1231 preregistration: common-world value of MAGPIE's skipped bingoes

## Question and falsifiable hypothesis

On the M1089 MAGPIE panel, when MAGPIE played a non-bingo despite having a legal bingo, did that logged play have higher one-reply public-information utility than the highest-immediate-score legal bingo after averaging over the same hidden opponent-rack worlds?

The descriptive hypothesis is that some non-bingo choices in MAGPIE-loss games were justified by leave or reply safety: their mean one-reply utility advantage over the best-scoring bingo is positive. Evidence against it is a negative advantage with the cluster-bootstrap 95% CI wholly below zero. A CI spanning zero is inconclusive. This is a retrospective action-value diagnostic, not a causal test of the game outcome.

## Frozen cohort

- Input: `M1089_magpie_progress.jsonl`, SHA-256 recorded by the runner.
- Lexicon: repository local `mitsake/lexicons/nwl23.txt`; runner records its SHA-256. No external or cloud data.
- Include every `completed_decision` whose actor is MAGPIE, phase is early (`bag_count > 45`) or middle (`20 < bag_count <= 45`), whose exact legal move set contains at least one bingo, and whose logged action is a legal non-bingo **play**.
- Join game outcome by `(source_seed, magpie_seat)`. The expected cohort is 40 decisions (M1230 counts: 3 early MAGPIE-win, 18 early MAGPIE-loss, 3 middle win, 16 middle loss). If the runner selects a different count or any identity/action fails legality, stop with no aggregate inference and preserve partial output.
- Treatment is the logged non-bingo play. Control is the legal bingo with highest immediate score; native generator order breaks exact score ties. The same fixed root pair is used for every world at that position.

## World construction and utility

- Use 64 deterministic worlds per position, sampled without replacement for the hidden opponent rack from the actor's public `unseen` multiset and `opponent_rack_size` using `agents._sample_tiles`.
- For each position/world, evaluate treatment and control on the **same sampled rack** (common random numbers). Derive a domain-separated deterministic world seed from `M1231`, source seed, MAGPIE seat, turn index, and world index. Do not persist sampled racks, boards, or move identities.
- Use the existing `_rollout_trial_value` with `reply_eval="max_score"`, `rollout_utility="legacy"`, and exact `_board_after`. Its one-reply utility is root score minus the opponent's maximum legal reply score plus local leave value. It omits longer continuation and is only a discriminating diagnostic proxy.
- Position effect is mean `(logged non-bingo utility - best-score bingo utility)` over 64 paired worlds. Primary aggregate is the equal-position mean across the fixed cohort. Report early/middle means and rates separately; do not reweight by game outcome.
- Uncertainty: 20,000 bootstrap resamples of the 40 independent M1089 source-seed clusters, retaining both seat-swapped games when present. Bootstrap position effects, not individual worlds.

## Interpretation limits and decision

A positive lower 95% CI supports the narrow hypothesis that the logged skips had higher one-reply proxy value on these fixed positions. A negative upper CI supports the opposite proxy ordering; otherwise inconclusive. None of these outcomes establishes actual game win probability, a MAGPIE policy defect, Mitsake strength, or a production improvement. The fixed best-score bingo may not be the best bingo by equity; the rollout omits deeper play and uses a fixed maximum-score reply. No source/default change or seed registry mutation is allowed under this diagnostic.

Preserve results, partial output, runtime, exact source/lexicon hashes, cohort counts, and all unchanged limits. No thresholds or cohort rules may be changed after seeing values.

## Durable run and recovery

Write one aggregate progress row after each completed position and flush it. A resumed runner may reuse only complete rows whose experiment ID, input hashes, selected position hash, world count, and preregistration hash match exactly; it must recompute missing positions using the same domain-separated worlds. Preserve any incompatible or malformed progress as an integrity-stop artifact and make no aggregate claim from it. Do not overwrite existing outputs.
