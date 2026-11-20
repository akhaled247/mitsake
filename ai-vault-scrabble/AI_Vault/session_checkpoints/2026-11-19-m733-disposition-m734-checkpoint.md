# Continuation checkpoint: M733 disposition / M734 route

## Verified state

- M732 is INCOMPLETE and provides no strength inference. Do not inspect its five completed panel outcomes or rerun any M732 seed. The helper failure was `context deadline exceeded` followed by an empty-PV index panic in pinned Macondo v0.13.9. M732 explicitly set `MACONDO_CGP_BOT_TIMEOUT_SIM=12`; repo helper default and benchmark rung 18 use 600s. All M732 seeds 20296878-20296937 are retired.
- M733 completed one-shot. 60 public local roots, seeds 7330201-7330260; full reserved frame 7330201-7330600 retired. 20 mined /20 random control roots, 3,072 holdout calls/root. Diagnostic delta +1.7964143 points/root, frozen bootstrap 95% interval [+0.7888469,+3.0048992]. This applies to static top-equity candidate 0 in top-12 support, not SearchAgent choice. No strength result. All scored roots bag 11-20; mined mean legal count 449.85 vs random 281.40. See disposition and interpretation amendment.
- Family streak: Opponent action/reply=1 after M734 is selected from M733's three-family slate. No candidate promotion. Global production defaults/champion and EX-182 remain unchanged.

## Active work

M734 preregistration selects fresh confirmation of frozen M704 profile-conditioned depth-2 reply policy against HASTY/SIMMING, using repository standard `MACONDO_CGP_BOT_TIMEOUT_SIM=600`, not M732's 12s override. Proposed seeds 20296938-20296967 HASTY and 20296968-20296997 SIMMING are **not reserved**. First audit exact child budgets, structured timeout/error handling, M704 digest, and no-orphan containment. Then Tier1 and seed-free Tier2 with the full panel matrix under <=3,600s; if any gate fails, stop without reservation. If feasible, freeze source/binaries/data and reserve only after collision audit. M734 has a 14,400s one-shot collection cap. Do not claim equal compute absent measured evidence.

## Reproduction / key artifacts

- M733 analysis: `ai-vault-scrabble/AI_Vault/experiments/M-733_analysis.json`
- M733 integrity: `ai-vault-scrabble/AI_Vault/experiments/M-733_postrun_integrity_audit.json`
- M733 seed retirement: `ai-vault-scrabble/AI_Vault/experiments/M-733_seed_retirement.json`
- M733 interpretation amendment: `ai-vault-scrabble/AI_Vault/experiments/M-733_interpretation_amendment01.md`
- M733 slate: `ai-vault-scrabble/AI_Vault/experiments/M-733_post_disposition_three_family_slate.md`
- M734 preregistration: `ai-vault-scrabble/AI_Vault/experiments/M-734_profile_reply_fresh_confirmation_preregistration.md`
- Frozen M733 source collection was run once from `mitsake/` using `.venv/Scripts/python.exe scripts/m733_collect.py --run`; never rerun it.
- Repository is dirty with user/experiment files; preserve all existing changes, do not reset or commit.

## Next experiment

Implement/verify M734 seed-free budget/failure tests only. No Macondo target seed invocation until the M734 Tier1/Tier2 artifacts, full freeze, collision audit, and explicit reservation are present.
