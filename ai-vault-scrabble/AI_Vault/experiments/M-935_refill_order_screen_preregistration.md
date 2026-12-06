# M-935: refill-order correction matched game screen

Registered 2026-12-05 UTC before invoking any game from seeds 20298021-20298030. This is a bounded exploratory screen of the M-934 continuation transition correction, not promotion evidence.

## Comparison

Exactly ten paired one-game clusters use the same seed within each pair, NWL23 (196,601 words), WESPA rules, the pinned Macondo v0.13.9 SIMMING_BOT binary/configuration, one Mitsake native worker, four Macondo simulation workers, and the same Cloud host. Alternate arm order across seeds. The panel's Mitsake seat stays fixed across arms; a separate seat-swapped confirmation is required for any promotion.

- **Control (`pre_m934`)**: frozen M-932 corrected release binary, before root-refill order was fixed.
- **Treatment (`refill_corrected`)**: frozen release binary containing the M-934 refill-order correction.

Both Mitsake arms use the same Python source, default score-only depth-two evaluation, 12 `equity_score_union` root candidates, uniform eight trials per candidate, 6,000 ms depth-two cap, exact endgame threshold six, spread objective, no adaptive late depth, and one native worker. The only intended arm difference is the native refill-order correction. Macondo's compute is identical across arms but is not compute-matched to Mitsake.

## Integrity and stopping

Require identical initial public view, acting rack, and ordered root support within each seed pair; NWL23 identity; both expected native binary hashes; complete non-truncated game; helper completion without timeout/CPU limit; legal search records; finite means; exactly eight trials per candidate; zero cap hits and zero depth-one fallbacks; game-level work reconciliation. Any first runtime or integrity failure retires the whole block; no retries or replacement seeds. Do not inspect outcomes before all ten pairs pass. Maximum 7,200 seconds per arm and 14,400 seconds total.

## Analysis and gates

After integrity closure, report paired treatment-minus-control spread with a two-sided 95% seed-cluster t interval, each arm's absolute spread and W/D/L, paired geometric total Mitsake thinking-wall ratio with two-sided log-t interval and one-sided 95% upper bound, full-game wall, panel CPU, helper CPU/wall, search work, and decision latency.

Exploratory advance to a fresh seat-swapped confirmation requires all: treatment absolute mean spread > -40, score rate > .15, paired spread mean >= +5, paired 95% lower bound > -50, and geometric thinking-time ratio <= 1.00. Regardless of this screen, no champion/default promotion is authorized. A passing screen only permits preregistering a new independent confirmation; a failed screen closes this package unchanged. No tuning on these seeds or M-934 position fixtures.
