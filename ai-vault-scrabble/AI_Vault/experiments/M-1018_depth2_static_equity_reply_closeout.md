# M-1018 closeout — depth-2 `static_equity_reply` vs `score` (local screen)

**Status:** CLOSED **GATES_FAILED** / **NO ADVANCE** (2026-12-13). Mechanism hunks **scoped-reverted**.

## Verdict

Registered local **12×64** serial spread court on fresh fixtures **101810007–101810117**. Control `depth2_inner_eval=score`; treatment `static_equity_reply` (static-equity opponent reply ply only; max-score own response; no horizon charge).

| Gate | Result |
| --- | --- |
| Repeatable actions | **pass** |
| Fixed work (768 sims/arm, no cap/fallback) | **pass** |
| Mechanism active **≥ 6 / 12** | **fail** (2 / 12) |
| Action change **≥ 3 / 12** | **fail** (2 / 12) |
| Mean held-out spread regret reduction **≥ 0.25** | **pass** (+0.415) |
| Wall geomean ratio **≤ 1.35** | **pass** (1.080) |
| Worst wall ratio **≤ 2.0** | **pass** (1.166) |
| All root moves legal | **pass** |

**Disposition:** **NO ADVANCE**; `static_equity_reply` opt-in **not** retained. Scoped revert of M-1018 Rust/agents hunks; runner, tests, prereg, and profile retained.

## Provenance

- Prereg: `M-1018_depth2_static_equity_reply_local_screen_preregistration.md`
- Profile: `M-1018_profile.json`, `M-1018_profile.md`
- Commands: `maturin develop --release`; `pytest tests/test_m1018_depth2_static_equity_reply_screen.py -q`; `scripts/m1018_depth2_static_equity_reply_local_screen.py --execute --overwrite`
- `git_head` `cf6cd80f7ba9545256b1a399a4bfde6c51121958` (dirty worktree)
- No official seeds; not Macondo strength.

## Next

Reply-top-4 and full-ply `static_equity` local families are closed or integrity-blocked. Consider **counter_search** information-set reply modeling (closed EX-224 family — audit before reuse), **root trial reallocation** toward high-regret candidates under fixed 12×64 work, or a **fresh Macondo v0.13.8** panel only for an opt-in that clears local gates (e.g. retained M-1005 partial CRN), with seeds **20301475+** and separate prereg.