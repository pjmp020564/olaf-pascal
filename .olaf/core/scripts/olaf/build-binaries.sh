#!/usr/bin/env bash
set -euo pipefail

# Builds platform-specific olaf binaries into <repo-root>/.olaf/installs/olaf/<os-arch>/
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$SCRIPT_DIR"

# Find repo root by walking up to .git
find_repo_root() {
  local d="$SCRIPT_DIR"
  while [ "$d" != "/" ] && [ -n "$d" ]; do
    if [ -d "$d/.git" ]; then
      printf '%s' "$d"
      return 0
    fi
    d="$(dirname "$d")"
  done
  return 1
}
REPO_ROOT="$(find_repo_root)"
if [ -z "$REPO_ROOT" ]; then
  echo "Unable to locate repository root (.git not found)" >&2
  exit 1
fi
OUT_ROOT="${REPO_ROOT}/.olaf/installs/olaf"
mkdir -p "$OUT_ROOT"

ldflags=""
if version=$(git describe --tags --dirty --always 2>/dev/null || true); then
    if [[ -n "$version" ]]; then
        ldflags+=" -X main.buildVersion=${version}"
    fi
fi
if commit=$(git rev-parse --short HEAD 2>/dev/null || true); then
    if [[ -n "$commit" ]]; then
        ldflags+=" -X main.buildCommit=${commit}"
    fi
fi
date_str="$(date -u +%Y-%m-%dT%H:%M:%SZ 2>/dev/null || true)"
if [[ -n "$date_str" ]]; then
    ldflags+=" -X main.buildDate=${date_str}"
fi
ldflags="${ldflags# }"

TARGETS=(
  "windows:amd64:.exe"
  "windows:arm64:.exe"
  "darwin:amd64:"
  "darwin:arm64:"
  "linux:amd64:"
  "linux:arm64:"
)

for target in "${TARGETS[@]}"; do
    IFS=":" read -r target_os target_arch target_ext <<< "$target"
    target_dir="${OUT_ROOT}/${target_os}-${target_arch}"
    mkdir -p "$target_dir"
    output_name="olaf${target_ext}"
    output_path="${target_dir}/${output_name}"
    printf 'Building %s/%s -> %s\n' "$target_os" "$target_arch" "$output_path"
    if [[ -n "$ldflags" ]]; then
        GOOS="$target_os" GOARCH="$target_arch" CGO_ENABLED=0 \
            go build -trimpath -ldflags "$ldflags" -o "$output_path" .
    else
        GOOS="$target_os" GOARCH="$target_arch" CGO_ENABLED=0 \
            go build -trimpath -o "${OUT_ROOT}/${target_os}-${target_arch}/olaf${target_ext}" .
    fi
    chmod +x "${OUT_ROOT}/${target_os}-${target_arch}/olaf${target_ext}" 2>/dev/null || true
done

echo "All targets built into ${OUT_ROOT}/<os-arch>/olaf[.exe]"