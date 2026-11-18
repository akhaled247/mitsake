# M724 preregistration: paired successive halving for root moves

**Date:** 2026-11-17. **Primary family:** Compute allocation, sampling, and metareasoning (streak 1 after M723 Search). **Class:** fresh public-root paired move-selection diagnostic. No strength or promotion claim.

## Hypothesis

At equal discovery calls, staged paired-world elimination on the top 12 equity-score-union root moves selects a higher independent shared-world depth-2 value action than fixed equal allocation across those 12 moves.

## Treatment and control

Use the frozen Rust SearchAgent configuration, full Python/native legality parity, and the first 12 unique native `equity_score_union` actions in frozen order.

- **Treatment schedule:** Stage 1 evaluates all 12 actions on 4 shared worlds each (48 calls), retaining the top 6 by cumulative mean. Stage 2 adds 8 new shared worlds/action to the six survivors (48 calls), retaining top 3. Stage 3 adds 16 new shared worlds/action to the three survivors (48 calls), retaining top 2. Stage 4 adds 24 new shared worlds/action to the last two; select the greater cumulative mean over 52 treatment worlds/action. Stable candidate index breaks ties.
- **Control:** evaluate the identical 12 actions on 16 common discovery worlds each (192 calls), then choose the greatest mean; stable candidate index breaks ties.
- Both arms use exactly **192 discovery calls/root**. Treatment total discovery support is [4,12,28,52] worlds/action for surviving actions; no action omitted at an earlier stage is restored.
- **Independent validation:** evaluate the treatment-selected and control-selected action on the same 128 new hidden-rack/evaluator worlds/root (256 calls). Total is **640 calls/root** (192 treatment discovery + 192 control discovery + 256 validation).
- Evaluator: frozen native depth-2 `legal_state` / `max_score`. This is a move-value diagnostic, not terminal outcome utility.

## Roots, seeds, and budgets

Collect fresh NWL23 public roots from the frozen SearchAgent against alternating Greedy/Random source opponents, alternating SearchAgent seat and opponent profile. Capture only the first eligible decision: turns 8-40, bag 1-80, rack size 7, opponent rack nonempty, and 12-300 legal moves. Never persist hidden opponent rack or ordered bag.

- Seed-free fixture frame **7240001-7240020**, first eligible root; no values during selection, no replacement. 600s scan, 180s root, 512MiB RSS caps.
- Fresh target frame **7240201-7240500**, quota 20/minimum 16 roots and maximum 300 source games. Reserve only after Tier1, one-root full-path runtime, and source/native/config freeze pass. No replacements or frame extension.
- Full target cap 14,400s. One-shot source collection and evaluation; any integrity or cap failure retires the complete reserved frame.

## Randomization, metrics, and gates

Treatment stage worlds are disjoint across stages; all active actions share the same physical rack draw and evaluator seed within each stage. Control uses a separate 16-world discovery stream. Validation streams are independent of both arms' discovery streams. Assert unique world/evaluator IDs within/across roots, correct physical tile inventory, immutable root, finite values, exact per-arm call counts, and a complete JSON result shell before native calls.

Primary: root-equal mean of **treatment-selected minus control-selected validation value**. Use 10,000 root-cluster percentile bootstrap replicates, seed **7240901**. Advance the diagnostic only if at least 16 roots complete, mean >= +1.0 point/root, and 95% interval lower >0. Evidence against requires at least 16 roots and interval upper <0. Otherwise inconclusive. Also report exact action survivors by stage, reference-best agreement among the two selected moves (under the 128-world validation values), call count, runtime, and seat/profile strata.

No repeated looks, schedule tuning, M723 seed/root/value reuse, whole-game strength claim, Macondo ladder claim, or production/default/champion/EX-182 change. The next substantive experiment after M724 must use a family other than Compute allocation.
