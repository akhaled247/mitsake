# Adversarial opponent-response planning (bag-empty deterministic planning)

**Stage:** exploration / mechanism development. Fresh local diagnostic roots
only; no official seeds; no default change; no strength claim.

## Mechanism

A distinct action-value/search model from the closed static terminal-rollout
family. At a deterministic bag-empty decision (`bag_count == 0`, total rack
tiles 7–14), for each candidate root play:

1. Apply the candidate.
2. Enumerate the opponent's top-`k` static-equity replies from the known
   opponent rack (the entire `unseen` multiset at bag empty).
3. Continue each branch to settlement with the static-equity policy.
4. Score the candidate by the **worst-case (minimum)** terminal spread over
   those explicit opponent responses; choose the candidate maximizing that
   worst-case value.

This is explicit adversarial opponent-response planning rather than the prior
single-policy static rollout. The opt-in engine path adds
`terminal_rollout_bagless_opponent_replies` and
`terminal_rollout_bagless_opponent_reply_aggregate("min"|"mean")`; defaults
remain `1` / `"min"`, with `terminal_rollout_eval=False` overall.

## Fresh local validation

### Scripted probe (seeds `945000000+`, 128 bag-empty total 7–14 roots)
- `min3` (3 opponent replies, worst-case): changed `71/128`; paired standard
  static-proxy **ΔMP +0.04297** CI `[+0.01172, +0.07813]`; **Δspread +6.3125**
  CI `[+4.3125, +8.4219]`.
- `mean3`: changed `68/128`; ΔMP `+0.03125` CI `[+0.00781, +0.0625]`;
  Δspread `+6.609` CI `[+4.594, +8.734]`.
- Selection wall mean `136.5 ms`, p95 `280.7 ms`, max `348.6 ms`; 0 overruns.

### Production engine path (`SearchAgent`, 6 candidates, top-3 worst-case)
Fresh `128` roots `seed_start=947000000`:
- Changed `70/128` actions
- **ΔMP +0.03906**, CI `[+0.00781, +0.07813]`
- **Δspread +6.84375**, CI `[+4.875, +8.992]`
- Decision wall mean `118.1 ms`, p95 `207.5 ms`, max `616.8 ms`; **0/128 over
  2,000 ms**; all active, 1 world, 0 fallbacks.
- Focused + related tests: **38 passed**.

### Boundary probe (negative for shallow minimax leaf without rollout)
A separate 128-root fresh-cohort probe (`seed_start=946000000`) of top-3
response planning with a single static-equity leaf (no terminal continuation)
gave ΔMP `+0.01953` `[0.0, +0.04688]` and Δspread `+2.984` `[+0.664, +5.367]`,
weaker than both the champion and the full-response planning; preserved as
`BAG0_MINIMAX_LEAF_PROBE_128_2026-12-27.json`. Selection wall max `157.9 ms`.

## Artifacts

- `ADVERSARIAL_RESPONSE_PLANNING_ENGINE_BAG0_128_2026-12-27.json`
- `ADVERSARIAL_RESPONSE_PLANNING_SCRIPTED_BAG0_128_2026-12-27.json`
- `BAG0_MINIMAX_LEAF_PROBE_128_2026-12-27.json`
- `docs/research/tools/terminal_rollout_engine_bag0_probe.py`
- `docs/research/tools/bag0_response_planning_probe.py`
- `docs/research/tools/bag0_minimax_leaf_probe.py`
