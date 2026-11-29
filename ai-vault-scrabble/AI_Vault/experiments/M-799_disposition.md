# M799 disposition: generator passed; first search attempt used incompatible Python

**Status:** implementation/environment failure. The shared-TT comparison did not complete and provides no mechanism or strength evidence.

## Frozen generation and interruption

The preregistered sustained single-tile policy produced one-bag legal states on all eight fixed local seeds (7990001-7990008). Each state was reached after 14-19 legal one-tile interventions at bag counts 2-20; no unavailable-intervention turn occurred. The position file was frozen before any search.

The search command selected the global Python 3.13 installation rather than `mitsake/.venv`. Its installed `scrabble_native` extension lacked `last_depth2_root_movegen_ms`. The first control entered the native depth-2 search, then raised while the Python bridge read diagnostics; no arm record or completed action was persisted. Treat that first position as possibly evaluated with unknown result and exclude it from any recovery. No remaining M799 arms ran. No Macondo, official seeds, strength analysis, or production change.

## Interpretation and follow-up

The sustained generator solves M797/M798's state-coverage problem (8/8). The search attempt is an execution-environment mismatch, not an algorithm result. M799's one-shot files remain immutable. M800 preregistered use of the seven untouched frozen states and explicitly verifies the project virtual environment's native accessor before search. See M799 freeze/positions and M800's preregistration/freeze/results.

Reproduction of generation only is not permitted: the one-shot runner refuses the frozen outputs and the cohort is retired. The original attempted command was `python mitsake/scripts/m799_sustained_one_tile_shared_tt.py`; the correct project interpreter is `mitsake/.venv/Scripts/python.exe`.
