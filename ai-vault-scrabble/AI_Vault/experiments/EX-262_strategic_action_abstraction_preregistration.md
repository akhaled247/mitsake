# EX-262 preregistration — feature-based strategic action abstraction

**Status:** Preregistered before implementation and panel.  
**Date:** 2026-11-03.  
**Survey:** [M-278 strategic action abstraction](M-278_strategic_action_abstraction_survey.md).  
**Seeds:** registered first in [`benchmark-seeds.md`](../../../docs/plan/benchmark-seeds.md), treatment screen 20265431–20265435, control screen 20265436–20265440, treatment confirm 20265441–20265460, control confirm 20265461–20265480, conditional hasty guardrail 20265481–20265485.  
**Mission:** Rung 13 remains blocked until a separately preregistered significant-win confirm on the frozen EX-182 court. EX-262 is exploration evidence only.

## Hypothesis

At matched search settings and compute, representing a broad equity-score candidate pool by feature-diverse strategic action representatives will improve move choice against `macondo-simming` over the current candidate union. The abstraction should retain the top-equity and top-score actions while spending the remaining root slots on moves with distinct score, leave, tile-use, and placement features.

## Single primary intervention

Add `search_candidate_pool=strategic_action_abstraction` as an opt-in Rust/Python-parity candidate-selection mode:

1. Generate the full legal root-play list, as today.
2. Form the discovery pool from the existing equity-score union with `discovery_cap = 4 * search_candidates` for each ranking; deduplicate by stable placement identity.
3. Compute an action feature vector containing: immediate score divided by 20; existing equity divided by 20; number of tiles played divided by 3.5; main-word length divided by 7; horizontal/vertical orientation as a binary feature; row and column divided by 7; and the remaining rack's 27 tile counts, each divided by 2.
4. Select up to `2 * search_candidates` distinct representatives (24 under the registered court, or every available candidate if the discovery pool is smaller). Seed the set with the top-equity and top-score candidates, then greedily add the candidate maximizing minimum Euclidean distance from the selected representatives. Resolve equal distances by existing equity rank and then stable placement identity.
5. Run the existing uniform depth-2 rollout allocator over the selected representatives. Do not change any rollout value, opponent reply, belief, transition, objective, clock schedule, endgame threshold, or champion default.

The fixed scaling and greedy selection are frozen. Any change to the representation after implementation is a new hypothesis and must use new seeds.

## Matched control and exploration court

| Setting | Treatment | Control |
|---|---|---|
| Engine | Rust | Rust |
| Opponent | `macondo-simming` | `macondo-simming` |
| Rollout depth | 2 | 2 |
| Decision cap | 6,000 ms | 6,000 ms |
| `search_candidates` | 12 | 12 |
| `search_trials` | 48 | 48 |
| Candidate pool | `strategic_action_abstraction` | `equity_score_union` |
| Maximum root count | 24 | Existing equity-score union under `uniform` allocation, capped at 24 |
| Reply/evaluator/transition/objective | Existing max-score reply, score inner evaluation, legacy transition, spread objective | Same |
| Rack model/allocation | Uniform / uniform | Uniform / uniform |
| Exact endgame threshold | 6 | 6 |

Treat/control must be run serially, each screen within 2 hours. If continuation is justified, run the 20-game arms serially within a combined 4-hour wall cap. Log actual Mitsake compute, per-move cap hits, trials completed, number of candidates discovered/selected, root visits, and Macondo compute if the harness exposes it. Also report whether the treatment meets the official 1,200ms promotion-court budget; the high-budget panel cannot clear a rung.

## Gates before a strength panel

- Run the required pre-change Python suite under `SCRABBLE_ENGINE=rust` and record its result before implementation.
- Add focused correctness tests for legal unique selection, stable deterministic tie breaks, inclusion of the top-equity/top-score anchors, distance-based representative coverage, empty/small pools, and Rust/Python order parity where both implementations exist.
- Run Rust tests and `maturin develop --release` after Rust changes. Run the required post-change Python quality suite. Keep all existing quality floors intact.
- Do not overlap any test suite with a Macondo panel.
- Run same-seed timeline replay for every completed screen or confirm game with exactly mirrored court kwargs.

## Decision rules

- Correctness, parity, or release-build failure stops the package before a panel.
- A complete treatment five-game screen with mean spread `<= -40` or score rate `<= .15` is crushed; stop and do not run later arms.
- Otherwise run the registered control screen. If treatment is clearly harmful relative to control and diagnostics show no technical value, stop before confirms and record why.
- If both screens support continuation, run the paired 20-game exploration confirms within the 4-hour combined cap. A positive screen alone never advances a rung.
- Report each arm's mean spread and 95% CI, score rate, treatment-minus-control estimate and uncertainty, per-decision compute/cap-hit, candidate coverage, root visits, replay findings, and loss patterns.
- Ambiguous or positive exploration results do not clear rung 13. Any promotion attempt requires a separately registered EX-182 significant-win confirm: mean spread at least +8 and 95% CI lower bound above 0.

## Stop and provenance rules

Consume any panel seed block that starts, including timeouts and early-stopped games. Do not reuse any EX-262 seed. Do not tune the action features, discovery cap, or distance rule using the registered confirm seeds. Keep the feature default off unless a later adoption review supports the locked implementation. Mechanism provenance is recorded in M-278; no source code or data are copied from the cited papers.
