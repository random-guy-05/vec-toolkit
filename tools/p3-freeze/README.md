# VEC P3 Freeze

Freeze a local copy of a prediction, record its hash and track the submission slot. The P3 rules allowed two submissions per board. Each was scored immediately and could not be withdrawn.

## Usage

```bash
# Freeze slot 1
vec-p3-freeze freeze \
  --bundle final_bundle \
  --board T2:heart:val_extrap \
  --slot 1 \
  --file candidates/model17.h5ad \
  --note "selected by pseudo-split + manual review"

# Freeze slot 2 later
vec-p3-freeze freeze --bundle final_bundle --board T2:heart:val_extrap --slot 2 --file candidates/model23.h5ad

# Verify no byte changed
vec-p3-freeze verify --bundle final_bundle

# Generate one upload checklist
vec-p3-freeze checklist --bundle final_bundle
```

The bundle stores a byte-for-byte copy, SHA256, source path, UTC freeze time and note. Frozen prediction files are made read-only. A third slot is refused by construction.

This is **not** a format validator; use the official/local validator before freezing.
