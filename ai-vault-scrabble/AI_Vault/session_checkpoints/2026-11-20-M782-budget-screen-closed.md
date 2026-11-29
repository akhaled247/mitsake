# M782 checkpoint: development budget screen closed

## Verified state

- Owner authority remains `docs/plan/mitsake-integration-efficiency-mission.md`; the research-diversity policy's old family rotation remains superseded.
- Champion and production defaults are unchanged. M752 remains opt-in.
- M782 preregistered 8 versus 16 uniform trials per candidate on the fixed M752 profile and pinned Macondo v0.13.9 SIMMING_BOT.
- Source freeze has 196 hashes. Seedless preflight passed for both arms with zero game calls and no seed consumption.
- Seeds 20297428-20297435 are consumed. All 8/8 clusters passed integrity; 32 games; zero depth-2 cap hits/fallbacks. No outcome review occurred before collection ended.
- The one-shot aggregate exists at `experiments/M-782_aggregate.json`; **never run its aggregator again**.
- Paired 16-minus-8 spread mean +5.8125, t95 [-51.5870,+63.2120]: inconclusive and below +8. Absolute 16 mean -19.9375, t95 [-68.3708,+28.4958], W/D/L 4-0-12: absolute-strength gate failed. Budget8 absolute mean -25.75, t95 [-62.2406,+10.7406], W/D/L 7-0-9. No eligible budget.
- Decision-wall gates against Macondo passed for both arms (geometric ratios 0.02660 and 0.04293), but this was not compute matched. Mean Mitsake CPU was 53.56s/cluster at 8 and 80.73s at 16; mean Macondo helper CPU was 5089.16s and 4407.18s. No superiority or promotion claim.
- The M782 analysis supports ending this uniform-budget selection route. It does not prove higher simulation budgets generally fail. Do not continue with uniform-32; its M781 arm hit the 900s watchdog.

## Most justified next hypothesis

Investigate hidden-rack inference. M782's M752 package sampled opponent racks uniformly. Pinned Macondo v0.13.9 includes a RangeFinder that conditions candidate rack/leave support on the observed opponent action, and Mitsake already has opt-in opponent-belief implementations. M739's cross-fitted action-choice likelihood and M629's sparse one-tile-leave study are adjacent but not the same mechanism; do not repeat either unchanged. First inspect source-level RangeFinder likelihood, budget, complete/incomplete posterior behavior, and Mitsake's `counterfactual_choice_filter`/posterior implementations. Record exact source/version/hash and GPL provenance; reimplement behavior without copying code. Preregister a fresh, held-out, complete-game-cluster posterior predictive diagnostic and compute-cost budget. A predictive result alone cannot support playing-strength claims; if it passes, the subsequent experiment must isolate its decision value under fixed total compute before a fresh strength panel.

## Next actions

1. Update active task routing and the gap-matrix addendum from M782, preserving earlier historical routes as history.
2. Inspect the pinned Macondo source under `%GOMODCACHE%\github.com\domino14\macondo@v0.13.9\rangefinder` and `ai\bot\elite.go`; inspect Mitsake's current belief implementations and relevant archived M739/M629/M479-M481 outcomes.
3. Choose a concrete posterior mechanism that is substantively distinct from M739/M629; preregister before implementing or reserving seeds.
4. Use a fresh official seed block beginning at **20297436** only after verifying no overlap and freezing the preregistration/reservation/source inputs. M782 seeds are not reused as outcome evidence.
5. Keep champion/defaults untouched. Report prediction, decision-value, compute, and strength evidence separately.

## Reproduction

From `mitsake/`, Python compile: `& .\.venv\Scripts\python.exe -m py_compile scripts\m782_run_cluster.py scripts\m782_run_all.py scripts\m782_aggregate.py scripts\m782_freeze.py scripts\m782_panel_entry.py`.

The collector was run as `& .\.venv\Scripts\python.exe .\scripts\m782_run_all.py --execute`. The aggregate was run once after 8/8 valid clusters. Its first invocation completed successfully; a subsequent diagnostic invocation was refused because output already existed. The authoritative result is the existing aggregate JSON.
