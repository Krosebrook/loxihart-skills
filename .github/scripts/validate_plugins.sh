#!/usr/bin/env bash
# Run `claude plugin validate --strict` on the marketplace, vendor/tonone and every plugin.
# Used by the validate and cli-canary workflows so both check exactly the same set.
set -euo pipefail
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"
cd "$ROOT"
claude plugin validate --strict .
echo "::group::vendor/tonone"
claude plugin validate --strict vendor/tonone
echo "::endgroup::"
for p in plugins/*/ portable/plugins/*/; do
  echo "::group::$p"
  claude plugin validate --strict "$p"
  echo "::endgroup::"
done
