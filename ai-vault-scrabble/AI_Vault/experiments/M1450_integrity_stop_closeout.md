# M1450 integrity stop / no inference

**CLOSED / INTEGRITY STOP / NO INFERENCE.** M1450's fresh-context review found a
blocking candidate-support defect before any outcome analysis: its M1450 runtime
accelerator ranked candidate roots with `native_topk_static_equity`, which does
not match the champion's `(equity, score, tie_key)` candidate set/order. The
accelerator therefore changed candidate support/ties in addition to the
registered opponent-leave utility. The independent preflight's "patched legacy
reproduction" also compared two native searches rather than exercising the
patched Python path.

The smoke arms had completed and passed blind integrity/clock audits, and the
main control arm had been invoked and was running when the review completed.
The main run was stopped before any outcome inspection or paired analysis; no
M1450 panel summary or outcomes were analyzed. All seeds `20303648-20303667`
(main) and `20303668` (smoke) remain `INVOKED_RETIRED` and are never reused;
partial main artifacts are preserved as incomplete. No source/default or
strength inference follows. M1451 is the separately preregistered corrected
route with fresh seeds `20303669-20303688` and smoke `20303689`.
