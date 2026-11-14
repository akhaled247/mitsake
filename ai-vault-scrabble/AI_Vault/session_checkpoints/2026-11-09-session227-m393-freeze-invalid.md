# Session 227 ? M-393 invalid collection start

M-393 was preregistered for seeds 20266859?20266898, but the command that should have written its implementation freeze failed due to using repo-relative paths from the `mitsake` working directory. PowerShell continued and began collection. I stopped the panel command immediately. The partial trace has five rows from seed 20266859, game index 0; no panel result, M-310 audit, root extraction, or evaluator analysis exists.

Retire the full seed block; no retries/replacements. M-393 is invalid under its preregistered freeze requirement. The hypothesis remains untested. Next M-394 must use a new seed block starting 20266899, and the freeze file must be verified present and hash-complete before invoking any collector command.

Artifacts: M-393 preregistration, invalid disposition JSON/MD, partial trace and hash. No strength inference, commit, or promotion.
