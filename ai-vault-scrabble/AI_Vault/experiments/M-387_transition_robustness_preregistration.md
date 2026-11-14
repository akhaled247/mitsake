# M-387 — paired racing across evaluator transitions

## Question and hypothesis

M-386 confirmed lower holdout regret for paired sequential selection on 40 fresh public positions using the native `legal_state` depth-2 diagnostic. M-380's earlier live fixed-work screen used the `legacy` transition and failed its five-game continuation gate. M-387 tests whether evaluator transition explains this apparent transfer gap on the same public states.

**H1 (primary):** Under the `legacy` transition, paired sequential halving at 96 candidate-world evaluations/root has lower holdout simple regret than independent uniform allocation on the M-386 roots.

**H2 (mechanism, descriptive):** The allocation contrast differs between `legacy` and `legal_state`. The interaction is reported with root-bootstrap uncertainty as exploratory; no gate or confirmatory claim is assigned to it.

## Cohort, reuse, and information boundary

Use the exact 40 public roots selected by M-386 from seeds `20266819-20266858`, after verifying the frozen M-310 audit passed and the trace/audit hashes match the M-386 artifacts. These roots have already been used by M-386, so M-387 is a same-state mechanism diagnostic, not independent confirmation.

Use only the public board, scores, bag count, rack sizes, Mitsake's own rack, public unseen multiset, candidate moves, and M-310 integrity status. Do not read or use the M-386 game scores, winners, opponent racks, future draws, or M-386 selector choices. The analyzer must not load the panel JSON or M-386 root-result JSON; it may read only the trace and M-310 audit.

## 2×4 fixed-budget design

Evaluate the same 12 legal `equity_score_union` candidates for each root under two native fixed-world transition modes: `legacy` and `legal_state`. Under each transition, compare four methods:

1. Independent uniform: 8 independent worlds/candidate.
2. Paired uniform: 8 shared worlds across candidates.
3. Independent sequential halving: active candidates `(12, 6, 3, 2)`, rounds `(2, 4, 8, 12)`, independent worlds per active candidate.
4. Paired sequential halving: the same schedule with a shared world per active set/round.

Every method uses exactly 96 candidate-world evaluations/root/transition. For every root and transition, score all 12 candidates on 256 new shared holdout worlds. Discovery and holdout streams are independently derived per root, transition, and method. The `legacy` and `legal_state` streams are also distinct. No world or stream is shared across discovery and holdout.

Holdout regret is relative to the best of these 12 candidates under the same transition's finite 256-world holdout estimates. This is not a game-theoretic oracle.

## Endpoints and decision rule

**Primary:** paired sequential minus independent uniform mean holdout regret under `legacy`, over roots complete under both transitions. Bootstrap roots with replacement for 10,000 resamples, seed `3870001`. Preserve the M-385/M-386 gate unchanged: mean contrast at most `−2` points and bootstrap 95% upper endpoint below zero.

**Secondary, exploratory:** the same allocator contrast under `legal_state`, plus the transition interaction `legacy contrast − legal_state contrast`, with root-bootstrap 95% intervals. These do not receive signal labels or advancement thresholds.

Require 40 unique roots; at least 30 roots complete under both transitions; all eight methods use exactly 96 evaluations per root/transition; finite values; 12 unique legal candidates and Python/Rust order parity; and no discovery/holdout stream collisions. Cap each root across both transitions at 240 seconds and the full analysis at 3 hours. Any timeout invalidates the root under both transitions; no retries or replacement. Preserve the progress journal and all failures.

## Interpretation and routing

A passing primary gate establishes that the paired-racing regret signal transfers to the `legacy` evaluator on these reused positions. A difference between evaluator arms is descriptive and may motivate a separately preregistered fresh-position test. Neither outcome establishes game strength. M-380's online result remains an adverse small-screen result, not overturned by this diagnostic. A new competitive panel requires separate preregistration and fresh seeds beginning at `20266859`.

No production default, champion, or EX-182 promotion change is authorized.

## Freeze

Implement a separate M-387 runner and tests. Extend the Python diagnostic bridge with an optional transition selector defaulting to the existing `legal_state` behavior, preserving existing callers. Freeze M-387 runner/test, bridge and native function source, M-386 trace/audit and input hashes, NWL23, release extension, and this protocol before evaluator calls. Do not modify M-386 runner or artifacts.
