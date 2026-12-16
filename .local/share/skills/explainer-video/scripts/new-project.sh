#!/usr/bin/env bash
# Create an explainer-video project from the skill template.
# usage: new-project.sh <project_dir>
# The project gets .venv -> the Manim uv tool env (Ansible role manim), so every command is .venv/bin/python ...
set -euo pipefail

skill_dir="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
tool_env="${EV_TOOL_ENV:-$HOME/.local/share/uv/tools/manim}"

[[ $# -eq 1 && -n "$1" ]] || { echo "usage: $0 <project_dir>" >&2; exit 2; }
dest="$1"
if [[ -e "$dest" && -n "$(ls -A "$dest" 2>/dev/null)" ]]; then
  echo "refusing: $dest exists and is not empty" >&2
  exit 1
fi
[[ -x "$tool_env/bin/manim" && -x "$tool_env/bin/python" ]] || {
  echo "Manim tool env missing at $tool_env (Ansible: ansible-playbook main.yml -e enable_manim=true)" >&2
  exit 1
}

mkdir -p "$dest"
cp -r "$skill_dir/template/." "$dest/"
mkdir -p "$dest"/{audio,out,media,narration}
ln -s "$tool_env" "$dest/.venv"
find "$dest" -name __pycache__ -type d -prune -exec rm -rf {} +
echo "project ready: $dest"
echo "next: edit script.py, then: cd \"$dest\" && .venv/bin/python make.py render"
