# Session 120 — EX-229 ambiguous; EX-230 preregistered

Rung 13 remains uncleared. Continue the mission; do not commit.

## EX-229 closed

Corrected PUCT confirm: mean −24.2, 95% CI −80.17..+31.77, score rate .40; ambiguous, no promotion. Hasty guardrail: +15.4, 95% CI −56.29..+87.09. SC-RUN: −10.8, 95% CI −85.16..+63.56. The complete matching timelines are stored for screen/confirm/guardrail. Confirm has 470 turns. Direct audit of 226 decisions found maximum 12 root actions, maximum 96 visits, zero violations. Full report: `experiments/EX-229_root_puct_budget_correction_results.md`.

Gates: pre-change full pytest 437 passed/1 skipped; release build succeeded; Rust 11 tests and focused 35 tests passed; post-change full pytest 437 passed/1 skipped. All EX-229 seed blocks are consumed. EX-228 is documented as implementation-invalid and all its seeds are consumed.

## EX-230 active

Seeds registered before implementation: screen 20264131–35; eligible confirm 20264131–50; guardrail 20264151–55. Preregistration: `experiments/EX-230_counterfactual_move_choice_belief_preregistration.md`.

The single intervention is a hard public-information support filter: keep rack hypotheses only when the observed opponent action ranks among the top three legal plays, or is within 15 points of the rack's top-ranked action; if fewer than 16 survive, use the existing safe transition fallback and count it. This is a new mechanism informed by Richards & Amir, IJCAI 2007; it is not an EX-222 temperature change. Next action is EX-230 pre-change full pytest, then implementation, release build, focused and full post tests, and panels only after tests finish.

## Routing

LOOP now points to M-237; `tasks/todo.md`, `tasks/plan.md`, and `AGENT_CURRENT.md` are synchronized. Current dirty tree contains prior EX work; do not commit.
