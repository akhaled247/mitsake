# VALUE-109 two-round event hazards: Tier 2 full-panel preregistration (Tier-1 promoted)

**Stage:** TASK.md §2a Tier 2 full-fledged experiment. Tier 1 promotion on
fresh seeds (commit `36306ba8`): event log-loss delta −0.14250 (95% CI
entirely < 0; reduction 20.09%), spread vs native +3.876 (CI lower > 0),
vs static control +0.668, MP +0.02370 (CI lower > 0), two-round delta
+0.548. Frozen before any Tier 2 panel outcomes. Default-off; no official
seed blocks, promotion, or default change implied by this panel alone.
Protocol P (fresh-local paired seat-swapped Macondo full-game panel), not
an official confirmation claim.

Material risks disclosed from Tier 1/prior screen: candidate−control
spread is only +0.668 with CI crossing zero, and the prior screen's policy
stage failed vs static control (spread −3.018 mean) despite passing
calibration. The panel below is the gated arbiter; no strength claim is
made from Tier 1.

## Candidate and control (frozen)

- Candidate: opt-in `SearchAgent(value109_event_hazards=True)` implemented
  for this panel faithfully to the Tier 1 evaluated policy:
  guard-feasible top-six argmax over 12 common public worlds
  (deterministic view-fingerprint world seeds in live play) of
  `immediate − reply + EV2` from the four frozen event models
  (`value109_event_weights.json`, sha256 verified against
  `VALUE109_MODEL_FREEZE_2026-12-28.json`); active at bag>=20 with
  opponent rack > 0 and >=2 guard-feasible plays; deadline fallback armed.
- Control: identical champion court with the flag off (default).
- Arms differ **only** in `--search-value109-event-hazards` (verified in
  each arm's panel JSON). Wiring: `agents.py` hook + stats/diagnostics,
  `value109_event_model.py`, `macondo_match.py` passthrough, `ex043` CLI
  flag, panel-runner flag/telemetry, bench whitelist keys. Focused tests:
  VALUE-109 + VALUE-104 suites **4 passed** (default-off, validation,
  trigger activation, determinism, guard-floor, no RNG consumption,
  diagnostics keys present).

## Protocol P panel (frozen)

- Opponent: pinned `macondo-zig-auto` v1.0.8 + NWL23 (`macondo-tf` SIU,
  5,000 ms movetime); `macondo-zig-v1.0.8+NWL23`.
- Fresh collision-checked local nonofficial seeds
  **`1868000001-1868000160`** (160 swapped-seat clusters; 320 games/arm,
  640 total). Exact numeric-boundary checks: 0 collisions in the
  standalone-seed corpus and 0 ripgrep hits across `docs`, `mitsake`,
  `ai-vault-scrabble`, `observability`. No official blocks; no replay.
- Matched hard **5,000 ms** decision deadline and SIU movetime both arms,
  identical **250 ms** reserve, cooperative movegen deadline, warmup,
  seat-swap pairs with preserved racks, 2 panel worker tasks, SIU threads
  4, ONNX threads 1, chunk size 4 clusters. Candidate world evaluation
  happens inside the same 5,000 ms hard deadline (deadline fallback armed).
- Prospective power (Protocol P standard): 160 clusters as justified for
  the A101-A107/A133/A141/VALUE-104/RECOVERY-111 panels (design MDE at
  assumed MP SD 0.22 ≈ 0.049 MP / ≈10 spread points at SD 45; observed
  paired SDs in those panels were larger, MP 0.38-0.45 / spread 69-83,
  implying observed MDEs ≈0.08-0.10 MP / ≈15-18 spread points —
  disclosed; observed-SD MDE will be reported). Paired cluster bootstrap
  95% CI (20,000 resamples, runner seed `base_seed+999999`).

## Gates (all required for node success)

1. All 160 clusters valid (exactly 2 games per arm per seed).
2. Paired delta spread (candidate − control) mean > 0 with paired 95% CI
   lower > 0.
3. Paired delta MP (candidate − control) mean > 0 (CI reported).
4. Activation: VALUE-109 `changed_vs_native / active` >= 5% of eligible
   candidate decisions; fallbacks reported.
5. Clean clocks: max decision overrun <= 1 ms both arms.
6. Config audit: arms differ only in the VALUE-109 flag; candidate
   telemetry active > 0 and control telemetry active == 0.

Failure of any gate closes the node `fail` on this Tier 2 result; success
records `success` (still default-off; any default change requires the
separate champion-adoption route). No retuning, seed extension, or
criterion change after seeing outcomes. A transient opponent-engine
timeout on a single chunk may be rerun once via runner resume (completed
chunks skipped, config unchanged), as in A133/A141/VALUE-104/RECOVERY-111.
