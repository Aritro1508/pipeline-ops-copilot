# AWS Glue Out of Memory (OOM) Errors

## Symptoms
AWS Glue Spark job fails after 20+ minutes with `Command failed with exit code 1` and driver/executor logs show `java.lang.OutOfMemoryError: Java heap space` or `Container killed by YARN for exceeding memory limits`.

## Common causes
1. Data skew on a single join key (e.g., `customer_id = NULL` or `"UNKNOWN"`) causes one Spark executor partition to process 80% of the dataset.
2. Calling `.collect()` or `.toPandas()` on a large Spark DataFrame pulls gigabytes of distributed data onto the single driver node.
3. Standard `G.1X` workers (16 GB RAM) are under-provisioned for large wide-table shuffles.

## Fix
1. Filter out `NULL` join keys before joining or apply key salting (`concat(join_key, '_', floor(rand() * 10))`) to distribute skewed partitions evenly.
2. Replace `.toPandas()` with distributed Spark writes (`df.write.parquet()`) and enable Adaptive Query Execution (`spark.sql.adaptive.enabled=true`).
3. Upgrade worker type from `G.1X` to `G.2X` (32 GB RAM) in Glue job parameters and enable Glue Spark UI metrics to pinpoint skewed stages.
