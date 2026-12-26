# M1398 closeout — deterministic replay integrity stop

**Disposition: stopped before outcome aggregation.** The first paired-world replay failed because the static suffix initialized the game's future draw RNG with `M1328:game:<world>`, while the replay helper used `M1398:game:<world>`. The mismatch produced an illegal later replay rack transition. The run exited before writing any world progress or summary, and no aggregate W/D/L or spread analysis was performed.

The world and root seeds are retired for this attempt. A new registration fixes the shared world-derived game seed across serious, cheap, and replay arms and uses an independent fresh root/world namespace. No strength inference or engine change.
