# M1325 — conditional leave evaluator terminal-value pilot

## Question

Does the M1324 board-centered conditional maximum-score census improve root-action terminal value over Mitsake's checked-in portable leave fallback on fresh public positions? This is a local development pilot, not an external-engine strength result.

## Frozen estimator

On 12 new public boards from native max-score self-play, draw 5,000 independent seven-tile racks per board from the physical tile pool after removing board tiles. Train only from those 60,000 racks. For each rack, call native maximum legal score and enumerate retained submultisets of sizes 1–5. For leave `L`, use the board-centered score mean weighted by `prod_t C(count_R(t), count_L(t))`. Use this census value only when `L` has at least 20 independent sampled full racks containing it; otherwise use the existing checked-in portable leave fallback exactly. Candidate move value is immediate score plus this leave value. The baseline is immediate score plus the same portable fallback on every leave. Select among the complete native legal move set using the existing score and `tie_key` tie order. Do not read KLV2 values or fit any data from evaluation roots or terminal outcomes.

## Disjoint evaluation and stop gate

- Training board seeds: `13250001–13250012`; rack sample seed: `13250210`.
- Evaluation root seeds: `13251001–13251016`. In each fresh max-score self-play game, use the first player-0 public decision with bag count 20–45 and at least 10 board tiles. Keep the actual actor rack and public unseen multiset only for action selection and valid hidden-world sampling. Do not select roots based on candidate activation.
- Freeze and record all 16 root actions. If fewer than 4/16 candidate actions differ from the portable baseline, stop before terminal rollouts.
- Otherwise, for every changed root draw four independent hidden rack/bag assignments from the public unseen multiset without replacement. Pair candidate and baseline actions on each identical world, and evaluate both with `max_score` and `depth1_search` continuations. Replay-check every terminal trace and tile transition. No actual hidden rack or future bag is used.

## Decision rule

The pilot has a local value signal only if all replay checks pass, at least 4 roots activate, the equal-weight two-policy mean paired terminal match-point delta is positive, each continuation-policy mean is nonnegative, and the root-cluster 95% bootstrap lower bound for the combined delta is above zero. Otherwise close with no candidate. No threshold, support floor, root cohort, policy, or analysis change follows outcomes. A pass authorizes independent confirmation only; it does not authorize a champion default or external strength claim.

## Integrity and artifacts

No official match seeds are used. Keep training values, leave keys, board words, rack identities, and raw terminal traces out of committed artifacts. Persist only code/configuration hashes, aggregate counts, replay status, paired W/D/L and spread summaries, and uncertainty. All NWL23-derived values stay local.

## Rationale

M1324 validated the physical-subrack weighting but showed sparse support beyond short leaves (median support 4 for four-tile leaves and 1 for five-tile leaves). M1318 rejected direct current-KLV2 substitution for the weak fallback because terminal-value signs differed by continuation policy. M1325 tests a materially different, original board-centered conditional evaluator, with a fixed support floor and portable fallback. MAGPIE's leave census and Woogles' rack-evaluation back-propagation motivate this method; neither validates its transfer to Mitsake.
