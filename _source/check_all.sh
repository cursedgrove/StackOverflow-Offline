#!/usr/bin/env bash
# Rebuild everything, then test the lessons and check the links at the same time
cd "$(dirname "$0")" && ./tools/bin/python learn.py && python3 build.py || exit 1
nice -n 19 python3 check.py links > links.txt 2>&1 & l=$!
python3 check.py; t=$?
wait $l || t=1
cut -c1-1500 links.txt; exit $t
