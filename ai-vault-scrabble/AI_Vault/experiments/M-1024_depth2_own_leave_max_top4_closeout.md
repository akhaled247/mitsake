# M-1024 closeout — GATES_FAILED / NO ADVANCE

**Status:** CLOSED **GATES_FAILED** / **NO ADVANCE** (2026-12-13). Profile `M-1024_profile.json` / `M-1024_profile.md`. M-1024 `own_leave_max_top4` engine hunks **scoped-reverted** after screen; runner/tests/prereg/source-analysis retained.

## Verdict (preregistered gates)

| Gate | Result |
| --- | --- |
| Completed work (768 sims, no cap/fallback) | **pass** |
| Repeatable actions | **pass** |
| Control activation zero | **pass** |
| Treatment activation ≥6/12 | **pass** (**12/12**) |
| Root action change ≥3/12 | **fail** (**1/12**) |
| Mean held-out regret reduction ≥0.25 | **pass** (**+0.275**) |
| Wall geomean ≤1.35 | **pass** (**0.987**); worst **1.022** |

**`all_pass`:** **false** → **NO ADVANCE**, no opt-in retain, no default, no commit.

## Evidence

- Fixtures **102410007–102410117** retired for this mechanism; do not retune **102410xxx**.
- Native `.pyd` at execute: SHA-256 `4984af15cf7301125c9b0ec3636bf7c0e098fe0d160f8bd26ad826179d308d77`.
- Execute wall ~993 s (12 positions × paired arms + held-out regret).
- **No** Macondo / official seeds (**20301475** unchanged).

## Disposition

Scoped revert: `search.rs`, `agents.py`, `lib.rs` M-1024-only hunks removed post-screen. Re-execute requires re-implementing opt-in `own_leave_max_top4`.