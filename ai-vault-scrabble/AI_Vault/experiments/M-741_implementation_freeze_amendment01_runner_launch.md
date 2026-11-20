# M741 implementation-freeze amendment 01: runner import preflight

**Date:** 2026-11-19, before fixture generation.

The first fixture-script launch used system Python and stopped at import with `ModuleNotFoundError: scrabble_engine`. A second launch used the project venv but invoked the file by path; Python then placed `scripts/` rather than the project root on `sys.path` and stopped at the same import. In both cases the fixture module did not execute, no public root was generated or viewed, and no value evaluation or seed use occurred. The frozen source tree is unchanged. Freeze field `fixture_capture_invoked: false` means fixture generation did not begin; the process-level launch attempts are recorded in `M-741_fixture_runner_preflight.json`.

The environment contains the project's `.venv`; invoke the already-frozen script as a module from the engine root with `.venv/Scripts/python.exe -m scripts.m741_capture_fixtures`. This is a runner-path correction only and does not change the hypothesis, source, fixture rule, or analysis. No replacement random seed or fixture trajectory is involved.
