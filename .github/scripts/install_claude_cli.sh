#!/usr/bin/env bash
# Install the Claude Code CLI used by CI.
#   install_claude_cli.sh          -> the version pinned in .github/claude-code-version
#   install_claude_cli.sh latest   -> the newest release (used by the cli-canary workflow)
# Bump the pin in a pull request after the canary is green on the new version.
set -euo pipefail
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"
VERSION="${1:-$(tr -d '[:space:]' < "$ROOT/.github/claude-code-version")}"
if [ -z "$VERSION" ]; then
  echo "::error::.github/claude-code-version is empty" >&2
  exit 1
fi
npm install -g "@anthropic-ai/claude-code@${VERSION}"
claude --version
