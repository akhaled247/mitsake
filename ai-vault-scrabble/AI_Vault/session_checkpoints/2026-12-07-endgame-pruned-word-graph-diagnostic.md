---
title: Endgame pruned-word-graph local correctness diagnostic
audience: agent
agent_load: default
date: 2026-12-07
---

# 2026-12-07 endgame pruned-word-graph diagnostic (no engine/game/seed)

LOOP remains **ACTIVE**. M-958 `20299095–20299134` and M-959 `20299135–20299174` remain **RETIRED_STOP**. Next unused official seed **20299175**. No champion/default change. No NWL23 transfer. No commit. Native trie was not initialized or mutated.

Prereg (written first): `session_checkpoints/2026-12-07-endgame-pruned-word-graph-preregistration.md`.

Independent line-constrained Python-trie overlay (not a GPL copy; not Macondo KWG bytes). Completeness: both players' full-trie `generate_plays` words ⊆ pruned set; supersets allowed; empty board must not prune.

## Focused validation

- `mitsake/.venv/Scripts/python.exe -m pytest tests/test_endgame_pruned_word_graph.py -q --tb=short` → **6 passed**
- `mitsake/.venv/Scripts/python.exe scripts/endgame_pruned_word_graph_checker.py` → exit **0**

JSON (counts only; no lexicon strings): `session_checkpoints/2026-12-07-endgame-pruned-word-graph-diagnostic.json`.

## Synthetic miniature

Empty board: `prune_applicable=false`. Occupied Q-center: completeness OK; pruned 6 / full 6 words; 2 legal-play words; 0 missing. Full/pruned local trie bytes **83/83**.

## Frozen M951 (8 bag-empty eligible public states)

In-place `nwl23.txt` (2,476,609 bytes) and eight `independent_sampling/turns.jsonl` files present. Full lexicon **196601** words; full serialized Python trie **3036662** bytes. Completeness **8/8**; `missing_legal_play_word_count=0` all rows; all `prune_applicable=true` (none empty).

| position | pruned words | legal-play words | word ratio vs full | pruned trie bytes |
| --- | ---: | ---: | ---: | ---: |
| 20298092:22 | 190 | 24 | 0.000966 | 2036 |
| 20298093:22 | 569 | 103 | 0.002894 | 5361 |
| 20298094:22 | 131 | 29 | 0.000666 | 1371 |
| 20298095:24 | 175 | 18 | 0.000890 | 1861 |
| 20298104:24 | 230 | 37 | 0.001170 | 2218 |
| 20298107:20 | 3582 | 559 | 0.018220 | 36868 |
| 20298109:24 | 520 | 51 | 0.002645 | 5102 |
| 20298110:20 | 500 | 72 | 0.002543 | 5396 |

Word-count ratio range **0.000666–0.018220**. Pruned-trie-byte / full-trie-byte range **1371/3036662–36868/3036662**. This is a **superset word-set size**, not Macondo node reduction and not solve-time.

## Non-claims

Not keep/revert. Not Macondo. Not Moves/Sec or Win Rate. Not production SearchAgent. Did not copy GPL. Did not change engine defaults. Do not implement native/process-global prune from this result alone.

## Next

Do not retune the overlay. Do not start a game or reserve **20299175**. Engine wiring of a local (non-global) endgame word-set is a **separate** cycle and is not authorized by this diagnostic.
