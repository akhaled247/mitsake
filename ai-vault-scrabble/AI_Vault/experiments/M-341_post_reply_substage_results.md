# M-341 results: post-reply substage attribution

**Disposition:** H341a passed. The acting player's own response generation accounts for most of the post-reply trial interval on this local fixed-work workload. Refill and cross-mask work are small by comparison.

## Results

- 20/20 states completed; exact on/off action parity and candidate-trial counts; no cap hits.
- Paired median overhead of all opt-in stage timers: **-0.59%** (noise, no performance claim).
- Stage timing sanity passed.
- Median own-response-generation share of post-reply time: **93.93%**, >=60% on **20/20** states.
- Median own-refill plus cross-mask share: **4.10%**, >=60% on **0/20**.

The key cost center is repeated best-response move generation for the acting player's simulated rack. `generate_plays_best` visits the full lane move space and retains only the best result; M341 times that repeated path. External source review found Macondo v0.13.9's primary `shadow.go` keeps upper bounds per anchor in a max-heap and processes promising anchors first; its movegen API also has a top-play-only recorder. This mechanism could avoid exhaustive work when a bound proves remaining anchors cannot beat the incumbent. It is not copied into Mitsake, and its safe bound transfer is unverified. See [Macondo source](https://github.com/domino14/macondo/blob/v0.13.9/movegen/shadow.go) and [movegen API](https://pkg.go.dev/github.com/domino14/macondo@v0.13.9/movegen).

## Next

Before building a new bound-guided generator, M-342 measures exact repeated `(board, rack, cross-mask)` response states across candidate-trial simulations. If repeated-state frequency is meaningful, exact memoization may provide a smaller correctness-preserving experiment; if it is negligible, prioritize a clean shadow-bound prototype. Any candidate must preserve exact best-response identity and meet a compute gate before a competitive panel.

## Artifacts

- [M-341 preregistration](M-341_post_reply_substage_preregistration.md)
- Raw paired state data: `M-341_post_reply_substage.json`
- Harness: `mitsake/scripts/m341_post_reply_substage.py`
- Native timer implementation: `mitsake/scrabble_native/src/search.rs`; opt-in Python/PyO3 bridge.
- No competitive seeds or strength claims; champion/EX-182 unchanged.
