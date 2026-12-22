#!/usr/bin/env bash
# Installs the pinned Ollama release on Linux or WSL2 (x86-64) after checking its SHA-256 sum.
# Use: models/install-ollama.sh [target directory]   (default: ~/.local)
set -euo pipefail

here="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
version="$(cat "$here/ollama.version")"
target="${1:-$HOME/.local}"
sha256=48dae470e2cf4a5d42d36dcf8a9364facef4bd277bf2a7a5e7518a9991d4ef99
archive=ollama-linux-amd64.tar.zst

if [ "$(uname -sm)" != "Linux x86_64" ]; then
  echo "This script supports Linux x86-64 only. See https://github.com/ollama/ollama/releases/tag/v$version" >&2
  exit 1
fi
command -v zstd > /dev/null || { echo "Install zstd first: sudo apt-get install zstd" >&2; exit 1; }

work="$(mktemp -d)"
trap 'rm -rf "$work"' EXIT
curl -fsSL -o "$work/$archive" "https://github.com/ollama/ollama/releases/download/v$version/$archive"
echo "$sha256  $work/$archive" | sha256sum --check --quiet
mkdir -p "$target"
tar --zstd -xf "$work/$archive" -C "$target"
echo "Installed Ollama $version in $target/bin"
