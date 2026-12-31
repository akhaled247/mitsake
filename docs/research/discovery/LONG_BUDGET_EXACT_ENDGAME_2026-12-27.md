# Longer-budget exact endgame root search: fresh local paired-exact probe

**Stage:** exploration / mechanism development. Fresh local diagnostic roots
only; no official seeds; no default change; no strength claim. Conducted under
the updated owner policy removing the fixed 2,000 ms development cap; elapsed
times and costs are recorded.

## Mechanism

Run the compact native exact-spread root solver with a **5,000 ms** budget and
14-tile cap on fresh bag-empty total 7–10 and 11–14 positions. Compare its
optimal action against the champion action using paired exact reference values
(5,000 ms bounded child solve or terminal settlement). The local proxy is exact
minimax spread regret and exact W/D/L crossing.

## Fresh local result

### Total tiles 7–10 (`16` fresh roots, `seed_start=961000000`, budget 5,000 ms)
- Root exact solver complete: **16/16**; changed **12/16** actions.
- Paired exact spread regret (optimal minus champion): mean **+9.125**, 95%
  bootstrap CI **`[+5.0625, +13.5]`**.
- Minimax WDL crossing: **1 positive** (champion non-win to exact win), **0
  negative**, mean WDL delta **+0.0625**.
- Root solve wall mean **86.9 ms**, max **611.1 ms**; **0/16 over 2,000 ms**.

### Total tiles 11–14 (`16` fresh roots, `seed_start=960000000`, budget 5,000 ms)
- Root exact solver complete: **2/16**; 14 timed out at 5,000 ms.
- Resolved exact spread regret mean **+3.0**, CI `[0.0, +6.0]`; 0 WDL
  crossings. Root wall max **5,004.5 ms**; 15/16 over 2,000 ms.
- The 11–14 range remains solver-infeasible at 5 s; close that range.

## Disposition

For 7–10 tiles, the longer-budget exact solver is clearly positive on the paired
exact-spread proxy with one positive and zero negative WDL crossings, and is
fast on average (max 611 ms despite the 5 s cap). This justifies a bounded
fresh-local Macondo development panel (separate sub-600 s batch, cli disclose
per-decision budget and extra compute vs 2,000 ms historical panels). No
promotion or official seed reservation follows from local evidence.

## Bounded Macondo development panel (10 clusters)

Fresh local seeds `962000001–962000010` in two 5-cluster sub-600 s batches;
both arms used a 5,000 ms Search deadline and 5,000 ms SIU movetime (matched
clocks, disclosed high-time development protocol); candidate additionally used
`exact_endgame_anytime_tiles=10`:

- MP: control `0.5000` vs candidate `0.5000`; **ΔMP `0.0000`**, CI
  `[0.0000, 0.0000]`
- Spread: control `+6.10` vs candidate `+10.55`; **Δspread `+4.45`**, CI
  `[+2.05, +6.95]`
- Exact solves: control `7`, candidate `19`; mean Search time per pair
  `1,626.7 ms` vs `3,133.4 ms`; max deadline overrun `0.0 ms`.
- No MP movement on this cohort; keep exact endgame as secondary and opt-in.
  Artifact: `LONG_BUDGET_EXACT_ENDGAME_PANEL_10_2026-12-28.json`.

## Artifacts

- `LONG_BUDGET_EXACT_ENDGAME_PANEL_10_2026-12-28.json`
- `BAG0_LONG_EXACT_7_10_16_2026-12-27.json`
- `BAG0_LONG_EXACT_11_14_16_2026-12-27.json`
- `docs/research/tools/bag0_long_exact_probe.py`
