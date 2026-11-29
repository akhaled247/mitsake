# Checkpoint: M816 bagless endgame diagnostic

M816 completed its preregistered local diagnostic on eight fresh bag-empty states with 7-10 combined rack tiles. M808/M809 treatment agreed with pinned Macondo v0.13.9 SIMMING endgame decisions on 6/8; default control agreed on 4/8. All actions were legal; the treatment completed depths 4-6 without fallback. This is a small action-alignment diagnostic, not exact-oracle proof or strength evidence.

Cost is the main concern: treatment mean decision wall/CPU was 3.954/3.848s versus control 0.160/0.152s. Macondo averaged 0.958s wall but 9.945s CPU and up to 72.953s CPU on a host with 16 logical CPUs, because its pinned endgame solver uses `runtime.NumCPU()` threads by default. The comparison is not worker-matched. Raw states, rows, traces, source freeze, and hashes are under `AI_Vault/external_runs/M816/`.

Next: preregister and test a default-off multicore version of M808's root continuations. Use M816 states only for development parity/performance, require identical selected action and common completed depth, and report CPU overhead with wall speed. Keep cloud NWL23 rights unresolved; no licensed data transfer and seed 20297485 remains unreserved. M794 remains the latest competitive result and did not advance; champion/defaults unchanged.
