# Search effectiveness — research notes (2026-10-16)

## Definition (this initiative)

**More effective search** means higher **expected game spread vs `HeuristicAgent`** on held-out ENABLE panels (SC-1), with mechanism checks:

- Fewer **harmful rollout overrides** (EX-034: negative mass is spread, not outliers).
- **Lower variance** in per-candidate trial means (Maven/Quackle: hundreds of iterations; Macondo: paired racks across candidates).

## External references

| Source | Idea | Our mapping |
| --- | --- | --- |
| [Quackle simulation](https://people.csail.mit.edu/jasonkb/quackle/doc/how_quackle_plays_scrabble.html) | ~300× 2-ply stochastic lookahead per candidate; static eval between plies | `candidates`×`trials` budget; depth-2 opt-in (runtime-gated) |
| [Macondo](http://domino14.github.io/macondo/howitworks.html) | Top ~15 equity moves; MC spread + leave after 2 plies | `equity_minus_reply_score` trial value; more candidates/trials |
| [IJCAI opponent modeling](https://www.ijcai.org/Proceedings/07/Papers/239.pdf) | Weight unseen racks by P(leave\|play) | HY-003 open; not this slice |
| [Global analysis](https://gtoal.com/wordgames/scrabble_solver/analysis.html) | Reply distribution without MC | Future EX; not implemented |

## Local diagnosis (why search loses)

1. Heuristic ≡ equity rank-1; search **overrides** rank-1 ~60% (EX-021).
2. Overrides with **lower immediate score** dominate harm (EX-034/035).
3. `max_equity` **reply** refuted on held-out prefix (EX-036, D-036).

## Intervention lanes (one per EX)

| ID | Intervention | Outcome |
| --- | --- | --- |
| EX-036 | `max_equity` reply | **REJECT** (D-036) |
| EX-037 | `rollout_utility=equity_minus_reply_score` | Not run (EX-041 adopted first) |
| EX-041 | `reject_score_sacrifice_override` | **ADOPT** (D-041): P0 paired **+53.25** vs legacy champion |
| EX-042+ | Budget (`candidates`/`trials`, `pair_trial_samples`) | If unpaired vs heuristic CI must narrow |

## Why the legacy champion lost (post-mortem)

1. **Too few rollouts** (4 trials) vs Maven/Quackle hundreds — wrong candidate wins from variance ([Breaking the Game](http://www.breakingthegame.net/cpu)).
2. Overrides that **drop immediate score** were systematically harmful (EX-034); equity rank-1 ≈ heuristic.
3. Guard keeps MC overrides only when they do not sacrifice points; paired +53 spread recovery on P0 panel.
