# Veto-triggered refinement exact finite-model result (2026-12-27)

**Preregistered:** `SELECTIVE_REFINEMENT_2026-12-27.md` (before execution;
no engine/default/seed change). Ran on all 213 M1476 control Search plays with
bag 1-6; archive hash `08665397cb8db7c6b28c9b430225712526f3a77d41ce8ccdd42ab81ec31a63d4`.
Scope checks passed: 5,568 native reply-maxima checks, 218,106 projected
maxima, input hash matched.

**Exact model means per root (uniform hidden split, iid trials, complete work):**
- Current 4-trial guarded policy loss: **0.565642** (sum 120.4818).
- Veto-triggered fresh-16-trial policy loss: **0.484920** (sum 103.2879).
- Aggregate improvement: **0.080723 per root** (17.1939 total).
- Always-16 loss: 0.295777; constrained-4 loss: 0.564019.
- Veto-trigger probability: **0.290771** (61.934/213; 186/213 roots have some veto mass).
- Root-level direction: **21 improved, 69 worsened, 123 equal**; more roots
  worsened than improved.

**Disposition:** The preregistered gate required both aggregate improvement and
no more worsened than improved roots. Aggregate loss improved, but 69 roots
worsened versus 21 improved, so the preregistered condition fails and this
veto-triggered refinement route is closed on this cohort without retuning,
official seeds, engine edits, or strength claim. The exact aggregate gain is
recorded as descriptive only; do not deploy or re-tune this policy.

Artifacts: `SELECTIVE_REFINEMENT_RESULT_2026-12-27.json` and
`docs/research/discovery/tools/selective_refinement.py`.
