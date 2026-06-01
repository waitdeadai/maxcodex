#!/usr/bin/env bash
# maxcodex installer — installs the harness into $CODEX_HOME (default ~/.codex).
# Idempotent. NEVER clobbers an existing config.toml / hooks.json / AGENTS.md — it prints
# merge guidance instead. Scripts and prompts are overwrite-safe.
#   Usage: ./install.sh            (installs into ~/.codex, or $CODEX_HOME if set)
set -euo pipefail

SRC="$(cd "$(dirname "$0")" && pwd)"
DIR="${CODEX_HOME:-$HOME/.codex}"
MX="$DIR/maxcodex"

mkdir -p "$MX/scripts" "$DIR/prompts"

# Deterministic gate scripts (overwrite-safe — they're ours).
cp "$SRC"/scripts/*.py "$MX/scripts/"
chmod +x "$MX/scripts/"*.py

# Codex prompts (overwrite-safe; namespaced filenames).
cp "$SRC"/prompts/*.md "$DIR/prompts/"

# Reference copies of the harness brain + base config (for merge).
cp "$SRC/AGENTS.md" "$MX/AGENTS.md"
cp "$SRC/config/maxcodex.config.toml" "$MX/maxcodex.config.toml"

# hooks.json: resolve the script path, then install only if absent (else: merge guidance).
HOOKS_OUT="$MX/hooks.json"
sed "s#__MAXCODEX_DIR__#${MX}#g" "$SRC/hooks/hooks.json" > "$HOOKS_OUT"
if [ -f "$DIR/hooks.json" ]; then
  echo "NOTE: $DIR/hooks.json exists — merge the PreToolUse/Stop entries from $HOOKS_OUT yourself."
else
  cp "$HOOKS_OUT" "$DIR/hooks.json"
  echo "Installed $DIR/hooks.json"
fi

# config.toml + AGENTS.md: never clobber.
if [ -f "$DIR/config.toml" ]; then
  echo "NOTE: $DIR/config.toml exists — merge $MX/maxcodex.config.toml (esp. [profiles.auto]) yourself."
else
  cp "$MX/maxcodex.config.toml" "$DIR/config.toml"
  echo "Installed $DIR/config.toml"
fi
if [ -f "$DIR/AGENTS.md" ]; then
  echo "NOTE: $DIR/AGENTS.md exists — append the maxcodex discipline from $MX/AGENTS.md yourself."
else
  cp "$MX/AGENTS.md" "$DIR/AGENTS.md"
  echo "Installed $DIR/AGENTS.md"
fi

command -v python3 >/dev/null 2>&1 || echo "WARNING: python3 not found — the gate hooks need it."
echo "maxcodex installed into $DIR. Run: codex --profile auto"
