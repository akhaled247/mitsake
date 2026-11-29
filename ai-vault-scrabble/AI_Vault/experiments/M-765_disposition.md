# M765 disposition

**Status:** aborted during collector execution; no measurements or hypothesis result.

The frozen collector terminated on the first state whose per-root elapsed trace had an empty row. It raised while calculating that root's mean, before writing a raw artifact. This is an instrumentation/reporting integrity failure, not evidence for or against root-cost heterogeneity. The script had already entered the registered seed block 950000-950023; retire the entire block because the exact point of failure and processed-state boundary were not durably captured. Do not rerun those seeds.

The native opt-in diagnostic compiled and passed focused tests on the deterministic fixture: with tracing disabled it returned no samples; with tracing enabled on both fixed allocators it preserved the move, root ordering, full 96-evaluation schedule, and expected per-root sample counts. The failure shows the test fixture did not cover an inactive or incomplete root trace. The next run will use a new diagnostic seed block and will record empty/incomplete traces as invalid cells without calculating unsupported cost estimates.

No strength claim, candidate, production default, or champion change follows. M765 was infrastructure-only and does not advance the substantive research-family streak.
