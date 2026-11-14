# M-420 preregistration: explain M-417 decision-time outliers

## Claim and mechanism

M-417 recorded three decisions above its 6,000 ms total-decision budget with zero full depth-2 trials and no cap hit. The frozen run enabled `total_decision_deadline_ms=6000`, `search_cooperative_movegen_deadline=true`, a 5,750 ms rollout cap, and a 250 ms reserve. Source inspection shows the native bridge passes the configured deadline state as `include_root_gen_in_cap=true`; root-generation exclusion alone therefore cannot explain the anomaly.

Hypothesis: native stage time and Python full-decision wall will reconcile on replay, and the zero-trial/no-cap records arise because the overrun is outside the native capped call or the cap-return telemetry is not recording the limiting path. A competing outcome is reproducible native overrun with cap-hit/movegen-interruption still false, indicating a native deadline-accounting defect.

## Frozen experiment

- Baseline/treatment: exact M-417 public states for all three >6,000 ms train/validation decisions, replayed under exact frozen M-417 search settings. Three repeated measurements/state after state reconstruction; no treatment modification.
- Scope: read only the 12 training and 3 validation batch traces. The M-417 test split and its files are prohibited. No games, opponent calls, model fit, or strength comparison.
- Captured fields: external elapsed wall, `SearchStats.full_decision_wall_ms`, native call time, root movegen time, rollout elapsed time, cap-hit flag, cooperative movegen-interrupted flag, full/fallback trial counters, and returned move presence.
- Correctness: require exactly the three audited overrun positions, explicit `SCRABBLE_ENGINE=rust`, positive exact-solver timing telemetry and solve count, public unseen-count consistency, a non-null returned legal action (SearchAgent candidate generation validates legal moves), and finite nonnegative timers. Stop immediately if native telemetry is missing; such runs are invalid and excluded. No production source/default changes.
- Primary diagnostic: per state, compare collected elapsed and replay median full decision; decompose median full decision into native call and residual (`full wall - native call`). Root movegen is nested within native call and will not be added a second time. Report cap/interruption/trial counters without inferring cause beyond captured stages.
- Expected evidence: if native call is within 6,000 ms but full wall exceeds it, the uncaptured residual explains the observed overrun; if native call itself exceeds its effective cap, identify the native stage and cap/interruption fields. If replay is not reproducible, classify as environment/state-runtime mismatch.
- Falsification: reject the simple residual explanation if the native call itself reproduces >6,000 ms with no cap hit or movegen interruption. Any state reconstruction failure or test access invalidates the experiment; no retries.
- Budget: three positions x three calls, strict 10-minute process timeout; stop on first integrity failure. No promotion gate or strength claim applies.

## Provenance

Implementation is `mitsake/scripts/m420_root_generation_cap_diagnostic.py`; source and runtime hashes are frozen in `M-420_implementation_freeze.json` before execution. Reproduce with `mitsake/.venv/Scripts/python.exe mitsake/scripts/m420_root_generation_cap_diagnostic.py`.
