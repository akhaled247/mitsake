> **Derived/historical summary overlay (entries below end at 2026-12-25; not current authority).** Verify every claim against the cited original artifact; later results through M1472+ exist in `EXPERIMENTS.jsonl`/vault and are not summarized here. Do not use this page as current experiment status.

# Results overlay

Canonical results and uncertainty live in:
- `ai-vault-scrabble/AI_Vault/BASELINE_RESULTS.md`
- `ai-vault-scrabble/AI_Vault/RESEARCH_LOG.md`
- `ai-vault-scrabble/AI_Vault/experiments/` (per-experiment JSON/MD closeouts)
- `docs/plan/benchmark-seeds.md` (seed lifecycle)

Append concise validated findings here only when a new experiment closes, with:
experiment id, mechanism, effect size + uncertainty (e.g., paired-cluster 95% CI),
exact seed block, compute budget/thinking time, artifact path, disposition, and
remaining limitations. Never present proxies or exploratory screens as strength
claims. Missing metrics are failures, not successes.

## 2026-12-25 session findings
- M1417 (screen only, 20 fresh clusters vs Macondo SIG v1.0.8 go auto): top-12 x 4-trial depth-1 candidate 17-0-23 vs champion 14-0-26; paired MP delta +0.075 (95% CI [-0.125,+0.250]), spread +9.125 ([-33.425,+50.250]); both audits passed under 2,100 ms ceiling. Screen gate passed; M1418 60-cluster independent confirmation in flight. No default/adoption change.
- M1413 spatial root proposal closed negative (-0.0531 MP, spread -21.29, 60 roots).
- M1414 endgame-aware bag-empty flag: +0.025 MP ([-0.075,+0.125]), spread -3.275 ([-15.20,+9.05]); screen gate failed; flag remains opt-in.
- M1415 first pre-endgame screen integrity stop (control Macondo decision 2,053.166 ms > 2,050 ms; no outcome inference; seed pre-marker error disclosed).
- M1416 fitted bag-1-12 pre-endgame table regressed: MP -0.025, spread -9.675 (CI [-18.65,-1.325]); closed, not retuned.
- Fresh exact diagnostic (200 bag-empty roots, seeds 141510201-400): endgame-aware flag changed 110/200 actions; 69 paired exact proofs all tied W/D/L (0 regrets both).

- M1418 independent 60-cluster confirmation (2026-12-25): top-12 depth-1 candidate 42-2-76 vs control 44-0-76; paired MP -0.0083 (95% CI [-0.1292,+0.1125]), spread +11.250 ([-6.683,+29.392]); integrity/clock audits passed under 2,100 ms; confirmation gate failed; no default change.

- M1419 equity_lead_floor=5.0 screen (20 clusters, 40 games/arm): candidate 14-0-26 vs control 17-0-23; MP -0.075 (95% CI [-0.175,+0.025]), spread -2.8 ([-21.05,+17.375]); both audits passed; closed/no advance.
