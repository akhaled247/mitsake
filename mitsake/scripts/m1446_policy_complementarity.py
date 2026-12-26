"""M1446: lock a small policy portfolio and estimate held-out terminal MP."""
from __future__ import annotations

import argparse
import copy
import hashlib
import json
import random
import statistics
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
MITS = ROOT / "mitsake"
if str(MITS) not in sys.path:
    sys.path.insert(0, str(MITS))

from scrabble_engine.agents import SearchAgent
from scrabble_engine.game import Game
from scrabble_engine.lexicon import default_lexicon_path, get_cached_lexicon
from scrabble_engine.m692_public_data import deserialize_view, serialize_view
from scrabble_engine.moves import Move, generate_exchanges, pass_move
from scrabble_engine.native_bridge import native_topk_static_equity
from scrabble_engine.rules import Placement
from scrabble_engine.tiles import Tile

EXP = ROOT / "ai-vault-scrabble/AI_Vault/experiments"
PREREG = EXP / "M1446_policy_complementarity_preregistration.md"
FREEZE = EXP / "M1446_source_freeze_v2.json"
LOCK = EXP / "M1446_actions_locked.json"
ACTION_FREEZE = EXP / "M1446_actions_freeze.json"
PROGRESS = EXP / "M1446_progress.jsonl"
RESULT = EXP / "M1446_results.json"
SMOKE = EXP / "M1446_smoke_nativefreeze_verified.json"
ROOT_START, ROOT_GAMES = 14460001, 60
SMOKE_START, SMOKE_GAMES = 14459001, 6
PER_PHASE, WORLDS = 12, 8
DISCOVERY_N, HOLDOUT_N = 4, 4
BOOT_SEED = 14460123
CALL_MAX_MS = 2050.0
POLICY_ORDER = ("champion_d1", "static1", "depth2", "top12_d1")


def sha_bytes(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for block in iter(lambda: f.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()


def digest(value: str) -> str:
    return hashlib.sha256(value.encode("utf-8")).hexdigest()


def frozen_paths() -> list[Path]:
    import scrabble_native
    return [Path(__file__).resolve(), PREREG, ROOT / "mitsake/scrabble_engine/agents.py",
            ROOT / "mitsake/scrabble_engine/game.py",
            ROOT / "mitsake/scrabble_engine/evaluate.py",
            ROOT / "mitsake/scrabble_engine/native_bridge.py",
            ROOT / "mitsake/scrabble_native/src/lib.rs", default_lexicon_path(),
            Path(scrabble_native.__file__).resolve(),
            Path(scrabble_native.scrabble_native.__file__).resolve()]


def freeze() -> None:
    paths = [p for p in frozen_paths() if p.is_file()]
    data = {"experiment": "M1446", "stage": "frozen_before_smoke",
            "sha256": {str(p.relative_to(ROOT)): sha_bytes(p) for p in paths}}
    FREEZE.write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"stage": data["stage"], "files": len(paths)}))


def verify() -> None:
    frozen = json.loads(FREEZE.read_text(encoding="utf-8"))["sha256"]
    current = {str(p.relative_to(ROOT)): sha_bytes(p) for p in frozen_paths() if p.is_file()}
    if current != frozen:
        raise RuntimeError("M1446 frozen source/build/lexicon mismatch")


def phase_for_seed(seed: int) -> str:
    return "early" if int(digest(f"M1446-phase|{seed}")[-1], 16) % 2 == 0 else "middle"


def root_candidates(lex, start: int, count: int) -> list[dict]:
    roots: list[dict] = []
    for seed in range(start, start + count):
        phase = phase_for_seed(seed)
        agent = SearchAgent(seed=seed, candidates=6, trials=4, exact_endgame=True,
                            exact_endgame_tile_threshold=6, reply_eval="max_score",
                            rollout_depth=1, reject_score_sacrifice_override=True,
                            candidate_pool="equity")
        game = Game.new(lex, seed=seed, endgame_mode="wespa_double")
        eligible: list[dict] = []
        for turn in range(180):
            if game.over:
                break
            view = game.public_view(game.turn)
            bag = len(game.bag)
            in_phase = (15 <= bag <= 30) if phase == "early" else (7 <= bag <= 14)
            if in_phase:
                public = serialize_view(view)
                eligible.append({"seed": seed, "turn": turn, "phase": phase,
                                 "public_view": public,
                                 "root_hash": digest(json.dumps(public, sort_keys=True, separators=(",", ":")))})
            move = agent.choose(view)
            game.apply(move)
        if not game.over:
            raise RuntimeError(f"M1446 seed {seed} did not terminate within 180 turns")
        if eligible:
            roots.append(min(eligible, key=lambda r: digest(f"M1446-root|{seed}|{r['turn']}")))
    return roots


def move_record(move: Move) -> dict:
    return {"kind": move.kind,
            "placements": [{"row": p.row, "col": p.col, "letter": p.letter,
                            "is_blank": p.is_blank} for p in move.placements],
            "exchange": list(move.exchange), "score": int(move.score),
            "words": list(move.words), "main_word": move.main_word,
            "direction": move.direction, "row": move.row, "col": move.col}


def move_from_record(row: dict) -> Move:
    if row["kind"] == "pass":
        return pass_move()
    placements = tuple(Placement(int(p["row"]), int(p["col"]), str(p["letter"]), bool(p["is_blank"]))
                       for p in row["placements"])
    return Move(kind=str(row["kind"]), placements=placements, score=int(row["score"]),
                words=tuple(row["words"]), main_word=str(row["main_word"]),
                direction=str(row["direction"]), row=int(row["row"]), col=int(row["col"]),
                exchange=tuple(row["exchange"]))


def action_hash(move: Move) -> str:
    value = {"kind": move.kind,
             "placements": sorted((p.row, p.col, p.letter, p.is_blank) for p in move.placements),
             "exchange": list(move.exchange)}
    return digest(json.dumps(value, separators=(",", ":")))


def choose(view, lex, seed: int, policy: str) -> tuple[Move, float]:
    started = time.perf_counter()
    if policy == "static1":
        ranked = native_topk_static_equity(view.board, view.rack, lex, k=1)
        if not ranked:
            raise RuntimeError("static1 found no legal action")
        move = ranked[0][1]
    else:
        kwargs = {"seed": seed, "candidates": 12 if policy == "top12_d1" else 6,
                  "trials": 4, "exact_endgame": True, "exact_endgame_tile_threshold": 6,
                  "reply_eval": "max_score", "rollout_depth": 2 if policy == "depth2" else 1,
                  "reject_score_sacrifice_override": True, "candidate_pool": "equity"}
        if policy == "depth2":
            kwargs["rollout_depth_ms_cap"] = 1800.0
        agent = SearchAgent(**kwargs)
        move = agent.choose(view)
    return move, (time.perf_counter() - started) * 1000.0


def select_roots(roots: list[dict]) -> list[dict]:
    by_phase = {"early": [], "middle": []}
    for root in roots:
        by_phase[root["phase"]].append(root)
    selected = []
    for phase in ("early", "middle"):
        rows = sorted(by_phase[phase], key=lambda r: digest(f"M1446-cluster|{r['seed']}"))
        if len(rows) < PER_PHASE:
            raise RuntimeError(f"M1446 {phase} roots {len(rows)} < {PER_PHASE}; no substitutes")
        selected.extend(rows[:PER_PHASE])
    return selected


def lock_actions(lex, *, smoke: bool) -> dict:
    roots = root_candidates(lex, SMOKE_START if smoke else ROOT_START,
                            SMOKE_GAMES if smoke else ROOT_GAMES)
    if smoke:
        roots = sorted(roots, key=lambda r: (r["phase"], r["seed"]))
        if {r["phase"] for r in roots} != {"early", "middle"}:
            raise RuntimeError("M1446 smoke did not cover both phases")
    else:
        roots = select_roots(roots)
    locked = []
    for i, root in enumerate(roots):
        view = deserialize_view(root["public_view"], lex)
        policy_rows = {}
        for j, policy in enumerate(POLICY_ORDER):
            move, elapsed = choose(view, lex, int(root["seed"]) + 1009 * j, policy)
            policy_rows[policy] = {"move": move_record(move), "action_hash": action_hash(move),
                                   "chooser_ms": round(elapsed, 3)}
        unique = {}
        for policy in POLICY_ORDER:
            unique.setdefault(policy_rows[policy]["action_hash"], []).append(policy)
        locked.append({**{k: root[k] for k in ("seed", "turn", "phase", "root_hash")},
                       "public_view": root["public_view"], "policies": policy_rows,
                       "unique_actions": [{"action_hash": key, "policies": names,
                                           "move": policy_rows[names[0]]["move"]}
                                          for key, names in unique.items()]})
    changed_roots = sum(r["policies"]["champion_d1"]["action_hash"]
                        != x["action_hash"]
                        for r in locked for x in r["unique_actions"]
                        if x["action_hash"] != r["policies"]["champion_d1"]["action_hash"])
    # Count roots with at least one proposed action distinct from the champion.
    support_roots = sum(any(x["action_hash"] != r["policies"]["champion_d1"]["action_hash"]
                            for x in r["unique_actions"]) for r in locked)
    search_times = [float(r["policies"][p]["chooser_ms"])
                    for r in locked for p in ("champion_d1", "depth2", "top12_d1")]
    sorted_times = sorted(search_times)
    p95 = sorted_times[max(0, min(len(sorted_times) - 1, int(0.95 * len(sorted_times) + 0.999999) - 1))]
    activation = (not smoke and support_roots >= 6 and p95 <= 2000.0 and max(search_times) <= CALL_MAX_MS)
    return {"experiment": "M1446", "stage": "smoke_actions" if smoke else "actions_locked",
            "roots": locked, "summary": {"roots": len(locked),
                "early_roots": sum(r["phase"] == "early" for r in locked),
                "middle_roots": sum(r["phase"] == "middle" for r in locked),
                "support_roots": support_roots,
                "distinct_proposals_beyond_champion": changed_roots,
                "chooser_p95_ms": round(p95, 3),
                "chooser_max_ms": round(max(search_times), 3),
                "activation_gate": activation}}


def run_actions(lex, *, smoke: bool) -> None:
    verify()
    record = lock_actions(lex, smoke=smoke)
    output = SMOKE if smoke else LOCK
    if output.exists():
        raise FileExistsError(output.name)
    if smoke:
        record["smoke_replay"] = smoke_terminal_replay(record, lex)
    output.write_text(json.dumps(record, indent=2, allow_nan=False) + "\n", encoding="utf-8")
    if not smoke:
        if ACTION_FREEZE.exists():
            raise FileExistsError(ACTION_FREEZE.name)
        freeze_record = {"experiment": "M1446", "action_lock_sha256": sha_bytes(LOCK),
                         "source_freeze_sha256": sha_bytes(FREEZE)}
        ACTION_FREEZE.write_text(json.dumps(freeze_record, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(record["summary"], sort_keys=True))


def root_world(view, seed: int, lex) -> Game:
    unseen = [Tile("?", True) if token == "?" else Tile(token)
              for token, count in sorted(view.unseen.items()) for _ in range(int(count))]
    if len(unseen) != int(view.opponent_rack_size) + int(view.bag_count):
        raise RuntimeError("M1446 public unseen inventory mismatch")
    random.Random(seed).shuffle(unseen)
    game = Game.new(lex, seed=seed, endgame_mode=view.endgame_mode)
    game.board = view.board.copy()
    game.racks = [[], []]
    game.racks[view.player] = list(view.rack)
    game.racks[1 - view.player] = unseen[:view.opponent_rack_size]
    game.bag = unseen[view.opponent_rack_size:]
    game.scores = list(view.scores)
    game.turn = int(view.player)
    game.consecutive_zeros = int(view.consecutive_zeros)
    game.assert_tile_invariant()
    return game


def continue_static(game: Game, lex) -> None:
    for _ in range(181):
        if game.over:
            return
        ranked = native_topk_static_equity(game.board, game.racks[game.turn], lex, k=1)
        if ranked:
            move = ranked[0][1]
        else:
            exchanges = generate_exchanges(game.racks[game.turn], len(game.bag))
            move = exchanges[0] if exchanges else pass_move()
        game.apply(move)
    raise RuntimeError("M1446 terminal continuation exceeded 181 plies")


def mp_spread(game: Game, actor: int) -> tuple[float, int]:
    margin = int(game.scores[actor] - game.scores[1 - actor])
    return (1.0 if margin > 0 else 0.5 if margin == 0 else 0.0), margin


def bootstrap(values: list[float]) -> list[float]:
    rng = random.Random(BOOT_SEED)
    draws = sorted(statistics.fmean(values[rng.randrange(len(values))] for _ in values)
                   for _ in range(20_000))
    return [draws[499], draws[19_499]]


def smoke_terminal_replay(record: dict, lex) -> dict:
    checked = 0
    for root in record["roots"]:
        view = deserialize_view(root["public_view"], lex)
        seed = int(digest(f"M1446-smoke-world|{root['seed']}|{root['turn']}")[:16], 16)
        base = root_world(view, seed, lex)
        for action in root["unique_actions"]:
            game = copy.deepcopy(base)
            game.apply(move_from_record(action["move"]))
            continue_static(game, lex)
            if not game.over:
                raise RuntimeError("M1446 smoke branch did not terminate")
            checked += 1
    return {"roots": len(record["roots"]), "terminal_branches_replayed": checked,
            "public_unseen_conservation": True, "shared_world_per_root": True}


def run_confirm(lex) -> None:
    verify()
    if not LOCK.is_file() or PROGRESS.exists() or RESULT.exists():
        raise RuntimeError("M1446 action lock missing or terminal outputs already exist")
    if not ACTION_FREEZE.is_file():
        raise RuntimeError("M1446 action-lock hash freeze is missing")
    action_freeze = json.loads(ACTION_FREEZE.read_text(encoding="utf-8"))
    if (action_freeze.get("action_lock_sha256") != sha_bytes(LOCK)
            or action_freeze.get("source_freeze_sha256") != sha_bytes(FREEZE)):
        raise RuntimeError("M1446 action lock or source freeze changed after action stage")
    lock = json.loads(LOCK.read_text(encoding="utf-8"))
    if lock["summary"]["activation_gate"] is not True or lock["stage"] != "actions_locked":
        raise RuntimeError("M1446 action-support/clock gate failed")
    if len(lock["roots"]) != PER_PHASE * 2:
        raise RuntimeError("M1446 root lock count mismatch")
    all_root = []
    selected_counts = {p: 0 for p in POLICY_ORDER}
    outcomes = {"portfolio": [0, 0, 0], "champion": [0, 0, 0]}
    progress = PROGRESS.open("x", encoding="utf-8", newline="\n")
    start = time.perf_counter()
    try:
        for ri, root in enumerate(lock["roots"]):
            view = deserialize_view(root["public_view"], lex)
            by_action = {a["action_hash"]: a for a in root["unique_actions"]}
            champion_hash = root["policies"]["champion_d1"]["action_hash"]
            values: dict[str, list[tuple[float, int]]] = {key: [] for key in by_action}
            for wi in range(WORLDS):
                world_seed = int(digest(f"M1446-world|{root['seed']}|{root['turn']}|{wi}")[:16], 16)
                base_game = root_world(view, world_seed, lex)
                for key, action in by_action.items():
                    game = copy.deepcopy(base_game)
                    game.apply(move_from_record(action["move"]))
                    continue_static(game, lex)
                    value = mp_spread(game, int(view.player))
                    values[key].append(value)
                    progress.write(json.dumps({"root": ri, "seed": root["seed"], "world": wi,
                                               "action_hash": key, "mp": value[0], "spread": value[1]},
                                              separators=(",", ":")) + "\n")
                progress.flush()
            discovery = {key: statistics.fmean(v[0] for v in vals[:DISCOVERY_N])
                         for key, vals in values.items()}
            pref = {}
            for i, policy in enumerate(POLICY_ORDER):
                key = root["policies"][policy]["action_hash"]
                pref[key] = max(pref.get(key, 0), len(POLICY_ORDER) - i)
            selected_hash = max(discovery, key=lambda key: (discovery[key], pref.get(key, 0)))
            selected_policy = next((p for p in POLICY_ORDER
                                    if root["policies"][p]["action_hash"] == selected_hash), "multiple")
            selected_counts[selected_policy] = selected_counts.get(selected_policy, 0) + 1
            hold_c = values[champion_hash][DISCOVERY_N:]
            hold_p = values[selected_hash][DISCOVERY_N:]
            root_delta = statistics.fmean(a[0] - b[0] for a, b in zip(hold_p, hold_c))
            root_spread = statistics.fmean(a[1] - b[1] for a, b in zip(hold_p, hold_c))
            for item in hold_p:
                outcomes["portfolio"][0 if item[0] == 1.0 else 1 if item[0] == 0.5 else 2] += 1
            for item in hold_c:
                outcomes["champion"][0 if item[0] == 1.0 else 1 if item[0] == 0.5 else 2] += 1
            all_root.append({"seed": root["seed"], "phase": root["phase"],
                             "selected_policy": selected_policy, "selected_action_hash": selected_hash,
                             "champion_action_hash": champion_hash,
                             "selected_distinct_from_champion": selected_hash != champion_hash,
                             "discovery_mp": discovery[selected_hash],
                             "holdout_mp_delta": root_delta, "holdout_spread_delta": root_spread,
                             "action_holdout_mp_delta": {
                                 key: statistics.fmean(a[0] - b[0] for a, b in zip(vals[DISCOVERY_N:], hold_c))
                                 for key, vals in values.items()}})
    finally:
        progress.close()
    mp = [r["holdout_mp_delta"] for r in all_root]
    spread = [r["holdout_spread_delta"] for r in all_root]
    mean_mp, ci_mp = statistics.fmean(mp), bootstrap(mp)
    result = {"experiment": "M1446", "stage": "terminal_screen_complete",
              "roots": len(all_root), "worlds_per_action": WORLDS,
              "discovery_worlds": DISCOVERY_N, "holdout_worlds": HOLDOUT_N,
              "portfolio_mean_holdout_mp_delta": mean_mp, "portfolio_ci95_root_bootstrap": ci_mp,
              "portfolio_mean_holdout_spread_delta": statistics.fmean(spread),
              "spread_ci95_root_bootstrap": bootstrap(spread),
              "portfolio_wdl_holdout": outcomes["portfolio"],
              "champion_wdl_holdout": outcomes["champion"],
              "selected_policy_counts": selected_counts,
              "selected_action_changed_roots": sum(r["selected_distinct_from_champion"] for r in all_root),
              "root_details": all_root, "elapsed_seconds": time.perf_counter() - start,
              "advance": mean_mp >= 0.03 and ci_mp[0] > 0,
              "strength_inference_permitted": False}
    RESULT.write_text(json.dumps(result, indent=2, allow_nan=False) + "\n", encoding="utf-8")
    print(json.dumps({k: v for k, v in result.items() if k != "root_details"}, sort_keys=True))


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--mode", required=True, choices=("freeze", "smoke", "actions", "confirm"))
    mode = parser.parse_args().mode
    if mode == "freeze":
        freeze()
        return 0
    lex = get_cached_lexicon(str(default_lexicon_path()))
    if mode == "smoke":
        run_actions(lex, smoke=True)
    elif mode == "actions":
        run_actions(lex, smoke=False)
    else:
        run_confirm(lex)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
