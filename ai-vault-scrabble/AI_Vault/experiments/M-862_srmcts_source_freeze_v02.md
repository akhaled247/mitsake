# M862 paired-world SR-MCTS source freeze v02

**Freeze time:** 2026-11-22, after amendment 01 and before any M862 test or runner execution. Freeze v01 is preserved as a pre-run source snapshot; it was never executed.

## Amendment

Final review found that v01 did not independently enumerate the complete paired/independent leaf reward supports required by the preregistration. Amendment 01 adds rational four-outcome support enumeration for every leaf and shock regime, compares it with treatment formulas, and makes support/bounds a frozen runner gate and focused test. No algorithm, reward, threshold, stream, budget, or bootstrap changed. See `M-862_amendment01_marginal_support_audit.md`.

## Environment and reproduction

- Repository: `C:\GitHub\scrabble`; preserve the pre-existing dirty worktree.
- Interpreter: `mitsake/.venv/Scripts/python.exe`, Python 3.13.14.
- From `C:\GitHub\scrabble\mitsake`, in order: `.venv\Scripts\python.exe -m pytest tests/test_m862_srmcts.py -q`; then `.venv\Scripts\python.exe scripts/m862_srmcts.py`.
- One combined parent wall cap: 30 seconds. Output directory: `ai-vault-scrabble/AI_Vault/experiments/children/M-862/`.
- Discovery seeds 8620001-8620128; held-out confirmation seeds 8620129-8620256. No retries or stream reuse.

## SHA-256 manifest

Captured before any test/runner execution:

| File | SHA-256 |
|---|---|
| `ai-vault-scrabble/AI_Vault/experiments/M-862_three-family_slate.md` | `5b58264142bcb3bdd2180cd32b001a641d5cfa25752da52fcd939635634f4016` |
| `ai-vault-scrabble/AI_Vault/experiments/M-862_paired_srmcts_preregistration.md` | `7689e24a5dce2e02ad703f2ee677023e13f279f7a916bcc3af41032749e6a6ed` |
| `ai-vault-scrabble/AI_Vault/experiments/M-862_amendment01_marginal_support_audit.md` | `346f91c001df8f7803a8265ebe2a8de170cd4a6d768b7b3f8a42f3feb835d51d` |
| `mitsake/scrabble_engine/m862_srmcts.py` | `045200375d450243f46d4a9025980d1d4937ba00f588d7789ff7ec58ba3b6bc5` |
| `mitsake/scripts/m862_srmcts.py` | `5459eefa79392430085b8914dc464c5e326af3250fe054e23d973cc403babc05` |
| `mitsake/tests/test_m862_srmcts.py` | `0fc78be80277d57a9c2053e4a756dd5cb5e8010fc0fb738243be8082471200e5` |

## Verification scope

The runner uses a standalone rational max-min oracle, exact mean-table agreement, rational four-point reward-support comparison for paired and independent modes, reward bounds, and actual leaf-call cap checks. Tests compare the paper-style phase/elimination procedure with an independently written reference on a deterministic table. The paired treatment remains outside the source paper's independent-leaf guarantee.
