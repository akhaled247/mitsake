# EX-254 preregistration — DESPOT-lite sparse scenario policy search

**Status:** preregistered after M-269 source survey and fresh seed registration, before implementation.  
**Survey:** [M-269 sparse scenario policy search](M-269_despot_sparse_policy_survey.md).  
**Policy:** owner-approved post-EX-239 exploration lane; formal promotion remains on EX-182.

## Hypothesis

The 6,000 ms depth-2 root trial list treats each hidden-rack determinization independently. A shallow sparse action-observation policy tree over a shared set of complete hidden-state scenarios can use the public opponent reply and refill draw to share one continuation action across scenarios with the same observation, reducing determinization overfit and improving mean spread against `macondo-simming`.

## Single primary intervention

Implement an original DESPOT-inspired root policy search in Rust. Sample a fixed scenario pool from the public unseen tile counts. Each scenario contains an opponent rack and residual bag order sampled without replacement. Reuse the same scenario pool for the ranked root candidates (common random scenarios). For each root candidate and scenario, apply the root move, generate the opponent's legal max-score reply, draw Mitsake's refill from that scenario, and group outcomes by the observable key `(opponent reply, own refill tiles)`. At each resulting observation child, choose one continuation move using the existing legal movegen and static-equity evaluator. Score each candidate by mean leaf spread-equity over scenarios, minus `2.0` points for each distinct continuation observation branch. Select the root action with highest regularized value. Keep the existing score-sacrifice guard. All other optional flags remain off.

This is a deliberately shallow scenario policy tree, not the full DESPOT anytime bound solver. It differs from EX-242's root action-reply-counter ISMCTS by sharing continuation actions across worlds with identical public observations and penalizing policy size. It differs from EX-240's terminal full-game rollouts by evaluating one observation-conditioned continuation with existing static equity.

## Frozen exploration court

Treatment and control use Rust, NWL23, `macondo-simming`, depth 2, 6,000 ms per decision, 12 candidates, 64 requested baseline scenarios, `equity_score_union`, uniform opponent racks, max-score reply, legacy transition/utility, exact endgame threshold 6, flat clock, and score-sacrifice guard enabled. Treatment uses `search_depth2_objective=despot`; control uses `search_depth2_objective=spread`. All other optional flags remain off. Hasty guardrail is diagnostic only.

## Correctness and fidelity gates

1. Before implementation, run the required full pytest gate. Add Rust tests for scenario tile conservation, exact opponent-rack/bag draw accounting, observation-key equality and separation, and policy penalty math.
2. Verify each scenario is shared across candidates, no hidden opponent-rack tile enters an observation key, and each continuation action is legal in every scenario assigned to that observation child.
3. Track scenario count, observation branches, merged scenarios, policy nodes, selected-policy size, candidate coverage, cap hits, and fallback reasons. No confirm promotion is allowed if fewer than 90% of treatment decisions build at least two observation branches and at least two candidates receive 16 complete scenario values.
4. Rebuild the native module and run Rust release tests and the full pytest gate before any panel. Preserve all existing quality floors.

## Seeds and continuation gates

Registered in `docs/plan/benchmark-seeds.md` before this preregistration and implementation:

- Treatment screen: `20264971–20264975`, 5 games.
- Matched control screen: `20264941–20264945`, 5 games.
- Conditional treatment exploration confirm: `20264946–20264955`, 10 games.
- Conditional control exploration confirm: `20264956–20264965`, 10 games.
- Hasty guardrail: `20264966–20264970`, 5 games, diagnostic only.

Run screens serially, each under a two-hour wall cap. Proceed to both 10-game exploration confirms only if treatment mean is greater than `-40`, score rate is greater than `.15`, and the fidelity gates pass. The two confirms together have a four-hour wall cap. A timeout consumes the launched block. No seed reuse. Discovery screens/confirms cannot clear rung 13; formal promotion remains a fresh EX-182-court confirm with mean spread at least `+8` and 95% CI lower bound above zero.

## Analysis

Report treatment and control mean spread and 95% CI, score rate, cap-hit fraction, wall time, complete/fallback trials, scenario and observation-tree coverage, average policy nodes, branch-penalty contribution, and candidate sample coverage. Replay every completed panel game with mirrored kwargs; give 3–5 qualitative loss patterns with explicit wall-clock nondeterminism caveats. Compare the matched 6,000 ms exploration arms and state the formal EX-182 budget separately. Do not tune branch penalty or scenario count on these seeds.

Record exact CLI, JSON and trace paths, seed blocks, git revision/worktree status, test/build results, and limitations. No pytest may run concurrently with a Macondo panel.


## Preregistration amendment — replacement treatment screen

The first treatment launch on 20264936–20264940 stopped before a completed game or JSON because native telemetry tried to assign DESPOT fields when no stats object was present. This was an implementation defect, not a strength observation. The launched block is consumed and will not be reused. The bridge now skips optional telemetry assignment when neither live stats destination exists. Replacement treatment seeds 20264971–20264975 were registered in docs/plan/benchmark-seeds.md before retrying; control (20264941–20264945), conditional confirms (20264946–20264965), and guardrail (20264966–20264970) remain reserved and unchanged. The hypothesis, algorithm, court, and continuation gates are unchanged.
