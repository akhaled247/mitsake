# M1177: score opportunity cost across M1126 Mitsake turns

Status: descriptive retrospective diagnostic; registered before full-trace score reconstruction.

## Question

Does Mitsake leave more immediate legal play score unused on loss-game turns than on win-game turns across the full M1126 panels, and does the depth-2 arm differ descriptively from control? This tests one direct decision component while keeping rack/board opportunity explicit.

## Cohort and primary measure

Use every M1126 Mitsake decision-start/decision-complete pair from both control and depth-2 arms (40 clusters, 80 games/arm). For each public board/rack, generate all legal plays under local NWL23. Match the recorded play by exact placement set and record chosen score, maximum legal play score, and regret `max_score - chosen_score`. Primary metric: mean score regret among recorded play actions, compared between Mitsake-win and Mitsake-loss games within each arm. Report number of play turns. If no legal play exists, record max score and regret as zero; exchange/pass turns are excluded from the primary denominator and reported separately. A recorded play with no generated matching legal move is an integrity stop.

Also report regret across all turns, exchange/pass rates, max-score tie rate among plays, and primary mean regret by bag phase (early >=45, middle 20–44, late 7–19, endgame <7). Compute public action metrics before joining terminal game outcomes. Use a 10,000-resample cluster bootstrap (M1126 seed cluster; seed 1177) for within-arm win-minus-loss differences in primary mean regret and max-score tie rate.

## Interpretation limits

Immediate score regret ignores leave value, opponent replies, and later game equity. Outcome-conditioned associations are retrospective and cannot establish that a different score choice would improve wins. No games, match seeds, engine changes, or champion changes are authorized by this diagnostic.
