"""Record M741's primitive-only Tier1 result and advance the active checkpoint."""
from __future__ import annotations

import os
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
VAULT = ROOT / "ai-vault-scrabble" / "AI_Vault"

ENTRIES = {
    VAULT / "EXPERIMENT_REGISTRY.md": "\n| M-741 Tier1 component | Event-key primitive component check | Compute allocation/sampling (implementation in progress) | **10/10 focused tests passed in 0.16s** for injective event-key encoding, call-order invariance, bounded/reproducible randbelow, keyed shuffle, and fail-closed inputs. This is not the full Scrabble Tier1 gate: no legal fixture, exact tile marginal, world enumerator, rollout, regret, or strength result. | `experiments/M-741_tier1_validation.json`, amendment01 |\n",
    VAULT / "HYPOTHESES.md": "\n\n**H-M741 implementation note (no mechanism result):** Event-key primitives passed 10 focused component tests. The tests establish deterministic call-order-independent keying and range behavior only; they do not validate Scrabble marginals or estimate variance/regret. Continue with deterministic legal fixtures and an independent physical-world enumerator under amendment01.\n",
    VAULT / "DECISION_LOG.md": "\n\n**2026-11-19 - M741 primitive Tier1 slice:** Added stateless keyed BLAKE2b/rejection-sampling primitives and keyed Fisher-Yates world shuffling. Focused Tier1 command passed 10/10 in 0.16s. Scope is deliberately limited: no NWL23 fixtures, exact hidden rack/bag marginal parity, rollout value, variance, regret, or strength inference. Next implement deterministic legal fixture and independent exact physical-world enumeration; no data or seeds are used.\n",
    VAULT / "SESSION_LOG.md": "\n\n**2026-11-19 M741 implementation checkpoint:** `m741_coupling.py` and focused tests implement injective event keys, stateless keyed draws with rejection sampling, and deterministic Fisher-Yates. `scripts/m741_validate_tier1.py` passed 10/10 in 0.16s; artifact `M-741_tier1_validation.json` records the limited claim. Amendment01 explicitly keeps full Scrabble Tier1 open. No fixture, rollout value, source freeze, or seed use.\n",
    VAULT / "RESEARCH_INDEX.md": "\n- **M741 primitive Tier1:** 10/10 component tests passed for keyed event primitives; Scrabble fixture/marginal correctness and variance/regret remain untested. Next build deterministic exact-world fixtures under preregistered bounds.\n",
    VAULT / "CURRENT_STATE.md": "\n\n**M741 progress (2026-11-19):** Event-key primitive tests pass 10/10; full Tier1 remains open pending deterministic NWL23 fixtures and exact hidden-world marginal checks. No rollout metrics, source freeze, or seeds. See amendment01 and `M-741_tier1_validation.json`.\n",
}
MARKERS = {
    "EXPERIMENT_REGISTRY.md": b"M-741 Tier1 component",
    "HYPOTHESES.md": b"H-M741 implementation note",
    "DECISION_LOG.md": b"M741 primitive Tier1 slice",
    "SESSION_LOG.md": b"M741 implementation checkpoint",
    "RESEARCH_INDEX.md": b"M741 primitive Tier1:",
    "CURRENT_STATE.md": b"M741 progress (2026-11-19)",
}


def append_once(path: Path, marker: bytes, entry: str) -> None:
    data = path.read_bytes()
    if marker in data[-8000:]:
        raise SystemExit(f"refusing duplicate M741 progress append: {path}")
    with path.open("ab") as stream:
        stream.write(entry.encode("utf-8"))
        stream.flush()
        os.fsync(stream.fileno())


def main() -> None:
    for path, entry in ENTRIES.items():
        append_once(path, MARKERS[path.name], entry)

    route = (
        b"**Current route (2026-11-19; M740 disposed / M741 Tier1 in progress):** Champion/defaults unchanged. "
        b"M739's conditional-logit model failed development (-0.45495 nats/choice; descriptive game-cluster CI "
        b"[-0.55699,-0.35904]); confirmation was not collected. Retire used 20297000-20297039 and unused "
        b"20297040-20297079; next fresh Macondo seed 20297080. M740's low-bag fixture seed 7400001 yielded no "
        b"eligible root; retire without replacement. No values were computed and no source frame was reserved. "
        b"M741 event-key primitives pass 10/10 focused tests, but full Scrabble Tier1 is still open: deterministic "
        b"legal fixtures and exact hidden-world marginal checks remain. No rollout values, source freeze, or seeds. "
        b"See M740 disposition, M741 preregistration/amendment01, and `session_checkpoints/2026-11-19-m740-disposition-m741-route.md`.\n\n"
        b"```text\n"
        b"LOOP|initiative=NWL23-MACONDO-ELITE|phase=M741_EVENT_KEYED_ROLLOUT_COUPLING|status=IMPLEMENTING_TIER1|open_tasks=1|blocked=none|next=BUILD_M741_DETERMINISTIC_FIXTURES_AND_EXACT_WORLD_ENUMERATOR|last_slice=M741_EVENT_KEY_PRIMITIVE_TIER1|last_gate=10_OF_10_COMPONENT_TESTS_PASS_FULL_SCRABBLE_TIER1_OPEN|family_streak=Search_structure_endgame:2->Opponent_action_reply:1->Root_candidate_generation:1->Compute_allocation:1\n"
        b"```"
    )
    for path in (VAULT / "AGENT_CURRENT.md", ROOT / "tasks" / "todo.md", ROOT / "tasks" / "plan.md"):
        data = path.read_bytes()
        if route in data[:12000]:
            continue
        if path.name == "AGENT_CURRENT.md":
            boundary = data.index(b"\n\n**Superseded M703")
            old = data[:boundary]
        elif path.name == "todo.md":
            start = data.index(b"**Current route (2026-11-19; M740 disposed / M741 preregistered):**")
            begin = data.index(b"```text", start)
            end = data.index(b"```", begin + 7) + 3
            old = data[start:end]
        else:
            boundary = data.index(b"**Current checkpoint (2026-11-17; M728):**")
            old = data[:boundary].rstrip(b"\r\n")
        if data.count(old) != 1:
            raise SystemExit(f"expected a single active route in {path}")
        new = route if path.name != "plan.md" else route + b"\r\n\r\n"
        path.write_bytes(data.replace(old, new, 1))

    print("M741 primitive-only Tier1 result archived; full fixture gate remains active")


if __name__ == "__main__":
    main()
