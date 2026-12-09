"""Diagnostic-only M951 first-call generate_plays_best profile.

Reuses the same 20 control traces and mid-bag public-turn selection as
mitsake/scripts/profile_m951_rollout_stages.py. Diagnostic RNG seed is 0.
Does not inspect game outcomes, reserve official seeds, or change native code.
"""

from __future__ import annotations

import json
import os
import statistics
import sys
import traceback
from pathlib import Path

PACKAGE = Path(__file__).resolve().parents[3] / "mitsake"
sys.path.insert(0, str(PACKAGE))

from scrabble_engine.agents import SearchAgent
from scrabble_engine.lexicon import get_cached_lexicon
from scripts.m312_posterior_phase_audit import _view

OUT_JSONL = Path(__file__).with_name("2026-12-07-m951-movegen-call-profile.jsonl")
OUT_MD = Path(__file__).with_name("2026-12-07-m951-movegen-call-profile.md")
DIAGNOSTIC_SEED = 0
REPEATS = 3
REPLY_SITE = "depth2_trial_value opponent ply generate_plays_best"
OWN_SITE = "depth2_trial_value ply-1 own-response generate_plays_best"
REQUIRED_APIS = (
    "arm_depth2_first_reply_best_play_profile",
    "last_depth2_first_reply_best_play_profile",
    "arm_depth2_first_own_response_best_play_profile",
    "last_depth2_first_own_response_best_play_profile",
)
TIMING_KEYS = (
    "total_elapsed_ns",
    "walk_elapsed_ns",
    "dedup_key_construct_lookup_insert_ns",
    "placement_scored_play_ns",
    "remaining_traversal_ns",
    "walk_node_visits",
)
PUBLIC_KEYS = (
    "player",
    "search_seat",
    "turn_index",
    "bag_count_before",
    "public_view_before",
    "board_before",
    "acting_rack_before",
    "rack_sizes_before",
    "scores_before",
    "seed",
)


def _public_row(raw: dict) -> dict:
    row = {key: raw[key] for key in PUBLIC_KEYS}
    row["consecutive_zeros_before"] = row["public_view_before"]["consecutive_zeros"]
    return row


def _timing_payload(profile: dict, expected_site: str, stage: str) -> dict:
    if profile is None:
        raise RuntimeError(f"missing {stage} capture")
    site = profile.get("capture_site")
    if site != expected_site:
        raise RuntimeError(
            f"{stage} capture_site mismatch: got {site!r}, expected {expected_site!r}"
        )
    if "count" not in profile:
        raise RuntimeError(f"{stage} capture missing count")
    count = int(profile["count"])
    best = profile.get("best")
    if best is not None:
        if not isinstance(best, (list, tuple)) or len(best) < 1:
            raise RuntimeError(f"{stage} capture best is not a profiled tuple")
        captured_count = int(best[-1])
        if captured_count != count:
            raise RuntimeError(
                f"{stage} best/count parity fail: best[-1]={captured_count} count={count}"
            )
    missing = [key for key in TIMING_KEYS if key not in profile]
    if missing:
        raise RuntimeError(f"{stage} capture missing timing fields: {missing}")
    return {
        "stage": stage,
        "capture_site": site,
        "count": count,
        "best_present": best is not None,
        "best_count_parity": True,
        **{key: int(profile[key]) for key in TIMING_KEYS},
    }


def _agent() -> SearchAgent:
    return SearchAgent(
        seed=DIAGNOSTIC_SEED,
        candidates=12,
        trials=8,
        rollout_depth=2,
        rollout_depth_ms_cap=6000,
        candidate_pool="equity_score_union",
        depth2_inner_eval="score",
    )


def _write_md(records: list[dict], failure: str | None) -> None:
    samples = []
    for rec in records:
        if rec.get("status") != "ok":
            continue
        samples.extend(rec["samples"])
    lines = [
        "---",
        "title: M-951 diagnostic first-call generate_plays_best profile",
        "audience: agent",
        "agent_load: default",
        "date: 2026-12-07",
        "---",
        "",
        "# 2026-12-07 M-951 movegen call profile",
        "",
        "## Scope",
        "",
        "Diagnostic-only extension of the local M951 production-stage profile. "
        "Same 20 `M-951/data/*/independent_sampling/turns.jsonl` control traces "
        "and the same one eligible mid-bag public decision per trace as "
        "`mitsake/scripts/profile_m951_rollout_stages.py`. Only predecision "
        "position/rack and public bag/unseen fields were used. SearchAgent RNG "
        "seed is the fixed diagnostic value **0**, not archived game seeds. "
        "No engine/native/test/frozen M951/M959 edits. No games, benchmarks, "
        "pytest, or official seed reservation.",
        "",
        "Per position: one unprofiled warmup `choose`, then three recorded "
        "`choose` calls. Both native one-shot arms were set before each recorded "
        "call; captures came from `last_depth2_first_reply_best_play_profile` "
        "and `last_depth2_first_own_response_best_play_profile`. Best/count "
        "parity used the profiled capture only (no extra `best_play` replay).",
        "",
        f"Raw JSONL: `{OUT_JSONL.name}` (UTF-8).",
        "",
        "## Cap / capture status",
        "",
    ]
    if failure:
        lines.append(f"- **FAIL closed:** `{failure}`")
        lines.append(f"- Completed position records before failure: **{len(records)}**.")
    else:
        lines.append(
            f"- Recorded samples: **{len(records)} positions × {REPEATS} = {len(samples)}**."
        )
        lines.append("- `cap_hit` false on all recorded samples (script fail-closes on cap).")
        lines.append(
            "- Both stage captures present on all recorded samples, with matching `capture_site`."
        )
        lines.append("- Profiled best/count parity held on all recorded captures.")
    lines.extend(["", "## Timing (recorded samples)", ""])
    if not samples:
        lines.append("No recorded samples.")
    else:
        lines.append("| stage | clock | min | median | mean | max |")
        lines.append("| --- | --- | ---: | ---: | ---: | ---: |")
        for stage in ("opponent_reply", "own_response"):
            for key in TIMING_KEYS:
                values = [int(sample[stage][key]) for sample in samples]
                lines.append(
                    f"| `{stage}` | `{key}` | {min(values)} | "
                    f"{statistics.median(values):.1f} | {statistics.mean(values):.1f} | "
                    f"{max(values)} |"
                )
        lines.append("")
        lines.append("Values are nanoseconds except `walk_node_visits` (visit count).")
    lines.extend(
        [
            "",
            "## Limitations",
            "",
            "Warm local mid-bag replays on one public turn per control trace. "
            "The first opponent-reply and first own-response `generate_plays_best` "
            "in each recorded search run through `generate_plays_best_profiled`; "
            "later inner calls stay on the ordinary path. Instrumentation perturbs "
            "those two calls. Not a game, not paired court, not Macondo, not a "
            "keep/revert or promotion result. Do not infer strength, move quality, "
            "or production thinking-time. Cold trie ensure is outside the recorded "
            "samples. Diagnostic seed 0 is not an official benchmark seed.",
            "",
        ]
    )
    OUT_MD.write_text("\n".join(lines) + "\n", encoding="utf-8")


def main() -> int:
    records: list[dict] = []
    failure: str | None = None
    OUT_JSONL.write_text("", encoding="utf-8")

    def persist(obj: dict) -> None:
        with OUT_JSONL.open("a", encoding="utf-8", newline="\n") as handle:
            handle.write(json.dumps(obj, ensure_ascii=False) + "\n")
            handle.flush()

    try:
        if os.environ.get("SCRABBLE_ENGINE") != "rust":
            raise RuntimeError("Set SCRABBLE_ENGINE=rust before running the profile")
        import scrabble_native

        missing = [name for name in REQUIRED_APIS if not hasattr(scrabble_native, name)]
        if missing:
            raise RuntimeError(f"native API unavailable: {missing}")

        experiment = PACKAGE.parent / "ai-vault-scrabble/AI_Vault/experiments/M-951"
        paths = sorted(experiment.glob("data/*/independent_sampling/turns.jsonl"))
        if len(paths) != 20:
            raise ValueError(f"Expected 20 completed control traces, got {len(paths)}")

        lexicon = get_cached_lexicon(PACKAGE / "lexicons/nwl23.txt")
        for path in paths:
            turns = [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines()]
            eligible = [
                raw
                for raw in turns
                if raw["player"] == raw["search_seat"]
                and raw["turn_index"] > 0
                and raw["bag_count_before"] >= 7
            ]
            row = _public_row(eligible[len(eligible) // 2])
            view = _view(row, lexicon)
            agent = _agent()
            agent.rng.seed(DIAGNOSTIC_SEED)
            agent.choose(view)
            samples = []
            for sample_index in range(REPEATS):
                agent.rng.seed(DIAGNOSTIC_SEED)
                scrabble_native.arm_depth2_first_reply_best_play_profile()
                scrabble_native.arm_depth2_first_own_response_best_play_profile()
                agent.choose(view)
                stats = agent.last_stats
                if stats is None:
                    raise RuntimeError(f"no last_stats on seed {row['seed']} sample {sample_index}")
                if bool(stats.depth2_cap_hit):
                    raise RuntimeError(
                        f"diagnostic search cap_hit on seed {row['seed']} sample {sample_index}"
                    )
                reply = _timing_payload(
                    scrabble_native.last_depth2_first_reply_best_play_profile(),
                    REPLY_SITE,
                    "opponent_reply",
                )
                own = _timing_payload(
                    scrabble_native.last_depth2_first_own_response_best_play_profile(),
                    OWN_SITE,
                    "own_response",
                )
                samples.append(
                    {
                        "sample_index": sample_index,
                        "cap_hit": False,
                        "opponent_reply": reply,
                        "own_response": own,
                    }
                )
            rec = {
                "status": "ok",
                "trace_seed": row["seed"],
                "turn": row["turn_index"],
                "diagnostic_rng_seed": DIAGNOSTIC_SEED,
                "samples": samples,
            }
            records.append(rec)
            persist(rec)
    except Exception as exc:
        failure = f"{type(exc).__name__}: {exc}"
        fail_rec = {
            "status": "FAIL",
            "error": failure,
            "traceback": traceback.format_exc(),
            "completed_positions": len(records),
        }
        persist(fail_rec)
        _write_md(records, failure)
        print(failure, file=sys.stderr)
        return 1

    _write_md(records, None)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
