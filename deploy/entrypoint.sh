#!/bin/sh
# Coolify entrypoint (fork patch): seed the persistent home volume on first
# run with the default config, prompts and skills, then start Sellbird.
set -e
HOME_DIR="${SELLBIRD_HOME:-/data}"
mkdir -p "$HOME_DIR/data"
[ -e "$HOME_DIR/sellbird.yaml" ] || cp /app/sellbird.yaml "$HOME_DIR/sellbird.yaml"
[ -e "$HOME_DIR/prompts" ] || cp -r /app/prompts "$HOME_DIR/prompts"
[ -e "$HOME_DIR/skills" ] || cp -r /app/skills "$HOME_DIR/skills"
[ -e "$HOME_DIR/.env" ] || : > "$HOME_DIR/.env"
exec python -m sellbird "$@"
