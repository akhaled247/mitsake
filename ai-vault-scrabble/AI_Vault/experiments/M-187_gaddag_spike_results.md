# M-187 — GADDAG rust spike results

**Slice:** `kwg.rs` + `gaddag.rs` (Gordon) + `init_kwg` / `list_plays_kwg` PyO3

## Parity

| Fixture | Result |
| --- | --- |
| Crowded midgame (`build_after_one_greedy_opening`) vs Python `generate_plays` | **PASS** |

```text
cd ai-vault-scrabble
.\.venv\Scripts\python.exe -m maturin develop --manifest-path scrabble_native/Cargo.toml
.\.venv\Scripts\python.exe -m pytest tests/test_gaddag_parity.py -q
```

Requires vendored `NWL23.kwg` under `.tools/macondo-v0.13.8/.../gaddag/`.

## Notes

- Scoring / cross-checks still use serialized **trie**; KWG drives enumeration only (M-171 slice 1).
- Opening-only parity not claimed (lexicon/board edge cases); court default unchanged.
