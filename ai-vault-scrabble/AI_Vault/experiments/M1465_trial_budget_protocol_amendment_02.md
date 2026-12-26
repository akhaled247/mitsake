# M1465 protocol amendment 02 - audit metadata assertion and replacement smoke seed

Recorded before any passing M1465 smoke audit and before main-block invocation.
No main seed was invoked and no outcome or strength analysis was performed.

Under amendment 01, smoke seed `20304104` ran with the intended configuration:
control panel metadata `trials=4`, candidate panel metadata `trials=16`, both
`siu_model="macondo-tf"`, `search_reply_eval="max_score"`,
`search_rollout_utility="legacy"`. However, the first independent smoke audit
of the control arm stopped with a metadata-assertion failure:
`search_canonical_unseen_order` was expected as `False`, while the base
`ex043_macondo_panel.py` omits that field (`None`) when the optional M1462
canonical-order wrapper is not installed. No legality, deal, config, or clock
error was reported and no outcomes were read. The failed audit record is
preserved under `M1465_smoke20304104_auditmeta_*`.

For correctness, `m1465_panel_tools.py` now expects
`search_canonical_unseen_order=None` and `canonical_unseen_patch_module=None`
for both arms, matching the unmodified base panel. Per the seed discipline,
smoke seed `20304104` is retained as `INVOKED_RETIRED` and not reused. Fresh
smoke seed `20304105` is registered as `RESERVED_NOT_INVOKED` and the smoke pair
will be re-run with the same config (control trials 4, candidate trials 16).
All preregistered endpoints, gates, clocks, the main block `20304083-20304102`,
and the analysis rules are unchanged. The freeze from amendment 01 is
preserved as `M1465_source_freeze_pre_amendment02.json`; the regenerated freeze
pins the corrected tool and both amendments. No M1465 main seed has been
invoked.
