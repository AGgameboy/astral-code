#!/usr/bin/env bash
set -euo pipefail
engine=$1
out=$2
fixed39=$3
fixed47=$4
fixed52=$5
scripts=$(CDPATH='' cd -- "$(dirname -- "$0")" && pwd)
mkdir -p "$out"
python -B -u "$scripts/capture.py" "$engine" "$out/$engine" \
    "39=$fixed39" "47=$fixed47" "52=$fixed52" > "$out/$engine.log" 2>&1
python -B -u "$scripts/capture.py" "$engine" "$out/$engine-negative" "52=$fixed52" \
    --conditions broken deadline blank --widths 390 --scenes normal --repeats 1 \
    > "$out/$engine-negative.log" 2>&1
