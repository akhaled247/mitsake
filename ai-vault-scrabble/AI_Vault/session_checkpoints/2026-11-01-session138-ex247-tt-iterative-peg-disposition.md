# Session 138 checkpoint: EX-247 TT iterative PEG disposition

Date: 2026-11-01  
Initiative: `NWL23-MACONDO-ELITE`  
Phase: `S-BELIEF-SEARCH-CORE`  
Rung: 13 `macondo-simming` remains **BLOCKED**.

## M-262 / EX-247 package

- Surveyed chess iterative deepening and transposition tables, citing Marsland's IJCAI-83 alpha-beta comparison and official Stockfish search mechanisms. No GPL code was copied.
- Registered treatment/control screen, exploration-confirm, and guardrail blocks before preregistration.
- Implemented a 1,500 ms balanced two-world stage-zero screen and a 4,500 ms TT-backed iterative depth 1–3 continuation for four finalists. Stage-one values are accepted only when every physical world reaches depth three.
- Release build and 29 Rust tests passed. Full pytest passed: **463 passed, 1 skipped in 397.45s**.

## Screen result

Valid JSON: `experiments/bench-external/EX-247_scrun_20264666_5games.json`.

- Mean spread **−54.8**, 95% CI **−141.48 to +31.88**, score rate **0.40**, record 2–3. The treatment meets the preregistered crushed rule.
- Mean search time 5,612 ms/decision; 31/65 decisions hit the 6,000 ms cap.
- Four one-bag activations completed the balanced stage-zero screen for 12 candidates over two common worlds (48 candidate-world evaluations). Four finalists per activation produced 16 total finalist slots.
- Only five physical worlds completed at stage one; no finalist completed all eight worlds at depth three. All four activations fell back.
- TT: 3,114 probes, zero hits, zero cutoffs. No evidence of transposition reuse on this search horizon.
- Same-seed replay was withheld because the preceding EX-246 replay on the same court stalled with Macondo at 4.36 GB, above the documented helper hazard. No ply-level loss pattern is claimed.
- No matched-control screen, exploration confirm, or guardrail was run under the stop rule. No rung promotion.

## Seed disposition

Consumed: treatment screen `20264666`–`20264670`. Reserved but unused and unavailable for recycling: matched-control screen `20264671`–`20264675`, confirms `20264676`–`20264695`, guardrail `20264696`–`20264700`.

## Routing

M-262/EX-247 is disposed. M-263 surveys a distinct next mechanism under `RESEARCH-EXPLORATION-POLICY.md`. Keep rung 13 blocked and promotion on the official EX-182 court. Worktree remains dirty; no commit requested.
