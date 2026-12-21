"""Outcome-stratified retrospective reference audit of M1253 actor moves."""
from __future__ import annotations

import hashlib
import json
import random
import statistics
import sys
import time
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "mitsake"))
sys.path.insert(0, str(ROOT / "ai-vault-scrabble" / "AI_Vault" / "experiments"))

import M1127_static_exchange_opportunity_diagnostic as view_codec
from scrabble_engine.agents import diagnostic_shared_trial_racks, _rank_search_candidates
from scrabble_engine.lexicon import default_lexicon_path, get_cached_lexicon
from scrabble_engine.moves import Move, generate_plays
from scrabble_engine.native_bridge import _ensure_trie, native_diagnostic_depth2_trial_value
from scrabble_engine.rules import Placement

EXP = ROOT / "ai-vault-scrabble" / "AI_Vault" / "experiments"
PANEL = EXP / "M1253_panel.json"
TURNS = EXP / "M1253_turns.jsonl"
OUTPUT = EXP / "M1260_M1253_loss_turn_reference_audit.json"
FREEZE = EXP / "M1260_M1253_loss_turn_sample_freeze.json"
SELECTION_SEED = 126003021
REFERENCE_SEED = 126003121
BOOTSTRAP_SEED = 126003221
WORLDS = 64
BOOTSTRAPS = 20_000


def sha(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1 << 20), b""):
            digest.update(block)
    return digest.hexdigest()


def move_from_record(raw: dict) -> Move:
    placements = tuple(Placement(
        int(p["row"]), int(p["col"]), str(p["letter"]), bool(p.get("is_blank", False))
    ) for p in raw.get("placements", []))
    return Move(kind=str(raw["kind"]), placements=placements,
                exchange=tuple(raw.get("exchange", [])))


def move_key(move: Move) -> tuple:
    return (move.kind, tuple(sorted((p.row, p.col, p.letter, p.is_blank) for p in move.placements)),
            tuple(move.exchange))


def phase(bag: int) -> str:
    return "early" if bag >= 45 else "middle" if bag >= 20 else "late"


def select_positions(panel: dict, turns: list[dict]) -> tuple[list[dict], dict[str, int]]:
    outcomes = {int(g["index"]): ("win" if g["spread_search"] > 0 else "loss")
                for g in panel["games_detail"] if g["spread_search"] != 0}
    grouped: dict[tuple[str, str], dict[int, list[dict]]] = defaultdict(lambda: defaultdict(list))
    for turn in turns:
        game = int(turn["game_index"])
        if game not in outcomes or turn["player"] != turn["search_seat"]:
            continue
        p = phase(int(turn["bag_count_before"]))
        grouped[(outcomes[game], p)][game].append(turn)
    rng = random.Random(SELECTION_SEED)
    selected = []
    counts = {}
    for outcome in ("win", "loss"):
        for p in ("early", "middle", "late"):
            games = sorted(grouped[(outcome, p)])
            counts[f"{outcome}_{p}_eligible_games"] = len(games)
            if len(games) < 4:
                raise RuntimeError(f"M1260 stratum {outcome}/{p} has only {len(games)} games")
            for game in sorted(rng.sample(games, 4)):
                candidates = sorted(grouped[(outcome, p)][game], key=lambda t: t["turn_index"])
                turn = rng.choice(candidates)
                selected.append({"outcome": outcome, "phase": p, "turn": turn})
    return selected, counts


def bootstrap(rows: list[dict]) -> dict:
    strata = {(o, p): [r for r in rows if r["outcome"] == o and r["phase"] == p]
              for o in ("win", "loss") for p in ("early", "middle", "late")}
    rng = random.Random(BOOTSTRAP_SEED)
    values: dict[str, list[float]] = {k: [] for k in ("overall", "win", "loss", "loss_minus_win")}
    for _ in range(BOOTSTRAPS):
        stratum_means = {}
        for key, positions in strata.items():
            sampled = [positions[rng.randrange(len(positions))] for _ in positions]
            per_position = []
            for row in sampled:
                worlds = row["heldout_value_delta"]
                per_position.append(sum(worlds[rng.randrange(len(worlds))] for _ in worlds) / len(worlds))
            stratum_means[key] = statistics.mean(per_position)
        win = statistics.mean(stratum_means[("win", p)] for p in ("early", "middle", "late"))
        loss = statistics.mean(stratum_means[("loss", p)] for p in ("early", "middle", "late"))
        values["win"].append(win)
        values["loss"].append(loss)
        values["overall"].append((win + loss) / 2)
        values["loss_minus_win"].append(loss - win)
    return {key: sorted([draws[int(.025 * (BOOTSTRAPS - 1))],
                         draws[int(.975 * (BOOTSTRAPS - 1))]])
            for key, draws in values.items()}


def main() -> int:
    if OUTPUT.exists():
        raise SystemExit(f"refusing to overwrite {OUTPUT}")
    panel = json.loads(PANEL.read_text(encoding="utf-8"))
    turns = [json.loads(line) for line in TURNS.read_text(encoding="utf-8").splitlines()]
    panel_hash, turns_hash = sha(PANEL), sha(TURNS)
    if sys.argv[1:] == ["--freeze"]:
        if FREEZE.exists():
            raise SystemExit(f"refusing to overwrite {FREEZE}")
        selected, eligibility = select_positions(panel, turns)
        manifest = {
            "experiment": "M1260", "stage": "sample_frozen_before_reference_evaluation",
            "selection_seed": SELECTION_SEED,
            "source_sha256": {PANEL.name: panel_hash, TURNS.name: turns_hash},
            "eligible_games_by_stratum": eligibility,
            "selected": [{"outcome": x["outcome"], "phase": x["phase"],
                          "game_index": int(x["turn"]["game_index"]),
                          "turn_index": int(x["turn"]["turn_index"]),
                          "seed": int(x["turn"]["seed"])} for x in selected],
        }
        FREEZE.write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
        print(json.dumps({"freeze": str(FREEZE), "selected": len(selected),
                          "eligible_games_by_stratum": eligibility}, indent=2))
        return 0
    if sys.argv[1:]:
        raise SystemExit("usage: m1260_m1253_loss_turn_reference_audit.py [--freeze]")
    frozen = json.loads(FREEZE.read_text(encoding="utf-8"))
    if frozen["source_sha256"] != {PANEL.name: panel_hash, TURNS.name: turns_hash}:
        raise RuntimeError("M1253 source hashes differ from frozen M1260 sample")
    by_id = {(int(t["game_index"]), int(t["turn_index"])): t for t in turns}
    selected = []
    for item in frozen["selected"]:
        turn = by_id[(int(item["game_index"]), int(item["turn_index"]))]
        selected.append({"outcome": item["outcome"], "phase": item["phase"], "turn": turn})
    eligibility = frozen["eligible_games_by_stratum"]
    lexicon = get_cached_lexicon(str(default_lexicon_path()))
    _ensure_trie(lexicon)
    rows = []
    wall_start = time.perf_counter()
    cpu_start = time.process_time()
    for sample in selected:
        turn = sample["turn"]
        view = view_codec.parse_view(turn["public_view_before"], lexicon)
        roots = _rank_search_candidates(generate_plays(view.board, view.rack, lexicon), view,
                                        candidates=12, candidate_pool="equity_score_union")
        actual = move_from_record(turn["move_before"])
        if not roots:
            roots = [actual]
        actual_key = move_key(actual)
        keys = [move_key(move) for move in roots]
        included = actual_key in keys
        actions = list(roots)
        if not included:
            actions.append(actual)
        seed = REFERENCE_SEED ^ (int(turn["seed"]) << 10) ^ int(turn["turn_index"])
        racks = diagnostic_shared_trial_racks(dict(view.unseen), view.opponent_rack_size,
                                               WORLDS, seed)
        values = [[float(native_diagnostic_depth2_trial_value(
            view, action, rack, seed=seed ^ world, transition="legacy"))
                   for world, rack in enumerate(racks)] for action in actions]
        chosen = max(range(len(roots)), key=lambda i: (statistics.mean(values[i][:32]), -i))
        actual_index = keys.index(actual_key) if included else len(roots)
        heldout_delta = [values[chosen][world] - values[actual_index][world]
                         for world in range(32, WORLDS)]
        row = {
            "outcome": sample["outcome"], "phase": sample["phase"],
            "game_index": int(turn["game_index"]), "seed": int(turn["seed"]),
            "turn_index": int(turn["turn_index"]), "bag_count": int(turn["bag_count_before"]),
            "actual_action": actual_key, "actual_in_equity_score_union_top12": included,
            "candidate_root_keys": keys,
            "discovery_selected_root_index": chosen,
            "heldout_value_delta": heldout_delta,
            "heldout_mean_delta": statistics.mean(heldout_delta),
        }
        rows.append(row)
        print(f"{sample['outcome']} {sample['phase']} game={row['game_index']} turn={row['turn_index']} "
              f"actual_in_top12={included} heldout_delta={row['heldout_mean_delta']:.2f}", flush=True)
    ci = bootstrap(rows)
    payload = {
        "experiment": "M1260", "stage": "retrospective_outcome_stratified_forensic_audit",
        "strength_inference_permitted": False, "preregistration":
            "M1260_M1253_loss_turn_reference_audit_preregistration.md",
        "source_sha256": {PANEL.name: sha(PANEL), TURNS.name: sha(TURNS)},
        "sample_freeze": FREEZE.name,
        "selection_seed": SELECTION_SEED, "reference_seed": REFERENCE_SEED,
        "bootstrap_seed": BOOTSTRAP_SEED, "bootstrap_resamples": BOOTSTRAPS,
        "eligible_games_by_stratum": eligibility,
        "positions": len(rows), "worlds_per_position": WORLDS,
        "metrics": {
            "actual_action_outside_top12_count": sum(not r["actual_in_equity_score_union_top12"] for r in rows),
            "mean_heldout_reference_delta_equal_weighted": statistics.mean(
                statistics.mean(r["heldout_mean_delta"] for r in rows if r["outcome"] == outcome)
                for outcome in ("win", "loss")),
            "mean_delta_win_positions": statistics.mean(r["heldout_mean_delta"] for r in rows if r["outcome"] == "win"),
            "mean_delta_loss_positions": statistics.mean(r["heldout_mean_delta"] for r in rows if r["outcome"] == "loss"),
            "loss_minus_win_delta": statistics.mean(r["heldout_mean_delta"] for r in rows if r["outcome"] == "loss") -
                                    statistics.mean(r["heldout_mean_delta"] for r in rows if r["outcome"] == "win"),
            "stratified_bootstrap_ci95": ci,
        },
        "wall_seconds": time.perf_counter() - wall_start,
        "cpu_seconds": time.process_time() - cpu_start,
        "rows": rows,
    }
    OUTPUT.write_text(json.dumps(payload, indent=2, allow_nan=False) + "\n", encoding="utf-8")
    print(json.dumps({"output": str(OUTPUT), "metrics": payload["metrics"],
                      "wall_seconds": payload["wall_seconds"], "cpu_seconds": payload["cpu_seconds"]}, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
