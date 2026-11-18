# M660 Colab handoff diagnostic A - result

**Disposition:** failed before allocation; no remote script execution occurred. The frozen upload-to-exec handoff remains untested.

The preregistered 300-second T4 probe stopped in the `allocate` phase after 82.64 seconds. The official Colab CLI received HTTP 503 Service Unavailable from the runtime assignment endpoint. No runtime was allocated, no script cell ran, no artifact was produced, and no labels or game data were accessed. This is a service-availability failure, not evidence about the M660 algorithm or the upload-to-exec path.

The tool reported cleanup confirmed, but its cleanup command printed `Session ... not found`; that output alone is not accepted as proof. Independent post-run checks through both the Colab GPU Workbench sessions tool and official WSL `colab sessions` showed **No active sessions found on server**. No GPU allocation remains active.

Do not rerun this probe unchanged while assignment returns HTTP 503. When service availability is independently restored, preregister a fresh probe ID and repeat the no-data execution/artifact gate before any training call. M660 training remains unstarted; validation seeds 20293228-20293527 remain retired due the earlier correctness smoke, and sealed test seeds 20293528-20293827 remain untouched. No strength, family-streak, or promotion change.

Reproduction inputs and exact SHA256 are in `M-660_handoff_probe_preregistration.md` and `M-660_handoff_probe_result.json`; the source script hash was verified at disposition.

## External service-status audit (2026-11-15)

The Google Workspace status dashboard showed no listed incidents as of 2026-11-16 05:00 UTC, but Google Workspace status does not establish Colab hosted-runtime assignment availability. The public `googlecolab/colabtools` issue #6217 was closed after a maintainer said runtime connectivity had been restored on Nov 9; a user report on Nov 12 still described allocation failure. The M660 probe itself received HTTP 503 on Nov 15. Therefore these public sources do not confirm recovery for this account/assignment path. Do not repeat allocation solely because the general dashboard is green. Record as unresolved service/account availability; no cause is inferred. Sources: [Workspace status](https://www.google.com/appsstatus/dashboard/), [Colab issue #6217](https://github.com/googlecolab/colabtools/issues/6217).

## Read-only recheck (2026-11-15)

The official CLI bridge diagnostic passed and verified OAuth; both the diagnostic's session query and the plugin session listing reported no active assignments. The installed CLI was 0.7.5 and reported 0.8.0 available (PyPI release date Nov 10). This is authentication/session-list evidence only, not an allocation probe or recovery evidence. The public 0.8.0 metadata confirms a new release, but no release-specific evidence was found that it resolves this assignment failure. No allocation was attempted and the no-retry gate remains in force. Sources: [google-colab-cli 0.8.0 release metadata](https://pypi.org/project/google-colab-cli/0.8.0/), [official CLI changelog](https://github.com/googlecolab/google-colab-cli/blob/main/CHANGELOG.md).
