# VEC RunLog

Append the command, Git commit, board and artifact hash to a JSONL file. Render the log as a Markdown table or verify that the files still match their recorded hashes.

## Usage

```bash
pip install -e .

vec-runlog add \
  --ledger runs.jsonl \
  --board T2:heart:val_extrap \
  --artifact predictions/model17.h5ad \
  --command "python export.py --checkpoint ckpt17" \
  --metrics local_score.json \
  --notes "seed 4; best extrap candidate"

vec-runlog render --ledger runs.jsonl --out RUNS.md
vec-runlog verify --ledger runs.jsonl
```

If `--git-sha` is omitted, RunLog records the current repository HEAD when available.

RunLog never reads Challenge data and never modifies logged artifacts.
