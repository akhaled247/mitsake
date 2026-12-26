# M1450: opponent-leave-aware depth-1 rollout utility screen vs Macondo

## Claim and mechanism

A depth-1 rollout currently scores a root play as
`our_score - opponent_max_score_reply + our_leave`. That values our own rack
future but leaves the opponent's retained rack after their reply out of the
utility. M1450 adds an opt-in utility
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

## Development basis (outcome-blind)

On 60 M1372 public decision views (no final score/W/D/L fields read), the
explicit one-shot runtime module (`scrabble_engine/m1450_opponent_leave.py`)
changed **34/60** candidate actions versus same-seed native legacy control,
while patched legacy reproduced native legacy on **60/60** roots and all
candidate searches completed **24/24** trials. Candidate decision wall was
mean 144.4 ms, p95 245.1 ms, max 1,010.6 ms with zero calls above 2,000 ms.
The module accelerates root generation/ranking with existing native primitives
only when the panel runner selects the new utility, without changing default
behavior. The utility formula is independently tested for reply-present and
no-reply cases. Final details are in `M1450_development_preflight.md`. This is
mechanism activation and feasibility only, not strength evidence.

## Arms and conditions

- Control: current champion defaults (Rust depth-1, six candidates x four
  trials, equity candidate pool, max_score reply, legacy rollout utility, exact
  endgame threshold 6, score-sacrifice guard on, cooperative movegen deadline,
  2,000 ms actor clock, 20 ms reserve, four workers each).
- Candidate: identical settings with only
  `--search-rollout-utility legacy_minus_opponent_leave`.
- Opponent: pinned local Macondo Zig v1.0.8 SIU `go auto`, NWL23/WESPA,
  four workers each. Same pinned data/model and panel runner as prior Macondo
  screens.
- Smoke seed `20303668`: one fresh seat-swapped cluster, two games per arm,
  blind legality/deal/configuration/clock audit only.
- Main seed block `20303648-20303667`: 20 fresh NWL23/WESPA seat-swapped
  clusters, 40 games per arm. Both arms use the same block; no outcome
  inspection between arms. Seeds are fresh and must not overlap any other
  experiment's reserved/consumed/retired rows; reserve both rows before
  invocation and follow the standard lifecycle (`RESERVED_NOT_INVOKED`,
  `INVOKED_RETIRED` before first arm, `CONSUMED` only after both arms, both
  audits, and summary succeed).

## Audits, endpoints, and decision rule

Prospective per-decision clock ceiling 2,100 ms. Both arms must pass independent
outcome-excluding legality, deal-parity, configuration (including recorded
`search_rollout_utility`), and clock audits before outcome analysis. Report
raw decision maxima and counts above 2,000/2,050/2,100 ms.

Primary: paired seed-cluster match points (candidate minus control) with 20,000
cluster-bootstrap resamples, seed `14500101`. Secondary: W-D-L, mean paired
spread delta with bootstrap seed `14500102`, SearchAgent and Macondo
game-total decision wall means, and search-engine action differences.

Advance to an independent confirmation only if both audits pass, mean paired
MP delta is at least +0.02, and mean paired spread delta is positive. Any
audit/integrity failure stops inference and leaves the seed block retired. A
screen pass authorizes no champion-default change and no adoption claim; a
failed or inconclusive screen closes this utility without retuning it on these
seeds.

## Collision and provenance note

M1446 is owned by another active writer's policy-complementarity route
(`m1446_policy_complementarity.py`). M1450 is used here as a non-colliding
identifier; no M1446 artifact, seed, source freeze, or outcome is reused or
modified.

## Integrity

No M1372 outcomes are used for panel inference; only public-state mechanism
activation was checked as development evidence. No official seed is invoked
until the implementation is frozen, the native build is verified, focused
tests pass, the preflight timing check passes, and the seed rows are written.
All source/build/lexicon/Macondo hashes are frozen before smoke invocation.
