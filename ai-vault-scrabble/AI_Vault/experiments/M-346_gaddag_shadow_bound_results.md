# M-346 results: GADDAG shadow-bound best-play search

**Disposition:** correctness gates passed on the frozen development and held-out sets; the total wall-time gate failed on both. Preserve the implementation and artifacts as a verified diagnostic negative. Do not route production move generation through it.

## Method and preregistered gates

The opt-in native path computes per-anchor, per-orientation score bounds using rack assignment, cross masks, premiums, playthrough tiles, and perpendicular scores, then visits lane-grouped GADDAG search tasks best-first. An independent Python Phase A oracle provides exact expected bounds. The untouched exhaustive best-play generator is the action oracle. The registered compute gates were exact action identity, at least 20% median traversal-node reduction, and at least 10% median total wall-time reduction, including bound construction.

The adaptive construction refinement uses a cheap independent-per-square upper bound to screen intervals, then runs exact rack assignment only when an interval could improve an anchor's current bound. This preserves the exact bound array while reducing bound-construction cost. It was evaluated on the same frozen 20 M-335 development states and the separate 20 M-334 held-out states. No competitive seeds were used.

## Results

| Set | Action parity | Bound oracle parity | Median node reduction | States with >=20% node reduction | Median total wall reduction | States faster |
|---|---:|---:|---:|---:|---:|---:|
| Development (M-335) | 20/20 | 20/20 | 24.25% | 15/20 | -7.22% | 10/20 |
| Held-out (M-334) | 20/20 | 20/20 | 33.13% | 17/20 | +0.17% | 10/20 |

The held-out median shadow call was 2.040 ms versus 1.997 ms exhaustive. Median bound construction was 0.56 ms. The development median bound construction was 0.57 ms. Thus adaptive screening materially improved on lane v2's 3.83 ms median bound construction, and node reduction cleared its gate on both sets, but total wall performance remained below the required 10% improvement.

The native orientation-specific bounds exactly matched the independent exhaustive Phase A arrays on all 40 positions. The development gate is not met; the held-out result independently confirms that the wall-time result is not a development-set anomaly. Per preregistration, stop this shadow-bound route here. Do not optimize timing thresholds or expand to a strength panel.

## Interpretation and limits

The bound is admissible and selective enough to skip substantial traversal, but the work avoided does not repay bound construction and scheduling costs at this search scale. This falsifies the proposed practical benefit for this implementation and workload, not the correctness of the score-bound mechanism or its potential in a different move-generation architecture. No champion, defaults, promotion court, or strength estimate changed. The earlier failed cross-word coefficient formula remains preserved as the M-346 v0 implementation-error artifact.

## Reproduction

From `mitsake/`, with the diagnostic native wheel built from the current source:

```powershell
python scripts/m346_crossmask_anchor_bound_audit.py --turn-jsonl ..\ai-vault-scrabble\AI_Vault\experiments\traces\M-335_local_softmax_states_333040.jsonl --output-json ..\ai-vault-scrabble\AI_Vault\experiments\M-346_crossmask_bound_dev_reference.json
python scripts/m346_crossmask_anchor_bound_audit.py --turn-jsonl ..\ai-vault-scrabble\AI_Vault\experiments\traces\M-334_local_softmax_states_333020.jsonl --output-json ..\ai-vault-scrabble\AI_Vault\experiments\M-346_crossmask_bound_heldout_reference.json
python scripts/m346_shadow_movegen_benchmark.py --turn-jsonl ..\ai-vault-scrabble\AI_Vault\experiments\traces\M-335_local_softmax_states_333040.jsonl --reference-bounds ..\ai-vault-scrabble\AI_Vault\experiments\M-346_crossmask_bound_dev_reference.json --output-json ..\ai-vault-scrabble\AI_Vault\experiments\M-346_shadow_native_adaptive_dev.json
python scripts/m346_shadow_movegen_benchmark.py --turn-jsonl ..\ai-vault-scrabble\AI_Vault\experiments\traces\M-334_local_softmax_states_333020.jsonl --reference-bounds ..\ai-vault-scrabble\AI_Vault\experiments\M-346_crossmask_bound_heldout_reference.json --output-json ..\ai-vault-scrabble\AI_Vault\experiments\M-346_shadow_native_adaptive_heldout.json
```

Key raw records: `M-346_shadow_native_adaptive_dev.json`, `M-346_shadow_native_adaptive_heldout.json`, `M-346_crossmask_bound_dev_reference.json`, and `M-346_crossmask_bound_heldout_reference.json`. Native implementation is diagnostic-only in `mitsake/scrabble_native/src/movegen.rs` and `src/lib.rs`; Python audits and runner are `mitsake/scripts/m346_*.py`.
