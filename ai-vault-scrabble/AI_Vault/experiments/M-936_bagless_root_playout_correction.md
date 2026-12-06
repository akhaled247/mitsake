# M936: Bagless root playout correction

## Finding

The standard Rust depth-two rollout applies a candidate to the board and
removes its tiles from the root rack in `depth2_trial_value`. The production
game transition (`game.rs::apply_play`) draws only from the remaining bag and
then ends the game when the acting rack is empty. Before this correction, the
rollout proceeded into opponent reply generation when the root rack was empty
and the bag was empty. That modeled a reply after a terminal play and omitted
playout settlement.

The error applies in bagless positions above the exact solver's six-tile
combined-rack threshold. It does not affect the exact bagless solver's eligible
states. The error is independent of hidden-rack sampling and of the chosen
opponent reply policy.

## Change

`search.rs::depth2_trial_value` now detects an empty root rack with an empty
remaining bag before reply generation. It returns the candidate's accumulated
score plus twice the opponent's remaining rack face value. This is the root
spread adjustment under both implemented playout rules: `wespa_double` adds
twice the opponent rack to the root; `transfer` adds that rack to the root and
subtracts it from the opponent. See `game.rs::settle_playout`.

## Disposition

Focused verification is complete. The release native extension built
successfully, and the targeted pytest parameterization passed for both
`wespa_double` and `transfer`. It compared the native legacy rollout against
the independent expected spread `move score + 2 * opponent rack face value`.
The diagnostic bridge now passes through the selected `PublicView` endgame
mode instead of forcing WESPA double. Rust emitted pre-existing unused-mut and
dead-code warnings; the build succeeded.

This remains a source-grounded rules-fidelity correction, not a measured
strength or runtime improvement. No M935 positions or outcomes were used to
tune it. M937's separately preregistered fresh reachable-position prevalence
audit completed on 100 local seeds; its scope and result are in
`M-937_bagless_outplay_prevalence_results.md`. No champion promotion is made.
