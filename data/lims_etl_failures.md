# LIMS ETL Failures

## Symptoms
Daily lab sample ingestion job fails with `ValueError: time data '2026-02-30' does not match format '%Y-%m-%d'` or `psycopg2.DataError: invalid input syntax for type numeric: "ND"`. Pipeline exits with status code 1 during the transformation stage.

## Common causes
1. LIMS instrument exports contain non-numeric string flags like `"ND"` (Not Detected), `"<0.05"`, or `"QNS"` in numeric measurement columns.
2. Manual data entry in the LIMS web portal introduces invalid calendar dates or missing sample IDs.
3. Upstream LIMS vendor update changed CSV delimiter from pipe (`|`) to comma (`,`) without notice.

## Fix
1. Add a pre-validation regex sanitizer in Python to strip `<` or `>` qualifiers and map `"ND"` or `"QNS"` strings to `None` (`NULL`) while storing raw flags in a separate `result_qualifier` column.
2. Quarantine malformed rows into an S3 dead-letter bucket (`s3://etl-quarantine/lims/`) instead of failing the entire batch.
3. Enforce strict Pandera or Pydantic schema checks before database loading and alert the lab operations team via SNS when quarantine row counts exceed `5%`.
