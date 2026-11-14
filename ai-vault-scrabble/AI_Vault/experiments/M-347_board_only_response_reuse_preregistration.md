# M-347 preregistration: board-only response repetition audit

## Question and hypothesis

M-342 found no exact repeated `(board, rack, cross masks)` states over 3,072 own-response calls. That result does not identify whether the same board recurs with different rack samples. M-341's fixed-work timing separately measured cross-mask update/build time on the same workload. M-347 will count exact board-only repeats among own-response calls and summarize the existing cross-mask cost; it will not cache or change move selection.

H347a: if same-board/different-rack recurrence is common, an exact board-key repetition counter will detect it while preserving action and completed-trial parity. The measurement is descriptive and cannot establish cache speedup. Cross-mask timing is contextual evidence about the maximum plausible return of caching masks.

## Frozen evaluation

- Workload: the same 20 distinct M-335 local states from `traces/M-335_local_softmax_states_333040.jsonl`.
- Policy: 12 candidates, 8 trials per candidate, depth 2, 60,000ms cap, `equity_score_union`, same seed per paired call.
- Treatment: existing opt-in M-342 diagnostic probe, extended to count response-call board keys independently from full board+rack+mask keys. No cache is added.
- Comparison: probe off/on, one warmup and two alternating paired calls per state, as M-342.
- Primary descriptive metric: exact repeated board calls / own-response calls, per state and overall. Record the full-state duplicate count as a parity check against M-342.
- Quality criteria: exact selected action and completed trial counts must match within every pair; no cap hits; paired median instrumentation overhead <=10%. If these fail, repetition counts are not interpreted.
- Report existing M-341 median cross-mask milliseconds and cross-mask/post-reply fraction on the identical frozen 20 states. Do not time-tune or use competitive strength seeds.

This is a bounded mechanism audit, not a performance or strength claim. Even frequent board repeats do not establish that caching improves total decision time; any actual cache requires a separate preregistration and parity/performance gate. Do not change champion, production defaults, EX-182, or seed allocation.

## Implementation/reproduction

Add an opt-in board-only key set/counter alongside the existing diagnostic full-response key in Rust. Extend diagnostic stats and Python harness output. Do not key on rack or cross masks for the board-only counter. Keep all instrumentation disabled by default.

From `mitsake/`:

```powershell
python scripts/m347_board_reuse_audit.py --turn-jsonl ..\ai-vault-scrabble\AI_Vault\experiments\traces\M-335_local_softmax_states_333040.jsonl --output-json ..\ai-vault-scrabble\AI_Vault\experiments\M-347_board_only_response_reuse.json
```
