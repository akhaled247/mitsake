# Hypothesis backlog

Ranks for the next cycle. Status history stays in `HYPOTHESES.md`. Do not open a second copy of a closed claim.

Scores are qualitative: strength value, information value, compute, implementation, risk. Higher priority is the better next spend. Rejected rows stay here so they are not rerun by accident.

| ID | Name | Target | Status | Priority now | Cheap falsification | Adoption bar |
| --- | --- | --- | --- | --- | --- | --- |
| HY-019 | Cheap best play for reply and counter | EX-017 native wall ratio 3.878. Crowded native control 0.337 s (`generate_plays_max_score`) vs treatment 2.568 s (Python `generate_plays`) | **done (EX-018, D-020).** Native ratio **1.025**; depth-2 uses `generate_plays_best` | — | — | `EX-018_best_play_results.md` |
| HY-020 | Depth-2 on fewer candidates | Same second ply, less work | **deprioritized** after EX-018 profile pass | Lower; only if best-play path regresses | New id only | Do not call it EX-017 |
| HY-016 | Bounded depth-2, cap 2500 ms, 6×4 | Search mean spread −30.95 vs heuristic | **untested**. EX-018 profile passed. EX-019 match **invalid** (1361 s). EX-020 prefix estimates 1505 s | Do not rerun seeds 20261010 or 20261050 as the strength sample | Cap 2500 at 6×4 does not fit a 1200 s 40+40 match | +8 spread and CI lower > 0, on a **valid** run. Not met |
| HY-018 | Paired racks / isolated CRN | Ranking noise | **rejected** as a strength change (EX-015 inconclusive, EX-016 reject) | Closed | Already run | Do not adopt from a lower variance or fewer distinct moves |
| HY-015 | Root playout spread | Going-out on one ply | inconclusive (EX-014) | Closed for this formula | Done. 1/40 games changed | Do not add a reply-side bonus under EX-014 |
| HY-014 | Equity minus reply score | Utility mismatch | inconclusive (EX-013) | Closed for this swap | Done. +2.13, CI crosses 0 | Default stays legacy |
| HY-003 | Rack inference from observed plays | Uniform unseen samples | open, blocked on search speed | After a cheaper reply generator | A fixture where the posterior rack changes the chosen move | Preregistered match, not a variance chart |
| HY-001 | Hand leave table | Greedy opponent | inconclusive | Do not retune on those 30 games | A new sample or a model trained off that set | Frozen constants (D-007) |

## Session 24 rank

EX-021: search overrides equity on 59.6% of rollout decisions; the heuristic move is never outside the top 6. EX-022's pre-specified lead floor missed the +8 bar (mean −0.675) and the 1200 s wall. Do not refit that floor. Depth-2 and a new leave table are still not the next spend.

## Session 23 rank

HY-019 is done. Cap 2500 at 6×4 does not fit the 1200 s match ceiling (EX-019, EX-020). Next spend is a **new** experiment that reduces depth-2 work, with a match-prefix gate, on seeds other than 20261010 and 20261050. Do not treat EX-019’s paired mean as a result.

## Why HY-019 outranks HY-020 and a new leave table

EX-017 showed the second ply executes and then blows the native budget because the extra generator is Python. A leave-table change does not remove that cost, and D-007 forbids fitting the old 30 games. A smaller candidate cap (HY-020) is cheaper to code and might still lose the wall-ratio gate for the same reason. Evidence that would flip the rank: a one-fixture profile where two Python full-play generations fit inside a 2.05× native control decision. That profile does not exist.

## Superseded / rejected

EX-016's "fewer unique choices" result is not a reason to ship CRN. EX-017's profile is not a reason to ship depth 2.
