# M1174 closeout: rack-intrinsic vs board-constrained bingo opportunity

**Finding: the bingo-availability gap remains on empty-board rack probes.** The analysis replayed all **1,893** public Mitsake decision starts from both M1126 arms. For each observed rack it counted seven-tile legal plays on the current board and on a fresh empty board. Public per-position measures were computed before final game outcomes were joined. Empty-board results were cached for 1,723 distinct racks. Runtime was **304.70 s** with the local NWL23 lexicon (SHA-256 recorded in results).

| M1126 depth-2 outcome | Positions | Empty-board rack bingo | Current-board bingo | Current-board bingo suppressed despite empty-board bingo |
|---|---:|---:|---:|---:|
| Mitsake wins | 529 | 95 (18.0%) | 111 (21.0%) | 18/95 (18.9%) |
| Mitsake losses | 423 | 41 (9.7%) | 50 (11.8%) | 13/41 (31.7%) |

Win-minus-loss difference in empty-board rack bingo rate was **+8.27 percentage points** (40-cluster bootstrap 95% CI **[+3.96,+12.91]**). The current-board bingo-rate gap was **+9.16 points** (**[+5.68,+12.72]**). Difference in suppression conditional on empty-board bingoability was **−12.76 points** (**[−29.23,+5.51]**), which is inconclusive. Thus the current board does not account for most of the candidate-arm opportunity gap in this descriptive comparison; rack-intrinsic opportunity already differs substantially. Outcomes are retrospective and confounded, so this does not establish that rack composition caused losses or that any rack policy can recover the difference.

The control arm showed the same empty-board pattern: win-minus-loss empty-board rate **+6.98 points** (CI **[+3.47,+10.54]**) and current-board rate **+11.06 points** (**[+8.10,+13.89]**). This reinforces that the rack signal is not unique to the depth-2 arm. The M1126 comparison did not randomize rack distributions, so this is still association, not an estimate of controllable engine strength.

One derived secondary measure, bingo plays enabled by the occupied board despite no empty-board bingo, was added after the initial aggregate inspection to avoid treating empty-board bingoability as an upper bound. It is exploratory and did not change the registered primary measures or any gate. In depth 2, those board-enabled opportunities were 34/529 wins and 22/423 losses; the win-minus-loss rate difference was **+1.23 points** (cluster CI **[−1.99,+4.16]**).

No engine source/default, game, or match seed changed. This is descriptive diagnostic evidence, not a strength claim. Next useful investigation is whether the rack-opportunity gap is already present at the first actor rack or emerges through subsequent draw/leave transitions; board-surface tuning alone is not supported by these data.

The initial measurement summary `M1174_initial_summary_without_board_created.json` preserves the original **304.70 s** run and **1,723** unique-rack cache count. The authoritative final result adds the explicitly exploratory board-created measure and records its separate 1.40 s summary rebuild; it does not replace the original measurement runtime.

Artifacts: `M1174_empty_board_bingoability_preregistration.md`, `M1174_empty_board_bingoability_diagnostic.py`, `M1174_progress.jsonl`, `M1174_initial_summary_without_board_created.json`, and `M1174_empty_board_bingoability_results.json`.

Follow-up M1175 found that the same rack-opportunity gap was already visible on the first Mitsake turn, before any Mitsake play or refill; see `M1175_first_mitsake_rack_bingoability_closeout.md`. This weakens an explanation based only on later Mitsake leave choices but remains retrospective and noncausal.
