# EX-144 — NWL23 rung 12: `search_candidates=8` (single knob)

**Preregistered:** 2026-10-18 (session 70)

## Context

EX-143 union pool main +23.9 ambiguous. Under `equity_lead_floor=1e9`, effective policy is top equity among **k** candidates — increasing **k** may capture high-equity lines missed at k=6 (cf. expanding action set in large games).

## Single knob

- `search_candidates`: **6 → 8**

## Held constant

- `search_candidate_pool=equity` (court default)
- `search_equity_lead_floor=1e9`, trials=4, depth-1, rust, NWL23

## Opponent

`macondo-level5-prob`

## Seeds

`20262981` … `20262990` (10 games).

## Gates

S4 `classify_prefix_panel`.
