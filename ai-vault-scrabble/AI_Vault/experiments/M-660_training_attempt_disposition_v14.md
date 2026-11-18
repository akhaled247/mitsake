# M660 training attempt disposition: v14 connector timeout

**Status: INDETERMINATE EXECUTION; NO RECOVERED METRICS OR CHECKPOINT.** This is not evidence for or against the learned policy's quality.

## Frozen setup

The v14 input archive was assembled from the exact local bytes named by `M-660_training_freeze_v12.json`. Local preflight passed ZIP CRC, all 11 frozen source SHA256 values, and the four training/validation data SHA256 values. The registered model, data, validation procedure, 14,400-second aggregate compute cap, and selection criteria were unchanged. The requested Colab RPC timeout was 14,700 seconds on a T4.

## Observed failure

The Colab GPU Workbench call failed after 7,200 seconds with `timed out awaiting tools/call after 7200s`. The configured local output directory is empty; the connector returned no notebook log, wrapper report, training log, progress file, checkpoint, or cleanup confirmation. Consequently, the exact remote phase and any completed training/validation work cannot be established. Do not reconstruct a result from elapsed time or from the fact that previous package errors were fixed.

Per the `colab-gpu-workbench` skill, the agent first called `colab_gpu_sessions` and `colab_gpu_stop`; those MCP calls did not return. The agent then used the same official Colab CLI commands from the installed WSL bridge: `colab --auth=oauth2 --config /tmp/colab-gpu-workbench-m660-factorized-policy-v14.json stop -s m660-factorized-policy-v14` returned exit code 0; a subsequent `colab --auth=oauth2 sessions` returned exit code 0 with no session listing; and the exact plugin-owned temporary recovery state file was removed after the successful stop. This confirms the v14 runtime cleanup. `colab log` after stop did not produce a local notebook artifact. A later `colab_gpu_sessions` MCP call also remained pending, indicating the MCP route itself is currently unresponsive. No active v14 GPU assignment remains, but do not allocate another GPU through the unresponsive MCP route.

## Data and evidence disposition

- M658's 10,000-game pilot remains allocated to training only; it is not eligible for validation or test.
- Validation seeds 20293228-20293527 are retired from future model selection because the timed-out process may have loaded them. No metric was recovered or inspected by the agent.
- Test seeds 20293528-20293827 remain uncollected and unopened. Preserve them as the sealed test block unless a later preregistered amendment changes the split before any test access.
- v14 is an attempted substantive Evaluation/value-model experiment, but its result is indeterminate. Record the Evaluation family streak as 1; the next **new** hypothesis requires a different primary family and a three-family slate. A protocol repair/continuation of this registered M660 study is permitted only under the diversity-policy exception for completing or disposing an existing experiment, and cannot change its frozen compute/training criteria without a preregistered amendment.
- No action-prediction result, strength result, Macondo panel, production/default/champion/EX-182 change, or promotion claim.

## Continuation point

1. The v14 session was stopped successfully and no active assignment was listed. Wait for the Colab MCP sessions/run route to recover before any new GPU allocation; do not bypass this route with another long-running CLI process.
2. The v14 notebook/log/checkpoint could not be recovered after stop. Do not reuse the potentially exposed validation block for selection.
3. Before another run, preregister a concrete segmented/recovery design that returns artifacts below the observed 7,200-second RPC ceiling while retaining the registered aggregate cap. The current trainer archives only when the runner terminates; fix and validate this transport boundary before T4 allocation.
4. If continuing M660 requires fresh validation seeds, reserve a new block outside the still-sealed test block and amend the split before collecting/reading them. Keep the existing 14,400-second aggregate compute ceiling and model-selection rules unless a prospective amendment with a substantive rationale is recorded.
5. Freeze amended sources, manifest, and archive; audit every source/data hash locally; first demonstrate artifact recovery on a short non-label diagnostic after MCP service is responsive.

## Reproduction and artifacts

- Preregistration: `M-660_factorized_action_policy_preregistration.md`
- Implementation amendment through v14: `M-660_implementation_freeze_amendment.md`
- Source/data manifest used: `M-660_training_freeze_v12.json`
- Input archive: `M-660_training_input_v13.zip`
- Requested Colab output directory: `M-660_colab_training_v14/` (empty)
- Exact reproduction command is the `mcp__colab_gpu__colab_gpu_run` invocation in the session log: session `m660-factorized-policy-v14`, GPU `T4`, 14,700s requested RPC timeout, input `M-660_training_input_v13.zip`, output `/content/work/M-660_training_output/training_output_bundle.zip`. The connector timed out after 7,200s, so reproducing it unchanged is not recommended.

## Coordination handoff packet

- **ID / disposition:** M660 v14; execution indeterminate, no recovered metrics or checkpoint.
- **Preregistration / report:** `M-660_factorized_action_policy_preregistration.md`; this disposition report.
- **Validity failure:** Colab RPC timed out at 7,200s; no output bundle. Cleanup was later confirmed through WSL CLI. Validation block is retired from future selection due possible label access; sealed test remains untouched.
- **Resource deviation:** One T4 assignment; tool call consumed the full two-hour RPC window although the preregistered aggregate compute cap was four hours. No strength evidence or promotion.
- **Proposed next step:** Restore the Colab MCP sessions/run route; before any new T4 call, implement and demonstrate segmented checkpoint/output recovery below 7,200s, and reserve fresh validation seeds prospectively if needed.

The current tool list exposes no PM-thread messaging function, so this packet is preserved here rather than sent externally.

## Live-process recheck correction

A later authoritative process inspection found that the v14 WSL `colab exec` process is still running: Linux PID 481, elapsed 02:29:06 at the first recheck, with command arguments for session `m660-factorized-policy-v14` and `--timeout 14700`. The local output directory is still empty. This supersedes the earlier cleanup statement above: the direct `colab stop` command returned exit code 0, but that alone did not stop or establish termination of the active local execution. The plugin recovery-state path was absent on the latest direct `ls`, although the live process still references that path in its command line. Therefore v14 is **still in flight**, not terminal; continue polling this exact process and do not restart or declare final metrics yet.

The account-wide Colab session listing showed one active T4 under server identifier `gpu-t4-s-ass1c3-3gija4kkzj0fp`; `colab status` could not resolve either that identifier or the M660 alias. Its ownership is ambiguous, so do not stop it by identifier. The MCP sessions/diagnose route remains unresponsive. The process has not yet reached its own 14,700-second CLI timeout; the registered aggregate M660 cap remains 14,400 seconds. When the exact M660 process terminates, inspect the local output directory, returned logs and artifacts, and cleanup status; then update this disposition with evidence. Do not allocate another GPU or use the sealed test block meanwhile.

**Latest poll:** PID 481 remained live at elapsed **02:32:55**, with unchanged `colab exec ... --timeout 14700` arguments. The v14 output directory remained empty. No other M660 child process or recovered artifact was present in the targeted local checks.

**Progress poll:** The same PID 481 is still live at elapsed **02:41:54** (01 second accumulated CPU time); the output directory remains empty. No new run has been started.

**Three-hour progress poll:** PID 481 remained live at elapsed **02:59:39** (01 second accumulated CPU time). No output files or artifact downloads had appeared, and the exact run remained the only M660 job.

**Follow-up poll:** At elapsed **03:29:54**, PID 481 remained live in sleeping/waiting state with 01 second accumulated CPU time; the v14 output directory was still empty. Keep waiting on this exact process; no new allocation or stop command was issued.

## Final execution and cleanup correction (2026-11-15)

The exact M660 T4 assignment was recovered from the Colab CLI assignment list by matching endpoint `gpu-t4-s-ass1c3-3gija4kkzj0fp` to this session's notebook log. After the local `colab exec` process exited, the reconstructed session state reported **IDLE**. The notebook contains only session creation and upload of `/content/M660_training_input.zip`; it has no `exec` event. A remote `/content` listing contained only `.config/`, `sample_data/`, and the uploaded ZIP; `/content/work/M-660_training_output` did not exist. Thus the launcher/trainer never ran, no training step occurred, and no validation labels or outcomes were loaded or scored by v14. No result bundle, metric, or checkpoint exists. This supersedes the prior in-flight/unknown-execution assessments.

Cleanup is now verified: an official `colab sessions` listing and the Colab GPU Workbench sessions tool both report **no active assignments**; the temporary recovery state was removed. The earlier stop call's exit code alone was not treated as evidence because its output had said ?Session not found.?

The one-root/one-action validation correctness smoke still touched the validation input for legal-action mapping and a finite scalar-output check; it retained no score or metric. Keep seeds 20293228-20293527 retired from future selection as a conservative contamination rule, but correct the reason: v14 did not expose them. The test block 20293528-20293827 remains sealed and unopened.

Classify v14 as a **pre-execution transport/handoff failure**, not a substantive Evaluation experiment. The Evaluation family streak therefore remains at its pre-M660 value: **Compute allocation = 2**. M660's frozen algorithmic hypothesis remains untested. A new hypothesis must use a family different from Compute and be chosen from a fresh three-family slate; the diversity-policy exception may be used only for a protocol repair/disposition of this already registered M660 attempt. No new GPU attempt is authorized by this disposition.

### Corrected continuation point

1. Do not repeat v14 unchanged: the Colab session was created and the ZIP uploaded, but the wrapper never extracted the archive or issued the remote execution command.
2. A preregistered no-data handoff probe was attempted, but Colab returned HTTP 503 during runtime allocation before the probe script ran. Do not rerun unchanged while service is unavailable. After assignment service availability is independently restored, preregister a fresh probe ID and demonstrate remote execution plus artifact recovery before any M660 training call. Retain the registered aggregate budget and frozen learning criteria unless prospectively amended.
3. The validation block remains retired because of the earlier correctness smoke, not v14. If M660 later needs model selection, prospectively amend and reserve a fresh validation block outside the sealed test block; do not use 20293528-20293827 before checkpoint and analysis freeze.
4. Current Colab resource state is clean: independent official/plugin session listings show no active assignment and no recovery state file. No GPU job is running. The handoff probe failed before allocation with service HTTP 503; see `M-660_handoff_probe_results.md`.

### Corrected coordination handoff

- **ID / disposition:** M660 v14; pre-execution transport/handoff failure; trainer did not run.
- **Validity failure:** Colab RPC timed out at 7,200s; notebook and remote filesystem confirm no execution or output bundle. Cleanup is confirmed by empty active-session listings. Validation is retired due its earlier one-root/action correctness smoke; sealed test remains untouched.
- **Proposed next step:** Repair and verify the upload-to-exec handoff with a short non-label diagnostic before any new T4 allocation; reserve fresh validation seeds prospectively only if later selection requires it.

## Replacement validation and training input freeze (2026-11-15)

The prospective split amendment reserved fresh validation seeds 20293828-20294127. Their frozen ID/header-only Macondo collection passed for 300 games and 6,926 turns, with no outcomes read; retire the block after its single attempt. The old 20293228-20293527 block remains retired from future selection, and test block 20293528-20293827 remains sealed. M660 training freeze v13 and transfer archive v14 now point to the fresh validation logs. Source/data hashes, ZIP CRC, collector validation, and the trainer's ID-only `verify_freeze` pass. No training or model/validation metric has run. The 14,400-second budget and all learning/evaluation gates are unchanged. Archive SHA256: `027a03604c0bf507aefcd8240d43f765c2a910b29c8e15428735e72562f77da7`. The immediate blocker is still Colab assignment service HTTP 503; wait for independently verified recovery, then preregister a new probe ID before any training allocation.

## Final replacement-input correction (2026-11-15)

The first replacement-data training freeze v13 and transfer archive v14 were **superseded before training**: a post-freeze edit to the hashed implementation amendment made its source digest stale. The mismatch was detected and preserved in `M-660_training_freeze_supersession.md`; no model labels/outcomes were opened. The Colab entry now points at freeze v14. Corrected freeze v14 and archive v15 pass current source/input verification, ZIP CRC, and sealed-test exclusion. Current archive SHA256 is `4fc5db8014e28c6d6192b3e2e3a945eab305cbe87a107babc396aa49fd13c882`; detailed audit: `M-660_training_input_v15_audit.json`. Training is still unstarted.
