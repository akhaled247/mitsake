# M-190 — Determinism harness v2 results

**Command:**

```text
cd ai-vault-scrabble
.\.venv\Scripts\python.exe scripts/determinism_replay_smoke.py --seed 20263571 --game-index 0
```

**Artifact:** `M-147_determinism_dual_run_stdout.json` (`harness_version`: **2**, `move_diff` on fail)

**Outcome:** **FAIL** (exit **1**) — dual Macondo replay still diverges; owner pin list recorded in JSON.

**Contract:** `M-147_determinism_replay_contract.md` § Harness v2.
