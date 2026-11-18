# 2026-11-17 checkpoint: M730 fixture infeasible; M731 selected

## Verified current authority

- Mission remains `NWL23-MACONDO-ELITE`; competitive strength claims/promotions require the frozen Macondo ladder and champion criteria in `CONSTRAINTS.md`, the champion registry, and current approved decisions.
- Champion remains `champion-guarded-legacy-depth1` (NWL23, Rust default). No default, champion, benchmark, or EX-182 changes.
- The NWL23 ladder registry reports rung 13 cleared by the tested M595 and M598 packages under EX-182, while their relative adoption comparisons remained inconclusive. Those packages were not adopted; the champion remains guarded legacy depth-1. Formal next-opponent progression is deferred pending a current champion/adoption baseline, per `S4_ladder_state.md`.
- The M729 reply-policy hypothesis is unadjudicated. M729 stopped during collection infrastructure; all M729 seeds remain retired and no paired strength analysis ran. The corrected Windows diagnosis says concurrent readers can collide with atomic manifest replacement; do not inspect live replace-on-write manifests. See M729 diagnosis amendment 02.
- The research diversity policy is active. M729 was Opponent action/reply streak 2; M730 selected Evaluation, utility, and learned value/policy models (streak 1). M730 is now formally disposed at fixture feasibility. The three-family slate selects M731 Search structure and endgame solving (streak 1).

## M730 result and artifacts

M730 preregistered full-phase symbolic MAP-Elites versus equal-budget scalar GP and equity on fixed-support depth-2 common-world labels. Tier 1 passed six focused tests, compilation, and both CLI help checks. Its seed-free fixture used 20 local Greedy-vs-Random games (7300002-7300021) but produced only 2 eligible roots against a minimum of 5. The collector stopped before any value calls; no labels, evolution, target collection, or strength result exist. Classify as cohort/eligibility feasibility failure, not evidence for/against the algorithm. Do not score the two roots or widen/replace the fixture.

Fixture roots: `experiments/M-730_fixture_roots.json`, SHA-256 `1581ea737784466e13c8647adbf5e76a4bdd7ff7536a0d319b5a915adb0017f9`. Result: `experiments/M-730_fixture_results.json`; disposition and slate: `M-730_disposition.md`, `M-730_post_disposition_three-family_slate.md`. External transfer notes: `M-730_external_research_audit.md`.

Retire local fixture/Tier1 seeds 7300001-7300021. Proposed M730 development 73001001-73001100 and heldout 73001101-73001200 remain unreserved and unused; do not treat them as replacements. M730's symbolic implementation and scripts are not frozen and have not been evaluated on labels.

## Next action

M731 is selected from the required independent three-family slate. Primary family: Search structure and endgame solving. First write a prospective preregistration for a tiny legal Scrabble information-set continuation with exact hidden-rack enumeration, an independently implemented oracle, strict runtime/node limits, and a stop rule. Then validate the oracle on deterministic synthetic two-world games before generating any Scrabble fixture. Do not reuse M675/M718 positions, values, or failed runtime data. No target seed frame has been reserved.

## Reproduction and continuation

From `C:\GitHub\scrabble\mitsake`:

```powershell
.venv\Scripts\python.exe -m pytest tests\test_m730_symbolic.py -q
.venv\Scripts\python.exe -m py_compile scrabble_engine\m730_symbolic.py scripts\m730_collect_roots.py scripts\m730_score_roots.py
```

The fixture collector is one-shot and must not be rerun: `scripts\m730_collect_roots.py --split fixture`. Do not run `scripts\m730_score_roots.py` for the fixture; the registered stop gate failed and its two rows must remain unscored.
