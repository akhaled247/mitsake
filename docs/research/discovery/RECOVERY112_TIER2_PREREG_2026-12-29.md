# RECOVERY-112 joint duplicate clearance: Tier 2 full-panel preregistration (Tier-1 promoted)

**Stage:** TASK.md §2a Tier 2 full-fledged experiment. Tier 1 promotion on
fresh seeds (commit `2db89b29`): retained-delta −0.0339 (reduction 1.73%),
spread vs native +2.203, vs static control +0.783, MP +0.00833; transfer F
2.304 descriptive. Frozen before any Tier 2 panel outcomes. Default-off;
no official seed blocks, promotion, or default change implied by this panel
alone. Protocol P (fresh-local paired seat-swapped Macondo full-game
panel), not an official confirmation claim.

Material risks disclosed from Tier 1: retained reduction is only 1.73%
(prior screen's 10% gate failed; retained CI crosses zero), Tier 0 mean
pricing time (1,576 ms) is close to the 2,000 ms bound, and Tier 1
promotions have repeatedly failed Tier 2
(A133/A141/VALUE-104/RECOVERY-111/VALUE-109). The panel below is the gated
arbiter; no strength claim is made from Tier 1.

## Candidate and control (frozen)

- Candidate: opt-in `SearchAgent(recovery112_dupclear=True)` implemented
  for this panel faithfully to the Tier 1 evaluated policy: on trigger
  decisions (bag>=20, opponent rack > 0, initial duplicate excess >= 1,
  >=2 guard-feasible plays with varying kept excess), guard-feasible
  top-six argmax of `static_equity(a) − 3.0 * E[retained_dup_turns(a)]`
  over 12 common public worlds (deterministic view-fingerprint world
  seeds in live play; `recovery112_model.py`); deadline fallback armed.
- Control: identical champion court with the flag off (default).
- Arms differ **only** in `--search-recovery112-dupclear` (verified in
  each arm's panel JSON). Wiring: `agents.py` hook + stats/diagnostics,
  `recovery112_model.py`, `macondo_match.py` passthrough, `ex043` CLI
  flag, panel-runner flag/telemetry, bench whitelist keys. Focused tests:
  RECOVERY-112 + VALUE-109 suites **4 passed** (default-off, validation,
  trigger activation, determinism, guard-floor, no RNG consumption,
  diagnostics keys present).

## Protocol P panel (frozen)

- Opponent: pinned `macondo-zig-auto` v1.0.8 + NWL23 (`macondo-tf` SIU,
  5,000 ms movetime); `macondo-zig-v1.0.8+NWL23`.
- Fresh collision-checked local nonofficial seeds
  **`1871000001-1871000160`** (160 swapped-seat clusters; 320 games/arm,
  640 total). Exact numeric-boundary checks: 0 collisions in the
  standalone-seed corpus and 0 ripgrep hits across `docs`, `mitsake`,
  `ai-vault-scrabble`, `observability`. No official blocks; no replay.
- Matched hard **5,000 ms** decision deadline and SIU movetime both arms,
  identical **250 ms** reserve, cooperative movegen deadline, warmup,
  seat-swap pairs with preserved racks, 2 panel worker tasks, SIU threads
  4, ONNX threads 1, chunk size 4 clusters. Candidate world evaluation
  happens inside the same 5,000 ms hard deadline (deadline fallback armed).
- Prospective power (Protocol P standard): 160 clusters as justified for
  the A101-A107/A133/A141/VALUE-104/RECOVERY-111/VALUE-109 panels (design
  MDE at assumed MP SD 0.22 ≈ 0.049 MP / ≈10 spread points at SD 45;
  observed paired SDs in those panels were larger, MP 0.19-0.45 / spread
  34-83, implying observed MDEs ≈0.04-0.10 MP / ≈8-18 spread points —
  disclosed; observed-SD MDE will be reported). Paired cluster bootstrap
  95% CI (20,000 resamples, runner seed `base_seed+999999`).

## Gates (all required for node success)

1. All 160 clusters valid (exactly 2 games per arm per seed).
2. Paired delta spread (candidate − control) mean > 0 with paired 95% CI
   lower > 0.
3. Paired delta MP (candidate − control) mean > 0 (CI reported).
4. Activation: RECOVERY-112 `changed_vs_native / active` >= 5% of eligible
   candidate decisions; fallbacks reported.
5. Clean clocks: max decision overrun <= 1 ms both arms.
6. Config audit: arms differ only in the RECOVERY-112 flag; candidate
   telemetry active > 0 and control telemetry active == 0.

Failure of any gate closes the node `fail` on this Tier 2 result; success
records `success` (still default-off; any default change requires the
separate champion-adoption route). No retuning, seed extension, or
criterion change after seeing outcomes. A transient opponent-engine
timeout on a single chunk may be rerun once via runner resume (completed
chunks skipped, config unchanged), as in prior panels.
