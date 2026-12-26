# M1414 preregistration — endgame-aware static evaluation for bag-empty depth-1 search

## Question

When the bag is empty, the current depth-1 search still ranks candidates with midgame KLV2 leave values and subtracts a sampled opponent reply even when the root play empties the rack and ends the game. Does an opt-in endgame-aware static evaluation for the bag-empty phase improve real match points against pinned Macondo Zig v1.0.8 SIU `go auto`?

## Mechanism

Add opt-in `SearchAgent(endgame_aware_eval=True)` for the default Rust depth-1 6-candidate, 4-trial legacy equity court. It is active only when the public unseen multiset is exactly the opponent rack (`bag_count == 0`).

- Static candidate ranking value (for the top-6 candidate pool): if the play leaves zero tiles, `score + 2 * opponent_rack_face_value`; otherwise `score - 2 * leave_face_value - 10`.
- Trial value: if the root play leaves zero tiles, `score + 2 * opponent_rack_face_value` (no phantom opponent reply). Otherwise `score - max_score_opponent_reply + (-2 * leave_face_value - 10)`.
- Existing exact-endgame solver still runs first when its threshold-6 eligibility is met, so this opt-in only changes the remaining bag-empty decisions. The existing score-sacrifice guard is unchanged. When the bag is nonempty, or when the flag is false, behavior is identical to the current champion.
- Pre-endgame and opening-adjustment terms are not part of this experiment.

## Conditions and arms

- Opponent: local pinned Macondo Zig v1.0.8 SIU `go auto`, NWL23/WESPA, local data/model; four workers each side, 2,000 ms actor clock per decision, 20 ms reserve, cooperative move generation.
- Arms: control = current champion defaults (6 candidates x 4 trials, depth 1, equity pool, max-score reply, legacy utility, exact endgame threshold 6, score guard on, `endgame_aware_eval` off); candidate = same plus `--search-endgame-aware-eval`.
- Cohort: smoke seed `20303420` (one seat-swapped cluster, two games per arm, blind integrity only); main block `20303380-20303419` (20 fresh NWL23/WESPA clusters, each two seat-swapped games per arm; 40 games/arm, 80 total). Seeds are reserved in `docs/plan/benchmark-seeds.md`; main row becomes `INVOKED_RETIRED` before the first arm and `CONSUMED` only after both arms, both audits and the paired summary succeed.

## Analysis and screen gate

Primary is paired seed-cluster match points (win=1, draw=0.5, loss=0), averaged over the two seat-swapped games per cluster, candidate minus control. Supporting: W/D/L, mean paired spread delta, game-total decision wall for both engines, legality/clock audit, and action activation recorded through outcomes. Use 20,000 paired-cluster bootstrap resamples with fixed seed `14140101` for the MP interval and `14140102` for spread.

Both arms must pass independent outcome-excluding replay/legality/clock audits (2,050 ms per-decision ceiling). The screen advances to a larger independent confirmation only if the candidate-minus-control mean paired MP delta is at least +0.02 and the mean paired spread delta is positive. No champion default change is authorized by this screen; a positive result requires fresh-seed confirmation.

## Integrity and limitations

Source, native binary, lexicon and local assets are frozen before smoke. No outcomes are analyzed before both arms complete and independent audits pass. Twenty clusters give a wide interval; a null or small point estimate does not prove equality, and a pass is only a screen. The endgame formula is a fixed heuristic evaluated under this fixed profile; no tuning after outcomes, no reuse of seeds, and no restriction-data transfer.
