# Duplicate Loads

## Symptoms
Downstream analytics tables show double row counts for specific batch dates, or primary key constraint violations (`ERROR: duplicate key value violates unique constraint`) occur during warehouse staging merges.

## Common causes
1. S3 Event Notifications triggered the ingestion Lambda twice due to at-least-once delivery guarantees during high-throughput uploads.
2. Retry logic re-ran a failed ETL step that had already committed partial records before timing out.
3. Missing idempotency keys or lack of `MERGE` / `UPSERT` logic when writing to the target table.

## Fix
1. Implement an idempotency check using a DynamoDB state table keyed on `s3_bucket + object_key + eTag` before starting ingestion.
2. Replace direct `INSERT` statements with staging table `MERGE` queries (`MERGE INTO target USING staging ON target.record_id = staging.record_id`).
3. To clean up existing duplicates, run a deduplication query using `ROW_NUMBER() OVER (PARTITION BY record_id ORDER BY ingested_at DESC) = 1`.
