# Discovery capability evaluation

Lightweight paired evaluation of **baseline harness** vs **enhanced discovery
harness** (new skill + tools + transfer library) on two representative tasks.

- Tasks: `tasks/E1_hidden_info_math.md` (known-answer hidden-information/EVSI
  problem) and `tasks/E2_cross_domain_transfer.md` (open-ended cross-domain
  transfer + falsification design).
- Conditions: fresh-context subagents, inherited same model and reasoning effort
  (`opencode-go/deepseek-v4.1-flash#high`), same task text and output schema;
  baseline received no new skill/tool instructions; enhanced was told to read the
  new skill and use its deterministic tools where useful. One response per cell.
- Scorer: `score_responses.py` (E1 exact fractions/decimals and reasoning key;
  E2 schema/logic checks). Blinded qualitative judge reads anonymized proposals
  `judge/proposal_P.json` (baseline) and `judge/proposal_Q.json` (enhanced).
- Results: `results/E1_*.json`, `results/E2_*.json`, `results/scores.json`,
  `results/source_audit.json`; optional `results/judge_result.json` if the
  blinded judge completes. Full analysis and limitations in
  `EVALUATION_REPORT.md`.

Re-run scoring:
```powershell
mitsake\.venv\Scripts\python.exe docs\research\discovery\evaluation\score_responses.py --dir docs\research\discovery\evaluation\results
```
