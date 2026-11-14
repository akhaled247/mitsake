# M-349 results: best-only wide-GADDAG collector

**Disposition:** exact action and legal-count parity passed, but the best-only collector still missed the preregistered median speed gate. Close the direct GADDAG response-generation route for this architecture; do not integrate it or run a strength panel.

## Method

The wide-GADDAG recursion now has a separate best-only collector. It updates the incumbent in `record_play` with the existing `beats_incumbent` comparator and keeps exact placement deduplication and legal-play count, without retaining the full scored move vector. The paired harness reuses the 200 frozen M-348 board/rack cases. It compares trie best-play to the new collector and makes an untimed cross-check against full-list GADDAG best reduction on every case. Each case uses one warmup and three alternating paired measurements.

## Results

| Set | Cases | Exact action/count parity vs trie and full list | Trie median | Best-only GADDAG median | Median paired speedup | p90 trie/GADDAG |
|---|---:|---:|---:|---:|---:|---:|
| M-335 development | 100 | 100/100 | 13.14ms | 12.58ms | 3.29% | 27.40 / 22.46ms |
| M-334 held-out | 100 | 100/100 | 12.95ms | 12.10ms | 5.55% | 18.98 / 16.40ms |

Both sets fail the unchanged >=10% median gate. p90 remains better, but does not meet the decision criterion. The collector did not recover the expected latency by avoiding the vector: the GADDAG traversal/scoring cost dominates. Index build was 2.23s; process working set 470.0MB; peak 683.1MB.

## Interpretation and next direction

The GADDAG family has now passed several exact parity audits, but neither best-first shadow scheduling nor full-list or best-only wide-GADDAG responses passed wall gates. Stop spending effort on more local variants of this response generator. Revisit the decision algorithm and root objective using fresh primary-source research and existing ladder failure evidence. No competitive seeds or defaults were changed in M347-M349; champion and EX-182 remain unchanged.

## Reproduction

From `mitsake/`, release-build/install the native wheel, then:

```powershell
python scripts/m349_gaddag_best_only_collector.py --dev-trace ..\ai-vault-scrabble\AI_Vault\experiments\traces\M-335_local_softmax_states_333040.jsonl --heldout-trace ..\ai-vault-scrabble\AI_Vault\experiments\traces\M-334_local_softmax_states_333020.jsonl --m348-reference ..\ai-vault-scrabble\AI_Vault\experiments\M-348_wide_gaddag_best_response.json --output-json ..\ai-vault-scrabble\AI_Vault\experiments\M-349_gaddag_best_only_collector.json
```

Preregistration: `M-349_gaddag_best_only_collector_preregistration.md`. Raw timings: `M-349_gaddag_best_only_collector.json`. The candidate stays opt-in in `scrabble_native/src/gaddag.rs` and `src/lib.rs`.
