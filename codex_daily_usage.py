import argparse
import csv
import json
import os
from collections import defaultdict
from datetime import datetime
from pathlib import Path


def iter_records(root: Path):
    for path in sorted(root.rglob("*.jsonl")):
        session_model = "unknown"
        try:
            with path.open(encoding="utf-8") as source:
                for line_number, line in enumerate(source, 1):
                    try:
                        row = json.loads(line)
                    except json.JSONDecodeError:
                        continue
                    if row.get("type") == "session_meta":
                        payload = row.get("payload", {})
                        session_model = payload.get("model", payload.get("model_provider", "unknown"))
                    if row.get("type") != "token_usage_record":
                        continue
                    payload = row.get("payload", {})
                    usage = payload.get("usage") or payload.get("turn_token_usage") or {}
                    if not usage:
                        continue
                    model = payload.get("model") or session_model
                    yield row.get("timestamp", ""), model, usage, str(path), line_number
        except OSError:
            continue


def main():
    parser = argparse.ArgumentParser(description="Export daily Codex session token usage as JSON and CSV.")
    parser.add_argument("--sessions", type=Path, default=Path.home() / ".codex" / "sessions")
    parser.add_argument("--out", type=Path, default=Path("codex_usage_report"))
    args = parser.parse_args()

    totals = defaultdict(lambda: defaultdict(int))
    records = 0
    for timestamp, model, usage, _, _ in iter_records(args.sessions):
        try:
            day = datetime.fromisoformat(timestamp.replace("Z", "+00:00")).astimezone().date().isoformat()
        except (ValueError, TypeError):
            continue
        key = (day, model)
        for field in ("input_tokens", "cached_input_tokens", "cache_write_input_tokens", "output_tokens", "reasoning_output_tokens", "total_tokens"):
            totals[key][field] += int(usage.get(field, 0) or 0)
        records += 1

    args.out.mkdir(parents=True, exist_ok=True)
    rows = []
    for (day, model), counts in sorted(totals.items()):
        rows.append({"date_local": day, "model": model, **counts})
    report = {
        "source": str(args.sessions),
        "records_counted": records,
        "unit": "tokens",
        "note": "Local session token totals are not official ChatGPT Plus credit totals or usage-limit percentages.",
        "daily_by_model": rows,
    }
    (args.out / "daily_usage.json").write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    columns = ["date_local", "model", "input_tokens", "cached_input_tokens", "cache_write_input_tokens", "output_tokens", "reasoning_output_tokens", "total_tokens"]
    with (args.out / "daily_usage.csv").open("w", newline="", encoding="utf-8") as target:
        writer = csv.DictWriter(target, fieldnames=columns)
        writer.writeheader()
        writer.writerows(rows)
    print(f"Counted {records} token records. Wrote {args.out / 'daily_usage.json'} and {args.out / 'daily_usage.csv'}")
    print("Amounts are tokens, not official Plus-plan credits or limit percentages.")


if __name__ == "__main__":
    main()
