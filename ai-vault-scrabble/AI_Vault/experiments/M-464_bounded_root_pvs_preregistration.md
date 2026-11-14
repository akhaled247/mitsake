# M464: Root PVS under exact-search deadlines

## Hypothesis

M462/M463 confirmed root PVS speeds complete exact solves, but the production-style deadline path uses a separate bounded solver. M464 transfers the same root null-window/re-search rule to that bounded solver. Under identical 100, 300, and 1,000 ms total budgets, PVS should complete more exact solves or preserve a stronger completed root action without changing any completed exact result.

## Data and procedure

- Use the 36 M458 audited development positions only; do not reuse M463 validation positions.
- Compare bounded baseline root mode 0 with bounded root PVS mode 13 at each fixed budget (100/300/1000 ms), alternating call order by position/budget.
- Set `preserve_completed_root_action=True` for both arms so an interrupted solve returns only a fully evaluated root incumbent when available; the legal fallback remains permitted when none exists.
- Every result must be a legal move. Every completed result must exactly match the archived unbounded baseline utility.
- Report paired exact-completion rates by budget, completed-node counts, timeout wall use, completed-action utility/regret where verifiable, and PVS null-window/re-search counts if instrumented.
- Development gate: at 300 and 1,000 ms, PVS must have no fewer exact completions overall, lower median node cost among completed solves, and improve completion in at least four positions without a paired regression greater than one completion. At 100 ms report feasibility only. Any exact-utility mismatch on a completed solve invalidates the implementation.
- Analysis cap 1,200 seconds. A pass only warrants fresh bounded validation and then an EX-182-compatible game screen; no default change.

## Falsification

If PVS does not improve or preserve completion and incumbent quality under equal budgets, reject the bounded transfer. Do not tune deadline values or search order using held-out positions.

## Reproduction

Freeze this preregistration, M458 public audit/results/traces, analyzer, Rust/Python bridge and bounded exact solver, extension, runtime, and NWL23. Verify hashes before analysis.
