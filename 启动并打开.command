#!/bin/bash
set -eu
cd "$(dirname "$0")"
./local start
open http://127.0.0.1:8080/
