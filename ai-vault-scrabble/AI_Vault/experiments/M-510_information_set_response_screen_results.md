# M510 result: invalid Macondo setup

**Disposition: invalid before completing a game; all reserved seeds retired. No strength inference.**

The frozen supervisor started the EX-182 `score` control on seed 20269578. Mitsake emitted a legal opening move. Macondo's pinned v0.13.9 helper then failed before returning an action:

```text
macondo-cgp-bot: lexicon ENABLE1: ENABLE1.kwg: no such lexicon data file is published
```

The run stopped after 6.12 seconds. The treatment arm did not start. No game completed, so no match outcome was analyzed. Preserve the supervisor, log, and partial turn trace as setup-failure evidence. Retire seeds 20269578-20269582 under the preregistered integrity rule; do not reuse or replace within M510.

## Diagnosis

The helper inherited a machine-level `MACONDO_DEFAULT_LEXICON=ENABLE1` setting. The frozen Macondo v0.13.9 bundle contains NWL23 data. An isolated helper call succeeded after explicitly setting `MACONDO_DEFAULT_LEXICON=NWL23`, with the same pinned helper/data, one simulation thread, and a 3-second decision context. This confirms a launch-environment error; it says nothing about either search treatment.

## Artifacts

- `M-510_implementation_freeze.json`
- `M-510_supervisor.json`
- `M-510_control.log`
- `M-510_control.jsonl` (partial; opening move only)
- `M-510_information_set_response_screen_preregistration.md`

## Follow-up

Register a fresh experiment and fresh seeds, add explicit `MACONDO_DEFAULT_LEXICON=NWL23` to the frozen environment, run the same compute-matched design, and preserve M510 unchanged. No default, champion, ladder, or promotion decision follows from this failed setup.
