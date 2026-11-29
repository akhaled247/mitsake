# M861 POMCP source freeze v03

**Freeze time:** 2026-11-22, after amendments 01 and 02 and before corrected v03 tests or runner. This is the final permitted source attempt under the current one-shot protocol.

## Amendment lineage

- v01: tests stopped 3/4 before runner because float `1/3` was compared to rational `1/3`; preserve original output.
- Amendment 01: uses explicit `1e-15` channel representation tolerance; separates smoke tests from runner seeds; retires label 8610001 and reserves 8611001-8611016.
- v02: all four focused tests passed, but runner crashed before the scenario/seed loops with an unbound `state` in a source-side channel-agreement expression. No trajectories were consumed. Preserve v02 outputs.
- Amendment 02: binds the state index explicitly, retires attempted labels 8611001-8611016, and reserves fresh labels 8612001-8612016. No gate, budget, channel, utility, or treatment changed.

The v03 focused suite may run once; only if it passes may the runner execute once. Any v03 failure ends this experiment without another repair or replay.

## Environment and reproduction

- Repository: `C:\GitHub\scrabble`; preserve pre-existing dirty files.
- Interpreter: `mitsake/.venv/Scripts/python.exe`, Python 3.13.14.
- From `C:\GitHub\scrabble\mitsake`: `.venv\Scripts\python.exe -m pytest tests/test_m861_pomcp.py -q`, then `.venv\Scripts\python.exe scripts/m861_pomcp.py`.
- Combined parent wall cap: 30 seconds. Output directory: `ai-vault-scrabble/AI_Vault/experiments/children/M-861/`.
- No retries; do not reuse 8610001-8610016 or 8611001-8611016 for runner inference.

## SHA-256 manifest

Captured before v03 execution:

| File | SHA-256 |
|---|---|
| `ai-vault-scrabble/AI_Vault/experiments/M-861_three-family_slate.md` | `951557760d68d75fe84c591ccd7532e4c926c6e68be82011d1e263bea7009455` |
| `ai-vault-scrabble/AI_Vault/experiments/M-861_pomcp_observation_tree_preregistration.md` | `eb36cc7228057c424a3e596ea48df07a9c1dbda2af8c87173fa36070647c37c2` |
| `ai-vault-scrabble/AI_Vault/experiments/M-861_amendment01_float_oracle_and_seed_collision.md` | `f4c61e809ecb6a888d662e889fd8d501e0d9351102f49897892d1fd22473f4b8` |
| `ai-vault-scrabble/AI_Vault/experiments/M-861_amendment02_pretrajectory_runner_nameerror.md` | `c45ccb8010cb8954feaa5df03eb8fa4b392c2270469f18dc6c4395bcff840b55` |
| `mitsake/scrabble_engine/m861_pomcp.py` | `d5356afd04d6f10eb2096b6a8b4bbe0ba07a7b164f5c0182534e9379f893e7e9` |
| `mitsake/scripts/m861_pomcp.py` | `2cb4250be799a2cd5157537a8311080a4fea7edaf352fd36943d9944b915e94f` |
| `mitsake/tests/test_m861_pomcp.py` | `e8d844d01957caaa996f8a399a7b6b37df07bd287b898374070a4f97a9f3081e` |

## Limits

The treatment samples from the exact root prior and uses observation-only child keys. The independent exact oracle is rational and enumerates all hidden-state/observation pairs. Even a pass validates only this finite history-tree mechanism. No Scrabble transfer, strength claim, production change, or champion promotion follows.
