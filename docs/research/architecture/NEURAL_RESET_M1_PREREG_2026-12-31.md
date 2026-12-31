# Neural Reset M1 Preregistration (2026-12-31)

**Authority:** owner approval of all M stages (MSG-20261231T043621Z-90acef);
M0 Critic PASS (MSG-20261231T045245Z-5616c3). Whitepaper §5.4 locked
recipe + §8 M1 gate: ≥20,000 games; labels/caps ≤48 core-hours M1;
≤20 GB/track; leakage/schema tests; per-track budgets. Track A executes
first (local NWL23/KLV2, both arms identical KLV2 access; no
redistribution). Track B held (ENABLE1 license + Macondo ENABLE1 smoke
test still open — not part of M1 execution).

## Self-play generation (20,000 games)

Verified classical engine, NWL23, GADGAG legal plays only (no
challenge/phonies path exists). Seat/game-type mix (frozen simplification
of §5.4 — no learned checkpoints exist yet, so "classical" = frozen
champion depth-1 court, 1000 ms deadline/100 ms reserve as in M0 pilot):
60% classical-vs-classical (within these, ε=0.10 of classical decisions
choose uniformly among guard-feasible alternatives, propensity logged),
10% classical-vs-greedy-score, 10% classical-vs-defensive (HeuristicAgent
leave-based), 10% classical-vs-bingo-hunter (max tiles placed, then
score), 5% classical-vs-exchange-heavy (exchange when best score <25
with p=0.7, else classical), 5% classical-vs-noisy (RandomAgent plays).
Seats randomized per game. Fresh seeds `1878000001-1878020000`.
During generation, classical-seat decisions are snapshot-sampled with
p=0.15 (serialized public view + actor + bag stratum); snapshots are the
label-position pool. Storage: views are small JSON dicts; total ≪1 GB.

## Labels (sized by measured rollout cost)

Committed probe (`M1_ROLLOUT_PROBE.json`, tools/m1_rollout_probe.py):
200 midgame finishes from 40 static-prefix positions (plies 10/20/30),
5 worlds each — finish-only **22.9 ms mean** (p50 12.9 ms), construct+
finish 18.1 ms mean (world construction before timing in the finish-only
arm; label path constructs per candidate×world, so the finish-only
figure is the conservative budget rate). The whitepaper target
50,000×K16×W8 = 6.4M rollouts ≈41 core-hours at 22.9 ms would leave no
margin inside the 48 core-hour M1 cap after self-play, so per §5.4's
reduce-before-proceeding rule the label set is sized at
**32,000 positions × K=16 × W=8 = 4.096M rollouts ≈26 core-hours**:
stratified subsample of the snapshot pool by bag phase with minimum
floors — opening (bag>70) ≥3,000, midgame (21–70) ≥8,000, pre-endgame
(8–20) ≥4,000, late (bag<8) ≥2,000 (each floor min(pool availability,
floor); shortfalls recorded in manifest), remainder allocated
proportionally to pool availability; exact achieved quotas in manifest.
Candidates per position (deterministic, unique by move key, K target 16):
static ranks 1–10 from `native_rank_search_candidates(candidates=50,
pool="equity")` plays-only, then static ranks 11–12, then 2 exploratory
plays sampled without replacement from static ranks 13–50 with RNG
seeded `int.from_bytes(sha256(f"{game_seed}:{ply}:{actor}")[:8])`, then
the best legal exchange (bag>=7 only: maximize leave_value of the
remaining rack over all 1–3-tile exchange subsets of distinct rack
letters, ties by smaller subset then lexicographic — exactly one
exchange slot, never duplicated), then exactly one pass candidate
(always legal, exactly once). If fewer legal plays exist, remaining
slots fill from static ranks in order; if still <16, actual K is
recorded (no duplicate padding). The same W=8 world seeds
(`1879000001 + position_index*8 + w`) are used for every candidate at a
position. Label per candidate: mean terminal margin (actor
perspective), win rate (**1.0 win / 0.5 tie (spread==0) / 0 loss**),
variance over the 8 worlds, static-equity continuation for both seats
after the candidate (fixed classical rollout policy, disclosed).
Isolated training-only hidden completions allowed (§5.4); deployed
inference uses public fields only.

Predeclared leakage/schema tests (generation script, run on a 20-game
smoke batch before the full run and asserted again on the full manifest):
T1 snapshot whitelist — serialized view fields ⊆ allowed public fields
(board, own rack, unseen counter, scores, player, bag_count,
opponent_rack_size, lexicon name, endgame_mode, consecutive_zeros);
no opponent-rack/bag-order fields exist to serialize.
T2 public-only invariance — features unchanged under unseen-Counter
permutation and history truncation to the last 2 plies (M0 checks).
T3 pass/exchange mask drift — smoke batch asserts the pass candidate
has is_pass=1/is_exchange=0 with spatial fields masked, the exchange
candidate is_exchange=1, and play candidates have both masks 0.
T4 split disjointness — game-seed hash sets across train/val/test
pairwise disjoint, asserted at manifest build. Opponent/agent configs
are recorded in the manifest as canonical JSON plus sha256 per archetype.

## Feature schema (public information only)

Root/state features (~24): margin/50, sqrt(unseen)/10, product, bag/100,
phase indicators (bag>70, 21–70, 8–20, ≤7, =0), board tiles/225, center
occupied, unseen blank/S/vowel counts (scaled), own-rack leave_value/20
(KLV2, Track A), own duplicate excess, hooks available/20, score sum/100.
Per-action features (~16 + masks): action-type one-hot (play/pass/
exchange), equity/50, score/50, tiles placed/7, bingo flag, exchange
size/7, leave_value(after)/20, dup excess(after), hooks created/20,
premium squares used/7, is_pass, is_exchange — spatial fields zeroed
with action-type masks for pass/exchange per §5.2 (zeroed fields can
never masquerade as empty board: masks are explicit features).
Feature-schema drift tests: schema version pinned in manifest; label
script asserts feature names/order and mask semantics on pass/exchange
candidates.

## Splits, leakage, storage, rollback

Game-level split by game-seed hash: 80% train / 10% validation / 10%
test (no turn from one game crosses splits). Labels and features stored
as one compressed npz + JSON manifest (schema version, seeds, config
hashes, sha256 of arrays, snapshot pool counts, strata quotas);
estimated ≤200 MB total (≪20 GB cap). Rollback: manifest-versioned
datasets; classical baseline checkpoint = frozen champion court config
(retained by construction, nothing to restore in engine code — M1
writes data only, no engine changes).

## Signed line-item budget (Track A)

| Item | Estimate | Cap |
|---|---:|---:|
| Self-play 20,000 games (pilot-derived: 23.9 decisions/game × 63 ms) | ≈8.4 core-h | 12 core-h |
| Snapshot storage/serialization | <0.5 core-h | 1 core-h |
| Labels 32,000×16×8 × 22.9 ms (M1_ROLLOUT_PROBE.json) | ≈26 core-h | 30 core-h |
| Feature extraction for labels | <1 core-h | 2 core-h |
| **M1 total** | **≈36 core-h** | **48 core-h** |

Stop-and-report to Critic if any line exceeds cap or projections exceed
48 total before spending. Local CPU only (8 workers), no new
dependencies, no external logs, NWL23 local only. Wall-clock estimate
at 8 workers ≈5–7 hours total; generation runs as checkpointed batches
with per-batch counts recorded (resumable, no silent restarts).

## Gate to M2

M1 complete when: 20,000 games generated with manifest; 32,000 labeled
positions with schema/leakage tests passing; splits verified disjoint;
budget actuals reported. M2 (ridge/bilinear heads, sweeps ≤4) starts
only after Critic PASS on the M1 dataset report.
