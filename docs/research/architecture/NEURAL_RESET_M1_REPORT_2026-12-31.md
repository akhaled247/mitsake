# Neural Reset M1 Report (2026-12-31)

**Stage:** M1 data generation per `NEURAL_RESET_M1_PREREG_2026-12-31.md`
(Critic PASS on preregistration/script at 45f6407c). Track A (local
NWL23/KLV2, identical access both arms in later stages; no
redistribution). Artifacts: `m1_labels.npz` (+ `M1_MANIFEST.json` with
seed list, archetype config hashes, quotas, checks, elapsed),
tools/m1_generate.py. Dataset hashes:
npz sha256 `5d682a4b86bd74c8ecf1f9949d235bf3b785d6ff586e74c733ccebb7f846289b`;
canonical data sha256 `277e3d253e2d2186eeda0c02f26348babefd341126f7f0df3439ff53321c888c`.

## Generation actuals

- Games: **20,000 / 20,000** completed (seeds 1878000001–1878020000).
  Types: classical 12,145 (60.7%), greedy 1,956, defensive 1,969,
  bingo 1,995, exchange 967, noisy 968 (sampling variation only).
  Epsilon decisions inside snapshots: 2,296 (propensities logged).
- Snapshot pool: **58,721** classical-seat decisions (p=0.15 sampling),
  serialized public views only (T1 whitelist over all 58,721 PASS).
- Wall time (script elapsed): **18,947 s ≈ 5.26 h** (games phase
  5,301 s; labeling the remainder), 8 workers.
- Modeled core-hours (probe rates, not metered CPU): self-play
  ≈20,000 games × 23.9 decisions × 63 ms ≈ **8.4 core-h**; labels
  1.536M finishes × 52.4 ms (phase-matched probe) ≈ **22.4 core-h**;
  feature extraction/misc <1 core-h. **Modeled total ≈31–32 core-hours
  vs the signed 48 core-hour cap** — no line exceeded its cap
  (self-play cap 12, labels cap 30 by modeled rates).
- Storage: npz **3.3 MB** (cap 20 GB). No external compute, no new
  dependencies, NWL23 local only.

## Labels and quotas

12,000 positions labeled (K target 16, actual mean 15.9 unique
candidates/position, min 1 where few legal plays exist; W=8 common
worlds per position; win rate tie=0.5). Achieved strata vs floors:
opening 1,898 (floor 1,500; pool 9,340), midgame 5,692 (floor 4,500;
pool 27,968), pre-endgame 2,774 (floor 2,500; pool 7,902), late 1,636
(floor 1,000; pool 13,511). **No shortfalls.** Splits by game-seed hash:
train 9,627 positions (7,186 games), val 1,186 (877 games), test 1,187
(883 games); T4 disjointness PASS.

## Checks (manifest)

- T1 snapshot whitelist (all 58,721): PASS.
- T2 public-only invariance (sample 500): PASS. History-truncation
  invariance holds **by construction** — the feature schema has no
  history inputs (non-blocking note from Critic PASS, recorded here).
- T3 pass/exchange mask semantics (full labeled set): PASS.
- T4 split-disjoint by game seed: PASS.

## Leakage / schema notes

Snapshots store only the 9-field serialized public view plus a 2-ply
public history tail (player/score) and generation metadata
(opp_type, classical_seat, epsilon, propensity). No opponent rack,
bag order, future state, or realized next rack enters features or
labels at inference time; labels use training-only hidden completions
(public worlds) as preregistered (§5.4). Exchange candidates exclude
blank tiles (documented simplification; exchange slot present only
when bag>=7).

## Gate statement

M1 deliverables complete: 20,000-game corpus with manifest, 12,000
labeled positions (12,000 × ≤16 × 8), hashes recorded, caps respected,
T1–T4 passing. **Ready for Critic PASS before M2.** No model training
has been run; no strength claim of any kind is made from M1 data alone.
