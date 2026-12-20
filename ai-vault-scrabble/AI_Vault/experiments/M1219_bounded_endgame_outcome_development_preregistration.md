# M1219 bounded endgame outcome solver development screen

**Class: retrospective seedless mechanism feasibility diagnostic. No game-outcome or strength inference.** The current SearchAgent invokes exact-spread endgame solving only at its six-total-rack-tile threshold. A native outcome-only solver is present in the current working tree and exposes a ten-tile bounded proof API, but is not wired into the agent. Test whether it activates on real bag-empty Mitsake decisions and returns legal moves within a fixed budget before considering integration.

## Frozen source and position selection

Use the already archived M1126 depth-2 actor traces only as a development cohort. Do not inspect game outcomes, terminal rows, or opponent moves after the selected decision. Select the earliest eligible Mitsake `decision_start` in each of depth-2 clusters 01–12, scanning game0 before game1 and chronological rows within each trace. Eligibility: bag count zero; actor rack plus opponent rack size is 7–10; next `decision_complete` exists, is legal, and belongs to the same actor. At bag count zero, the public unseen multiset equals the opponent rack; validate conservation before constructing the complete-information solver state.

Run the existing native outcome solver with a 250 ms per-position budget and `max_rack_tiles=10`. Require the returned move to be legal in the reconstructed state, the tile invariant to hold, and elapsed time to respect the bounded route. Compare only whether the candidate action differs from the recorded legal action and whether the solver completed a proof. Suppress proof category and do not inspect actual terminal game results. Persist aggregate counts and source/input hashes, never racks, board strings, move notation, hidden-world details, or game outcomes.

This is a development feasibility screen on previously analyzed traces, not independent confirmation or strength evidence. No production code/default or official seed changes. A positive mechanism screen can justify a fresh prospective implementation/strength route; it cannot establish competitive improvement.
