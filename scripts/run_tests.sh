#!/usr/bin/env bash
# Wrapper to run tests in a clean environment
# - Unset common prompt hooks or env vars that may print before commands (e.g. PROMPT_COMMAND)
# - Use the project's venv python to run pytest

set -euo pipefail

# Clear environment variables that may interfere with CI/local shells
unset PROMPT_COMMAND || true
unset PS1 || true
unset PROMPT_DIRTRIM || true

# If you want to extend, add variables here (e.g. GIT_PS1_SHOWDIRTYSTATE)

# If args are given, run them sanitized; otherwise run pytest
if [ "$#" -gt 0 ]; then
    exec "$@"
else
    exec /workspaces/sistema-916/.venv/bin/python -m pytest
fi
