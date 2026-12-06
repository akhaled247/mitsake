#!/usr/bin/env bash
set -euo pipefail

repo_root=$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)
tool_dir="$repo_root/.tools"
source_dir="$tool_dir/macondo-v0.13.9-context-bound"
output_dir="$tool_dir/macondo-v0.13.9"
go_bin="$tool_dir/go-1.26.1/bin/go"

if [[ ! -x "$go_bin" ]]; then
  go_bin=$(command -v go || true)
fi
if [[ -z "$go_bin" || ! -x "$go_bin" ]]; then
  printf 'Go 1.26.1 is required. Install it or place it at %s\n' "$tool_dir/go-1.26.1/bin/go" >&2
  exit 1
fi
if [[ ! -f "$source_dir/go.mod" || ! -f "$source_dir/cmd/shell/main.go" ]]; then
  printf 'Pinned Macondo source checkout is missing under %s\n' "$source_dir" >&2
  exit 1
fi
if [[ ! "$($go_bin version)" =~ go1\.26\.1 ]]; then
  printf 'Go 1.26.1 is required, found %s\n' "$($go_bin version)" >&2
  exit 1
fi

export GOTOOLCHAIN=local
export GOCACHE="$tool_dir/go-build-cache"
export GOMODCACHE="$tool_dir/go-module-cache"
export GOMAXPROCS="${GOMAXPROCS:-4}"
mkdir -p "$output_dir"
(
  cd "$source_dir"
  "$go_bin" build -trimpath -o "$output_dir/macondo" ./cmd/shell
)
printf 'Built %s\n' "$output_dir/macondo"
