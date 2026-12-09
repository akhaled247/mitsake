# M-958 integrity stop

Seed 20299099 stopped the preregistered screen in the control arm. This was a runtime/integrity failure; no outcome analysis was performed.

Exact stderr:

- `UnicodeDecodeError: 'charmap' codec can't decode byte 0x8d in position 156: character maps to <undefined>` while a subprocess reader thread decoded helper output using Windows cp1252.
- `AttributeError: 'NoneType' object has no attribute 'encode'` in `mitsake/scrabble_engine/macondo_client.py::_run_traced_helper` while hashing `stdout` after the decode failure.

The helper emitted nine successful trace records before the failing call. The runner recorded seed 20299099 as `INTEGRITY_STOP`, `return_code=1`, `timed_out=false`; its treatment arm was not invoked. Four preceding clusters passed integrity. Reservation `M-958_seed_reservation.json` is `RETIRED_STOP`; retire the full 20299095-20299134 block and do not retry or reuse it. Keep raw files under `data/`; do not inspect game scores/spreads or infer strength/runtime effects from the partial panel.

Next unused official seed is 20299135. A future test requires a separate preregistration after explicit helper-output encoding and failure-path fixes.