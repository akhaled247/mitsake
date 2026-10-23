# M-94 / M-101 — Simming loss static CGP parity audit (EX-147 pattern)

**Run:** 2026-10-22 (session E + session L scale-up)  
**git:** `663343e`  
**Artifact:** `bench-external/M-94_simming_loss_audit.json`  
**Panel source:** EX-184 main 20g (`20263421+` losses)

## Summary (M-101 — 4 loss games)

| Metric | Value |
| --- | --- |
| Loss seeds replayed | 4 (`20263421`, `20263422`, `20263423`, `20263425`) |
| Positions audited | 16 (4 per game, EX-182 court replay vs `macondo-simming`) |
| Pass rate | **0.875** (14/16) |
| Errors | 0 |
| Move-count failures | 1 |
| Strict top-equity mismatches | 4 |

**Gate vs EX-147 bar (≥ 0.90):** **FAIL** by 0.025 — unchanged from M-94 2-game sample (0.875 on 8 positions).

## Mechanism

L1 static movegen/equity largely aligns with Macondo gen on simming **loss** trajectories; binding gap is unlikely to be wholesale illegal tops (cf. EX-147 **PASS** on level-5 losses). Residual failures are move-count breadth (30-gen cap) and rank-1 equity disagreement on a subset of snapshots — not systematic collapse.

## Commands

```text
cd ai-vault-scrabble
$env:MACONDO_CGP_BOT_TIMEOUT_SIM='1200'
.\.venv\Scripts\python.exe scripts/simming_loss_audit.py --max-loss-games 2 --max-positions-per-game 4
.\.venv\Scripts\python.exe scripts/simming_loss_audit.py --max-loss-games 4 --max-positions-per-game 4
```
