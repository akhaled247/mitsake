# M1222 coupled depth-2 local preflight closeout

**Disposition: STOP before the registered 12-position screen.** The smoke fixture was repeatable and legal, and the 96-trial candidate activated paired sampling and native partial opponent-rack draws. It failed the prospectively registered complete-work gate; no held-out regret evaluation or multi-position screen was run.

On smoke seed `12220001`, the runner's first paired execution reported 732 control and 1,536 treatment full trials. A follow-up diagnostic execution reported 775 control (one depth-1 fallback) and 1,425 treatment (15 fallbacks). Both had depth-2 cap hits. The independent root shortlist contained 16 candidates, while M1222 preregistered 12; the two actions happened to match. Wall times were 5.96s and 6.14s in the first run, and 7.58s and 6.14s in the diagnostic run, exceeding or reaching the 6s per-decision boundary. This is insufficient to claim the 12x64/12x96 work profile or a fair timing comparison.

The candidate-enabling guard edits were reverted after this failed preflight. No source change, default change, held-out utility result, or strength claim is retained. Do not invoke the 12-position screen under this preregistration; any follow-up needs a new preregistration addressing the actual 16-root shortlist and measured deadline/work behavior.

Evidence: `M1222_smoke_12220001.json`, `M1222_smoke_diagnostics.json`; runner `mitsake/scripts/m1222_parallel_crn_96trial_local_screen.py`.
