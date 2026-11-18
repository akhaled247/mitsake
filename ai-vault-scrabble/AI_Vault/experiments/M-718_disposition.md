# M718 disposition: delayed-resolution subgame search

**Date:** 2026-11-17. **Primary family:** Search structure and endgame solving (family streak 1). **Outcome:** Tier 1 mechanism supported; Tier 2 feasibility failed its preregistered wall cap. No strength inference.

## Registered claim and gates

M718 tested whether delaying perfect-information evaluation through a shared hidden-world information set avoids strategy fusion in a tiny exact counterexample, then whether the Scrabble observation/action adapter could build a bounded depth-2 diagnostic on fixture seed 7180001 within 6,000ms and 512MiB. Tier 1 passed; Tier 2 stopped at the parent-enforced wall cap. No outcome values or selected-move/regret statistics were persisted.

## Tier 1 result

- Focused tests: `mitsake/.venv/Scripts/python.exe -m pytest tests/test_m718_delayed_resolution.py -q` — **5 passed**.
- `mitsake/.venv/Scripts/python.exe scripts/m718_tier1.py` — **PASS**, artifact `M-718_tier1_validation.json`, SHA-256 `0c85c2d59a6e1a86117b78bdf2df588d098ff4e213883d1f2ccdbbc0021b9621`.
- Delayed-resolution shared-information value/action: `0.0`, PLAY. Perfect-information control: `-0.6`, SAFE. Independent mixed-strategy matrix oracle agrees on value 0 and pure PLAY probability 1.
- Real-Game keys merge distinct hidden opponent racks/bag orders at the root and split the opponent's private-rack observation.

## Tier 2 result and interpretation

The fixed-seed probe `mitsake/.venv/Scripts/python.exe scripts/m718_scrabble_probe.py` was terminated by its parent after **6,000ms**. No worker report was produced, no diagnostic values were serialized, and no seed replacement or expanded budget was attempted. Because the registered cap covers fixture discovery, key construction, move generation, and native evaluator calls together, the timeout does not identify which component consumed the budget. The adapter feasibility hypothesis therefore fails as registered; the strategy-fusion mechanism is not falsified. This is not evidence that delayed-resolution search improves or harms Scrabble play.

The probe source is retained at `mitsake/scripts/m718_scrabble_probe.py`. Its fixed fixture seed 7180001 is retired. No Macondo seeds were reserved. M716/M717 cohorts and values were not used. No production defaults, champion, EX-182, or ladder settings changed.

## Reproduction

From `mitsake/`:

```powershell
.\.venv\Scripts\python.exe -m pytest tests/test_m718_delayed_resolution.py -q
.\.venv\Scripts\python.exe scripts/m718_tier1.py
.\.venv\Scripts\python.exe scripts/m718_scrabble_probe.py
```

The last command is recorded as a one-shot timeout and must not be rerun unchanged. A future test requires a new hypothesis and a new fixture/budget registered before execution.

## Research update

The exact counterexample confirms that shared information-set constraints can reverse the PIMC root choice. The Scrabble probe failed before its combined budget yielded structural diagnostics, so the informative limit is presently adapter/runtime feasibility, not strategic value. The next cycle compares different mechanism families rather than silently raising the cap or substituting another fixture.
