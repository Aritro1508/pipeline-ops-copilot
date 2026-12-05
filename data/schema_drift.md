# Schema Drift

## Symptoms: column count or order mismatch
Snowflake `COPY INTO` throws `Number of columns in file (24) does not match that of the corresponding table (22)` after an upstream API or vendor added new optional columns to the middle of the export file.

## Fix: column count or order mismatch
1. Enable automatic schema evolution on the target Snowflake table (`ALTER TABLE target_table SET ENABLE_SCHEMA_EVOLUTION = TRUE`) and use `MATCH_BY_COLUMN_NAME = CASE_INSENSITIVE` in the `COPY INTO` command.
2. Avoid positional column mapping in ETL scripts; always select and align columns explicitly by header name before writing staging files.

## Symptoms: Parquet column data type conflict
Parquet ingestion fails with `pyarrow.lib.ArrowInvalid: Casting from string to int64 failed` because a column previously containing only integers now contains floating-point decimals or alphanumeric IDs.

## Fix: Parquet column data type conflict
1. Pin explicit `pyarrow.schema(...)` definitions in the Python ingestion script rather than relying on automatic type inference on small sample batches.
2. Configure AWS Glue Crawlers to `Update the table definition in the data catalog` while ignoring schema changes on existing partitions (`InheritFromTable`).
