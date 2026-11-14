# M-329 results: compact move deduplication

**Disposition: exact, modest speed gain, below the preregistered gate.** The compact `u128` key preserved exact posterior probabilities and legal counts on all 20×64 comparisons. Its paired median speedup over the legacy streaming key was 9.78%, below the required 15%; p90 improved slightly from 2,046.4 ms to 1,914.2 ms. Do not route production posterior inference through this path.

The Rust key unit test passed, covering order independence, location, blank flag, tile count, and seven-tile keys. Focused native tests passed (6), `cargo fmt --check` passed, and the release extension rebuilt successfully. Together with M328, this shows allocation and duplicate-key storage contribute to latency, but they do not explain the dominant cost.

- Preregistration: [`M-329_compact-move-deduplication_preregistration.md`](M-329_compact-move-deduplication_preregistration.md)
- Raw artifact: [`M-329_compact_dedup_timing.json`](M-329_compact_dedup_timing.json)
- Runner: `mitsake/scripts/m328_streaming_softmax_timing.py --compare-compact --turn-jsonl ai-vault-scrabble/AI_Vault/experiments/traces/M-310_live_collection_20266169.jsonl --output-json ai-vault-scrabble/AI_Vault/experiments/M-329_compact_dedup_timing.json`
- Next research target: move-generation traversal, especially anchor-prefix branching and a GADDAG representation.
