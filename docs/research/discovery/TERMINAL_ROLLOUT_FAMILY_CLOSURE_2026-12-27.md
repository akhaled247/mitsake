# Terminal-rollout family: external development closure

**Status: CLOSED for external-strength advancement.** Exploration/mechanism-development
evidence only; fresh local diagnostic seeds; no official seeds, default change,
promotion, or strength claim.

## Panel summary

All external panels used pinned Macondo Zig v1.0.8 + NWL23 `macondo-zig-auto`
with `macondo-tf` movetime 2,000 ms, seat-swap pairs, preserved racks, 2,000 ms
Search decision deadline, 20 ms reserve, two panel workers, and 10-cluster
sub-600 s batches.

| Candidate | Fresh local clusters | ΔMP (95% CI) | Δspread (95% CI) | Activation / clock |
|---|---:|---|---|---|
| Bag 1–6 only | 10 | 0.0000 `[-0.1500, +0.1500]` | +15.80 `[-3.70, +38.15]` | 18 decisions / 223 worlds / 0 overruns |
| Bag 1–6 + bag-empty 7–14 (top-6) | 15 completed (of 20 planned; final 5 excluded after 600 s timeout) | +0.0500 `[-0.0333, +0.1500]` | +4.07 `[-6.83, +14.70]` | 63 decisions / 412 worlds / 0 overruns |
| Same, pooled with prior 10 clusters | 25 | +0.0300 `[-0.0500, +0.1100]` | +14.52 `[-0.42, +32.00]` | active / zero overruns |
| Bag-empty top-24 slate + bag 1–6 | 20 (two batches) | +0.0500 `[-0.0750, +0.1750]` | +5.225 `[-9.025, +20.875]` | 85 decisions / 542 worlds / 0 overruns |

Fresh-local paired proxy effects were consistently positive (for example
bag-empty top-24 engine pathway: ΔMP `+0.04297` `[+0.01172, +0.08203]`,
Δspread `+13.453` `[+10.844, +16.227]`, max wall `893 ms`), but no Macondo
panel produced a 95% interval excluding zero on primary MP. The top-6 pooled
spread CI was barely crossing zero and the follow-up spread point estimate
changed sign/magnitude across cohorts.

## Decision

Close the terminal-rollout family as not externally demonstrated. Retain the
opt-in code and artifacts for reproducibility, with `terminal_rollout_eval=False`
by default; do not run further confirmation or promotion on this family. Any
next mechanism must be materially different and validated on fresh local roots
with paired proxy and 2,000 ms clock gates before a larger bounded Macondo
panel.

## Artifacts

- `TERMINAL_ROLLOUT_PANEL_DEV_10_2026-12-27.json`
- `TERMINAL_ROLLOUT_BAG0_PANEL_DEV_10_2026-12-27.json`
- `TERMINAL_ROLLOUT_BAG0_PANEL_DEV_15_2026-12-27.json`
- `TERMINAL_ROLLOUT_TOP24_PANEL_DEV_20_2026-12-27.json`
- earlier local probe artifacts listed in `TERMINAL_ROLLOUT_ACTION_2026-12-27.md`
  and `TERMINAL_ROLLOUT_BAG0_AND_ENGINE_2026-12-27.md`
