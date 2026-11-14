# M524 results: Macondo decision-budget characterization

**Disposition: INVALID FOR PAIRED INFERENCE. Retire all reserved seeds 20269648-20269667; no replacement or pooling.**

The 3.0-second control completed 20/20 legal games, but one Mitsake decision exceeded the preregistered 1,200ms limit, violating the paired integrity gate. The 1.2-second Macondo treatment then failed during an endgame after seven complete games and one partial game (seed 20269655). The helper logged `context deadline exceeded`, followed by a Macondo v0.13.9 `endGameBest` panic (`index out of range [0] with length 0`). The treatment panel did not produce a complete result JSON. Do not calculate or interpret a paired strength estimate.

The 38-file post-run audit matched every frozen input. The control Macondo median decision time was 3,107ms (244 decisions); the partial 1.2s treatment median was 1,099.8ms (99 decisions). Thus the helper clock override does alter actual runtime in full games, but the 1.2s budget is not robust to the opponent's endgame path. M523's fixed opening probe did not expose this late-game failure. Control mean spread (+0.1) is arm-only descriptive data and is not compared with the incomplete treatment.

## Artifacts

- Preregistration and 38-file implementation freeze: adjacent `M-524_*` files.
- Control panel/trace/log: `M-524_control.json`, `.jsonl`, `.log`.
- Partial treatment trace/log: `M-524_treatment.jsonl`, `.log`.
- Supervisor and audit: `M-524_supervisor.json`, `M-524_integrity_audit.json`.
- Reproduction command: from `mitsake/`, `PYTHONPATH=. .venv/Scripts/python.exe scripts/m524_macondo_budget_characterization.py`.

No strength conclusion, promotion, or default change. Do not repeat the 1.2s Macondo arm unchanged. Next candidate: test equal 3.0s decision budgets (allowed exploration clock) with a separate warmed Mitsake deadline-feasibility gate before any game panel; preserve the official EX-182 court unchanged.
