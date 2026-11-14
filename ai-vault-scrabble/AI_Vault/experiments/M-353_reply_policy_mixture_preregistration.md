# M-353: Public-rack reply-policy mixture screen — preregistration

**Date:** 2026-11-07. **Scope:** offline held-out action-likelihood test using M-352 only. No engine integration, strength claim, seed use, or default change.

## Hypothesis

Macondo's observed replies may reflect a stable mixture of static-equity-sensitive and immediate-score-sensitive choices. A convex mixture of the two frozen choice kernels will improve held-out public-only reply log likelihood over the M-314 equity-softmax baseline, because the two components can explain behavior that neither max-score nor static equity alone captures. This predicts a positive held-out log-likelihood delta in most held-out games without selecting mixture weight on held-out rows.

## Frozen data, partition, and integrity boundary

- Input: `traces/M-352_live_collection_replacement_20266279.jsonl`, replacement games on seeds `20266279-20266298` only.
- Held-out game seeds fixed now: `20266279`, `20266280`, `20266283`, `20266286`, `20266290` (five games; seat split 2/3). The other fifteen seeds are training-only.
- The split is by complete seed/game, never by turn. No M-310, M-314, M-350, M-301, or other game rows enter the likelihood or fitting.
- Eligible reply definition matches M-314: a Macondo play immediately after a Mitsake search turn and followed by a Mitsake search turn that supplies its own acting rack. Non-play and terminal/no-following-rack rows are excluded and enumerated before likelihood scoring.
- Do not read or infer Macondo's rack. Derive the public unseen pool from the board and the following Mitsake acting rack; condition simulated Macondo racks on the publicly observed played tile multiset.
- Use 16 deterministic public-consistent conditional rack worlds per eligible reply, sampled without replacement by the M353-specific `sha256("M353:<seed>:<turn>")` seed stream. Multiply mean conditional action probability by the exact multivariate hypergeometric mass of the observed played-tile multiset.

## Policies and fit

For a hypothesized rack `r`, legal action set `A`, move score `s(a)`, and frozen static equity `e(a)`, define full-legal-set softmax kernels:

`p_eq(a|r) = softmax(e(a) / 3)`

`p_score(a|r) = softmax(s(a) / 3)`

and mixture `p_lambda(a|r) = lambda * p_eq(a|r) + (1-lambda) * p_score(a|r)`.

The M-314 comparator is fixed `lambda=1`; no temperature refit. Fit one global `lambda` on the 15 training games by maximizing summed public-marginalized log likelihood over the fixed grid `{0.00, 0.05, ..., 1.00}`. Deterministic ties choose the larger lambda (equity component). Evaluate the selected lambda once on the five held-out games.

All legal moves contribute to each normalization; the observed action must be generated and validated under every conditioned rack world. No top-K restriction or action-specific denominator. Report exact move legality/score failures, candidate weight, reply counts, game-level log likelihoods, and calibration by predicted-probability bins as descriptive diagnostics.

## Primary metric and decision rule

Primary metric: held-out mean per-reply log-probability difference (nats) between the training-selected mixture and fixed `lambda=1`, first averaging replies within each held-out game and then averaging the five game values. Compute a deterministic 10,000-resample game-cluster bootstrap 95% interval from those five paired game values.

Support for this mechanism requires all integrity gates, at least 25 held-out eligible replies across all five held-out games, a fitted `lambda < 1`, positive held-out mean delta, and all five held-out game deltas nonnegative with at least four strictly positive. Anything else rejects this candidate for this corpus. The confidence interval is reported regardless; because there are only five held-out games, it is descriptive and does not substitute for external confirmation.

Falsification: selected `lambda=1`, held-out mean delta <=0, or fewer than four positive held-out games. An incomplete computation, insufficient rows, or integrity failure is a feasibility/evaluation failure, not evidence against the mechanism.

## Resource and reproduction

Serial offline run, 16 worlds/reply, two-hour hard wall cap. Reuse the currently installed release extension in the preregistered Python environment. Do not run game panels or parameter searches concurrently. Save the raw per-reply JSON before summarizing. Command from `mitsake/`:

```powershell
..\ai-vault-scrabble\.venv\Scripts\python.exe scripts\m353_reply_policy_mixture.py --turn-jsonl ..\ai-vault-scrabble\AI_Vault\experiments\traces\M-352_live_collection_replacement_20266279.jsonl --output-json ..\ai-vault-scrabble\AI_Vault\experiments\M-353_reply_policy_mixture.json --wall-cap-seconds 7200
```

## Provenance and limitations

The 2025 paper by Ganzfried, *Consistent Opponent Modeling in Imperfect-Information Games* (arXiv:2508.17671, v9 dated 2026-10-25), separates consistency of the inferred opponent strategy from exploitability. Its sequence-form convex procedure is not implemented here; the transfer is to test out-of-sample predictive stability on a disjoint group split. The mixture mechanism is independently specified above and does not use paper code. M-352 is one Macondo configuration and 20 games; passing this screen is model-fit evidence only, never proof of stronger Scrabble play. Source: https://arxiv.org/abs/2508.17671.

## Final disposition (2026-11-07)

Completed 203 replies (151 training, 52 held out across all five frozen games), with zero errors in 444.7 seconds. Training selected `lambda=0.95`; held-out mean delta was -0.00719 nats/reply (game-cluster bootstrap 95% CI [-0.01230, -0.00308]), and all five held-out games were worse than fixed `lambda=1`. The preregistered support gate failed. Reject this fixed-temperature global mixture for this corpus; no engine integration or strength seeds. See [`M-353 results`](M-353_reply_policy_mixture_results.md).
