# M537 retry1 amendment

The first preregistered call stopped before parity or inference. Macondo's GCG parser rejected event 2 because the generator copied Mitsake's compact move notation but omitted an existing endpoint tile: `11A TZIGANE` needed the GCG through marker for the adjacent board `S`. The public trace proves this is a serialization defect; the selected moves/state and bot settings are unchanged.

Retry1 changes only GCG serialization: derive the full contiguous main-word span from frozen before/after boards and emit `.` for every pre-existing square. It writes new `retry1` fixture/result artifacts, freezes the corrected generator and helper inputs, and makes one call under the original parity/inference gates. The failed original output remains immutable. No inference result was observed in the first attempt.
