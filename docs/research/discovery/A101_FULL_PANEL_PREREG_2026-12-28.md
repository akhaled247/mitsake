# A101 paired continuation advantage: full-panel preregistration (reopened node)

**Stage:** full-fledged experiment under TASK.md §2a / Protocol P (fresh-local
paired seat-swapped Macondo full-game panel). The prior 60-root local screen
(`A101_PAIRED_CONTINUATION_2026-12-28.md`) is diagnostic evidence only and does
not decide this node. Frozen before any A101 panel outcomes. Default-off; no
official seed blocks, promotion, default change, or strength claim.

## Candidate and control (frozen)

- Candidate: existing opt-in `SearchAgent(a101_paired_advantage=True)` with the
  frozen ridge weights from `A101_MODEL_FREEZE_2026-12-28.json` (sha prefix
  `bd0152656b9eb8d0`), active only at `bag>=20` inside the champion depth-1
  court, score-sacrifice guard preserved.
- Control: identical champion court with the flag off (default).
- Arms differ **only** in `--search-a101-paired-advantage` (verified in each
  arm's panel JSON `search_a101_paired_advantage` field). Panel wiring added
  for this experiment: `macondo_match.py` passthrough, `ex043` CLI flag, and
  `--a101-paired-advantage` in `early_rack_board_panel_dev.py` with A101
  telemetry aggregation. Focused A101 tests pass (6 passed).

## Protocol P panel (frozen)

- Opponent: pinned `macondo-zig-auto` v1.0.8 + NWL23 (`macondo-tf` SIU,
  5,000 ms movetime); `macondo-zig-v1.0.8+NWL23`.
- Fresh collision-checked local nonofficial seeds
  **`1417300001-1417300160`** (160 swapped-seat clusters; 320 games/arm,
  640 total). Exact numeric-boundary checks: 0 hits in the standalone-seed
  corpus and 0 ripgrep hits across `docs`, `mitsake`, `ai-vault-scrabble`,
  `observability`. No official blocks; no replay/seed reuse.
- Matched hard **5,000 ms** decision deadline and SIU movetime both arms,
  identical **250 ms** reserve, cooperative movegen deadline, warmup,
  seat-swap pairs with preserved racks, 2 panel worker tasks, SIU threads 4,
  ONNX threads 1, chunk size 4 clusters.
- Prospective power: design target paired delta MP **+0.05** at paired
  cluster SD **0.22** requires `((1.96+0.84)*0.22/0.05)^2 ≈ 152` clusters;
  160 clusters predeclared. Predeclared MDE at SD 0.22 for 160 clusters =
  `2.8*0.22/sqrt(160) ≈ 0.0487 MP`, and ≈ **10 spread points** at paired
  spread SD 45. Observed-SD MDE will be reported. Paired cluster bootstrap
  95% CI (20,000 resamples, runner seed `base_seed+999999`).

## Gates (all required for node success)

1. All 160 clusters valid (exactly 2 games per arm per seed).
2. Paired delta spread (candidate − control, per-seed mean over seat-swap
   pair) mean > 0 with paired 95% CI lower > 0 (original A101 gate).
3. Paired delta MP mean >= 0 (original A101 gate; CI reported).
4. Activation: A101 `changed_vs_native / active` >= 5% of eligible candidate
   decisions (original activation gate).
5. Clean clocks: max decision overrun <= 1 ms both arms.
6. Config audit: arms differ only in the A101 flag; candidate telemetry
   active > 0 and control telemetry active == 0.

Failure of any gate closes the node `fail` on this full-experiment result;
success records `success` for the node with no default change or promotion.
No retuning, seed extension, or criterion change after seeing outcomes.
