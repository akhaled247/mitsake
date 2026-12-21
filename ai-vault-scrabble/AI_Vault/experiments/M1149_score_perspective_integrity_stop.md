# M1149 score-perspective integrity stop

**Status: original M1149 entry-lead statistics invalid; no inference.** The replay view serializes `scores` actor-relative as `[current actor, opponent]`, while `actor_seat` is a separate physical-seat field. The original script indexed the score vector by seat, which reversed Mitsake's lead in seat-1 games. This was confirmed against `Game.public_view` and paired trace transitions (for example, a Quackle start after Mitsake scored 26 records `[0,26]`, and the next Mitsake start records `[26,0]`).

M1149's cohort and routing threshold remain unchanged; only the score-coordinate calculation is corrected to `scores[0] - scores[1]` at Mitsake decision starts. The old results and closeout remain preserved as invalid artifacts. M1150 and its two initial outputs depend on the old cohort/coordinate and are also invalid. No source/default/seed changed.
