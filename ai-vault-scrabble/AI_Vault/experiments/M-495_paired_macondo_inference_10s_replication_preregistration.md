# M495 ? independent 40-pair 10s rack-inference replication

Preregistered after M494's valid but inconclusive 20-pair result. Fresh seeds and unchanged paired design; no threshold tuning.

## Hypothesis

Macondo v0.13.9 `SIMMING_INFER_BOT` improves over `SIMMING_BOT` through choice-based rack inference at matched 10,000ms contexts against EX-182. Predict lower Mitsake spread for inference. M494's paired estimate (+15.55 Mitsake points for inference minus plain, t95 [-17.61,+48.71]) did not support this prediction; M495 is an independent, higher-precision replication to test whether the apparent direction generalizes. M494 data are not pooled into the primary M495 estimate.

## Frozen design

- Same M494 arms and settings: Mitsake EX-182 at 10,000ms; Macondo v0.13.9 NWL23 `SIMMING_BOT` vs `SIMMING_INFER_BOT`, one thread, 10,000ms context, same helper and runtime.
- Forty fresh common seeds 20268318?20268357; both modes once per seed (80 games), identical seat schedule within pair.
- Total cap 14,400 seconds. No retries, substitutions, or replacements. Freeze inputs before collection.

## Primary analysis and integrity

Per seed `d = Mitsake spread (infer) - Mitsake spread (plain)`. Primary is mean paired d with two-sided 95% paired t interval (df=39). Benefit to Macondo: mean <= -8 and upper endpoint <0. Harm: mean >= +8 and lower endpoint >0. Otherwise inconclusive. Report all seed pairs, legality/completion, seat schedule, timeouts, versions, context and wall-time distributions. Any missing pair, illegal move, incomplete game, timeout/panic, or configuration mismatch retires the block and invalidates strength interpretation. Do not pool M494 into the primary statistic or change criteria. No official promotion/default/champion implications.

## Reproduction

Run the M494 two-panel command sequence from `mitsake/`, with base seed 20268318, 40 games per arm, IDs `M-495-plain` and `M-495-infer`; change only Macondo opponent ID and output paths. Keep all M494 environment and EX-182 settings fixed.
