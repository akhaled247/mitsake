"""Compare legacy and legal-state depth-2 root values on M1126 views."""
from __future__ import annotations

import json
import random
import statistics
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "mitsake"))
sys.path.insert(0, str(ROOT / "mitsake" / "scripts"))
sys.path.insert(0, str(ROOT / "ai-vault-scrabble" / "AI_Vault" / "experiments"))

from m1265_pairwise_move_value_screen import collect_game_views, sha
import M1127_static_exchange_opportunity_diagnostic as view_codec
from scrabble_engine.agents import diagnostic_shared_trial_racks, _rank_search_candidates
from scrabble_engine.lexicon import default_lexicon_path, get_cached_lexicon
from scrabble_engine.moves import generate_plays
from scrabble_engine.native_bridge import _ensure_trie, native_diagnostic_depth2_trial_value

EXP = ROOT / "ai-vault-scrabble" / "AI_Vault" / "experiments"
FREEZE = EXP / "M1266_native_transition_fidelity_freeze.json"
OUTPUT = EXP / "M1266_native_transition_fidelity_screen.json"
DISCOVERY_SEED = 126601021
REFERENCE_SEED = 126601121
BOOTSTRAP_SEED = 126601221
WORLD_COUNT = 48
BOOTSTRAPS = 20_000


def freeze() -> int:
    if FREEZE.exists():
        raise SystemExit(f"refusing to overwrite {FREEZE}")
    contexts, hashes = [], {}
    for cluster in range(1, 41):
        trace = EXP / f"M1126_control_cluster{cluster:02d}_game1.trace.jsonl"
        views = collect_game_views(trace)
        if len(views) < 3:
            raise RuntimeError(f"cluster {cluster} has too few playable game1 views")
        selected = views[(len(views) - 1) // 2]
        rel = str(trace.relative_to(ROOT)).replace("\\", "/")
        contexts.append({"cluster": cluster, "game_index": 1,
                         "trace_path": rel, "line_number": selected["line_number"],
                         "public_view": selected["public_view"]})
        hashes[rel] = sha(trace)
    payload = {"experiment": "M1266", "stage": "frozen_public_development_views",
               "contexts": contexts, "source_trace_sha256": hashes}
    with FREEZE.open("x", encoding="utf-8", newline="\n") as stream:
        json.dump(payload, stream, indent=2, allow_nan=False)
        stream.write("\n")
    print(json.dumps({"freeze": str(FREEZE), "contexts": len(contexts)}))
    return 0


def bootstrap(values: list[float]) -> list[float]:
    rng = random.Random(BOOTSTRAP_SEED)
    n = len(values)
    draws = sorted(statistics.mean(values[rng.randrange(n)] for _ in range(n))
                   for _ in range(BOOTSTRAPS))
    return [draws[499], draws[19_499]]


def evaluate() -> int:
    if OUTPUT.exists():
        raise SystemExit(f"refusing to overwrite {OUTPUT}")
    frozen = json.loads(FREEZE.read_text(encoding="utf-8"))
    hashes = {name: sha(ROOT / name) for name in frozen["source_trace_sha256"]}
    if hashes != frozen["source_trace_sha256"]:
        raise RuntimeError("M1266 source trace hash mismatch")
    lexicon = get_cached_lexicon(str(default_lexicon_path()))
    _ensure_trie(lexicon)
    rows = []
    for context in frozen["contexts"]:
        view = view_codec.parse_view(context["public_view"], lexicon)
        roots = _rank_search_candidates(
            generate_plays(view.board, view.rack, lexicon), view,
            candidates=6, candidate_pool="equity",
        )
        if len(roots) != 6:
            raise RuntimeError(f"cluster {context['cluster']} has fewer than six equity roots")
        discovery_seed = DISCOVERY_SEED ^ (context["cluster"] << 12) ^ context["line_number"]
        reference_seed = REFERENCE_SEED ^ (context["cluster"] << 12) ^ context["line_number"]
        discovery_racks = diagnostic_shared_trial_racks(
            dict(view.unseen), view.opponent_rack_size, 16, discovery_seed,
        )
        heldout_racks = diagnostic_shared_trial_racks(
            dict(view.unseen), view.opponent_rack_size, 32, reference_seed,
        )
        discovery_legacy, discovery_legal = [], []
        for move in roots:
            discovery_legacy.append([])
            discovery_legal.append([])
            for world, rack in enumerate(discovery_racks):
                eval_seed = discovery_seed ^ (world * 0x9E3779B1)
                discovery_legacy[-1].append(float(native_diagnostic_depth2_trial_value(
                    view, move, rack, seed=eval_seed, transition="legacy")))
                discovery_legal[-1].append(float(native_diagnostic_depth2_trial_value(
                    view, move, rack, seed=eval_seed, transition="legal_state")))
        legacy_index = max(range(6), key=lambda i: (statistics.mean(discovery_legacy[i]), -i))
        legal_index = max(range(6), key=lambda i: (statistics.mean(discovery_legal[i]), -i))
        heldout_legacy, heldout_legal = [], []
        for world, rack in enumerate(heldout_racks):
            eval_seed = reference_seed ^ (world * 0x9E3779B1)
            heldout_legacy.append(float(native_diagnostic_depth2_trial_value(
                view, roots[legacy_index], rack, seed=eval_seed, transition="legal_state")))
            heldout_legal.append(float(native_diagnostic_depth2_trial_value(
                view, roots[legal_index], rack, seed=eval_seed, transition="legal_state")))
        heldout = [new - old for old, new in zip(heldout_legacy, heldout_legal, strict=True)]
        rows.append({
            "cluster": context["cluster"], "line_number": context["line_number"],
            "legacy_selected_root": legacy_index, "legal_state_selected_root": legal_index,
            "choice_changed": legacy_index != legal_index,
            "heldout_legal_state_value_delta": statistics.mean(heldout),
            "heldout_world_deltas": heldout,
            "discovery_legacy_values": discovery_legacy,
            "discovery_legal_state_values": discovery_legal,
        })
        print(f"cluster={context['cluster']} legacy_root={legacy_index} "
              f"legal_root={legal_index}", flush=True)
    values = [row["heldout_legal_state_value_delta"] for row in rows]
    ci = bootstrap(values)
    changed = sum(row["choice_changed"] for row in rows)
    payload = {
        "experiment": "M1266", "stage": "native_transition_development_screen",
        "strength_inference_permitted": False,
        "preregistration": "M1266_native_transition_fidelity_screen_preregistration.md",
        "freeze": "M1266_native_transition_fidelity_freeze.json",
        "source_trace_sha256": hashes,
        "seeds": {"discovery": DISCOVERY_SEED, "reference": REFERENCE_SEED,
                  "bootstrap": BOOTSTRAP_SEED},
        "config": {"positions": len(rows), "roots": 6, "worlds": WORLD_COUNT,
                   "discovery_worlds": 16, "heldout_worlds": 32},
        "metrics": {
            "mean_heldout_legal_state_gain": statistics.mean(values),
            "source_cluster_bootstrap_ci95": ci,
            "transition_choice_changes": changed,
            "all_positions_and_calls_complete": len(rows) == 40,
            "advance_gate": statistics.mean(values) > 0 and ci[0] > 0 and changed >= 8,
        },
        "rows": rows,
    }
    with OUTPUT.open("x", encoding="utf-8", newline="\n") as stream:
        json.dump(payload, stream, indent=2, allow_nan=False)
        stream.write("\n")
    print(json.dumps({"output": str(OUTPUT), "metrics": payload["metrics"]}, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(freeze() if sys.argv[1:] == ["--freeze"] else evaluate())
