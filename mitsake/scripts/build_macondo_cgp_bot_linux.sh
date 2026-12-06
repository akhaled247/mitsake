#!/usr/bin/env bash
set -euo pipefail

repo_root=$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)
tool_dir="$repo_root/.tools"
helper_dir="$tool_dir/macondo-cgp-bot-v0.13.9"
macondo_source="$tool_dir/macondo-v0.13.9-context-bound"
go_bin="$tool_dir/go-1.26.1/bin/go"
output="$tool_dir/macondo-cgp-bot-linux"

if [[ ! -x "$go_bin" ]]; then
  go_bin=$(command -v go || true)
fi
if [[ -z "$go_bin" || ! -x "$go_bin" ]]; then
  printf 'Go 1.26.1 is required. Install it or place it at %s\n' "$tool_dir/go-1.26.1/bin/go" >&2
  exit 1
fi
if [[ ! -f "$helper_dir/go.mod" || ! -d "$macondo_source" ]]; then
  printf 'Pinned Macondo helper or source checkout is missing under %s/.tools\n' "$repo_root" >&2
  exit 1
fi
if [[ ! "$("$go_bin" version)" =~ go1\.26\.1 ]]; then
  printf 'Go 1.26.1 is required, found %s\n' "$("$go_bin" version)" >&2
  exit 1
fi

export GOTOOLCHAIN=local
export GOCACHE="$tool_dir/go-build-cache"
export GOMODCACHE="$tool_dir/go-module-cache"

modfile=$(mktemp "$helper_dir/go.linux.XXXXXX.mod")
sumfile="${modfile%.mod}.sum"
cp "$helper_dir/go.mod" "$modfile"
cp "$helper_dir/go.sum" "$sumfile"
trap 'rm -f "$modfile" "$sumfile"' EXIT

(
  cd "$helper_dir"
  "$go_bin" mod edit -modfile="$modfile" \
    -replace="github.com/domino14/macondo=$macondo_source"
  "$go_bin" build -mod=mod -modfile="$modfile" -o "$output" .
)
printf 'Built %s\n' "$output"

