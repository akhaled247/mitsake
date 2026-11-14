# M-348 results: wide-GADDAG best-response generation

**Disposition:** exact action and legal-play-count parity passed, but median latency gates failed on both datasets. Keep the direct wide-GADDAG path diagnostic-only; do not route production response search through it.

## Method

Built the existing 64-bit wide GADDAG and compared the current trie `generate_plays_best` against wide-GADDAG all-play enumeration followed by the same deterministic `beats_incumbent` comparator. Each of 20 frozen M-335 development states and 20 M-334 held-out states used the recorded rack and four deterministic seven-tile draws from that state's unseen multiset (100 board/rack cases per set). Each case had one warmup and three alternating paired measurements. Timing includes common board/rack/mask packing, FFI, native generation/scoring, and bridge conversion; index build and process memory are reported separately.

## Results

| Set | Cases | Exact action/count parity | Trie median | GADDAG median | Median paired speedup | p90 trie/GADDAG |
|---|---:|---:|---:|---:|---:|---:|
| M-335 development | 100 | 100/100 | 13.20ms | 12.57ms | 5.87% | 27.64 / 22.86ms |
| M-334 held-out | 100 | 100/100 | 13.11ms | 12.35ms | 7.33% | 20.17 / 16.36ms |

Both sets missed the preregistered >=10% median latency gate. p90 was lower, but that does not meet the frozen median threshold. The wide GADDAG built in 2.27s after trie load. Process working set after both indexes was 469.8MB; peak working set 682.9MB; peak private/pagefile use 765.8MB. Those costs are disproportionate to the observed median speed gain for a response-only route.

## Interpretation

The M-331 gain does not transfer directly to best-response selection: the trie path's specialized best-play traversal captures most of the benefit, while GADDAG full enumeration's residual gain is modest. The full-list GADDAG result nevertheless reduces p90 latency and is exactly compatible on the tested positions. The next focused candidate is a best-only GADDAG collector that avoids materializing the complete move vector while using the same tie comparator. It must be independently preregistered and pass the same action/parity and >=10% median latency gates before any integration is considered.

No strength seeds, promotion, production routing, or default changes. Champion and EX-182 remain unchanged.

## Reproduction

From `mitsake/`, release-build/install the native wheel, then run:

```powershell
python scripts/m348_wide_gaddag_best_response.py --dev-trace ..\ai-vault-scrabble\AI_Vault\experiments\traces\M-335_local_softmax_states_333040.jsonl --heldout-trace ..\ai-vault-scrabble\AI_Vault\experiments\traces\M-334_local_softmax_states_333020.jsonl --output-json ..\ai-vault-scrabble\AI_Vault\experiments\M-348_wide_gaddag_best_response.json
```

Preregistration: `M-348_wide_gaddag_best_response_preregistration.md`. Raw state/rack timings: `M-348_wide_gaddag_best_response.json`. Diagnostic code: `scrabble_native/src/lib.rs`, `scrabble_engine/native_bridge.py`, and `scripts/m348_wide_gaddag_best_response.py`.
