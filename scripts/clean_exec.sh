#!/usr/bin/env bash
# Execute a command with potentially interfering env vars cleared.
set -euo pipefail

# Clear environment variables that may interfere with prompt or command execution
unset PROMPT_COMMAND || true
unset PS1 || true
unset PROMPT_DIRTRIM || true

# Execute the provided command
exec "$@"
