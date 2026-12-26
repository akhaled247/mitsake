# M1438 preregistration: prevalence and bounded rescue coverage for opponent rackout wins

## Question

On outcome-blind public bag-zero decisions, how often does the logged production action give the opponent a legal immediate full-rack play that wins under the recorded WESPA-double rules? Among such certificates, how often can the existing bounded exact root solver prove a strictly better win/draw category for another legal root action?

This is a read-only diagnostic on completed M1372 public decision records. It uses no outcomes, hidden rack assignments, new game seeds, official match seeds, build, source edit, or default change. Since bag count is zero, the exact opposing rack is the public unseen multiset; this inventory equality is checked for every selected root. The sample has one root per independent M1372 pairing cluster. Three hash-selected roots are excluded as a runner smoke; the following 160 roots are the main cohort.

## Procedure

For each sampled public root, reconstruct the logged production action from the public board and acting rack. Apply it with the local `Game.apply` implementation. If it ends the game, do not classify an opponent threat. Otherwise, enumerate all legal opponent plays with the exact public rack. A threat is present only when a legal play consumes the whole rack and the actual WESPA-double settlement gives the opponent a positive final spread. This is an exact loss certificate for the logged fixed action.

Only on certified threats with at most 14 combined rack tiles, run `native_solve_endgame_outcome_bounded` on the original public root with a 100 ms cap. If it returns a complete non-loss root category, independently fixed-action-prove its returned legal action with a separate 100 ms cap. Any incomplete result remains unknown. Report prevalence across all sampled states, threat counts and proof coverage by combined rack size (<=6, 7–14, >14), verified strict non-loss rescues, actual node counts and wall time. Do not serialize rack tokens, boards, moves, scores, tile identities, or final outcomes.

## Frozen continuation rule

The current route advances to a separate implementation feasibility review only if at least 8/160 sampled actions expose the certified immediate opponent win, at least half of those threats are within the existing solver's 14-tile bound, and at least two independent roots yield a separately fixed-action-proven draw or win under the bounded search. Otherwise close this targeted route without source integration. Even a pass is diagnostic evidence only and requires a separately registered fair-clock serious-opponent comparison before any strength claim or adoption.

## Integrity and coordination

The M1372 public-turn and panel files, current game/rules and proof wrappers, local NWL23 list and loaded native extension are hashed before the smoke. No native extension rebuild or edits to shared engine/routing files are allowed in this cycle. The diagnostic runner and output paths are uniquely M1438-owned. The 160-root main cohort is selected by deterministic SHA-256 ordering of public seed/game/turn identifiers, with at most one root per pairing cluster. M1372's past benchmark seeds remain historical data, not new match seeds.

### Amendment 01 — terminal action score replay

The first M1438 smoke passed, and the first main root passed. The main runner then stopped on a second main root because it compared the legal move generator's placement score directly with the logged terminal turn score. That row emptied the actor's rack; the public `Game.apply` turn score includes WESPA-double settlement, so these values are intentionally different. No prevalence or proof summary was produced and no outcome fields were read. The failed run is retained as `M1438_main.stderr.log` and `M1438_main.stdout.log`.

For the corrected run, verify the logged turn score against the actual score delta from applying the move to the reconstructed public bag-zero game, including terminal settlement. Preserve all sample, threat, proof, time and advancement rules above. Record the corrected runner/freeze in `M1438_source_freeze_v2.json`; smoke and main outputs use `M1438_smoke_v2.json` and `M1438_results_v2.json`. The same public cohort is safe to rerun because this was a diagnostic implementation failure before any outcomes or aggregate results were observed; it did not invoke or consume match seeds.
