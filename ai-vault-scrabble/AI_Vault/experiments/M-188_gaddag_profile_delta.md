# M-188 — GADDAG profile delta (crowded midgame)

**Fixture:** `build_after_one_greedy_opening` (same as M-110/M-118 crowded one-shot)  
**Lexicon:** NWL23 (`lexicons/nwl23.txt`)  
**Repeats:** 5× full `generate_plays` / native list

| Path | mean wall (s) / call |
| --- | ---: |
| Python trie | **0.259** |
| Rust trie `list_plays` | **0.198** |
| Rust GADDAG `list_plays_kwg` | *(requires `NWL23.kwg` on disk; parity test PASS when vendored)* |

## Go/no-go (default wiring)

**NO-GO** for champion default flip — rust trie already beats Python on this fixture; GADDAG spike is **parity-validated engineering** only (M-171). Trace midgame remains rollout/cap-bound per M-118/M-169.

**Command (trie slice):**

```text
cd ai-vault-scrabble
.\.venv\Scripts\python.exe -c "..."  # see session M-188 profile one-liner in checkpoint
```
