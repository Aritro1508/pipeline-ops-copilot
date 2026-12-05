# RDS Connection Pool Exhaustion

## Symptoms
Concurrent Lambda workers fail with `FATAL: remaining connection slots are reserved for non-replication superuser connections` or `OperationalError: too many connections for role "etl_user"`.

## Common causes
1. High Lambda concurrency (over 100 simultaneous invocations) opens new PostgreSQL connections on every cold start without closing them.
2. Connections are opened inside the `lambda_handler` function instead of being initialized globally outside the handler.
3. Database instance class (`db.t3.medium`) has a low `max_connections` limit (~400) and connects directly without RDS Proxy.

## Fix
1. Route all Lambda database traffic through **AWS RDS Proxy** to pool and reuse connections across concurrent invocations.
2. Initialize the SQLAlchemy engine outside `lambda_handler` using `NullPool` when connecting via RDS Proxy, or `QueuePool(pool_size=2, max_overflow=0)` for direct connections.
3. Terminate idle leaked sessions in PostgreSQL using: `SELECT pg_terminate_backend(pid) FROM pg_stat_activity WHERE state = 'idle' AND state_change < now() - interval '15 minutes';`.
