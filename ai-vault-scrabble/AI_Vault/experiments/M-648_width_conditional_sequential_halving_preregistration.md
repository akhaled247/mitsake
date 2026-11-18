# M648: width-conditional sequential-halving allocation

**Date:** 2026-11-15. **Primary family:** Compute allocation, sampling, and metareasoning (family streak 2 if completed after M647). **Class:** fresh local NWL23 decision-quality diagnostic; no competitive-strength claim.

## Hypothesis and M647 protocol repair

M647 stopped before any rack-world calls because one valid E4+S8 candidate set had only eight unique actions; its registered fixed 12-arm schedule was infeasible for that state. M648 leaves the E4+S8 candidate selector unchanged and conditions the equal budget on its realized width `k` (8-12). Uniform control and sequential-halving treatment each receive exactly `8k` training action/world evaluations. This repairs only the allocation protocol; the tested hypothesis remains that staged elimination improves independent held-out selected-action utility at equal search compute.

This is a protocol repair based on a public pre-value feasibility failure. It uses fresh seeds, does not reuse M647 states, and does not change the root candidate distribution or outcome metric.

## Fresh cohort

- Generate 32 local NWL23 games from seeds **64810001-64810032**, following M647's fixed top-eight-static-equity randomized policy. Retain the first state/game at or after ply 8 with bag >=10, a seven-tile acting rack, and >=40 legal plays. Require >=24 states from >=24 games; otherwise stop before rack sampling with no replacement or selector changes.
- Save public board, acting rack, unseen multiset, opponent rack size, scores, game/ply, legal action identities. Never serialize the hidden opponent rack or bag order.
- Freeze the public cohort, E4+S8 candidate identity/width per state, source/native hashes, world maps, and analyzer before rack values. Width must be 8-12; otherwise stop pre-value as a new feasibility failure.

## Equal-call training procedures

For each state with `k` unique E4+S8 actions, both arms have a budget of `8k` action/world evaluations.

- **Control:** evaluate all `k` actions on common world IDs 0-7 and choose the highest eight-world mean.
- **Treatment:** give every action four common worlds, then two more worlds for every action; eliminate the lower half by paired sample mean; allocate all remaining calls to the surviving `ceil(k/2)` actions. Let `R=8k-6k=2k`; distribute `floor(R/ceil(k/2))` additional worlds to each survivor, then give the remaining calls one each to survivors in descending six-world mean order, ties by stable action ID. Choose the highest final training mean among survivors. The treatment consumes exactly `8k` calls.
- Train worlds are sampled from the public unseen multiset using root **64820001**; each rack is drawn without replacement internally. Reuse identical worlds across root actions wherever both schedules request them; cache action/world values.
- Lock both selected moves before generating/evaluating 32 independent held-out rack worlds from root **64830001**. Score the selected control and treatment moves on the same held-out racks using `root_score - max_opponent_static_equity` with complete legal replies.

## Metrics and gates

- Primary metric: held-out mean utility of the treatment-selected action minus that of the control-selected action, averaged equally by game.
- 20,000 whole-game bootstrap replicates, seed **64850001**.
- Pass: mean >=1.0 point and 95% game-cluster lower endpoint >0. Interval containing zero is inconclusive; upper endpoint <=0 is evidence against this schedule.
- Integrity: identical legal E4+S8 actions, fixed exact `8k` call budget per arm, common training worlds, disjoint held-out world IDs, deterministic allocation/tie-breaking, legal selected actions, and no held-out values before selection.
- No strength or production inference. A pass only justifies a fresh matched-budget competitive screen preregistration.

## Resources

Reserve local state seeds **64810001-64810032**, training world root **64820001**, held-out root **64830001**, and bootstrap seed **64850001**. Hard cap 1,800 seconds for generation, evaluation, and analysis. No retry/replacement/pooling, interim looks, or M647/M643-M646 outcome reuse. Next official Macondo seed remains 20271223.
