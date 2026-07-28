#!/usr/bin/env bash
set -euo pipefail

REPO="${CODEX_SKILLS_REPO:-Yu952705/protein_design_skill}"
BRANCH="${CODEX_SKILLS_BRANCH:-main}"

if [[ -z "$REPO" || "$REPO" == "__REPOSITORY_FULL_NAME__" ]]; then
  echo "Set CODEX_SKILLS_REPO=owner/repo before running this bootstrap script." >&2
  exit 1
fi

tmp_dir="$(mktemp -d)"
zip_path="$tmp_dir/repo.zip"
cleanup() {
  rm -rf "$tmp_dir"
}
trap cleanup EXIT

curl -fsSL "https://github.com/$REPO/archive/refs/heads/$BRANCH.zip" -o "$zip_path"
unzip -q "$zip_path" -d "$tmp_dir"
repo_dir="$(find "$tmp_dir" -mindepth 1 -maxdepth 1 -type d | head -n 1)"

bash "$repo_dir/install.sh" --force
