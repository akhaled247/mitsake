# M1472 protocol amendment 01 - expose existing Pareto pool and replace smoke seed

Recorded before any valid M1472 smoke audit or main-block invocation. No game
outcome was produced or analyzed. The first smoke attempt used seed `20304311`;
the control arm completed two games, but the candidate arm was rejected by
`ex043_macondo_panel.py` argparse before game start because its
`--search-candidate-pool` choice list omitted the already-implemented
`pareto_score_leave_exposure` pool accepted by `SearchAgent`. All smoke files
under `M1472_smoke_*` are preserved as `M1472_invalid_smoke_20304311_*`; no
outcomes were read.

The parser choice list now includes `pareto_score_leave_exposure`; the engine's
existing candidate-pool implementation is unchanged. Per seed discipline,
seed `20304311` is retained as `INVOKED_RETIRED` and not reused. A fresh smoke
seed `20304312` is registered as `RESERVED_NOT_INVOKED` for the corrected smoke
pair. The main block `20304291-20304310`, arms, endpoints, gates, clocks, and
analysis rules are unchanged. The prior freeze is preserved as
`M1472_source_freeze_pre_amendment01.json`; the regenerated freeze pins the
corrected parser, amended panel tool, and this amendment. No main seed has been
invoked.
