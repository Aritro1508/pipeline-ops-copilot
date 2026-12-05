# AWS Glue Out of Memory (OOM) Errors

## Symptoms: Spark executor memory exceeded on skewed joins
AWS Glue Spark job fails after 20+ minutes with `Command failed with exit code 1` and executor logs show `Container killed by YARN for exceeding memory limits` because a single join key (such as `customer_id = NULL` or `"UNKNOWN"`) routes 80% of the dataset to one partition.

## Fix: Spark executor memory exceeded on skewed joins
1. Filter out `NULL` and placeholder join keys before joining, or apply key salting (`concat(join_key, '_', floor(rand() * 10))`) to distribute skewed partitions evenly across executors.
2. Enable Spark Adaptive Query Execution (`--conf spark.sql.adaptive.enabled=true --conf spark.sql.adaptive.skewJoin.enabled=true`) in Glue job parameters.

## Symptoms: driver Java heap space OOM from collect or toPandas
Glue job crashes immediately with `java.lang.OutOfMemoryError: Java heap space` on the driver node when converting a large Spark DataFrame into Python memory.

## Fix: driver Java heap space OOM from collect or toPandas
1. Remove `.collect()` and `.toPandas()` calls on large DataFrames; write results directly using distributed Spark writers (`df.write.mode("overwrite").parquet(s3_output_path)`).
2. Upgrade worker type from `G.1X` (16 GB RAM) to `G.2X` (32 GB RAM) in Glue job parameters and enable the Glue Spark UI to monitor driver memory usage.
