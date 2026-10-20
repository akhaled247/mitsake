# EX-125 — NWL23 formal rung 2 vs `macondo-no-leave`

**Preregistered:** 2026-10-18 (session 69, task N-28)

## Hypothesis

After EX-122 cleared rung 1 with **ladder court kwargs** (`equity_lead_floor=1e9`, NWL23 klv2 equity without TW exposure), the same court package should beat **`NO_LEAVE_BOT`** (`BestPlay` without leave valuation) by a margin that satisfies S4 **significant_win** on a fresh seed block. EX-093 (+66.2) used pre-court champion kwargs and is **not** a formal clear.

**Cross-discipline note:** `NO_LEAVE` is a **myopic score maximizer** (approximate level-0 policy in MDP terms). Static equity root selection is **one-step lookahead with a terminal heuristic**; against a reply that ignores rack quality, equity-ranked opens should preserve tempo without rollout override noise.

## Panel

| Field | Value |
| --- | --- |
| Opponent | `macondo-no-leave` (`NO_LEAVE_BOT`, CGP `BestPlay`) |
| Seeds | `20262771`–`20262780` (10 games) |
| Lexicon | NWL23 default |
| Knob | `search_equity_lead_floor=1e9` (`NWL23_EQUITY_STATIC_LEAD_FLOOR`) |
| Search | champion 6×4, depth-1, `max_score` / `legacy` |
| Backend | `SCRABBLE_ENGINE=rust` (record in artifact) |

## Gate (S4)

- **Advance rung 2:** mean spread ≥ +8 and paired 95% CI lower **> 0** → `significant_win`.
- **Ambiguous:** run EX-126 confirm (`20262781+`) or EX-127 main (`20262791+`) — same court kwargs, new `EX-###`.
- **Loss / crushed:** halt rung 2; open new single-knob improvement `EX-###` (not bundled here).

## Disposition rules

- Do not change court kwargs under EX-125 after seeing results.
- Champion **default** unchanged unless `CHAMPION_REGISTRY` adoption criteria met (not expected).
