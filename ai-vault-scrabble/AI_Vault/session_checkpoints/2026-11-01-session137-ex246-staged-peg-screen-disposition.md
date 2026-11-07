# Session 137 checkpoint: EX-246 staged PEG screen disposition

Date: 2026-11-01  
Initiative: `NWL23-MACONDO-ELITE`  
Phase: `S-BELIEF-SEARCH-CORE`  
Rung: 13 `macondo-simming` remains **BLOCKED**.

## Work completed

- Surveyed MAGPIE/Macondo staged pre-endgame search mechanics and preregistered EX-246 under the post-EX-239 exploration policy: integrated package, 6,000 ms/decision, 2-hour five-game screen, and 4-hour combined exploration confirm when justified.
- Registered EX-246 blocks before prereg/code. Original treatment seeds `20264626`–`20264630` completed but were lost as evidence when JSON merge failed. Registered replacement treatment seeds `20264661`–`20264665` before Amendment 1.
- Implemented one-bag stage-zero enumeration and top-four known-rack bounded continuation, native/Python/panel/timeline wiring, and PEG diagnostics. Release build and 28 Rust tests passed. Full pytest passed twice after the core implementation; final run after the merger fix: **460 passed, 1 skipped in 388.47s**.

## EX-246 result

Valid replacement JSON: `experiments/bench-external/EX-246_scrun_20264661_5games.json`. Exact treatment command is recorded in `experiments/EX-246_staged_one_bag_preendgame_results.md`.

- Five-game mean spread **−67.8**, 95% CI **−153.54 to +17.94**, score rate **0.20**, record 1–4. This meets the preregistered crushed threshold.
- Mean search time 5,432 ms/decision; 28/59 decisions hit the 6,000 ms cap.
- PEG diagnostics: four finalists in one eligible decision, zero completed worlds, zero nodes, one fallback, 5,856.5 ms. Fidelity gate failed because the treatment produced no refined value.
- No matched-control screen, confirm, or guardrail was run under the preregistered stop rule. No promotion.
- Same-seed replay stalled with the Macondo helper at 4.36 GB and no JSONL rows; the process was stopped. No ply-level loss attribution is claimed.

## Seed disposition

Consumed: original treatment `20264626`–`20264630` (complete games, missing panel JSON) and replacement treatment `20264661`–`20264665` (valid JSON). Reserved but unused and unavailable for recycling: matched control `20264631`–`20264635`, treatment/control confirms `20264636`–`20264655`, and guardrail `20264656`–`20264660`.

## Routing

M-261/EX-246 is disposed. M-262 surveys the next distinct mechanism under `RESEARCH-EXPLORATION-POLICY.md`. Keep rung 13 blocked and promotion on the official EX-182 confirm court. The worktree is intentionally dirty; no commit was requested.
