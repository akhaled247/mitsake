# EX-249 results: aspiration windows for bounded PEG

## Disposition

**Exploration inconclusive; fidelity gate failed; no confirm and no promotion.** The completed treatment screen was +4.8 (95% CI −79.96 to +89.56), score rate .60 (3–2). PEG screened 12 stage-zero candidates and selected four finalists, but completed zero physical finalist worlds and fell back once. No aspiration fail-low/high or aspiration re-search occurred. Thus EX-249 did not exercise the intervention in a completed continuation and cannot support a strength claim. Per preregistration, stop after screen.

The independent control screen on `20264741`–`20264745` was interrupted by the owner before a completed-game line or JSON; mark the entire block consumed. It supplies no control estimate or treatment-control comparison. No exploration confirm or guardrail was launched. Rung 13 remains blocked; formal promotion stays on EX-182.

## Panel and diagnostics

Treatment: five games, wins 3, losses 2, mean spread +4.8 (95% CI [−79.96,+89.56]), score rate .60, cap-hit fraction .339, mean reported search time 4,679 ms/decision, panel wall time 1,002.6 s. Individual spreads were +21, +117, −21, +50, and −143.

PEG diagnostics: 12 stage-zero candidates, four finalists, zero worlds completed, one fallback, 13,391 continuation nodes, 364 TT probes, zero TT hits, aspiration fail-low 0, fail-high 0, re-searches 0. This is an activation/fidelity failure, not a negative evaluation of aspiration behavior.

Same-seed timeline replay: [`EX-249-treatment-screen.jsonl`](traces/EX-249-treatment-screen.jsonl), 117 turns across five games. Replay outcomes diverged from the panel in multiple seeds, consistent with wall-clock nondeterminism in both seats; use it only for move-pattern diagnostics. It showed opponent bingo/high-score plays including RATOONER (122), SENOPIA (101), PERVADER (94), and WRATHFUL (78), while the panel's largest loss was −143. These replay moves are not asserted as the exact causes of the panel spreads.

## Seed and execution record

- Original treatment launch `20264736`–`20264740`: consumed; stopped before game 1 because `_search_agent` lacked the newly forwarded argument; no JSON.
- Replacement treatment screen `20264771`–`20264775`: completed; JSON `bench-external/EX-249_treatment_screen_20264771_5games.json`.
- Control screen `20264741`–`20264745`: consumed on owner interruption before a completed-game line or JSON.
- Treatment/control confirms `20264746`–`20264765` and guardrail `20264766`–`20264770`: not launched; remain reserved and unavailable for recycling.

Exact treatment CLI (environment: `SCRABBLE_ENGINE=rust`, `MACONDO_CGP_BOT_TIMEOUT_SIM=1200`, `PYTHONUNBUFFERED=1`):

```text
python scripts/ex043_macondo_panel.py --experiment-id EX-249 --macondo-opponent macondo-simming --base-seed 20264771 --games 5 --search-rollout-depth 2 --search-rollout-depth-ms-cap 6000 --search-candidates 12 --search-trials 64 --search-candidate-pool equity_score_union --search-depth2-peg1-aspiration --json-out ..\ai-vault-scrabble\AI_Vault\experiments\bench-external\EX-249_treatment_screen_20264771_5games.json --overwrite
```

The control command used base seed `20264741`, five games, same search court and 6,000 ms cap, with no aspiration flag; it was interrupted and produced no JSON.

## Quality and provenance

Release extension build succeeded; Rust release tests 29 passed; full pytest 465 passed, 1 skipped. The aspiration implementation was independently adapted from the iterative-deepening aspiration-window mechanism in official Stockfish `src/search.cpp`; no source or tuning tables were copied. JSON records HEAD `24f491e0f00b1419b2217c6eb2da1fdd974bd466`; the worktree was dirty, so that revision does not contain the uncommitted EX-249 implementation.
