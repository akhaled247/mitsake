# M-348 preregistration: wide-GADDAG best-response generation

## Hypothesis

M-341 measured own best-response generation at 93.93% of post-reply trial time. M-346's admissible shadow-bound route reduced traversal nodes but failed total wall gates. M-331's separately stored 64-bit wide GADDAG improved all-move softmax likelihood latency 34.4% with exact complete-action parity, while M-334's direct root full-list benchmark improved only 4.88%. The workload-specific hypothesis is that using the wide GADDAG to enumerate and score a response rack, then selecting the exact best play, can outperform the trie-specific best-play traversal used repeatedly inside depth-2 search.

H348a: direct wide-GADDAG best-score selection will return the same canonical best action and legal-play count as the trie generator and reduce median paired end-to-end best-response call latency by at least 10% on both frozen state sets.

## Method

- Development: the 20 states in `traces/M-335_local_softmax_states_333040.jsonl`.
- Held-out: the 20 states in `traces/M-334_local_softmax_states_333020.jsonl`.
- For each state, test its recorded acting rack plus four deterministic seven-tile racks sampled without replacement from that state's `unseen` multiset. Derive rack RNG from `(trace seed, game index, state turn index, fixed rack index)`; do not inspect timing or parity when generating racks.
- Build one wide GADDAG from the active NWL23 lexicon; record build time and process memory. Keep the trie baseline active in the same process.
- Compare native `generate_plays_best` to native wide-GADDAG all-play generation followed by the existing deterministic `beats_incumbent` tie comparator. Calls include common Python packing, cross-mask construction, FFI, Rust generation/scoring, and result conversion.
- One warmup per condition; three paired repetitions per board/rack, alternating call order.

## Gates and analysis

Correctness requires exact canonical selected-action identity and exact legal-play count on every board/rack pair. Any mismatch fails the correctness gate. Performance support requires >=10% median paired call-time reduction separately on development and held-out sets, with no p90 latency regression on either set. Report build time/memory separately; do not amortize them invisibly. This is a mechanism/performance study, not a strength claim. If correctness passes but speed misses, preserve the direct GADDAG function as diagnostic-only and do not route production search through it. If all gates pass, register a new independent integration/strength experiment before changing defaults.

No competitive seeds, champion/default changes, or EX-182 changes. Preserve the trie path as current default and fallback.

## Implementation and reproduction

Add an opt-in native direct GADDAG best-play binding; use the shared `beats_incumbent` comparator, not an ad hoc tie rule. Add a Python bridge and paired local benchmark only. From `mitsake/`:

```powershell
python scripts/m348_wide_gaddag_best_response.py --dev-trace ..\ai-vault-scrabble\AI_Vault\experiments\traces\M-335_local_softmax_states_333040.jsonl --heldout-trace ..\ai-vault-scrabble\AI_Vault\experiments\traces\M-334_local_softmax_states_333020.jsonl --output-json ..\ai-vault-scrabble\AI_Vault\experiments\M-348_wide_gaddag_best_response.json
```

## Disposition (2026-11-07)

All 100 development and 100 held-out board/rack cases had exact selected-action and legal-count parity. Median speed gains were 5.87% and 7.33%, below the frozen 10% threshold, while p90 latency improved on both sets. The full-list GADDAG response path is not promoted. Preserve it as a diagnostic result; test a distinct best-only collector only under a new preregistration. Full memo: `M-348_wide_gaddag_best_response_results.md`.
