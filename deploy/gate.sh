#!/usr/bin/env bash
# The one gate for this repo (replaces .github/workflows/pr-check.yml).
#   quick : seconds; pulse pre-receive runs it on every push (git config gate.cmd 'bash deploy/gate.sh quick')
#   full  : quick + everything CI ran (gitleaks, install + import on python 3.12, on xserver)
#           scl ship runs it: git config scionlite.gate 'bash deploy/gate.sh full'
set -euo pipefail
mode=${1:?usage: gate.sh quick|full}
cd "$(dirname "$0")/.."

python3 -m compileall -q src >/dev/null
echo "gate quick: ok"
[ "$mode" = quick ] && exit 0
[ "$mode" = full ] || { echo "unknown mode $mode"; exit 2; }

gitleaks git --no-banner --redact -l warn
bash ~/devops/gate/xserver-ci.sh python:3.12-slim 'pip install -q -e . && python -c "import pulseagent_mcp"'
