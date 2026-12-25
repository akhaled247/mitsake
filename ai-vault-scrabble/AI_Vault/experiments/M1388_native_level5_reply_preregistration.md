# M1388 preregistration — native shortlist for LEVEL5 reply choice

## Hypothesis

M1386 predicts Macondo reply choices with an equity-top-three 0.5/0.3/0.2 mixture far better than max-score, but the Python implementation exceeds a fair per-decision clock. A native top-32 equity shortlist, re-ranked by the existing Python equity/score/tie key, should preserve the selected LEVEL5 reply and make the D1 6x4 policy usable within the 2,000 ms clock.

## Implementation and correctness

Change only the `level5_mix` reply-generation hot path. For each sampled opponent rack, call the existing Rust `native_topk_static_equity(k=32)`, re-score/re-rank those candidates using the exact existing Python `equity`, score, and `tie_key` expression, then preserve `_level5_mix_pick`. If the third-ranked candidate is tied in equity with the 32nd candidate, fall back to full Python generation and sorting; this prevents a truncated tie from changing the top-three policy. Keep the existing full path as an explicit reference fallback.

On all six top-level roots x four paired sampled racks for the smoke root and eight held-out roots, compare optimized top-three identities to a full Python generation/ranking oracle. Require exact ordered top-three parity for all checked reply states, legal root choices, completed 24 trials, and per-arm p95 <=2,000 ms/max <=2,050 ms before terminal outcomes. If exact parity fails, stop and fix/reject without opening outcomes. If no root action changes across eight roots, stop without terminal evaluation.

## Terminal screen

Use the exact eight M1387 roots whose actions were never evaluated; retain its reserved smoke cluster as excluded. Compare frozen champion `reply_eval=max_score` against accelerated `reply_eval=level5_mix`, with identical depth-1, equity top-six, six candidates, four trials, score-sacrifice guard, per-root seed, and 1,800 ms rollout cap. Lock all actions before worlds. Four same-world terminal continuations/root use M1378 static-equity rank-one continuation. Primary is candidate-minus-control match points/root with 20,000 cluster bootstrap resamples. Advance only for mean >=+0.02/root and 95% cluster CI lower >0, plus correctness and clock gates. A pass permits only a separately registered fresh-seed serious-opponent match; no default change.

Engine seeds 138810001-138810008; world seeds 138820000-138820031; bootstrap seed 138830001. No official match seeds. Never serialize hidden racks/bag assignments. Do not alter criteria after results.
