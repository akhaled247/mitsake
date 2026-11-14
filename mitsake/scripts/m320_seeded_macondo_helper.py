from __future__ import annotations

import argparse
import hashlib
import json
import math
import os
import random
import subprocess
import tempfile
import time
from collections import Counter
from pathlib import Path

from scrabble_engine.game import Game
from scrabble_engine.lexicon import default_lexicon_path, get_cached_lexicon
from scrabble_engine.macondo_cgp import game_to_cgp
from scrabble_engine.macondo_client import macondo_bot_play
from scrabble_engine.moves import generate_plays, pass_move


def sha_seed(label: str) -> bytes:
    return hashlib.sha256(label.encode("utf-8")).digest()


def direct_helper(cgp: str, helper: Path, data_dir: Path, seed: bytes | None, timeout: float, sim_threads: int | None = None) -> tuple[str, float]:
    with tempfile.NamedTemporaryFile("w", suffix=".cgp", delete=False, encoding="utf-8") as handle:
        handle.write(cgp)
        cgp_path = handle.name
    env = os.environ.copy()
    env["CGP_FILE"] = cgp_path
    env["MACONDO_BOT_CODE"] = "SIMMING_BOT"
    env["MACONDO_DIR"] = str(data_dir)
    env["MACONDO_BOT_TIMEOUT_SEC"] = str(int(timeout))
    env.pop("MACONDO_BOT_SEED", None)
    if seed is not None:
        env["MACONDO_BOT_SEED"] = seed.hex()
    if sim_threads is not None:
        env["MACONDO_BOT_SIM_THREADS"] = str(sim_threads)
    started = time.perf_counter()
    try:
        proc = subprocess.run([str(helper)], cwd=data_dir, env=env, capture_output=True, text=True, timeout=timeout + 5)
    finally:
        Path(cgp_path).unlink(missing_ok=True)
    elapsed = time.perf_counter() - started
    if proc.returncode:
        raise RuntimeError(proc.stderr[-2000:] or f"helper exit {proc.returncode}")
    line = next((row.strip() for row in proc.stdout.splitlines() if row.strip().startswith("PLAY:")), None)
    if line is None:
        raise RuntimeError(f"missing PLAY output: {proc.stdout[-1000:]} {proc.stderr[-1000:]}")
    return line.removeprefix("PLAY: "), elapsed


def make_positions(root: Path, opening_cgp: str) -> list[dict]:
    lex = get_cached_lexicon(default_lexicon_path())
    game = Game.new(lex, seed=3202026)
    targets = [6, 12, 18, 23]
    captured: dict[int, str] = {}
    while len(captured) < len(targets) and not game.over:
        if len(game.history) in targets:
            captured[len(game.history)] = game_to_cgp(game, on_turn=game.turn, lexicon="NWL23", hide_opponent_rack=True)
        plays = generate_plays(game.board, game.racks[game.turn], lex)
        game.apply(plays[0] if plays else pass_move())
    rows = [{"position_id": "opening_m318", "cgp": opening_cgp}]
    for turn in targets:
        if turn not in captured:
            raise RuntimeError(f"could not generate legal position at turn {turn}")
        rows.append({"position_id": f"generated_turn_{turn}", "cgp": captured[turn]})
    for row in rows:
        row["cgp_sha256"] = hashlib.sha256(row["cgp"].encode()).hexdigest()
    return rows


def entropy(counts: Counter[str]) -> float:
    n = sum(counts.values())
    if not n:
        return 0.0
    return -sum((v / n) * math.log2(v / n) for v in counts.values() if v)


def tv_distance(a: Counter[str], b: Counter[str]) -> float:
    na, nb = sum(a.values()), sum(b.values())
    actions = set(a) | set(b)
    return 0.5 * sum(abs(a[x] / na - b[x] / nb) for x in actions)


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--calls-per-arm-position", type=int, default=100)
    parser.add_argument("--timeout", type=float, default=20.0)
    parser.add_argument("--json-out", type=Path, required=True)
    args = parser.parse_args()
    root = Path(__file__).resolve().parents[2]
    data_dir = root / ".tools" / "macondo-v0.13.8"
    baseline = root / ".tools" / "macondo-cgp-bot.exe"
    seeded = root / ".tools" / "macondo-cgp-bot-seeded.exe"
    if args.calls_per_arm_position < 20 or not baseline.is_file() or not seeded.is_file():
        raise SystemExit("invalid sample count or helper binary missing")
    old_artifact = json.loads((root / "ai-vault-scrabble/AI_Vault/experiments/M-318_identical_snapshot_diagnostic.json").read_text(encoding="utf-8"))
    positions = make_positions(root, old_artifact["cgp"])
    out = args.json_out.resolve()
    out.parent.mkdir(parents=True, exist_ok=True)
    if out.exists():
        result = json.loads(out.read_text(encoding="utf-8"))
        if result.get("calls_per_arm_position") != args.calls_per_arm_position or [x["cgp_sha256"] for x in result.get("positions", [])] != [x["cgp_sha256"] for x in positions]:
            raise SystemExit("existing artifact does not match frozen M-320 procedure/positions")
        old_failures = result.pop("failures", [])
        result.setdefault("attempt_history", []).extend(old_failures)
        result["failures"] = []
        result["resume_note"] = "Resumed after fixing wall-clock vs cumulative per-arm bound accounting; prior completed position blocks were retained without rerun."
    else:
        result = {
            "experiment": "M-320", "seed_protocol": "SHA256(M320-action-seed-v1:<position-index>:<draw-index>)",
            "calls_per_arm_position": args.calls_per_arm_position, "positions": positions,
            "baseline_binary_sha256": hashlib.sha256(baseline.read_bytes()).hexdigest(),
            "seeded_binary_sha256": hashlib.sha256(seeded.read_bytes()).hexdigest(),
            "same_seed_repeat": {}, "distinct_seed_check": {}, "distribution": [], "failures": [],
        }
    def checkpoint() -> None:
        out.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")

    old_artifact_times = old_artifact.get("elapsed_seconds", [])
    conservative_opening_call_seconds = max(old_artifact_times, default=2.0)
    cumulative_seconds = {
        "baseline": sum(sum(row.get("baseline_elapsed_seconds", [])) for row in result.get("distribution", [])),
        "seeded": sum(sum(row.get("seeded_elapsed_seconds", [])) for row in result.get("distribution", []))
            + conservative_opening_call_seconds * (len(result.get("same_seed_repeat", {}).get("moves", [])) + len(result.get("distinct_seed_check", {}).get("moves", []))),
    }
    try:
        cgp = positions[0]["cgp"]
        repeat_seed = sha_seed("M320-repeat-same-seed-v1")
        if not result.get("same_seed_repeat", {}).get("moves"):
            repeat_moves, repeat_times = [], []
            for _ in range(20):
                move, elapsed = direct_helper(cgp, seeded, data_dir, repeat_seed, args.timeout)
                repeat_moves.append(move); repeat_times.append(elapsed)
            cumulative_seconds["seeded"] += sum(repeat_times)
            result["same_seed_repeat"] = {"seed_hex": repeat_seed.hex(), "moves": repeat_moves, "elapsed_seconds": repeat_times, "distinct_moves": len(set(repeat_moves))}
        distinct_seed_data = result.get("distinct_seed_check", {})
        if len(distinct_seed_data.get("moves", [])) < 100:
            distinct, distinct_times = [], []
            for i in range(len(distinct_seed_data.get("moves", [])), 100):
                move, elapsed = direct_helper(cgp, seeded, data_dir, sha_seed(f"M320-distinct-seed-v1:{i}"), args.timeout)
                distinct.append(move); distinct_times.append(elapsed)
            distinct = distinct_seed_data.get("moves", []) + distinct
            cumulative_seconds["seeded"] += sum(distinct_times)
            result["distinct_seed_check"] = {"moves": distinct, "move_counts": dict(sorted(Counter(distinct).items())), "distinct_moves": len(set(distinct)), "elapsed_seconds": distinct_seed_data.get("elapsed_seconds", []) + distinct_times}
        checkpoint()
        completed = {row["position_id"] for row in result.get("distribution", [])}
        for pos_index, row in enumerate(positions):
            if row["position_id"] in completed:
                continue
            in_progress = result.get("in_progress", {})
            if in_progress.get("position_id") == row["position_id"]:
                base_moves = in_progress.get("baseline_moves", [])
                treat_moves = in_progress.get("seeded_moves", [])
                base_times = in_progress.get("baseline_elapsed_seconds", [])
                treat_times = in_progress.get("seeded_elapsed_seconds", [])
            else:
                base_moves, treat_moves, base_times, treat_times = [], [], [], []
            start_draw = min(len(base_moves), len(treat_moves))
            base_moves, treat_moves = base_moves[:start_draw], treat_moves[:start_draw]
            base_times, treat_times = base_times[:start_draw], treat_times[:start_draw]
            for draw_index in range(start_draw, args.calls_per_arm_position):
                seed = sha_seed(f"M320-action-seed-v1:{pos_index}:{100+draw_index}")
                arms = ((seeded, seed), (baseline, None)) if pos_index % 2 == 0 else ((baseline, None), (seeded, seed))
                for helper, use_seed in arms:
                    arm_name = "baseline" if helper == baseline else "seeded"
                    if cumulative_seconds[arm_name] > 1800:
                        raise TimeoutError(f"M-320 {arm_name} cumulative helper time exceeded 30-minute bound")
                    move, seconds = direct_helper(row["cgp"], helper, data_dir, use_seed, args.timeout)
                    cumulative_seconds[arm_name] += seconds
                    if helper == baseline:
                        base_moves.append(move); base_times.append(seconds)
                    else:
                        treat_moves.append(move); treat_times.append(seconds)
                if draw_index % 10 == 9:
                    result["in_progress"] = {"position_id": row["position_id"], "baseline_moves": base_moves, "seeded_moves": treat_moves, "baseline_elapsed_seconds": base_times, "seeded_elapsed_seconds": treat_times, "arm_elapsed_seconds": cumulative_seconds}
                    checkpoint()
            base_counts, treat_counts = Counter(base_moves), Counter(treat_moves)
            result["distribution"].append({
                "position_id": row["position_id"], "baseline_moves": base_moves, "seeded_moves": treat_moves,
                "baseline_counts": dict(sorted(base_counts.items())), "seeded_counts": dict(sorted(treat_counts.items())),
                "baseline_entropy_bits": entropy(base_counts), "seeded_entropy_bits": entropy(treat_counts),
                "entropy_delta_seeded_minus_baseline": entropy(treat_counts)-entropy(base_counts),
                "total_variation_distance": tv_distance(base_counts,treat_counts),
                "baseline_elapsed_seconds": base_times, "seeded_elapsed_seconds": treat_times,
            })
            result.pop("in_progress", None)
            checkpoint()
        rng = random.Random(3203200)
        boot = []
        for _ in range(2000):
            sampled_base: Counter[str] = Counter()
            sampled_treat: Counter[str] = Counter()
            for row in result["distribution"]:
                base_pool = row["baseline_moves"]
                treat_pool = row["seeded_moves"]
                for _ in base_pool:
                    sampled_base[rng.choice(base_pool)] += 1
                    sampled_treat[rng.choice(treat_pool)] += 1
            boot.append(entropy(sampled_treat) - entropy(sampled_base))
        boot.sort()
        result["distribution_summary"] = {
            "total_variation_by_position": [x["total_variation_distance"] for x in result["distribution"]],
            "positions_with_tv_above_0_15": sum(x["total_variation_distance"] > 0.15 for x in result["distribution"]),
            "pooled_entropy_delta_bits": entropy(Counter(move for row in result["distribution"] for move in row["seeded_moves"])) - entropy(Counter(move for row in result["distribution"] for move in row["baseline_moves"])),
            "position_stratified_bootstrap_entropy_delta_95ci": [boot[int(0.025*len(boot))], boot[int(0.975*len(boot))-1]],
            "bootstrap_replicates": len(boot),
        }
    except Exception as exc:
        result["failures"].append(f"{type(exc).__name__}: {exc}")
        checkpoint()
        raise
    checkpoint()
    summary = {"experiment": "M-320", "same_seed_repeat_distinct": result["same_seed_repeat"]["distinct_moves"], "distinct_seed_distinct": result["distinct_seed_check"]["distinct_moves"], "position_tv": [round(x["total_variation_distance"], 4) for x in result["distribution"]], "artifact": str(out)}
    print(json.dumps(summary, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

