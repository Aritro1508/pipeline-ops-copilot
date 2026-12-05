# Lambda Timeouts

## Symptoms: large file memory exhaustion
AWS Lambda function terminates abruptly with `Task timed out after 900.00 seconds` or `Runtime.ExitError` when ingesting CSV/Parquet files larger than 200 MB. CloudWatch logs stop mid-execution without raising a Python exception.

## Fix: large file memory exhaustion
1. Process large files in batches using `pd.read_csv(s3_uri, chunksize=50000)` to keep memory usage under 400 MB instead of loading the entire S3 object into memory.
2. Increase Lambda memory allocation to at least `3008 MB` in the AWS Console or Terraform config to unlock maximum vCPU performance and network throughput.
3. For files exceeding 1 GB, offload processing to an AWS Glue Python Shell job or ECS Fargate task triggered via EventBridge.

## Symptoms: slow row-by-row database inserts
Lambda execution exceeds the 15-minute timeout limit even on medium-sized files (50–150 MB), with CloudWatch metrics showing low CPU utilization and prolonged network wait times against RDS.

## Fix: slow row-by-row database inserts
1. Replace synchronous row-by-row `INSERT` loops with bulk `psycopg2.extras.execute_values()` or PostgreSQL `COPY` commands from an in-memory `io.StringIO` buffer.
2. Route connections through AWS RDS Proxy to eliminate TLS handshake overhead on cold starts.
