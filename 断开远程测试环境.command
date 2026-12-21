#!/bin/bash
set -eu
cd "$(dirname "$0")"
mkdir -p .local/run
ssh -S "$PWD/.local/run/fineract-sg.sock" -O exit hw-sg-1
