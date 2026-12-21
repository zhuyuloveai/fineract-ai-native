#!/bin/bash
set -eu
cd "$(dirname "$0")"
mkdir -p .local/run
socket="$PWD/.local/run/fineract-sg.sock"
if ! ssh -q -S "$socket" -O check hw-sg-1 2>/dev/null; then
  ssh -fNT -M -S "$socket" -o BatchMode=yes -o ServerAliveInterval=30 -o ServerAliveCountMax=3 -o ExitOnForwardFailure=yes -o ConnectTimeout=12 -L 127.0.0.1:18081:127.0.0.1:18081 -L 127.0.0.1:18082:127.0.0.1:18082 hw-sg-1
fi
for port in 18081 18082;do curl --noproxy '*' --fail --silent --show-error "http://127.0.0.1:$port/config.json" >/dev/null; done
echo 'SIT  http://127.0.0.1:18081/   UAT  http://127.0.0.1:18082/'
if [ "${1:-}" != "--connect-only" ]; then open 'http://127.0.0.1:18081/' 'http://127.0.0.1:18082/';fi
