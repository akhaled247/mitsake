# A105 sparse pair interactions: full-panel preregistration (reopened node)

**Stage:** full-fledged experiment under TASK.md §2a / Protocol P (fresh-local
paired seat-swapped Macondo full-game panel). The prior local screen
(`A105_PAIRS_2026-12-28.md`; held-out MAE PASS, policy spread CI FAIL) is
diagnostic evidence only. Frozen before any A105 panel outcomes. Default-off;
no official seed blocks, promotion, default change, or strength claim.

## Candidate and control (frozen)

- Candidate: opt-in `SearchAgent(a105_sparse_pairs=True)` implemented for
  this experiment from the frozen screen policy (tool `_selection_root` +
  `_value_state`): guard-feasible top-six support only
  (`score >= rank1.score`), 12 common coherent public worlds per decision
  (deterministic view-fingerprint world seeds in live play; the screen used
  a per-root seed schedule — world count, common-world pairing, max-score
  reply model, terminal-spread-on-game-over handling, and guard restriction
  are unchanged), candidate value = mean ridge terminal-spread value
  (intercept + margin/bag base + sparse rack-pair × supply-bin features,
  pair indexing verified by the frozen `pair_index_hash`) from the frozen
  weights (`a105_pairs_weights.json`, sha256 verified against
  `A105_MODEL_FREEZE_2026-12-28.json`), deadline fallback to the native
  guarded move. Active only at `bag>=20` and `opponent_rack_size>0` inside
  the champion depth-1 court.
- Control: identical champion court with the flag off (default).
- Arms differ **only** in `--search-a105-sparse-pairs` (verified in each
  arm's panel JSON). Wiring: `agents.py` hook + stats/diagnostics,
  `a105_pairs_model.py`, `macondo_match.py` passthrough, `ex043` CLI flag,
  panel-runner flag/telemetry, bench whitelist keys. Focused tests:
  A105+A104+A102 suites **6 passed** (default-off, validation, determinism,
  guard-floor, no RNG consumption).

## Protocol P panel (frozen)

- Opponent: pinned `macondo-zig-auto` v1.0.8 + NWL23 (`macondo-tf` SIU,
  5,000 ms movetime); `macondo-zig-v1.0.8+NWL23`.
- Fresh collision-checked local nonofficial seeds
  **`1443000001-1443000160`** (160 swapped-seat clusters; 320 games/arm,
  640 total). Exact numeric-boundary checks: 0 collisions in the
  standalone-seed corpus and 0 ripgrep hits across `docs`, `mitsake`,
  `ai-vault-scrabble`, `observability`. No official blocks; no replay.
- Matched hard **5,000 ms** decision deadline and SIU movetime both arms,
  identical **250 ms** reserve, cooperative movegen deadline, warmup,
  seat-swap pairs with preserved racks, 2 panel worker tasks, SIU threads 4,
  ONNX threads 1, chunk size 4 clusters. Candidate world evaluation happens
  inside the same 5,000 ms hard deadline (deadline fallback armed).
- Prospective power (Protocol P standard): design target paired delta MP
  **+0.05** at paired cluster SD **0.22** requires ≈152 clusters; 160
  predeclared (MDE ≈0.0487 MP at SD 0.22; ≈10 spread points at SD 45).
  Disclosed: the A101/A102/A104 panels observed larger paired SDs
  (MP 0.40–0.44, spread 73–83; observed-SD MDEs ≈0.09–0.10 MP / ≈16–18
  spread points at 160 clusters). Observed-SD MDE will be reported either
  way. Paired cluster bootstrap 95% CI (20,000 resamples, runner seed
  `base_seed+999999`).

## Gates (all required for node success)

1. All 160 clusters valid (exactly 2 games per arm per seed).
2. Paired delta spread mean > 0 with paired 95% CI lower > 0 (original A105
   policy gate, candidate vs native champion analogue = control arm).
3. Paired delta MP mean >= 0 (CI reported).
4. Activation: A105 `changed_vs_native / active` >= 5% of eligible candidate
   decisions; fallbacks and elapsed reported.
5. Clean clocks: max decision overrun <= 1 ms both arms.
6. Config audit: arms differ only in the A105 flag; candidate telemetry
   active > 0 and control telemetry active == 0.

Failure of any gate closes the node `fail` on this full-experiment result;
success records `success` with no default change or promotion. No retuning,
seed extension, or criterion change after seeing outcomes.
