# M873 source freeze v01 ? finite active-context information test

**Frozen:** 2026-11-22, before tests. Seedless Tier 1 only. The test validates exact mutual information, hidden-rack marginalization, posterior style inference, expected log loss, and deterministic context ranking on finite normalized models. It does not certify Scrabble transfer or strength.

Exact command from `mitsake/`:

```powershell
.\.venv\Scripts\python.exe -m pytest --tb=line --override-ini addopts= -q tests/test_m873_active_context.py
```

Maximum 60 seconds. Recompute all frozen hashes from repository root with stop-on-error before the single focused run. On any mismatch/failure, preserve the result and stop; no repair/replay under this freeze. No game factory or seed manifest is used at this tier.

## SHA-256 frozen inputs

```text
ff27742cb3d5861cec8d3a76b134ad13253a8e6cf9399d39d99c5829cdb9a243  ai-vault-scrabble/AI_Vault/experiments/M-873_three_family_slate.md
dcf1c77c9b7a5b2fba7351c59eb7750e6ef047b4b083439e960fcf49896ddea2  ai-vault-scrabble/AI_Vault/experiments/M-873_prior_art_audit.md
d852eeb50ffe93287c44e0a28696ca007eabf5d93507c4f769a4c8b298c7b172  ai-vault-scrabble/AI_Vault/experiments/M-873_active_context_information_preregistration.md
505f464f0da1b517c0b2e19de8f711b74f0da118e4e9859866d5a988729d25ae  mitsake/scrabble_engine/m873_active_context.py
d97db54be552392b3200b9cc7db4cb71b252d0035b6ba7bcca898d90af97692a  mitsake/tests/test_m873_active_context.py
41c6379f3d16585bc0181850ed36b9b39c160251e55464debffe360973da23c9  mitsake/pyproject.toml
```
