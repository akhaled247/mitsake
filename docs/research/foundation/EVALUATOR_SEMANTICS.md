# Evaluation semantics and inert-term audit (FOUND-EVAL-05)

This note records the production evaluator semantics checked against the current source and
regression tests. It is descriptive evidence for remediation, not an adoption or strength claim.

## Quantities, units, perspective, and horizon

| Mechanism | Unit / perspective / horizon | Missing-data and fallback behavior |
| --- | --- | --- |
| `evaluate.leave_value`, native `evaluate::leave_value` | Points of static leave value for the acting player's remaining rack; one-ply horizon (no future draws or replies). | For NWL23 with a loaded KLV2 table, returns the table value when present. Missing table/entry/unsupported key falls back to the portable handcrafted `TILE_LEAVE` heuristic; a genuine table value of `0.0` is returned as zero and does not trigger fallback. Empty rack is `0.0`. |
| `evaluate.exposure_penalty`, native `evaluate::exposure_penalty` | Points penalty for opening an empty triple-word square adjacent to a newly placed tile; static one-ply horizon. | Added to the heuristic fallback equity when the KLV2 leave lookup did **not** provide a value. When a KLV2 leave value is present, the KLV2 value is used alone and the placeholder exposure term is omitted, matching both Python and native backends. |
| `evaluate.equity`, native `evaluate::equity` | Points relative to the acting player's static move evaluation: `score + leave - exposure` on heuristic fallback, or `score + KLV2_leave` when KLV2 supplies the leave. | The decision to apply exposure is based on whether the leave lookup succeeded, not on the global table-loaded flag. A missing entry with a loaded table therefore uses heuristic leave **and** exposure in both backends. |
| Python `klv2_leave` / `KLV2.leave_value_for_machine_letters` | Table leave points for an NWL23 machine-letter multiset. | Returns `None` when the lexicon is not NWL23, the table is unavailable, or the key is absent/out of range. An empty rack returns `0.0`; a stored `0.0` is preserved as a genuine value. |
| Native `klv2::leave_value_macondo`, `leave_for_machine_tiles`, Python binding `nwl23_macondo_leave` | Same table value in native points. | Returns `Option<f64>` / Python `Optional[float]`: `None` for unavailable table or missing key, `Some(0.0)` for a genuine zero/empty rack. |
| `_rollout_trial_value` / native depth-2 trial evaluation | Points of final spread relative to the acting player (root score differential), with reply evaluation at the configured reply horizon (`legacy` max-score reply by default; `legacy_minus_opponent_leave` includes opponent leave). | Incomplete deadline trials use the explicit depth-1 fallback and are counted separately; they never masquerade as completed depth-2 trials. |
| `depth2_objective` variants | `spread` is points; probability objectives are probabilities in `[0,1]`; CVaR/despot variants operate in their respective registered utility units. | Non-linear objectives are not mixed with the additive margin parameter (see below). |

## Additive margin term scoping

`match_margin_weight` contributes

```text
margin_bias = weight * (acting_player_score - opponent_score)
```

to each trial utility passed to candidate accumulation. For the linear `spread` depth-2
objective, every candidate's trial values in a decision receive the same additive constant.
Therefore for candidate means and trial variances:

```text
mean(u_c' ) = mean(u_c) + margin_bias
Var(u_c' )  = Var(u_c)
u_a' - u_b' = u_a - u_b
```

Pairwise candidate order, means-gap gates, confidence-interval widths, sequential-halving
mean ranking, and CVaR/logging comparisons are invariant to this common shift. The parameter
does not alter utility magnitudes in depth-1 production search, and it cannot affect actions
under the linear spread court. It is **not** translation-invariant for non-linear transforms
such as win-probability or margin-CVaR objectives, and it is not applied uniformly by every
legacy branch. The current validation therefore rejects `match_margin_weight` unless the
configuration is depth-2, legacy max-score reply, legacy rollout utility, and linear `spread`
objective. This makes the parameter either scoped-and-proven-inert or rejected, rather than
silently ignored or inconsistently applied.

## Verification evidence

- `mitsake/tests/test_foundational_integrity.py`: margin-weight scoping and rejection tests.
- `mitsake/tests/test_klv2_reader.py`: missing-vs-zero, heuristic exposure fallback, native
  binding zero/missing checks, and Python/native equity parity on both missing and zero
  entries.
- `mitsake/scrabble_native/src/evaluate.rs`: native unit tests for leave allocation parity
  and oversized racks; `mitsake/scrabble_native/src/klv2.rs`: stack lookup parity.
- `docs/research/foundation/verification/blank_scoring.json`: harness-owned independent
  blank-scoring live probe passed.
