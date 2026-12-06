# Example Delivery: cloud-quota-admin

This is a complete synthetic delivery package for the core delivery contract. All rules, IDs, and endpoints are synthetic.

## What it proves

- The delivery contract X0 to X13 is satisfiable.
- A package can keep every status at or below its evidence.
- Eight cases are seven `candidate` and one `needs_info`. All are `DESIGN_ONLY`.
- A `needs_info` case records a stable gap ID, affected claim, required evidence, and owner.

## What it does not prove

- It does not prove measurement validity.
- It does not prove the grading contracts are correct. They have no independent review.
- It does not prove the cases represent a real task distribution.
- It has no real execution evidence. Every case is `DESIGN_ONLY`.

## Validate

```bash
python scripts/check_deliverable.py \
  --cases examples/cloud-quota-admin/cases.jsonl \
  --manifest examples/cloud-quota-admin/manifest.json \
  --source-map examples/cloud-quota-admin/source-map.json \
  --coverage-matrix examples/cloud-quota-admin/coverage-matrix.json \
  --quality-report examples/cloud-quota-admin/quality-report.md \
  --output /tmp/deliverable-check.json
```

Expected result: `overall_status: PASS`, zero failed checks, one `NOT_CHECKED` item (X14).

## Files

| File | Content |
|---|---|
| `cases.jsonl` | Eight cases |
| `manifest.json` | Dataset manifest, including unsupported uses |
| `source-map.json` | Three sources |
| `coverage-matrix.json` | Coverage items |
| `quality-report.md` | Six-section quality report |
