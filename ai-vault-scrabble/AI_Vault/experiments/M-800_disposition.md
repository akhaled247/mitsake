# M800 disposition: shared PEG TT did not meet the fixed-budget mechanism gate

**Status:** diagnostic mechanism gate failed under the preregistered 6-second decision cap. No playing-strength claim or champion/default change.

## Run integrity

The project virtual environment preflight passed, confirmed the expected native accessor, and instantiated both frozen arms without games or searches. All seven untouched M799 states were evaluated in paired alternating order: 14/14 search calls returned results, with no execution exception, legality failure, tile-invariant failure, or action mismatch. No Macondo process or official match seed was used.

## Observations

- Both arms hit their decision cap on all seven states. All four finalists were present, but each arm completed only 0-6 of the 32 required finalist/world evaluations; therefore there were **zero full paired world sets**.
- Control and treatment chose the same legal action on all seven pairs.
- Treatment recorded cross-world hits on 3/7 states, with 15 total hits. It missed the registered requirement of at least four hit-bearing positions.
- Because no pair completed the same full world set, the preregistered median node and wall ratios are undefined. Partial-work ratios are not interpreted as savings.

## Conclusion

The frozen practical gate (full-world completion in at least six states, cross-world hits in at least four, matching actions, and node/wall reductions) was not met. The experiment establishes that this four-finalist shared-TT configuration cannot complete the one-bag world workload within the frozen cap on these states. It does not isolate whether the cache is intrinsically ineffective, because the cap prevented matched completion; sparse cross-world hits are a diagnostic warning, not a standalone falsification. Do not raise the cap or tune on this cohort and do not rerun these positions. A future hypothesis must materially change the computation structure and use a fresh preregistered diagnostic cohort.

Reproduction: from repository root, run `mitsake/.venv/Scripts/python.exe mitsake/scripts/m800_shared_tt_environment_recovery.py --preflight`, followed by the same command without `--preflight`. Frozen outputs: M800 freeze, progress JSONL, and result JSON. M799's attempted seed 7990001 state remains excluded from M800.
