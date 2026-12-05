# Lambda Timeouts

## Symptoms
AWS Lambda function terminates abruptly with `Task timed out after 900.00 seconds` or `Runtime.ExitError` when ingesting CSV/Parquet files larger than 200 MB. CloudWatch logs stop mid-execution without raising a Python exception.

## Common causes
1. Loading the entire S3 object into memory using `pandas.read_csv()` without streaming or chunking.
2. Synchronous row-by-row database inserts over RDS Proxy instead of bulk `COPY` or batch operations.
3. Lambda memory is configured at 512 MB or 1024 MB, throttling vCPU allocation and network throughput.

## Fix
1. Process large files in batches using `pd.read_csv(s3_uri, chunksize=50000)` to keep memory usage under 400 MB.
2. Increase Lambda memory allocation to at least `3008 MB` in the AWS Console or Terraform config to unlock maximum vCPU performance.
3. For files exceeding 1 GB, offload processing to an AWS Glue Python Shell job or ECS Fargate task triggered via EventBridge.
