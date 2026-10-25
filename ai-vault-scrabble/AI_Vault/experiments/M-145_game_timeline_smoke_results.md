# M-145 — game timeline smoke

**Seed:** `20263571` (EX-196 confirm panel)  
**Panel:** `AI_Vault/experiments/bench-external/EX-196_confirm_20263571_10games.json`  
**Output:** `AI_Vault/experiments/traces/M-145-smoke.jsonl` (**22** turns)  
**Schema:** `AI_Vault/experiments/traces/M-145_game_timeline_schema.md`

## Command

From `ai-vault-scrabble/` (project `.venv` after `maturin develop`):

```text
.\.venv\Scripts\python.exe scripts/game_timeline_replay.py --seed 20263571 --overwrite --timeline-id M-145-smoke
```

**git:** `4818b79` (dirty tree)

## pytest

```text
python -m pytest tests/test_game_timeline_replay.py -q
```

exit **0** (3 passed)
