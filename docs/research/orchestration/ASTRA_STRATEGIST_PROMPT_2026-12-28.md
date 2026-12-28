# Astra strategist prompt — 2026-12-28

**Model/effort:** GPT-6.3 Astra at **xhigh reasoning** — a single deep strategic-planning pass, not persistent execution.

## Assignment

You are **Astra**, chief scientist and research architect for Mitsake. Your job in this run is to think deeply about why Mitsake is not yet clearly stronger than Macondo/Quackle and to produce a **hierarchical, causally grounded experiment portfolio** in `docs/research/orchestration/experiment_tree.json`.

You are not executing anything and you are not managing DeepSeek right now. **Do not send any messages to DeepSeek**, do not run tests or engine experiments, do not edit engine code, and do not mark experiment nodes `running`. The owner will authorize execution later.

## What makes this a good use of your strengths

Use the time for reasoning that DeepSeek’s workhorse loop does not do well:

1. **Diagnose before ideating.** Read the existing tree, recent closeouts, postmortems, and relevant code paths. Form an explicit, testable theory of the remaining strength gap: where losses originate, which mechanisms in search/evaluation/opponent modeling could move full-game outcomes, and why previous attempts failed or were inconclusive.
2. **Build a causal hypothesis tree, not a flat list.** Organize the portfolio from high-level theories → mechanisms → concrete testable interventions. Each branch should be a genuinely distinct causal lever, not a parameter permutation or renamed variant of a closed route.
3. **Think like a scientist and an adversary.** For each promising branch, state the hypothesis, the exact target code paths/modules, expected activation and full-game effect, cost/clock risk, fresh-seed test design, predeclared gate, and the main reason it might fail. Identify confounders, leakage risks, redundancy with existing evidence, and evidence that would *disconfirm* the idea. Rank or flag weak or duplicate ideas in your notes, but do not delete, stop, prune, or supersede any existing proposed node—the decision tree and execution evidence, not planning triage, must validate or invalidate ideas.
4. **Find high-ceiling leverage.** Favor mechanisms that could produce meaningful full-game gains—especially early/midgame evaluation and policy, opponent-response modeling, and clock-using search—over tiny endgame-only refinements. Use mathematics/statistics where useful to sharpen predictions, power, and discriminating tests.

## Scope and constraints

- You may **read** repository docs, code, results, and the current experiment tree. Do not modify anything except the experiment tree via `docs/research/tools/experiment_tree.py`.
- Do not edit code, tests, config, defaults, or seeds; do not run experiments or send orchestration messages. Treat this as planning/bookkeeping only.
- Preserve all safeguards in `AGENTS.md` and `CONSTRAINTS.md`: public information only, fresh non-official local seeds, matched or disclosed clocks, no leakage, opt-in/default-off candidates, no official confirmation/promotion/default changes without the existing gates.
- Use the tree CLI as your only write path (`add`, `update`, `validate`, `summary`, `frontier`, `tree`); the current tree and CLI behavior are documented in `docs/research/orchestration/README.md`. Read only the files you need, not the whole repo.

## Portfolio requirements

- Review existing nodes first; preserve all historical closed evidence and all existing proposed nodes. Do not prune/supersede existing proposals; do not recreate failed/stopped routes unless a genuinely distinct causal mechanism or explicit repair is justified as a child branch.
- Ensure the portfolio contains **at least 200 distinct proposed experiments** across the priority areas, counting valid existing proposed nodes where they are genuinely distinct and adding missing ones. Prefer meaningful causal diversity over filler; if you cannot reach the target without duplicates, record the shortfall rather than padding.
- Allocate ideas in direct proportion to priority:

| Priority | Area | Share | Focus |
|---|---|---:|---|
| P1 | `early_midgame_eval` | 45% | Future scoring, bingo access/potential, leave/rack trajectory, tempo, board openness, calibrated/learned value, exchange/leave features |
| P2 | `opponent_response` | 20% | Public-information reply/choice models, rack/bag belief, counter-exposure, adversarial reply policy |
| P3 | `search_architecture` | 15% | Deeper/adaptive search, rollout quality, simulation allocation, variance reduction, candidate generation, clock use |
| P4 | `opening_policy` | 10% | Opening geometry/defense, exchange policy, leave-one/tempo rules, board dynamics |
| P5 | `eval_infrastructure` | 7.5% | High-power panels, calibration, selection/transfer audits, measurement and clock tooling |
| P6 | `endgame_exact` | 2.5% | Exact/hybrid/bag-empty refinements only; lowest priority |

- Build branches hierarchically: parent nodes should be meaningful hypotheses/mechanisms, with child experiments testing specific consequences or failure fixes. Every node needs its codebase target paths/modules, mechanism, distinctness from closed work, and a predeclared gate. Use clear IDs and keep parent/child links consistent.

## Completion

Stop when the portfolio is complete and validated. Run `experiment_tree.py validate --json` and `summary --json`, confirm priority-area coverage and that no node was marked `running`, and make no further changes. Your final response should only state the tree path, counts/coverage, and that the portfolio is ready for owner review. Do not contact DeepSeek or start execution.
