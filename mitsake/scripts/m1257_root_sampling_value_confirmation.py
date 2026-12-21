"""Independent common-world value check for M1256 6x64-vs-6x4 choices."""
from __future__ import annotations

import json
import random
from pathlib import Path

import m1254_dev_root_error_decomposition as prior
from M1127_static_exchange_opportunity_diagnostic import parse_view
from scrabble_engine.agents import diagnostic_shared_trial_racks
from scrabble_engine.lexicon import default_lexicon_path, get_cached_lexicon
from scrabble_engine.moves import generate_plays
from scrabble_engine.native_bridge import _ensure_trie, native_diagnostic_depth2_trial_value

ROOT = Path(__file__).resolve().parents[2]
EXP = ROOT / "ai-vault-scrabble" / "AI_Vault" / "experiments"
INPUT = EXP / "M1256_clock_budget_root_sampling_screen.json"
OUTPUT = EXP / "M1257_root_sampling_value_confirmation.json"
REFERENCE_SEED = 125703021
WORLD_COUNT = 32
BOOTSTRAPS = 20_000


def key(move) -> list:
    return [move.kind, [list((p.row, p.col, p.letter, p.is_blank)) for p in move.placements]]


def hierarchical_interval(rows: list[dict]) -> list[float]:
    rng = random.Random(REFERENCE_SEED + 1)
    n = len(rows)
    draws = []
    for _ in range(BOOTSTRAPS):
        positions = [rows[rng.randrange(n)] for _ in range(n)]
        sampled_position_means = []
        for row in positions:
            worlds = [row["world_deltas_6x64_minus_6x4"][rng.randrange(WORLD_COUNT)]
                      for _ in range(WORLD_COUNT)]
            sampled_position_means.append(sum(worlds) / WORLD_COUNT)
        draws.append(sum(sampled_position_means) / n)
    draws.sort()
    return [draws[499], draws[19_499]]


def main() -> int:
    if OUTPUT.exists():
        raise SystemExit(f"refusing to overwrite {OUTPUT}")
    treatment = json.loads(INPUT.read_text(encoding="utf-8-sig"))
    reference = json.loads((EXP / "M1254_dev_root_error_decomposition.json").read_text(encoding="utf-8-sig"))
    selected, _ = prior.trace_positions()
    lexicon = get_cached_lexicon(str(default_lexicon_path()))
    _ensure_trie(lexicon)
    rows = []
    for phase in ("early", "middle", "late"):
        m1254_rows = [r for r in reference["rows"] if r["phase"] == phase]
        m1256_rows = [r for r in treatment["rows"] if r["phase"] == phase]
        for position, root_row, choice_row in zip(selected[phase], m1254_rows, m1256_rows, strict=True):
            view = parse_view(position["view"], lexicon)
            roots = prior._rank_search_candidates(
                generate_plays(view.board, view.rack, lexicon), view,
                candidates=6, candidate_pool="equity_score_union",
            )
            if [key(m) for m in roots] != root_row["candidate_root_keys"]:
                raise RuntimeError("reference roots differ from M1126 development view")
            worlds = diagnostic_shared_trial_racks(
                dict(view.unseen), view.opponent_rack_size, WORLD_COUNT,
                REFERENCE_SEED ^ (position["cluster"] << 8) ^ position["bag_count"],
            )
            selected_roots = sorted({d[arm]["root"] for d in choice_row["paired_decisions"] for arm in (0, 1)})
            value_by_root = {}
            for root_index in selected_roots:
                values = [float(native_diagnostic_depth2_trial_value(
                    view, roots[root_index], rack,
                    seed=REFERENCE_SEED ^ (position["cluster"] << 20) ^ world,
                    transition="legacy",
                )) for world, rack in enumerate(worlds)]
                value_by_root[root_index] = values
            world_deltas = []
            for world in range(WORLD_COUNT):
                world_deltas.append(sum(
                    value_by_root[pair[1]["root"]][world] - value_by_root[pair[0]["root"]][world]
                    for pair in choice_row["paired_decisions"]
                ) / len(choice_row["paired_decisions"]))
            rows.append({
                "phase": phase, "cluster": position["cluster"],
                "game_index": position["game_index"], "bag_count": position["bag_count"],
                "unique_selected_roots_evaluated": selected_roots,
                "world_deltas_6x64_minus_6x4": world_deltas,
                "mean_value_delta": sum(world_deltas) / len(world_deltas),
            })
            print(f"{phase} cluster={position['cluster']} bag={position['bag_count']} "
                  f"value_delta={rows[-1]['mean_value_delta']:.3f}", flush=True)
    means = [r["mean_value_delta"] for r in rows]
    payload = {
        "experiment": "M1257", "stage": "independent_native_value_confirmation",
        "strength_inference_permitted": False,
        "choices": "fixed M1256 native 6x4 and 6x64 choices; not reselected",
        "reference": "32 new common racks/view; native depth-2 legacy value; separate seed from M1254/M1256",
        "seed": REFERENCE_SEED, "worlds_per_position": WORLD_COUNT,
        "positions": len(rows), "bootstrap_resamples": BOOTSTRAPS,
        "metrics": {"mean_value_delta_6x64_minus_6x4": sum(means) / len(means),
                    "hierarchical_position_world_bootstrap_ci95": hierarchical_interval(rows)},
        "rows": rows,
    }
    with OUTPUT.open("x", encoding="utf-8", newline="\n") as stream:
        json.dump(payload, stream, indent=2, allow_nan=False)
        stream.write("\n")
    print(json.dumps({"output": str(OUTPUT), "metrics": payload["metrics"]}, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
