# M592 results: 20-pair E4+S8 exploration confirmation

**Disposition:** Integrity passed; the preregistered paired-improvement criterion was **not met**. No promotion, champion, or default change.

## Integrity

Both arms completed all 20 games on seeds 20270188?20270207. All 16 frozen input hashes matched. Control and treatment each had zero truncations, helper errors, illegal actions, and >1200ms decisions; every game reached playout. Turn streams contained 492 control and 494 treatment rows. Total runner time was 1,906.4 seconds, below the four-hour cap. Full gates and artifact hashes are in `M-592_preanalysis_integrity.json`.

## Preregistered paired result

Treatment-minus-control mean spread was **+20.15** (median +17.5); the paired-seed bootstrap 95% interval was **[-25.4, +63.0]**. Fourteen of 20 pairs favored treatment and six favored control. The interval crosses zero, so the preregistered improvement gate failed; this is inconclusive evidence.

Control finished 11?0?9 (score rate 0.55), mean spread +23.35 (panel CI -23.61 to +70.31). Treatment also finished 11?0?9 (score rate 0.55), mean spread +43.50 (panel CI -1.87 to +88.87). Neither arm clears the official EX-182 significant-win threshold from these intervals. These panels also used reserve/cooperative timing settings, so neither is an official rung confirm.

## Compute observation and interpretation

Across 244 Mitsake decisions in each arm, treatment completed 15,403 full depth-2 trials versus 20,418 in control, and averaged 577.6ms versus 699.1ms of search per decision. Total panel wall time was 935.5s vs 961.2s. The treatment therefore used less observed search work and elapsed time; this screen does not identify whether the difference is caused by root-pool size, interruption behavior, or state mix. Per-decision root counts were not recorded.

No strength improvement is established. Keep `equity4_score8` opt-in. The next diagnostic should collect per-decision candidate/root counts, completed work, interruption state, and elapsed time on paired fixed states to determine whether the shortlist changes actual compute allocation. Do not rerun the same 20-game comparison unchanged. A future promotion decision still requires a separate frozen test on exact EX-182.

## Reproduction

Preregistration: `M-592_e4s8_confirmation_preregistration.md`; implementation and analysis freeze: `M-592_implementation_freeze.json`; integrity: `M-592_preanalysis_integrity.json`; paired analyzer: `mitsake/scripts/m592_e4s8_confirmation_analysis.py`; machine result: `M-592_paired_confirmation_results.json`; raw panels, turns, and logs: `M-592_control_panel.*` and `M-592_treatment_panel.*`.
