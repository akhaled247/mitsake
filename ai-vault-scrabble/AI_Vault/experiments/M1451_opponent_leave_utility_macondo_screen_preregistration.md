# M1451: opponent-leave-aware depth-1 rollout utility screen vs Macondo

## Claim and mechanism

A depth-1 rollout currently scores a root play as
`our_score - opponent_max_score_reply + our_leave`. That values our own rack
future but leaves the opponent's retained rack after their reply out of the
utility. M1451 adds an opt-in utility
`legacy_minus_opponent_leave = our_score - opponent_max_score_reply +
our_leave - opponent_reply_leave`, using the existing leave table (NWL23 KLV2)
for both sides. The opponent reply remains the deterministic maximum-score
legal play; no hidden rack, bag order, or future tile is supplied. This is a
single mechanistic change to the evaluation of a two-ply exchange, not a
retuned threshold on a closed cohort.

The option is implemented as `rollout_utility="legacy_minus_opponent_leave"`
and is not a champion default. The opponent leave is the leave value remaining
after the opponent's best max-score reply, or the leave value of their entire
sampled rack if they have no legal play.

## M1450 integrity stop and correction

M1450 froze and invoked smoke plus one partial main control arm, then the
outcome-excluding fresh-context review found that its M1450 runtime accelerator
ranked roots with `native_topk_static_equity`, which does not match the
champion's `(equity, score, tie_key)` candidate ranking/tie order. The main
control was stopped before any outcome analysis; all M1450 main seeds
20303648-20303667 and smoke 20303668 remain `INVOKED_RETIRED` and are never
reused. M1450 closed with no inference.

M1451 fixes the accelerator to call the existing native
`rank_search_candidates` implementation (the same comparator used by the
native control search), freezes and verifies the KLV2 table hash, and audits
the KLV2-loaded flag and all relevant champion configuration fields. Forced
Python-path legacy parity is tested explicitly: candidate support/order,
RNG state after decision, and actions must match native control/same-seed
legacy on shared fixtures. The preregistered M1451 development preflight
records exact ranking parity, same-RNG-state evidence, action-change counts,
and clock margins before any M1451 official seed is invoked.

## Development basis (outcome-blind, M1451 fixed accelerator)

M1451 development preflight reads only public decision views (no final score,
spread, W/D/L, hidden rack, or hidden bag order fields). It verifies:
- exact candidate ranking list equality between original Python ranking and
  the fixed native ranker across sampled views including ties;
- forced-Python legacy action and post-decision RNG state equal native legacy
  control; and
- candidate action change/timing/trials with explicit checks that patched and
  unpatched Python candidate actions agree on a shared sample.
Final numbers are in `M1451_development_preflight.md`. This is mechanism
activation and feasibility only, not strength evidence.

## Arms and conditions

- Control: current champion defaults (Rust depth-1, six candidates x four
  trials, equity candidate pool, max_score reply, legacy rollout utility, exact
  endgame threshold 6, score-sacrifice guard on, cooperative movegen deadline,
  2,000 ms actor clock, 20 ms reserve, four workers each, uniform opponent
  rack model, no immediate-rackout override, no exchange override).
- Candidate: identical settings with only
  `--search-rollout-utility legacy_minus_opponent_leave`.
- Opponent: pinned local Macondo Zig v1.0.8 SIU `go auto`, NWL23/WESPA,
  four workers each. Same pinned data/model and panel runner as prior Macondo
  screens.
- Smoke seed `20303689`: one fresh seat-swapped cluster, two games per arm,
  blind legality/deal/configuration/clock audit only.
- Main seed block `20303669-20303688`: 20 fresh NWL23/WESPA seat-swapped
  clusters, 40 games per arm. Both arms use the same block; no outcome
  inspection between arms. Seeds are fresh and must not overlap any other
  experiment's reserved/consumed/retired rows. Reserve both rows before
  invocation and follow the standard lifecycle (`RESERVED_NOT_INVOKED`,
  `INVOKED_RETIRED` before first arm, `CONSUMED` only after both arms, both
  audits, and summary succeed).

## Audits, endpoints, and decision rule

Prospective per-decision clock ceiling 2,100 ms. Both arms must pass independent
outcome-excluding legality, deal-parity, configuration (including recorded
`search_rollout_utility` and expected KLV2-loaded state), and clock audits
before outcome analysis. Reports must include raw decision maxima and counts
above 2,000/2,050/2,100 ms, cluster/game counts, action-difference statistics,
and game-total decision wall for both engines.

Primary: paired seed-cluster match points (candidate minus control) with 20,000
cluster-bootstrap resamples, seed `14510101`. Secondary: W-D-L, mean paired
spread delta with bootstrap seed `14510102`, SearchAgent and Macondo
game-total decision wall means, and first/search action-difference counts.

Advance to an independent confirmation only if both audits pass, mean paired
MP delta is at least +0.02, and mean paired spread delta is positive. Any
audit/integrity failure stops inference and leaves the seed block retired. A
screen pass authorizes no champion-default change and no adoption claim; a
failed or inconclusive screen closes this utility without retuning it on these
seeds.

## Collision and provenance note

M1446 belongs to another active writer's policy-complementarity route
(`m1446_policy_complementarity.py`); its frozen source/build/seed state is not
modified or reused by M1451. M1450 remains an integrity-stopped retired block.

## Integrity

No M1372 outcomes are used for panel inference; only public-state mechanism
activation was checked as development evidence. No official seed is invoked
until the implementation is frozen, the native build and KLV2 table are
verified, focused tests pass, the preflight timing/parity check passes, and
the seed rows are written. All source/build/lexicon/KLV2/Macondo hashes are
frozen before smoke invocation.
