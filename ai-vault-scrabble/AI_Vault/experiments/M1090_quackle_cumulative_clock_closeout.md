# M1090 Quackle cumulative-clock closeout

**Disposition: one fresh seat-swapped pair ran; feasibility integrity gate incomplete; no strength inference.** Seed `20301801` remains `INVOKED_RETIRED` and must not be reused.

The corrected seedless probe passed. Both seat-swapped adapter runs emitted terminal records for seed `20301801` with 19 and 21 legal decision applications (Quackle validates each mapped move before applying it). Decision-wall sums reconcile exactly to the charged per-side totals; all four game-side totals were below 60 seconds, and neither game recorded a >2.1-second decision. Results were 1–1, for feasibility only. Quackle spent 3.465s / 3.215s and Mitsake 2.492s / 1.844s across the two games; resource use differed (one vs four threads).

The output wrapper did not preserve a valid child-process exit status: the raw logs end in malformed `EXIT_CODE` markers. This fails the preregistered record-integrity condition, so the seed remains retired rather than consumed. The game records also contain move/score/wall rows but not full pre-move views for independent replay. No restart, repair by seed reuse, or outcome inference is allowed. Retain raw logs and summary for audit.

## Evidence and next action

- Preregistration: `M1090_quackle_cumulative_clock_feasibility_preregistration.md`.
- Seedless JSON and frozen local source/binary hashes: `M1090_quackle_preflight.json`.
- Raw one-shot records: `M1090_quackle_game0.raw.log`, `M1090_quackle_game1.raw.log`.
- Paired accounting: `M1090_quackle_summary.json`.
- Next: repair the launcher to persist process exit status and complete replayable decision-start public views in a new prospective route; any retry needs a fresh seed. Preserve M627, M1038 and all prior dispositions.
