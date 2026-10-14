# EX-014 results — root playout spread

Recorded 2026-10-13, session 17. Decision: **inconclusive**. Default stays `rollout_utility="legacy"`. HY-015 is not supported.

The preregistration is `EX-014_root_playout_spread_preregistration.md`. This file does not change that design.

## Source state

- Branch `main`, HEAD `5365d37c90b3f7c6a443c2c637227797fca8c586` (`101326 current progress`). Not committed after the treatment.
- `git_revision` in both JSON files is that HEAD. It does **not** contain `root_playout_spread`. The treatment lived only in the dirty tree both arms shared.
- SHA-256 of `scrabble_engine/agents.py` at run time: `419fd8ff430cb7b282385f3aa963da8a165aa7df703a55b9babcd6b120604fa5`.
- Other dirty files were already present (web UI, `analysis.py`, and a `rules.py` change that treats a blank direction string as no direction). `Game._play` already passed `move.direction or None`. No engine file was edited between the two arms.
- Pre-existing dirty work was not reset.

## Correctness gate

`tests/test_root_playout_spread.py` (15 tests) passed before the match. The oracle is `Game.apply`'s change in the mover's score difference, not a second copy of `2V`.

Checked:

- Audit fixture: legacy 2, apply difference 22 (`wespa_double`, Q face 10). Treatment returns 22. Prior scores 5–3 still yield a difference of 22, not 24.
- Opponent has a positive-score legal reply (`AA`) and the game still ends on the root play. Treatment equals the apply difference and does not subtract that reply. `generate_plays_max_score` is not called on that branch.
- Nonempty bag, nonempty leave, partial unseen multiset, short sample, pass, and exchange stay on the legacy value.
- Player 1 going out, and both `wespa_double` and `transfer`, match apply. A blank on the opponent rack contributes face 0.
- `exact_endgame=True` on the 1+1 fixture does not call `_rollout_trial_value`. `solve_exact` still returns the apply spread.
- The same flag on an empty bag with 8 rack tiles (above the cap of 6) does call the rollout. The match can reach the treatment without disabling the solver.
- `SearchAgent()` and `make_agent("search")` still default to `legacy`. `max_equity` ignores the new mode.

Full `python -m pytest -q --tb=line` exited 0 with one skip marker in the progress line, then the same command with `SCRABBLE_NATIVE=1` exited 0 with one skip marker. Collection lists 136 tests. The unconditional skip in the tree is the seed-3 web exchange case. Native import skips did not add further skips; `scrabble_native` imports.

## Match

Both arms: search vs heuristic, 40 games, seed base 20261010, ENABLE (`enable1`, 168,551 words), `wespa_double`, 6 candidates, 4 trials, `max_score` replies, exact endgame on, `SCRABBLE_NATIVE=1`. A starts on even indexes (20/20). No truncation. Every `end_reason` is `playout`. Pairing keys match.

| Arm | W–D–L | Mean spread_a | Total wall |
| --- | --- | --- | --- |
| Control `legacy` | 17–0–23 | −30.95 | 176.381 s |
| Treatment `root_playout_spread` | 17–0–23 | −30.85 | 179.206 s |

Primary outcome: paired `Δ = spread_a(treatment) − spread_a(control)`.

- n = 40 complete pairs
- mean = **+0.10**
- sample variance uses the n−1 divisor; SE = **0.10**
- 95% interval = mean ± 1.96·SE = **−0.096 to +0.296**
- indexes with Δ ≠ 0: **1** (index 18, seed 20261028, A starts, spread 17 → 21, Δ = +4, both `playout`)
- treatment mean wall / control mean wall = **1.016** (4.480 s/game vs 4.410 s/game)

`root_playout_trials` is an extra counter on each row. It does not change move choice. Control sum is 0. Treatment sum is 40 trials across 4 games. At 4 trials per decision, that is 10 candidate evaluations on the terminal branch. Three of those games kept the same spread.

Fresh control versus `EX-013_search_vs_heuristic_control_2026-10-11.json`: all 40 `spread_a` values and end reasons match. The EX-013 file was not passed in as this control. The EX-013 file has no `movegen_backend` field.

## Decision rule (section G)

The run is valid: 40 complete pairs, pairing keys agree, backends agree, no abort, historical JSON not overwritten, section 5 passed, the only agent difference is the rollout flag.

Adoption fails because the paired mean is +0.10, not ≥ +10, and the interval includes 0. The wall-time cap (1.15) holds and does not rescue the spread bar.

First matching rule: **inconclusive**. Default stays `legacy`.

## What this does not show

It does not show that the 22-versus-2 fixture is unimportant in positions the exact solver already takes. Those positions never call this mode. It does not show the engine is stronger or weaker than Quackle, Macondo, or BestBot. It does not authorize a reply-side going-out term under this experiment id.
