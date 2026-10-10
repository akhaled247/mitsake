# Reproducibility

From `C:\GitHub\scrabble\ai-vault-scrabble` with Python 3.13:

```text
python -m pytest
python -m scrabble_engine selfplay --games 30 --seed 20261010 --agent-a heuristic --agent-b greedy --json-out AI_Vault/experiments/HY-001.json
python -m scrabble_engine selfplay --games 20 --seed 20261011 --agent-a greedy --agent-b random --json-out AI_Vault/experiments/HY-002.json
```

The JSON files already in `experiments/` are the runs from 2026-10-10. Re-running should match if the generator, the heuristic constants, and the bag shuffle stay the same. Python's `random.Random` is version-stable for a given seed in the 3.x Mersenne Twister, which is what the bag shuffle uses. A future Python that changes that algorithm would change the deals. The save files store the RNG state explicitly so a single game can be resumed without depending on that.

HY-001 elapsed 69.371 s and HY-002 elapsed 33.863 s on one core of a Ryzen 7 PRO 8840HS. Wall time will move. Wins should not, for these one-ply agents, because they do not use the clock.

`experiments/sample_opening.json` is a seed-7 game saved before the first move. The lexicon path inside it points at the ENABLE file. Loading it needs that file.
