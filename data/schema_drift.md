# Schema Drift

## Symptoms
Parquet ingestion fails with `pyarrow.lib.ArrowInvalid: Casting from string to int64 failed` or Snowflake `COPY INTO` throws `Number of columns in file (24) does not match that of the corresponding table (22)`.

## Common causes
1. Upstream API or vendor added new optional columns to the middle of the export file instead of appending at the end.
2. A column previously containing only integers now contains floating-point decimals or alphanumeric IDs, changing inferred Parquet types.
3. AWS Glue Crawler overwrote table metadata with conflicting partition schemas.

## Fix
1. Enable schema evolution in Snowflake (`ENABLE_SCHEMA_EVOLUTION = TRUE`) or set `ON_ERROR = 'CONTINUE'` with explicit column mapping (`MATCH_BY_COLUMN_NAME = CASE_INSENSITIVE`).
2. Pin explicit PyArrow schemas in the ingestion script rather than relying on automatic type inference on small sample batches.
3. Configure Glue Crawlers to `Update the table definition in the data catalog` while ignoring schema changes on existing partitions (`InheritFromTable`).
