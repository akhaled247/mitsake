# M-436 preregistration: fast-source high-branching cohort pilot

## Question and rationale

Does Macondo v0.13.8 `macondo-hasty` generate a useful rate of public states in the frozen M433 complexity stratum: empty bag, combined rack size at most six, and at least 16 recorded legal candidates?

M433 found 2 qualifying game groups in 15 validation games against `macondo-simming`. M434/M435 showed that simming collection is too slow for a reliable large validation corpus under a four-hour cap. M436 changes only the opponent used to generate positions; the Mitsake teacher, lexicon, public eligibility definition, and downstream move-regret comparison remain fixed. `macondo-hasty` is used as a fast state source, not as a strength opponent or evaluation target.

## Frozen pilot

- Reserve seeds `20267475-20267489` for 15 training games only, in three fixed five-game batches.
- Use Macondo v0.13.8, NWL23, the frozen M417 teacher configuration, and the standard public trace/privacy validation.
- Use `macondo-hasty` through its pinned Lua oracle; no Macondo CGP simming helper.
- Hard-cap each batch at 900 seconds using an external process-tree watchdog; cap the whole pilot at 3,600 seconds. Request Windows `ES_SYSTEM_REQUIRED` while the supervisor runs and clear it on exit.
- Freeze and verify all collector, supervisor, audit, and runtime inputs before collection. Any batch timeout/error retires the full seed block. No retries or replacements.

## Pilot analysis and next-stage rule

Run a public-only integrity/eligibility audit on the 15 training groups. Count groups and rows meeting exactly the M433 public filter. Do not fit models, inspect selected actions or move values, or compute a treatment statistic. This pilot is for source-rate estimation only; it cannot confirm or falsify M431.

If no training groups qualify, stop this source line and preserve the negative feasibility result. Otherwise, use only the public training eligibility count and a preregistered Beta(0.5,0.5) prior to size a separate fresh validation cohort for a later experiment, subject to the project’s collection time budget. Freeze that validation protocol before collecting validation data. No validation or test seeds are part of M436.

M431 remains opt-in/default-off; champion, EX-182, and promotion gates are unchanged.
