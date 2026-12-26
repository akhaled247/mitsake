#!/usr/bin/env bash
# Swappable unattended loop: ./overnight.sh [claude|codex|auto]
# Default: auto (Claude first, failover to Codex on rate/usage limit).
set -uo pipefail

PROMPT='Read AGENTS.md, TASK.md, and RESEARCH_LOG.md. Execute the next single optimization cycle.'
MODE="${1:-auto}"
SLEEP_OK=30
SLEEP_LIMIT=1800

rate_limited() {
  local text="$1"
  printf '%s' "$text" | grep -qiE \
    'rate[[:space:]_-]?limit|usage[[:space:]_-]?limit|overloaded|too many requests|429|quota exceeded|capacity|usage cap|hit your limit'
}

missing_bin() {
  local text="$1"
  local name="$2"
  printf '%s' "$text" | grep -qiE "command not found|not found: ${name}|${name}: not found|No such file"
}

run_claude() {
  claude -p "$PROMPT" --dangerously-skip-permissions --max-turns 35 2>&1
}

run_codex() {
  codex exec --dangerously-bypass-approvals-and-sandbox "$PROMPT" 2>&1
}

echo "overnight.sh mode=${MODE} (Ctrl+C to stop). Loop is idle until you start this script."

while true; do
  case "$MODE" in
    claude)
      echo "=== cycle: claude $(date -Iseconds) ==="
      out="$(run_claude)" || true
      printf '%s\n' "$out"
      if rate_limited "$out"; then
        echo "Claude rate/usage limit. Sleeping ${SLEEP_LIMIT}s."
        sleep "$SLEEP_LIMIT"
      else
        sleep "$SLEEP_OK"
      fi
      ;;
    codex)
      echo "=== cycle: codex $(date -Iseconds) ==="
      out="$(run_codex)" || true
      printf '%s\n' "$out"
      if rate_limited "$out"; then
        echo "Codex rate/usage limit. Sleeping ${SLEEP_LIMIT}s."
        sleep "$SLEEP_LIMIT"
      else
        sleep "$SLEEP_OK"
      fi
      ;;
    auto)
      echo "=== cycle: auto/claude $(date -Iseconds) ==="
      claude_out="$(run_claude)" || true
      printf '%s\n' "$claude_out"
      if rate_limited "$claude_out" || missing_bin "$claude_out" "claude"; then
        echo "Claude unavailable or rate-limited. Failing over to Codex for this cycle."
        echo "=== cycle: auto/codex $(date -Iseconds) ==="
        codex_out="$(run_codex)" || true
        printf '%s\n' "$codex_out"
        if rate_limited "$codex_out"; then
          echo "Both providers limited. Sleeping ${SLEEP_LIMIT}s."
          sleep "$SLEEP_LIMIT"
        else
          sleep "$SLEEP_OK"
        fi
      else
        sleep "$SLEEP_OK"
      fi
      ;;
    *)
      echo "Usage: $0 [claude|codex|auto]" >&2
      exit 1
      ;;
  esac
done
