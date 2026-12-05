# Duplicate Loads

## Symptoms: duplicate S3 event notifications
Downstream analytics tables show exact double row counts for specific batch dates after high-throughput file uploads, with CloudWatch logs showing two concurrent Lambda invocations for the same S3 object key.

## Fix: duplicate S3 event notifications
1. Implement an idempotency check using a DynamoDB state table keyed on `s3_bucket + object_key + eTag` with a conditional write (`attribute_not_exists(idempotency_key)`) before starting ingestion.
2. Route S3 Event Notifications through an SQS queue with visibility timeout set to 6x the Lambda timeout to absorb burst retries cleanly.

## Symptoms: primary key constraint violations on retry
Retry logic re-runs a failed ETL step that already committed partial records before timing out, throwing `ERROR: duplicate key value violates unique constraint` during warehouse loads.

## Fix: primary key constraint violations on retry
1. Load incoming records into a temporary staging table first, then run an idempotent upsert (`MERGE INTO target USING staging ON target.record_id = staging.record_id` or `INSERT ... ON CONFLICT DO UPDATE`).
2. Clean up existing duplicate rows in production tables using `DELETE FROM target WHERE ctid NOT IN (SELECT min(ctid) FROM target GROUP BY record_id)` or `ROW_NUMBER() OVER (PARTITION BY record_id ORDER BY ingested_at DESC) = 1`.
