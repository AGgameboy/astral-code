#!/usr/bin/env bash
# Run the same normal-input suite for both ZIPs, one WPE browser at a time.
set -eu
base=$1 trial=$2 out=$3
scripts=$(CDPATH='' cd -- "$(dirname -- "$0")" && pwd)
mkdir -p "$out"
for attempt in 1 2 3; do
    for arm in base trial; do
        if [ "$arm" = base ]; then root=$base; else root=$trial; fi
        python -B -u "$scripts/probe.py" "$root" "$out/$arm-$attempt" > "$out/$arm-$attempt.log" 2>&1
    done
done
