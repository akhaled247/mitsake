# M860 OOS source freeze v01

**Freeze time:** 2026-11-22, before any M860 fixture, test, or runner execution.
**Status:** immutable for the registered one-shot Tier 1 run. A source mismatch or correctness failure stops the run; any repair requires a recorded amendment and a new freeze before execution.

## Frozen claim and limits

The exact hypothesis, mechanisms, test game, gates, streams, budgets, and stop rules are in `M-860_oos_nonlocality_preregistration.md`. The family comparison is in `M-860_three-family_slate.md`. This freeze does not establish Scrabble transfer or playing strength and authorizes no production change.

## Environment and reproduction

- Repository: `C:\GitHub\scrabble`; preserve the pre-existing dirty worktree.
- Interpreter: `mitsake/.venv/Scripts/python.exe`, Python 3.13.14.
- From `C:\GitHub\scrabble\mitsake`, in this order: `.venv\Scripts\python.exe -m pytest tests/test_m860_oos.py -q`; then `.venv\Scripts\python.exe scripts/m860_oos.py`.
- One combined parent wall cap: 30 seconds. No retries or changes after observing outputs. Record exit status, total wall time, full test output, runner JSON, and source hashes.
- The runner's stream IDs are synthetic PRNG stream labels only, not Scrabble or official match seeds.

## SHA-256 manifest

Hashes were captured before the first experiment execution:

| File | SHA-256 |
|---|---|
| `ai-vault-scrabble/AI_Vault/experiments/M-860_three-family_slate.md` | `5bfe892a4106b0eb9b5e466f7e4a9f230b3e29464c305e4591eea95a97432596` |
| `ai-vault-scrabble/AI_Vault/experiments/M-860_oos_nonlocality_preregistration.md` | `3a4555b0971bd3145bea1e227f4740c265e75a8eba1e4a143c6f7687a4d6722e` |
| `mitsake/scrabble_engine/m860_oos.py` | `5e77f0e5cf5b6aeac25fda30bd95bf6a3f697bd0f4ffb34be231e6e74a6f1097` |
| `mitsake/scripts/m860_oos.py` | `df204256c0be1f28757692fec39d3f44d764f7a7253802d8ee5560bda9e07075` |
| `mitsake/tests/test_m860_oos.py` | `8eba7447b823800e1b4d83b6119bbb5086fd807c902af6e44288506c947f1469` |

The runner includes the independent exact strategy/exploitability oracle, paired arm comparison, frozen bootstrap, and registered pass gates. Focused tests check exact values, all terminal mixture probabilities, the sampled counterfactual-regret estimator by full enumeration, zero-sum terminal utilities, and information-set reach/policy normalization.

## Research provenance

The OOS mechanism is independently reimplemented, not copied. Primary reference and transfer limits are documented in the preregistration: Lanctot, Lisý & Bowling (AAMAS 2015), OpenSpiel OOS header at frozen upstream HEAD `4956843d7375e29a4c986425c66f897d7ac15340`. No Scrabble lexicon, position, game seed, Macondo run, or cloud resource is used.
