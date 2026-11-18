"""Record completed M726 and route the active loop to M727."""
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]

registry = ROOT / "ai-vault-scrabble/AI_Vault/EXPERIMENT_REGISTRY.md"
content = registry.read_bytes().decode("cp1252")
old = next(line for line in content.splitlines() if line.startswith("| M-726 |"))
new = "| M-726 | Fill-to-12 root candidate support improves equal-budget selected-action value | Fresh SearchAgent public roots; `equity4_score8_fill12` vs capped `equity_score_union`; 192 depth-2 calls/arm plus 128 paired validation worlds | **INCONCLUSIVE; integrity PASS.** Twenty fresh roots, 12,800 calls; mean treatment-minus-control selected-action validation value 0.000/root (95% root bootstrap [0,0]); same action selected on all 20. Mean support overlap 80%; control had 12 actions on all roots, so the preregistered missing-twelfth trigger was never active. Do not repeat this mechanism unchanged. Retire all fixture/target frames; no strength or production claim. | `experiments/M-726_disposition.md`, amendment, Tier1/runtime/source freeze/reservation, cohort/results/rows/analysis, seed disposition, external research audit and slate |"
content = content.replace(old, new, 1)
needle = next(line for line in content.splitlines() if line.startswith("| M-726 |"))
row = "| M-727 | Fixed-work rack posterior improves decision value under hidden-rack uncertainty | Sampled public rack posterior from frozen action-policy likelihoods; uniform and true-rack oracle controls | **SELECTED; preregistration/feasibility pending.** New Belief-state family after M726 root-support result. First gate is outcome-blind high-bag sampled-likelihood feasibility and exact low-bag oracle parity; no target seeds reserved. | `experiments/M-726_post_disposition_three_family_slate.md`, `experiments/M-726_external_research_audit.md` |"
content = content.replace(needle + "\n", needle + "\n" + row + "\n", 1)
registry.write_bytes(content.encode("cp1252"))

def replace_current(path: Path, prefixes: dict[bytes, bytes]) -> None:
    lines = path.read_bytes().splitlines(keepends=True)
    for i, line in enumerate(lines):
        for prefix, replacement in prefixes.items():
            if line.startswith(prefix):
                lines[i] = replacement
                break
    path.write_bytes(b"".join(lines))

route = ("**Current route (2026-11-17; M727):** M726 passed integrity on 20 fresh roots and 12,800 equal-call native evaluations, but both arms selected the same action on every root (mean delta 0.000; 95% CI [0,0]). Its proposed missing-twelfth mechanism was inactive because the capped control support had 12 candidates on every eligible root. M726 fixture and target seeds are retired. The new three-family slate selects M727 Belief state: sampled fixed-work rack posterior using frozen action-policy likelihoods, with uniform and true-rack oracle controls. First action: preregister and test high-bag sampled-likelihood feasibility plus low-bag exact-oracle parity; no target seeds reserved. No defaults/champion/EX-182 changes.\n").encode()
loop = b"LOOP|initiative=NWL23-MACONDO-ELITE|phase=M727_FIXED_WORK_RACK_POSTERIOR|status=ACTIVE|open_tasks=1|blocked=none|next=PREREGISTER_M727_FIXED_WORK_RACK_POSTERIOR|last_slice=M726_INTEGRITY_PASS_ZERO_SELECTED_ACTION_DELTA|last_gate=20_OF_20_SAME_ACTIONS|family_streak=Belief_state:1\n"
replace_current(ROOT / "ai-vault-scrabble/AI_Vault/AGENT_CURRENT.md", {
    b"**Current route (": route,
    b"LOOP|initiative=NWL23-MACONDO-ELITE|phase=M726_": loop,
})
continuation = ("**Current continuation (2026-11-17; M727):** M726 integrity passed on 20 fresh roots and 12,800 equal-call native evaluations, but both arms selected the same action on all roots (mean delta 0.000; 95% CI [0,0]). Control support had 12 actions throughout, so the proposed missing-twelfth mechanism never activated. Retire all M726 fixtures and target seeds; no strength/default/champion/EX-182 change. The M726 three-family slate selects M727 Belief state: sampled fixed-work rack posterior from frozen action-policy likelihoods, with uniform and true-rack oracle controls. **Next:** preregister outcome-blind feasibility and low-bag exact-oracle parity before any target reservation.\n").encode()
replace_current(ROOT / "tasks/todo.md", {
    b"**Current continuation (2026-11-17; M726):**": continuation,
    b"LOOP|initiative=NWL23-MACONDO-ELITE|phase=M726_": loop,
})
checkpoint = ("**Current checkpoint (2026-11-17; M727):** M726 completed 20 roots/12,800 calls with integrity PASS; both policies chose the same action on every root and the mean independent-validation difference was exactly 0 (95% CI [0,0]). The missing-twelfth trigger was inactive because the capped control always had 12 actions. All M726 seeds are retired. M727 is selected in the Belief-state family: test sampled, fixed-work rack inference from frozen action likelihoods against uniform and true-rack oracle controls. **Next:** preregister high-bag feasibility and low-bag exact-oracle validation before target seeds. No strength/default/champion/EX-182 change.\n").encode()
replace_current(ROOT / "tasks/plan.md", {
    b"**Current checkpoint (2026-11-17; M726):**": checkpoint,
})

session_note = b"""

## M726 disposition and M727 selection (2026-11-17)

- M726 preregistered a fill-to-12 root-support comparison. A first seed-free implementation stopped before evaluator calls because it omitted SearchAgent's final 12-action cap on the raw equity/score union. Amendment 01 retired fixture 7260001-7260020; corrected fresh fixture seed 7260102 passed 640 calls in 10.69s. Tier1 passed 8/8 focused tests; freeze `80626d47a86e2b0d8a2d1bb5c70517d304bf1ac9c4585459a29c806789b4add6`.
- Target frame 7260201-7260500 produced 20 fresh roots from 23 games. All roots passed legal-set parity and received exactly 640 native calls (12,800 total). Integrity passed. Treatment-minus-control selected action value was 0.000/root (95% bootstrap [0,0]); both arms selected the same move in all 20 roots. Average support overlap was 80% and ordered supports matched on 2/20 roots. Root runtime p95 was 16.79s. This is inconclusive, not a strength result.
- The intended missing-twelfth mechanism was absent: equity and score lists each contain 12 distinct actions on eligible roots, so their union cannot underfill 12. Do not repeat unchanged. All fixtures and target seeds are retired; 7260201-7260223 were source games, 7260224-7260500 unused/retired.
- External research audit records Macondo v0.13.9's fixed counted-leaf inference budget, sampled/exhaustive crossover, and true-rack posterior scoring API; IJCAI-07 Scrabble opponent modeling; ISMCTS's domain-dependent information-set sharing results; and Bayesian top-two best-arm allocation assumptions. No source code copied. See `experiments/M-726_external_research_audit.md`.
- Three-family slate selects M727 Belief state: bounded sampled rack posterior from frozen action-policy likelihoods, compared with uniform and true-rack oracle controls. First gate is outcome-blind high-bag feasibility plus low-bag exact oracle parity; no M727 target seeds reserved.
"""
for name, note in (("SESSION_LOG.md", session_note), ("HYPOTHESES.md", b"\n\n## M726 - Fill-to-12 support and SearchAgent width cap\n\n- Status: INCONCLUSIVE; no advancement. On 20 fresh public roots both `equity_score_union` (after the SearchAgent cap) and `equity4_score8_fill12` selected the same move. Treatment-minus-control independent validation value was exactly 0.000/root (95% CI [0,0]); support overlap averaged 80%.\n- The registered missing-twelfth trigger cannot occur when at least 12 legal actions exist and the control is the union of two distinct top-12 lists. Future root-support studies need a different causal mechanism. This result is not a playing-strength claim.\n- Next selected family: Belief state; M727 will test fixed-work sampled rack inference with uniform and true-rack oracle controls.\n")):
    path = ROOT / "ai-vault-scrabble/AI_Vault" / name
    with path.open("ab") as stream:
        stream.write(note)
print("Updated registry and active routing docs.")
