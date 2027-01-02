# Script Skeletons

Reference templates for Bash and PowerShell. Copy and fill in SCRIPT BODY section.

---

## Bash Skeleton

```bash
#!/usr/bin/env bash
# Script: <name>.sh
# Purpose: <one-line description>
# Author: <author>
# Version: 1.0.0
# Last Modified: <date>
# Usage: ./<name>.sh [OPTIONS]
#
# Dependencies: <list any>
# Notes: <anything ops needs to know>

set -euo pipefail
IFS=$'\n\t'

# ── Constants ────────────────────────────────────────────────────────────────
readonly SCRIPT_NAME="$(basename "$0")"
log_dir="${SCRIPT_LOG_DIR:-/var/log/loxihart}"
while [[ "$log_dir" == ?*/ ]]; do log_dir="${log_dir%/}"; done
readonly LOG_DIR="$log_dir"
readonly LOG_FILE="${LOG_DIR}/${SCRIPT_NAME%.sh}.log"
readonly TIMESTAMP="$(date +%Y%m%dT%H%M%S)"

# An override must be an absolute path with no link in it (needs GNU realpath). When root runs
# the script, nobody else may own or write to any folder on that path.
if [[ -n "${SCRIPT_LOG_DIR:-}" ]]; then
  [[ "$LOG_DIR" == /* ]] || { echo "SCRIPT_LOG_DIR must be an absolute path" >&2; exit 1; }
  [[ "$(realpath -m -- "$LOG_DIR")" == "$LOG_DIR" ]] || { echo "Refusing a symlinked or relative log path" >&2; exit 1; }
  if [[ $EUID -eq 0 ]]; then
    dir="$LOG_DIR"
    while :; do
      if [[ -e "$dir" && -n "$(find "$dir" -maxdepth 0 \( ! -user root -o -perm /022 \))" ]]; then
        echo "Refusing a log path that others can change: $dir" >&2; exit 1
      fi
      [[ "$dir" != / ]] || break
      dir="$(dirname -- "$dir")"
    done
  fi
fi
[[ ! -L "$LOG_DIR" && ! -L "$LOG_FILE" ]] || { echo "Refusing a symlinked log path" >&2; exit 1; }

# ── Logging ──────────────────────────────────────────────────────────────────
log()  { echo "[$(date +%H:%M:%S)] [INFO]  $*" | tee -a "$LOG_FILE"; }
warn() { echo "[$(date +%H:%M:%S)] [WARN]  $*" | tee -a "$LOG_FILE" >&2; }
err()  { echo "[$(date +%H:%M:%S)] [ERROR] $*" | tee -a "$LOG_FILE" >&2; exit 1; }

# ── Cleanup trap ─────────────────────────────────────────────────────────────
cleanup() { rm -f /tmp/"${SCRIPT_NAME}".lock; }
trap cleanup EXIT

# ── Preflight ────────────────────────────────────────────────────────────────
check_deps() {
  local deps=("$@")
  for dep in "${deps[@]}"; do
    command -v "$dep" &>/dev/null || err "Required dependency not found: $dep"
  done
}

check_root() {
  [[ $EUID -eq 0 ]] || err "This script must be run as root."
}

# ── Input validation ─────────────────────────────────────────────────────────
usage() {
  cat <<EOF
Usage: $SCRIPT_NAME [OPTIONS]
  -h, --help      Show this message
  # Add flags here
EOF
  exit 0
}

parse_args() {
  while [[ $# -gt 0 ]]; do
    case "$1" in
      -h|--help) usage ;;
      --) shift; break ;;
      -*) err "Unknown flag: $1" ;;
      *) break ;;
    esac
    shift
  done
}

# ── Main ─────────────────────────────────────────────────────────────────────
main() {
  parse_args "$@"
  mkdir -p "$(dirname "$LOG_FILE")"
  log "Starting $SCRIPT_NAME at $TIMESTAMP"

  # << SCRIPT BODY >>

  log "Completed successfully."
}

main "$@"
```

---

## PowerShell Skeleton

```powershell
#Requires -Version 5.1
<#
.SYNOPSIS
  <one-line description>
.DESCRIPTION
  <full description>
.PARAMETER ParamName
  Description of parameter
.EXAMPLE
  .\<name>.ps1 -ParamName value
.NOTES
  Author:        <author>
  Version:       1.0.0
  Last Modified: <date>
  Requirements:  Run as Administrator (if applicable)
#>

[CmdletBinding(SupportsShouldProcess)]
param(
  [Parameter(Mandatory=$false)]
  [string]$ExampleParam = "default"
)

Set-StrictMode -Version Latest
$ErrorActionPreference = "Stop"

# ── Logging ───────────────────────────────────────────────────────────────────
$LogDir  = if ($env:SCRIPT_LOG_DIR) { $env:SCRIPT_LOG_DIR } else { "C:\ProgramData\Loxihart\Logs" }
# An override must be a full local path, never a relative or network one.
if ($LogDir -notmatch '^[A-Za-z]:\\') { throw "SCRIPT_LOG_DIR must be a full local path" }
if (([System.IO.DriveInfo]::new($LogDir.Substring(0, 1))).DriveType -eq 'Network') { throw "SCRIPT_LOG_DIR must not be on a network drive" }
$LogPath = "$LogDir\$(($MyInvocation.MyCommand.Name).Replace('.ps1',''))_$(Get-Date -Format yyyyMMddTHHmmss).log"
New-Item -ItemType Directory -Force -Path (Split-Path $LogPath) | Out-Null

function Write-Log {
  param([string]$Message, [ValidateSet('INFO','WARN','ERROR')]$Level = 'INFO')
  $entry = "[$(Get-Date -Format HH:mm:ss)] [$Level] $Message"
  Add-Content -LiteralPath $LogPath -Value $entry
  switch ($Level) {
    'ERROR' { Write-Error $Message }
    'WARN'  { Write-Warning $Message }
    default { Write-Host $entry }
  }
}

# ── Preflight ─────────────────────────────────────────────────────────────────
function Test-Admin {
  $identity  = [Security.Principal.WindowsIdentity]::GetCurrent()
  $principal = New-Object Security.Principal.WindowsPrincipal($identity)
  return $principal.IsInRole([Security.Principal.WindowsBuiltInRole]::Administrator)
}

# ── Main ──────────────────────────────────────────────────────────────────────
try {
  Write-Log "Starting $($MyInvocation.MyCommand.Name)"

  # << SCRIPT BODY >>

  Write-Log "Completed successfully."
}
catch {
  Write-Log "Fatal error: $_" -Level ERROR
  exit 1
}
```
