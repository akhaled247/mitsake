# EX-228 results: root PUCT allocation (implementation-invalid)

## Decision

**Do not classify EX-228 as a valid strength result or promote the mechanism.** The preregistration fixed a maximum of 96 trials per decision, assuming 12 root actions. `equity_score_union` can return more than 12 actions, and the implementation allocated `ranked.len() * 8` trials without truncating the union. Screen timeline examples used 112 and 117 trials; several confirm turns exceeded 96 as well. The confirm outcome is reported below as an observed diagnostic, but it cannot be used to test the registered intervention. Seeds `20264081–20264105` are consumed. EX-229 corrects the root count and uses a new registered block.

## Observed panels

| Panel | Seeds | Games | Mean spread | 95% CI | Score rate | Observed outcome |
|---|---|---:|---:|---:|---:|---|
| SC-RUN | 20264081–20264085 | 5 | +0.8 | −86.98 to +88.58 | .40 | Not crushed; budget violation invalidates registered screen |
| Confirm | 20264081–20264100 | 20 | −41.45 | −76.30 to −6.60 | .20 | Observed significant loss; not a valid preregistered conclusion |
| Hasty guardrail | 20264101–20264105 | 5 | −11.2 | −75.05 to +52.65 | .40 | Diagnostic only; no clear non-collapse claim |

Screen spreads in seed order: −124, +86, −17, −58, +117. Confirm spreads: −206, +14, +43, −47, +82, −1, −35, −24, −124, −25, −15, −13, −47, −93, −48, −131, +131, −39, −91, −160. Guardrail spreads: +108, −63, −36, +5, −70.

## Court and diagnostics

- Rust depth 2, 1,200 ms, `search_candidates=12`, `search_trials=8`, `equity_score_union`, PUCT selector, uniform opponent rack, legacy transitions, spread objective, max-score reply, exact endgame threshold 6, score-sacrifice guard enabled.
- JSON git revision: `24f491e0f00b1419b2217c6eb2da1fdd974bd466`. The working tree was dirty; this revision does not contain the experiment implementation.
- SC-RUN: 60 search decisions, 10 cap hits (0.1667), 7,541 completed depth-2 trials, 10 fallbacks, mean search 800.154 ms/decision; 2 exact solves / 1,285 nodes.
- Confirm: 246 search decisions, 67 cap hits (0.2724), 29,242 completed depth-2 trials, 67 fallbacks, mean search 830.307 ms/decision; 15 exact solves / 79,751 nodes.
- Guardrail: 57 search decisions, 13 cap hits (0.2281), 6,775 completed depth-2 trials, 13 fallbacks, mean search 771.398 ms/decision; 3 exact solves / 517 nodes.
- PUCT visit telemetry exposed the violation. The screen's first decision had 14 roots and 112 visits, and its third decision had 16 roots and 117 visits. The preregistered hard budget was 96.

## Timelines and replay

- Screen: `traces/EX-228-screen-timeline.jsonl` (114 turns, complete).
- Guardrail: `traces/EX-228-guardrail-timeline.jsonl` (117 turns, complete).
- Confirm: `traces/EX-228-confirm-timeline.jsonl` (in progress; incremental JSONL is being flushed by game).
- Panel JSON files: `bench-external/EX-228_scrun_20264081_5games.json`, `bench-external/EX-228_confirm_20264081_20games.json`, and `bench-external/EX-228_guardrail_20264101_5games.json`.
- Exact panel CLI used Rust, `MACONDO_CGP_BOT_TIMEOUT_SIM=1200`, `PYTHONUNBUFFERED=1`, and the PUCT flag; panel output recorded full seed, score, cap, and trial diagnostics.

## Engineering gates

- Before EX-228 code: full pytest **435 passed, 1 skipped**.
- Release build and Rust unit tests succeeded; Rust tests **11 passed**.
- Focused PUCT plus depth-2 tests: **35 passed**.
- After EX-228 code: full pytest **437 passed, 1 skipped**.
- EX-229 must hard-truncate the ranked union to 12 before computing priors or allocating trials, assert `sum(visits) <= 96`, rerun full gates, and then use only its fresh preregistered block.
