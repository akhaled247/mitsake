# M-386 — fresh-position confirmation of low-budget paired racing

## Question and hypothesis

M-385 met its preregistered holdout-regret signal gate for paired sequential selection at 96 candidate-world evaluations/root, but all positions were reused from M-377. M-386 tests whether that result generalizes to a genuinely fresh public-position cohort.

**H1:** On new M-310-audited NWL23 public roots, paired sequential halving at 96 evaluations/root has lower independent holdout simple regret than independent uniform allocation at the same 96-evaluation budget.

This is still a move-identification diagnostic under a fixed depth-2 evaluator. It is not a playing-strength or promotion test.

## Fresh cohort and seed policy

Reserve exactly 40 serial observation games on seeds `20266819-20266858`, balanced seats, unchanged M-357 `macondo-simming` opponent and observation settings, no retries, substitutions, or replacements. Run M-310 against the full panel and trace before root extraction. Require exact seed/index coverage, balanced seats, complete games, correct opponent identity, public unseen-tile accounting, and zero privacy violations. A failed audit invalidates the cohort; do not repair by dropping seeds.

From each game, select only the earliest search-seat position satisfying bag count 1–20 and both racks totaling 14 tiles. Root extraction uses only public board/scores/rack sizes/bag count and Mitsake's own rack. Require at least 30 eligible roots and at least 30 complete analyses; otherwise report underpowered/incomplete. The entire seed block is retired after the run regardless of completion. No M-377/M-385 root may be included.

## Frozen candidate and world procedure

Use the existing `equity_score_union` pool, 12 unique legal candidates, exact Rust/Python order parity, NWL23, uniform public-conditional opponent-rack sampling, and the existing native fixed-world `legal_state` depth-2 evaluator. No opponent rack, future draw, panel winner, or game outcome enters candidate selection or regret analysis.

Four equal-budget methods are retained to separate pairing from adaptive elimination:

1. Independent uniform: 8 independent worlds per candidate.
2. Paired uniform: 8 shared worlds across all candidates.
3. Independent sequential halving: active counts `(12, 6, 3, 2)`, rounds `(2, 4, 8, 12)`, independent worlds per active candidate.
4. Paired sequential halving: same stage schedule, shared world across each active set per round.

Each method receives exactly 96 candidate-world evaluations per root. Use M-386-specific deterministic discovery streams, distinct by root and method. For every root, evaluate all 12 candidates on 256 new shared holdout worlds from a separately labeled M-386 holdout stream. The finite-sample oracle is the candidate with highest mean on these 256 worlds.

## Endpoints and decision rule

Primary contrast: paired sequential minus independent uniform mean holdout simple regret over complete roots. Use 10,000 root-bootstrap resamples with seed `3860001`. Preserve M-385's gate unchanged: mean contrast at most `−2` points and bootstrap 95% upper endpoint below zero. The other method comparisons are descriptive; no additional inferential thresholds.

Require exact 96-call accounting for every arm/root, 12-candidate legality/order parity, finite values, unique fresh root IDs, independent discovery/holdout stream IDs, and no M-377/M-385 root IDs. A root timeout at 240 seconds invalidates it across all methods, with no retry. Total audit plus analysis cap is 3 hours; panel observation cap is 4 hours. Preserve the progress journal and all incomplete/error records. No partial results if fewer than 30 roots complete.

## Interpretation

A passing result supports generalization of move-identification regret to this fresh observed-position distribution only. It does not demonstrate higher game win rate or superiority to Macondo. The holdout oracle is finite-sample and shares the fixed evaluator. A later strength study must have its own preregistration, fresh game seeds, compute parity and opponent audits; formal promotion remains frozen on EX-182.

No candidate promotion, production default change, champion change, or EX-182 change is authorized by this diagnostic.

## Implementation and freeze

Create a separate M-386 runner derived from the frozen M-385 mechanism with the cohort identity and stream namespace changed to M-386. Do not modify the M-385 runner or artifacts. Freeze the runner, tests, panel/audit scripts and binaries, native extension, lexicon, M-310 audit contract, trace-generation arguments, and this preregistration before starting the observation games. The analysis script must reject mismatched experiment IDs and seed/index coverage.
