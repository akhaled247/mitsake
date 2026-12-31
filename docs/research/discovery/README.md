# Discovery capability layer

This directory hosts the lightweight harness for interdisciplinary reasoning,
mathematical verification, cross-domain transfer, automated local algorithm
search, and event-triggered strategic reconsideration. It improves **how the main
agent finds and evaluates directions**; it does not develop the engine and does
not alter the main session's model, prompt, active goal, or experiments.

Installed skill:
`.opencode/skills/interdisciplinary-algorithm-discovery/SKILL.md`
(project-local, selective activation, MIT).

## Files

| Path | Role |
| --- | --- |
| [PLATEAU_2026-12-27.md](PLATEAU_2026-12-27.md) | Guarded search, screen selection, opening geometry and bag timing. Includes reproducible offline checks and the paused research handoff. |
| `CAPABILITY_AUDIT.md` | Audit of existing skills/tools, support vs guidance-only, redundancies, historical stagnation evidence, gaps |
| `EXTERNAL_RESOURCES.md` | Verified external frameworks/libraries/skills.sh check, maintenance/license/dependency/security notes, disposition |
| `PROTOCOL.md` | Bounded discovery protocol: divergence/convergence, 10-field transfer, math contract, triggers, portfolio, automated search, literature, knowledge transfer, independent perspective |
| `transfer_library.jsonl` | Append-only machine-readable transfer records (8 seeded entries) |
| `TRANSFER_LIBRARY.md` | Human-readable index/status and update rules |
| `stagnation_scan_2026-12-26.json` | Saved read-only trigger scan output (evidence for audit) |
| `tools/discovery_tools.py` | Stdlib deterministic CLI: `triggers`, `validate-proposal`, `bayes`, `ev`, `evsi`, `transfer-search` |
| `tools/EXAMPLES.md` | Compact input examples/schemas for every CLI command |
| `tests/test_discovery_tools.py` | 16 known-answer/unit tests (all pass) |
| `evaluation/` | Bounded empirical baseline-vs-enhanced harness evaluation (tasks, rubric, scorer, responses, report) |
| `../MAIN_SESSION_DISCOVERY_DIRECTIVE.md` | Concise directive delivered via existing non-interrupting session inbox mechanism |
| `../MAIN_SESSION_TOOLING_DIRECTIVE.md` | Concise tooling update queued for evidence/ledger/status and position-lab tools |

## Quick commands

```powershell
$py = 'C:\GitHub\scrabble\mitsake\.venv\Scripts\python.exe'

# Stagnation/strategic reconsideration signals (read-only)
& $py docs\research\discovery\tools\discovery_tools.py triggers

# Search transfer knowledge selectively
& $py docs\research\discovery\tools\discovery_tools.py transfer-search --query "OCBA ranking selection"

# Validate a structured proposal (stage-proportional; default strict confirmation)
& $py docs\research\discovery\tools\discovery_tools.py validate-proposal --file proposal.json --stage exploration
& $py docs\research\discovery\tools\discovery_tools.py validate-proposal --file proposal.json --stage confirmation --require-transfer

# Exact finite probability/decision math (JSON input file or stdin)
& $py docs\research\discovery\tools\discovery_tools.py bayes --file bayes_problem.json
& $py docs\research\discovery\tools\discovery_tools.py ev --file actions.json
& $py docs\research\discovery\tools\discovery_tools.py evsi --file signal_problem.json

# Tests
& $py -m unittest discover -s docs\research\discovery\tests -p "test_*.py" -v
```

## Design boundaries

- **No dependencies installed**: stdlib + already-present SymPy/NumPy/NetworkX
  documented; SciPy/Z3/OR-Tools/Hypothesis/PyMC/JAX remain absent.
- **No external services, paid APIs, or inference** used by the tools; the
  evaluator used a bounded set of fresh-context subagents (disclosed in the
  evaluation report).
- **No hard-coded live research values** in tools; trigger inference derives
  direction/outcome from the experiment register. A few generic domain keywords
  drive transparent heuristic family labels.
- **Selective activation**: skill loads only for direction/bottleneck/stagnation/
  synthesis triggers, not routine edits. Main agent receives a concise directive
  in the existing inbox mechanism, not this prompt or whole library.
- **No gate weakening**: correctness, seed lifecycle, preregistration,
  confirmation, integrity, adoption, and champion rules remain authoritative for
  confirmation/promotion. Stage-aware methodology
  (`docs/research/METHODOLOGY.md`) permits lightweight exploration/mechanism
  development and conditional reconsideration without bypassing those gates.

## Context/overhead summary

See `evaluation/EVALUATION_REPORT.md` for measured file sizes, approximate token
overhead per selectively loaded artifact, evaluation scores, and limitations.
