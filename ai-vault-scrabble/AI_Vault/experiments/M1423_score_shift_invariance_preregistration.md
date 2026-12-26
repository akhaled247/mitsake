# M1423 preregistration — score-shift invariance of paired terminal labels

## Question

Can exposed M1379 static-continuation action pairs be converted into dense hypothetical-margin W/D/L labels by shifting only the root actor's initial score? This is a development-data feasibility test, not evidence of playing strength.

## Frozen screen

Use existing M1379 development roots, whose terminal action pairs are already exposed. The excluded smoke is seed 137920000. Main roots are the first 12 eligible records at seeds 137920001–137920012, selected by seed order without outcome filtering. Reconstruct each root using frozen M1379 code/model and require exact public-root hash plus baseline/candidate action parity with the locked M1379 artifact.

For each distinct locked root action, run the same static-equity continuation and continuation RNG at root actor score shifts {-120,-40,0,+40,+120}. Change only the actor's score before applying the locked root action. Record the suffix action-sequence hash, terminal actor-relative score difference, and residual difference after subtracting the original root margin and injected shift. Do not serialize racks, refill orders, or hidden assignments.

## Fixed falsification rule

The hypothesis passes only if every main root/action has identical suffix action-sequence hashes across all five shifts and every residual terminal score difference is exactly identical to its zero-shift value. Any mismatch closes the score-shift label route; no fit follows. The smoke must independently show this equality on its three shifts {-40,0,+40} before the main screen.

If invariance passes, it permits a separately registered small grouped margin-indexed fit and fresh real-margin decision-value comparison. It does not permit using synthetic shifted rows as independent games, does not change the M1380 model or any production default, and makes no competitive claim. Existing exposed M1379/M1380 data are development-only; evaluation must use independent fresh real-margin roots and terminal worlds.

## Integrity

Freeze this preregistration, runner, M1379 reconstruction/continuation source, frozen model, M1379 root/action/progress artifacts, engine source/native extension, and NWL23 lexicon before smoke. The reused M1379 development seeds are not match seeds and will not be added to the match seed registry.
