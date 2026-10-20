# EX-146 — NWL23 rung 12 **court amendment** (level-5 panel only)

**Preregistered:** 2026-10-18 (session 70)

## Rationale

Under `equity_lead_floor=1e9`, effective play is static equity over the candidate set. EX-143 (union, 20g) and EX-144/145 (k=8) each raise mean spread but remain ambiguous alone. This EX tests a **preregistered opponent-specific court** (not champion default):

| Parameter | Ladder default | Level-5 court |
| --- | --- | --- |
| `search_candidate_pool` | equity | **equity_score_union** |
| `search_candidates` | 6 | **8** |

Hypothesis: joint expansion of the static-equity action set clears `significant_win` vs `macondo-level5-prob` where single-knob moves did not.

## Seeds

`20263011` … `20263030` (20 games).

## Gates

S4 `classify_prefix_panel` on 20-game report.

## Non-goals

No champion default change; no kwargs transfer to rungs 1–11 without new `EX-###`.
