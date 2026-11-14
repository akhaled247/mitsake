# M501 failure: helper thread setting mismatch

M501 was stopped before the preregistered cohort completed. The launch set `GOMAXPROCS=1` but omitted the Macondo helper's actual `MACONDO_BOT_SIM_THREADS=1` control. The helper therefore did not run under the frozen one-thread configuration. The 1.2-second decision override was present, but the overall Macondo decision times showed a clear runtime mismatch with M500.

- Seeds 20268778-20268877 are retired; do not reuse them.
- Five games completed and the sixth game was partial when stopped.
- The partial turn file contains 140 rows across seeds 20268778-20268780; no aggregate results JSON exists.
- No paired analysis or strength inference was performed. Partial scores are not opened for performance analysis.
- This is an execution/configuration failure, not evidence for or against the seat-asymmetry hypothesis.

Corrective action: retain the paired-seat implementation, explicitly set `MACONDO_BOT_SIM_THREADS=1`, freeze that environment in a new preregistration, and use fresh seeds beginning at 20268878. The new cohort must not be pooled with M500 or M501.
