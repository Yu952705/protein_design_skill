#!/usr/bin/env bash
set -euo pipefail

DESTINATION="${CODEX_SKILLS_DIR:-$HOME/.codex/skills}"
FORCE=0
SKILLS=()

while [[ $# -gt 0 ]]; do
  case "$1" in
    --dest)
      DESTINATION="$2"
      shift 2
      ;;
    --skill)
      SKILLS+=("$2")
      shift 2
      ;;
    --force)
      FORCE=1
      shift
      ;;
    -h|--help)
      echo "Usage: ./install.sh [--force] [--dest DIR] [--skill NAME ...]"
      exit 0
      ;;
    *)
      echo "Unknown argument: $1" >&2
      exit 1
      ;;
  esac
done

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
SKILLS_ROOT="$SCRIPT_DIR/skills"

if [[ ! -d "$SKILLS_ROOT" ]]; then
  echo "Cannot find skills directory: $SKILLS_ROOT" >&2
  exit 1
fi

mkdir -p "$DESTINATION"

skill_selected() {
  local name="$1"
  if [[ ${#SKILLS[@]} -eq 0 ]]; then
    return 0
  fi
  local wanted
  for wanted in "${SKILLS[@]}"; do
    [[ "$wanted" == "$name" ]] && return 0
  done
  return 1
}

shopt -s nullglob
installed=0
for skill_dir in "$SKILLS_ROOT"/*; do
  [[ -d "$skill_dir" ]] || continue
  skill_name="$(basename "$skill_dir")"
  skill_selected "$skill_name" || continue

  target="$DESTINATION/$skill_name"
  if [[ -e "$target" && "$FORCE" -ne 1 ]]; then
    echo "Skip existing skill: $skill_name. Use --force to overwrite files."
    continue
  fi

  mkdir -p "$target"
  cp -R "$skill_dir"/. "$target"/
  echo "Installed: $skill_name"
  installed=$((installed + 1))
done

if [[ ${#SKILLS[@]} -gt 0 && "$installed" -eq 0 ]]; then
  echo "No requested skills were found." >&2
  exit 1
fi

echo "Done. Restart Codex to reload installed skills if it is already running."

