# M862 paired-world SR-MCTS source freeze v03

**Freeze time:** 2026-11-22 after amendments 01 and 02, before v03 tests or runner. v01 was never executed; v02 tests stopped before runner and produced no registered-stream outcomes. This is the final permitted source attempt for M862.

## Amendment lineage

- Amendment 01 adds an independent rational enumeration of every leaf's paired/independent reward support and bounds. No algorithm or gate changed.
- v02 focused tests: 3 passed / 1 failed because action-value diagnostics tried to take a minimum over leaves in a fully eliminated subtree. No runner or registered streams were touched.
- Amendment 02 computes diagnostic action minima over all sampled leaves without affecting elimination or the final survivor; adds the regression assertion. It retires the unused v02 block 8620001-8620256 and reserves fresh discovery labels 86210001-86210128 and confirmation labels 86210129-86210256. No reward, algorithm gate, budget, epsilon, or bootstrap changed.

Run the focused suite once; only if it passes, run the runner once. Any v03 failure ends M862 without another repair or replay.

## Environment and reproduction

- Repository: `C:\GitHub\scrabble`; preserve all pre-existing work.
- Interpreter: `mitsake/.venv/Scripts/python.exe`, Python 3.13.14.
- From `C:\GitHub\scrabble\mitsake`: `.venv\Scripts\python.exe -m pytest tests/test_m862_srmcts.py -q`, then `.venv\Scripts\python.exe scripts/m862_srmcts.py`.
- Combined parent cap 30 seconds. Output directory `ai-vault-scrabble/AI_Vault/experiments/children/M-862/`.
- No v03 retries. Do not reuse 8620001-8620256.

## SHA-256 manifest

Captured before v03 execution:

| File | SHA-256 |
|---|---|
| `ai-vault-scrabble/AI_Vault/experiments/M-862_three-family_slate.md` | `5b58264142bcb3bdd2180cd32b001a641d5cfa25752da52fcd939635634f4016` |
| `ai-vault-scrabble/AI_Vault/experiments/M-862_paired_srmcts_preregistration.md` | `7689e24a5dce2e02ad703f2ee677023e13f279f7a916bcc3af41032749e6a6ed` |
| `ai-vault-scrabble/AI_Vault/experiments/M-862_amendment01_marginal_support_audit.md` | `346f91c001df8f7803a8265ebe2a8de170cd4a6d768b7b3f8a42f3feb835d51d` |
| `ai-vault-scrabble/AI_Vault/experiments/M-862_amendment02_eliminated_value_report.md` | `eca87132fad6822e0fe0d0f88b6ae07223a6ef08c81f64e82dd18ecf04cba73a` |
| `mitsake/scrabble_engine/m862_srmcts.py` | `74e5d94e976f1fbf584ebf10e62bd2e22e0ea56553519ee41d247ac7a4efdeee` |
| `mitsake/scripts/m862_srmcts.py` | `e45e7ca825af2908b3c83223e63064a7b129addd268301aa0349f9fea014e570` |
| `mitsake/tests/test_m862_srmcts.py` | `7650a09945b7c09b141d4d62f5fe203f730315117d0e275b78727eb40e4b7efb` |

The independent source/purpose limits remain in the v02 freeze. The paired algorithm has no transferred theorem guarantee.
