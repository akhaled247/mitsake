# M862 paired-world SR-MCTS source freeze v01

**Freeze time:** 2026-11-22, before any M862 focused test or result-producing execution. No seed has been sampled by the M862 implementation.

## Frozen scope

The exact max-min table, aligned/null/heterogeneous shock regimes, fixed-budget SR-MCTS schedule, paired and independent controls, held-out confirmation block, gates, bootstrap, and source-transfer limits are in `M-862_paired_srmcts_preregistration.md`. Candidate selection and prior-art audit are in `M-862_three-family_slate.md`. The source theorem assumes independent leaves and does not cover the paired treatment.

## Environment and reproduction

- Repository: `C:\GitHub\scrabble`; preserve the pre-existing dirty worktree.
- Interpreter: `mitsake/.venv/Scripts/python.exe`, Python 3.13.14.
- From `C:\GitHub\scrabble\mitsake`, run in order: `.venv\Scripts\python.exe -m pytest tests/test_m862_srmcts.py -q`; then `.venv\Scripts\python.exe scripts/m862_srmcts.py`.
- One combined parent wall cap: 30 seconds. Record complete stdout/stderr, exit status, wall time, and hashes under `experiments/children/M-862/`.
- Discovery labels: 8620001-8620128. Held-out confirmation labels: 8620129-8620256. No stream reuse, post-discovery tuning, or retry.

## SHA-256 manifest

Hashes captured before first test/runner execution:

| File | SHA-256 |
|---|---|
| `ai-vault-scrabble/AI_Vault/experiments/M-862_three-family_slate.md` | `5b58264142bcb3bdd2180cd32b001a641d5cfa25752da52fcd939635634f4016` |
| `ai-vault-scrabble/AI_Vault/experiments/M-862_paired_srmcts_preregistration.md` | `7689e24a5dce2e02ad703f2ee677023e13f279f7a916bcc3af41032749e6a6ed` |
| `mitsake/scrabble_engine/m862_srmcts.py` | `045200375d450243f46d4a9025980d1d4937ba00f588d7789ff7ec58ba3b6bc5` |
| `mitsake/scripts/m862_srmcts.py` | `3aa2ea082245d1d68d887b0d89bec1e8bc5162e6c4ff43814cbd9b967a32db18` |
| `mitsake/tests/test_m862_srmcts.py` | `01ebfd94324546f6c85a56956cc867bb9c0d930a5f04f01eee6558b9cc2bfa88` |

## Verification design

The runner uses an independent rational oracle and separately compares treatment leaf means with the rational table. Focused tests compare the implementation's phase schedule/elimination outcome against a distinct pseudocode translation on a deterministic tree, check exact max-min values, paired versus independent shock pathways, and the per-call cap. All actual leaf calls and per-leaf counts are emitted for audit.

## Source provenance

Li, Nguyen & Jun, *epsilon-Good Action Identification in Fixed-Budget Monte Carlo Tree Search*, arXiv:2605.11324v1, 11 May 2026. Algorithm 2 is reimplemented from the paper description; no source code copied. The paired-world extension is a new hypothesis and carries no theorem claim from the independent-leaf analysis.
