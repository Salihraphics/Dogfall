#!/bin/bash
# shots.sh <outdir> <w> <h> <spp> views...   (two renders at a time, two threads each)
D=$1; W=$2; H=$3; S=$4; shift 4
for v in "$@"; do timeout 1500 python3 render.py $v $D/r_$v.png $W $H $S 2 2>&1 | grep -E "Error|Trace" & [ $(jobs -r | wc -l) -ge 2 ] && wait -n; done; wait
