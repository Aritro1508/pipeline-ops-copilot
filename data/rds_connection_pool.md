# RDS Connection Pool Exhaustion

## Symptoms: too many concurrent Lambda connections
Concurrent Lambda workers fail with `FATAL: remaining connection slots are reserved for non-replication superuser connections` or `OperationalError: too many connections for role "etl_user"` during traffic spikes.

## Fix: too many concurrent Lambda connections
1. Route all Lambda database traffic through **AWS RDS Proxy** to pool and multiplex connections across hundreds of concurrent invocations.
2. Initialize the SQLAlchemy engine globally outside `lambda_handler` using `NullPool` when connecting via RDS Proxy, or `QueuePool(pool_size=2, max_overflow=0)` for direct connections.
3. Set `reserved_concurrent_executions` on the Lambda function below the database instance's `max_connections` threshold.

## Symptoms: leaked idle database sessions
Database `max_connections` remains saturated even after batch jobs finish because previous Lambda containers exited without closing open transactions.

## Fix: leaked idle database sessions
1. Wrap all database sessions in Python `with engine.begin() as conn:` context managers so connections always close or roll back on exit.
2. Terminate leaked sessions in PostgreSQL immediately using: `SELECT pg_terminate_backend(pid) FROM pg_stat_activity WHERE state = 'idle' AND state_change < now() - interval '15 minutes';`.
