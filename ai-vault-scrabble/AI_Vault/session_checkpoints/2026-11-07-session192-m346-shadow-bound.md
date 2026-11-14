# Session 192 — M-346 shadow-bound feasibility disposition

## Authority and preserved baseline

Rung 13 remains **BLOCKED**. EX-182 is still the frozen promotion court. EX-282 consumed `20266254-20266258`; next fresh competitive seed is `20266259`. This session's M-346 work used only frozen local states and consumed no competitive seeds. No champion/default, production route, or promotion setting changed. No commit or push was made. Preexisting unrelated user modifications and untracked artifacts were preserved.

## M-346 preregistration and findings

M-346 tested clean Mitsake implementations of Macondo's documented shadow-bound concept; no source code was copied. The source reference and staged amendments are in `experiments/M-346_gaddag_shadow_bound_preregistration.md`.

- Phase A v0 exposed a real formula error: cross-word score omitted the letter multiplier for a newly placed tile. The failed script and raw counterexamples remain preserved as `mitsake/scripts/m346_crossmask_anchor_bound_audit_v0_bug.py` and `M-346_crossmask_anchor_bound_audit.json`.
- Corrected orientation-specific bounds had zero violations and met Phase A selectivity on both 20-state sets.
- Native per-anchor v1 was exact but increased median nodes 50.4% and wall time 179.6%.
- Lane-grouped v2 matched actions and cut median nodes 24.2%, but bound construction dominated (3.83ms median) and wall time regressed.
- The registered independent-square ablation was safe but insufficiently selective by its gate.
- The preregistered adaptive exact-bound screen preserved exact anchor-bound arrays while reducing median bound-construction time to 0.57ms development / 0.56ms held-out.

Final adaptive results, using two paired repetitions per state:

| Set | Exact action parity | Exact bound-oracle parity | Median node reduction | >=20% node gate states | Median total wall reduction | >=10% wall gate |
|---|---:|---:|---:|---:|---:|---|
| Development: M-335 seeds 333040-333059 | 20/20 | 20/20 | 24.25% | 15/20 | -7.22% | Fail |
| Held-out: M-334 seeds 333020-333039 | 20/20 | 20/20 | 33.13% | 17/20 | +0.17% | Fail |

The bound and action correctness claims are supported on these sets. The practical acceleration hypothesis failed its unchanged compute gate twice; stop the M-346 shadow-bound route and do not use it in production or run a strength panel. Full memo and commands: `experiments/M-346_gaddag_shadow_bound_results.md`. Raw JSON files are adjacent. The last held-out attempt using an obsolete path failed before loading; the corrected trace was `M-334_local_softmax_states_333020.jsonl` and the complete run passed parity.

## Research interpretation and next experiment

M-341 found own response generation was 93.93% of post-reply interval; M-342 found no exact `(board,rack,cross-mask)` duplicates across 3,072 calls. These findings do not rule out repeated **board-only** states paired with different sampled racks. Search code shows reply and own-response paths build masks with `pack_cross_masks` after applying moves. M-347 is queued as a distinct low-cost audit: count same-board/different-rack repeats and measure mask-build cost on the frozen M-335 states. Proceed to a cache prototype only if both repetition and time-cost evidence justify it; otherwise reject reuse without a broad timing implementation.

No strength seeds or confirmation data are to be spent for M-347. Preserve `20266259` as the next fresh competitive seed.

## Validation and continuation

The adaptive dev/held-out harnesses completed with `errors=[]`, `all_action_matches=true`, and `all_anchor_bounds_match_oracle=true`. The native diagnostic build loaded and ran. Final checks passed: `cargo check --release` (existing dead-code warnings only), Python byte-compilation for all three M-346 scripts, and `git diff --check` (line-ending notices only). The working tree contains extensive preexisting user changes; no unrelated file was reverted or cleaned.

Next exact step: read the M-347 queued task and relevant `simulate_depth2_candidate` / `search_choose_depth2` sections in `mitsake/scrabble_native/src/search.rs`. Write a frozen mechanism-audit preregistration before adding any diagnostic counter, then use the M-335 states. Keep instrumentation opt-in and preserve same-RNG action/work parity. If board repetition is not common or `pack_cross_masks` is negligible, stop that cache idea and derive the next experiment from M-335/M-341 stage data.
