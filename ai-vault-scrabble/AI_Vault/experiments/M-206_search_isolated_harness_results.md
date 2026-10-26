# M-206 — Search-isolated harness results

**Command:**

```text
cd ai-vault-scrabble
.\.venv\Scripts\python.exe scripts/determinism_replay_smoke.py --seed 20263571 --game-index 0 --search-isolated ^
  --artifact-out AI_Vault/experiments/M-206_search_isolated_smoke.json
```

**Artifact:** [`M-206_search_isolated_smoke.json`](M-206_search_isolated_smoke.json)  
**Exit code:** **1** (`pass`: false)

| Field | Value |
| --- | --- |
| `search_moves_stable` | **false** |
| `full_game_pass` | false |
| `spread_match` | false |
| First divergent ply | **4** (`4C JERID` vs `4D DJIN`) |

## Interpretation

Dual Macondo simming replays diverge on **search-seat** moves once opponent paths differ (ply 4+). `--search-isolated` correctly quarantines spread/turn-count from the PASS bit, but **does not** make search lists independent of opponent stochasticity.

**M-207 gate:** Proceed with **single-run** v2b harvest on frozen panel seeds (`--seeds` train block); record `git_revision` + opponent pins per row. Do **not** block harvest on `search_moves_stable` until stub-opponent replay exists.

## Tests

```text
.\.venv\Scripts\python.exe -m pytest tests/test_determinism_search_isolated.py -q
```

**Result:** 2 passed.

## Contract

[`M-210_search_isolated_replay_contract.md`](M-210_search_isolated_replay_contract.md); M-147 § Search-isolated updated.
