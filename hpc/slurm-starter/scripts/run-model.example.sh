#!/usr/bin/env bash
set -euo pipefail

SEED="${SLURM_ARRAY_TASK_ID:-0}"
OUT_DIR="${VEC_RUN_DIR:-runs/manual-${SEED}}"
mkdir -p "$OUT_DIR"

printf 'Replace this example with your VEC command. seed=%s out=%s\n' "$SEED" "$OUT_DIR"
