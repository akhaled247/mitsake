# M861 POMCP source freeze v01

**Freeze time:** 2026-11-22, before any M861 test or runner execution.
**Status:** one-shot frozen Tier 1 run. A source/hash mismatch, correctness failure, or timeout stops the run; any repair requires a documented amendment and new freeze before execution.

## Frozen claim and limits

The game family, exact noisy/perfect/null channels, independent rational oracle, comparator, seeds, trajectory budget, gates, and stop rules are frozen in `M-861_pomcp_observation_tree_preregistration.md`. Candidate selection and source-transfer analysis are in `M-861_three-family_slate.md`. This experiment is synthetic only and changes no production path or default.

## Environment and reproduction

- Repository: `C:\GitHub\scrabble`; preserve the pre-existing dirty worktree.
- Interpreter: `mitsake/.venv/Scripts/python.exe`, Python 3.13.14.
- From `C:\GitHub\scrabble\mitsake`, run in order: `.venv\Scripts\python.exe -m pytest tests/test_m861_pomcp.py -q`, then `.venv\Scripts\python.exe scripts/m861_pomcp.py`.
- One combined parent wall cap: 30 seconds. Record exit codes, complete stdout/stderr, wall time, and hashes. No retry or tuning on the registered seed set.
- Output directory: `ai-vault-scrabble/AI_Vault/experiments/children/M-861/`.

## SHA-256 manifest

Hashes captured before first test/runner execution:

| File | SHA-256 |
|---|---|
| `ai-vault-scrabble/AI_Vault/experiments/M-861_three-family_slate.md` | `951557760d68d75fe84c591ccd7532e4c926c6e68be82011d1e263bea7009455` |
| `ai-vault-scrabble/AI_Vault/experiments/M-861_pomcp_observation_tree_preregistration.md` | `eb36cc7228057c424a3e596ea48df07a9c1dbda2af8c87173fa36070647c37c2` |
| `mitsake/scrabble_engine/m861_pomcp.py` | `d5356afd04d6f10eb2096b6a8b4bbe0ba07a7b164f5c0182534e9379f893e7e9` |
| `mitsake/scripts/m861_pomcp.py` | `2c547c39ec32912b1599cccb927162160d6fe3156c2a248c3f8105d921055c26` |
| `mitsake/tests/test_m861_pomcp.py` | `48873d5ebede395e3e1d6831f947285ef189da2fc8c806d0811742ce4e5f16df` |

The treatment samples hidden state at the root and indexes later guess nodes by observation only. The leaked-state control is intentionally separate and test-only. The script's exact oracle uses rational likelihoods and explicit hidden-state/observation enumeration without treatment imports; the runner also compares treatment channel probabilities with that independent rational specification.

## Prior art and provenance

Silver & Veness (2010), https://www.davidsilver.uk/wp-content/uploads/2020/03/pomcp.pdf. The experiment reimplements the bounded history-tree mechanism; no source code is copied. M838 is not reused: M861 adds a stochastic observation update and three-state posterior choice; its seeds, utilities, and outputs are distinct.
