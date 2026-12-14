#!/usr/bin/env bash
scripts="$(dirname -- "${BASH_SOURCE[0]}")"
: "${3:?Usage: parse_and_filter.sh RUN_DIR RAW_CSV FILTERED_CSV [local|isp]}"
python3 "$scripts/parse_run.py" --input "$1" --outfile "$2" --dataset "${4:-local}" &&
    python3 "$scripts/filter.py" --input "$2" --output "$3"
