"""M1292: complete-game midgame policy substitution against fixed Macondo."""
from __future__ import annotations

import hashlib
import json
import os
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REPO = ROOT.parent
EXP = REPO / "ai-vault-scrabble" / "AI_Vault" / "experiments"
SEED_BASE = 20302907
CLUSTERS = 8
DEADLINE_MS = 2000.0
PHASE_MIN_BAG = 14
PHASE_MAX_BAG = 35
TEACHER = "macondo-zig-auto"
OPPONENT = "macondo-zig-auto"
MACONDO_DIR = REPO / ".tools" / "macondo-v1.0.8" / "unpacked"
MACONDO_EXE = MACONDO_DIR / "macondo-zig.exe"
LEXICON_PATH = ROOT / "lexicons" / "nwl23.txt"
PREREG = EXP / "M1292_phase_policy_substitution_preregistration.md"
PROGRESS = EXP / "M1292_phase_policy_substitution_progress.jsonl"
RESULT = EXP / "M1292_phase_policy_substitution.json"
AUDIT = EXP / "M1292_phase_policy_substitution_audit.json"
FREEZE = EXP / "M1292_phase_policy_substitution_freeze.json"

sys.path.insert(0, str(ROOT))
from scrabble_engine.agents import SearchAgent
from scrabble_engine.game import Game
from scrabble_engine.lexicon import get_cached_lexicon
from scrabble_engine.macondo_cgp import game_to_cgp
from scrabble_engine.macondo_siu import MacondoSiuClient
from scrabble_engine.macondo_move import parse_macondo_play_line
from scrabble_engine.moves import notation
from scrabble_engine.endgame import _utility


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def derive(*parts: object) -> int:
    payload = "M1292:" + ":".join(map(str, parts))
    return int.from_bytes(hashlib.sha256(payload.encode()).digest()[:8], "big")


def move_key(move) -> dict:
    return {"kind": str(move.kind),
            "placements": [[p.row, p.col, p.letter, bool(p.is_blank)] for p in move.placements],
            "exchange": list(move.exchange)}


def freeze() -> int:
    outputs = [PROGRESS, RESULT, AUDIT, FREEZE]
    if any(p.exists() for p in outputs):
        raise SystemExit("M1292 official output already exists")
    seed_row = "| 20302907 | 8 | 20302914 | RESERVED_NOT_INVOKED |"
    if (REPO / "docs/plan/benchmark-seeds.md").read_text(encoding="utf-8-sig").count(seed_row) != 1:
        raise SystemExit("M1292 seed row is not uniquely reserved")
    smoke_audit = json.loads((EXP / "M1292_phase_policy_substitution_smoke_audit.json").read_text(encoding="utf-8-sig"))
    if smoke_audit.get("status") != "PASS_INTEGRITY_OUTCOME_BLIND_AUDIT" or smoke_audit.get("games") != 2:
        raise SystemExit("M1292 matched smoke audit did not pass")
    files = [Path(__file__), Path(__file__).with_name("m1292_phase_policy_substitution_audit.py"),
             PREREG, MACONDO_EXE, LEXICON_PATH, ROOT / "scrabble_engine/macondo_siu.py",
             ROOT / "scrabble_engine/macondo_cgp.py", ROOT / "scrabble_engine/macondo_move.py",
             ROOT / "scrabble_engine/game.py", ROOT / "scrabble_engine/agents.py"]
    record = {"experiment": "M1292", "status": "FROZEN_AFTER_SMOKE_BEFORE_SEED_INVOCATION",
              "seed_block": "20302907-20302914 RESERVED_NOT_INVOKED",
              "smoke_audit_sha256": sha(EXP / "M1292_phase_policy_substitution_smoke_audit.json"),
              "worker_count": 4, "deadline_ms": DEADLINE_MS,
              "files_sha256": {str(p.relative_to(REPO)).replace("\\", "/"): sha(p) for p in files}}
    FREEZE.write_text(json.dumps(record, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"status": record["status"], "files": len(files),
                      "freeze_sha256": sha(FREEZE)}, indent=2))
    return 0


def invoke(game: Game, player: int, client: MacondoSiuClient, *, seed: int) -> tuple[object, float, dict]:
    cgp = game_to_cgp(game, on_turn=player, lexicon="NWL23", hide_opponent_rack=True)
    started = time.perf_counter()
    result = client.search(cgp, mode="auto", movetime_ms=int(DEADLINE_MS), seed=seed,
                           hard_deadline_at=time.perf_counter() + DEADLINE_MS / 1000.0,
                           stop_reserve_ms=20.0, stop_grace_ms=50.0)
    elapsed = (time.perf_counter() - started) * 1000.0
    if elapsed > DEADLINE_MS + 50.0:
        raise RuntimeError(f"Macondo decision exceeded 2050ms: {elapsed:.3f}")
    move = parse_macondo_play_line(game.board, result.bestmove, game.lexicon)
    return move, elapsed, {"seed": seed, "stop_requested": result.stop_requested,
                           "bestmove": result.bestmove, "lines": list(result.lines)}


def play(seed: int, game_index: int, arm: str, lexicon) -> dict:
    game = Game.new(lexicon, seed=seed)
    actor = game_index % 2
    if game_index % 2:
        game.racks[0], game.racks[1] = game.racks[1], game.racks[0]
        game.assert_tile_invariant()
    deal = "|".join(("".join(t.token() for t in game.racks[actor]),
                     "".join(t.token() for t in game.racks[1-actor]),
                     "".join(t.token() for t in game.bag)))
    agent = SearchAgent(seed=derive(seed, game_index, arm), candidates=6, trials=4, rollout_depth=1,
                        total_decision_deadline_ms=DEADLINE_MS, search_cooperative_movegen_deadline=True,
                        search_decision_deadline_reserve_ms=20.0, exact_endgame=True,
                        exact_endgame_tile_threshold=6, candidate_pool="equity",
                        reject_score_sacrifice_override=True)
    siu_client = MacondoSiuClient(MACONDO_EXE, data_path=MACONDO_DIR / "data", lexicon="NWL23",
                                  threads=4, model="macondo-tf", onnx_threads=1)
    times = {"challenger": 0.0, "opponent": 0.0}
    teacher_calls = 0
    turns = []
    while not game.over:
        player = game.turn
        before = game.scores.copy()
        bag_before = len(game.bag)
        if player == actor:
            view = game.public_view(player)
            use_teacher = arm == "hybrid" and PHASE_MIN_BAG <= bag_before <= PHASE_MAX_BAG
            if use_teacher:
                move, elapsed, provenance = invoke(game, player, siu_client,
                                                   seed=derive(seed, game_index, len(turns), "teacher"))
                teacher_calls += 1
            else:
                started = time.perf_counter()
                move = agent.choose(view)
                elapsed = (time.perf_counter() - started) * 1000.0
                provenance = {"bot_code": "MITSAKE_6x4", "metrics": {}}
                if elapsed > DEADLINE_MS + 50.0:
                    raise RuntimeError(f"SearchAgent decision exceeded 2050ms: {elapsed:.3f}")
            times["challenger"] += elapsed
            agent_id = "teacher" if use_teacher else "champion"
        else:
            move, elapsed, provenance = invoke(game, player, siu_client,
                                               seed=derive(seed, game_index, len(turns), "opponent"))
            times["opponent"] += elapsed
            agent_id = OPPONENT
        action = notation(game.board, move)
        structured_move = move_key(move)
        game.apply(move)
        turns.append({"player": player, "agent": agent_id, "bag_before": bag_before,
                      "action": action, "move": structured_move, "elapsed_ms": elapsed,
                      "scores_after": game.scores.copy(),
                      "teacher_provenance": provenance if agent_id == "teacher" else {}})
        if len(turns) > 160:
            raise RuntimeError("game exceeded 160 turns")
    siu_client.close()
    spread = int(_utility(game, actor))
    return {"seed": seed, "game_index": game_index, "arm": arm, "actor_seat": actor,
            "initial_deal_sha256": hashlib.sha256(deal.encode("ascii")).hexdigest(),
            "terminal": True, "end_reason": game.end_reason,
            "spread": spread, "outcome": "W" if spread > 0 else "D" if spread == 0 else "L",
            "match_points": 1.0 if spread > 0 else 0.5 if spread == 0 else 0.0,
            "charged_ms": times, "teacher_calls": teacher_calls,
            "turns": turns}


def run(smoke: bool = False) -> int:
    if not (MACONDO_EXE.is_file() and LEXICON_PATH.is_file()):
        raise SystemExit("pinned Macondo v1.0.8 or NWL23 lexicon missing")
    if not smoke and (not PREREG.is_file() or PROGRESS.exists() or RESULT.exists() or AUDIT.exists()):
        raise SystemExit("M1292 prereg missing or official outputs already exist")
    if not smoke:
        frozen = json.loads(FREEZE.read_text(encoding="utf-8-sig"))
        if frozen.get("status") != "FROZEN_AFTER_SMOKE_BEFORE_SEED_INVOCATION":
            raise SystemExit("M1292 freeze status mismatch")
        for relative, expected in frozen["files_sha256"].items():
            if sha(REPO / relative) != expected:
                raise SystemExit(f"M1292 frozen source changed: {relative}")
        row = "| 20302907 | 8 | 20302914 | INVOKED_RETIRED |"
        seeds = (REPO / "docs/plan/benchmark-seeds.md").read_text(encoding="utf-8-sig")
        if seeds.count(row) != 1:
            raise SystemExit("M1292 seed block is not uniquely invoked-retired")
    lexicon = get_cached_lexicon(str(LEXICON_PATH))
    os.environ["MITSAKE_SEARCH_PARALLEL_WORKERS"] = "4"
    work = [(arm, 0) for arm in ("control", "hybrid")] if smoke else [
        (arm, i) for arm in ("control", "hybrid") for i in range(CLUSTERS * 2)]
    rows = []
    path = EXP / "M1292_phase_policy_substitution_smoke.json" if smoke else RESULT
    progress_path = None if smoke else PROGRESS
    if path.exists() or (progress_path and progress_path.exists()):
        raise SystemExit("M1292 refuses overwrite")
    for arm, index in work:
        seed = 12920001 if smoke else SEED_BASE + index // 2
        row = play(seed, index, arm, lexicon)
        rows.append(row)
        if progress_path:
            progress = {"seed": seed, "game_index": index, "arm": arm,
                        "teacher_calls": row["teacher_calls"],
                        "charged_ms": row["charged_ms"], "turn_count": len(row["turns"])}
            with progress_path.open("a", encoding="utf-8", newline="\n") as f:
                f.write(json.dumps(progress, separators=(",", ":")) + "\n")
        print(json.dumps({"arm": arm, "game": index, "seed": seed,
                          "teacher_calls": row["teacher_calls"],
                          "charged_challenger_ms": round(row["charged_ms"]["challenger"], 1)}, separators=(",", ":")), flush=True)
    payload = {"experiment": "M1292", "status": "SMOKE_COMPLETE" if smoke else "COMPLETE",
               "seed_base": None if smoke else SEED_BASE, "clusters": 1 if smoke else CLUSTERS,
               "teacher": TEACHER, "opponent": OPPONENT,
               "macondo_exe_sha256": sha(MACONDO_EXE),
               "freeze_sha256": None if smoke else sha(FREEZE),
               "lexicon_sha256": sha(LEXICON_PATH), "rows": rows}
    path.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")
    return 0


if __name__ == "__main__":
    if "--freeze" in sys.argv:
        raise SystemExit(freeze())
    raise SystemExit(run("--smoke" in sys.argv))
