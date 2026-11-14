# M-331: isolated wide-pointer GADDAG result

## Disposition

**Mechanism screen passed.** The GADDAG-only 64-bit node format preserves full move-generation behavior and exact all-legal softmax probabilities on the frozen M-315 workload. Median native likelihood latency improved by **34.4%**, treatment p90 improved, full NWL23 construction completed in about **2.14 s**, and measured process peak working set was **472.5 MiB** (peak private/pagefile usage **552.3 MiB**). These are runtime and correctness findings, not playing-strength evidence.

## Frozen gates

| Gate | Result |
|---|---:|
| Filtered NWL23 | 196,601 words |
| Wide GADDAG node count | 4,663,380 (37,307,040 bytes) |
| Full-list build time | 2.142 s |
| All 20 frozen transitions and 1,280 rack worlds | Complete |
| Complete legal-action identity parity | Pass on every rack: placements, score, main word, formed words, direction |
| Likelihood and posterior parity | Pass; maximum probability absolute error `2.66e-15`, posterior weight errors <= `1e-12` |
| Control vs treatment median native time | 219.4 ms vs 124.8 ms |
| Median paired native-time gain | **34.4%** (gate >=20%) |
| Control vs treatment p90 | 2,063.0 ms vs 1,282.4 ms (no regression) |
| Peak process working set | 495,513,600 bytes (472.5 MiB), below 2 GiB |
| Strength seeds/defaults/champion | None consumed or changed |

The comparison used trace SHA-256 `21dea097a30e2cd3ce447b78f389ed3b4c3d6fc483da8776d5f8c85298f1ee14`, alternating control/treatment order by state. The process memory measurement includes Python, lexicon, trie, and the experimental index; it is therefore a conservative upper bound on GADDAG-attributable resident memory.

## Implementation and compatibility

`WideKwg` holds 64-bit nodes with a 32-bit child pointer field, keeping symbol and flags separate from the pointer. The GADDAG has its own initializer, static storage, likelihood function, and move-list API. Existing Macondo `.kwg` loading and `list_plays_kwg` behavior remain on the original 32-bit `Kwg` path. No production inference path or default selects the experimental index.

Focused release-native verification passed: `pytest mitsake/tests/test_m330_gaddag.py -q` (1 test). `cargo check` and the release maturin build passed. Full details and per-state timings: [screen JSON](M-331_wide_gaddag_screen.json), [build/memory probe](M-331_gaddag_build_probe.json), [preregistration](M-331_wide-gaddag_preregistration.md).

## Research interpretation and next question

M-330's width failure was a format constraint, not an algorithmic failure. M-331 demonstrates that a separate wide index removes that ceiling at modest measured memory and materially speeds this repeated likelihood workload. The next uncertainty is whether that saved compute improves useful inference or playing strength. M-324 found that reducing particle count to 8/16/32 hurt root-choice agreement or missed timing; do not repeat that reduction. A distinct next test is whether GADDAG-enabled **larger** posterior particle budgets can improve root-action stability while remaining within the same inference and decision compute budgets. Keep all strength evaluation on fresh, preregistered seeds and preserve EX-182 promotion unchanged.

## Reproduction

```powershell
$env:VIRTUAL_ENV = (Resolve-Path ai-vault-scrabble/.venv).Path
$env:PYTHONPATH = (Resolve-Path mitsake).Path
$env:SCRABBLE_ENGINE = 'rust'
ai-vault-scrabble/.venv/Scripts/maturin.exe develop --release --manifest-path mitsake/scrabble_native/Cargo.toml
ai-vault-scrabble/.venv/Scripts/pytest.exe mitsake/tests/test_m330_gaddag.py -q
ai-vault-scrabble/.venv/Scripts/python.exe mitsake/scripts/m331_wide_gaddag_screen.py --turn-jsonl ai-vault-scrabble/AI_Vault/experiments/traces/M-310_live_collection_20266169.jsonl --output-json ai-vault-scrabble/AI_Vault/experiments/M-331_wide_gaddag_screen.json
ai-vault-scrabble/.venv/Scripts/python.exe mitsake/scripts/m331_gaddag_build_probe.py
```
