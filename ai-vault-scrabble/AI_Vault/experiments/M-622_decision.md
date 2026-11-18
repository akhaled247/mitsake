# M622 decision

- **Disposition:** preregistered exact-completion gate failed (-2 MTD(f) completions versus baseline; required +2).
- **Correctness:** passed small exhaustive fixtures for maximizing and minimizing roots and a forced terminal pass; all 16 timed-call actions were legal; all completed values agreed within state.
- **Inference:** the MTD(f) mechanism had mixed position-level throughput and did not improve aggregate exact feasibility on the four frozen M621 development states. No general Scrabble-strength inference.
- **Data boundary:** M621 held-out actions and oracle outcomes remained unopened. M621 development states used by this experiment are retired from further MTD(f) tuning.
- **Production:** no defaults, champion, ladder, or official benchmark changes. Root mode 14 remains diagnostic only.
- **Next:** select a distinct candidate using a three-family slate. Any MTD(f) follow-up needs an independently motivated mechanism and fresh development states.

See `M-622_mtdf_bounded_search_results.md`, the preregistration, external source audit, implementation freeze, and raw result JSON.
