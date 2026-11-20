# M742 Tier 2 runner launch correction 01

**Date:** 2026-11-19. **Issued after source freeze, before any Tier 2 algorithm execution or fixture-value inspection.**

The first runner launch failed at child-process import with `ModuleNotFoundError: scrabble_engine`. The parent exited before the worker loaded the fixture, started the registered algorithm timer, traversed worlds, or wrote any worker artifact. This is an invocation defect only; no registered outcome or fixture has been examined.

Correction: launch the worker as `python -m scripts.m742_run_tier2 --worker` from the Mitsake project root, matching the repository's package import convention. The 20-second parent wall cap, 512-MiB RSS cap, six-second algorithm cap, fixture, solver, and all acceptance criteria are unchanged. The corrected runner source hash is recorded in `M-742_tier2_source_freeze_amendment01.json` before retry. This one-time preflight repair does not consume or replace any Macondo seed.
