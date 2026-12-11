# Runbook: Database connection pool exhausted

## Symptoms
Requests fail with errors like "timeout acquiring db connection" or "too many clients already". Latency climbs before the errors start. Application logs show the pool at its maximum, for example 20/20 connections in use.

## Diagnose
Check slow queries first: a query that takes seconds holds a connection the whole time. In Postgres, run `SELECT pid, now() - query_start AS runtime, query FROM pg_stat_activity WHERE state = 'active' ORDER BY runtime DESC;`. Look for missing indexes with EXPLAIN ANALYZE on the slowest query.
Also check for connection leaks: code that opens a connection and never returns it to the pool.

## Fix
Add the missing index, or fix the slow query. As a short-term fix, restart the service to drain the pool, but the problem will come back if the slow query stays. Do not just raise the pool size: Postgres has a hard `max_connections` limit, and more connections can make the database slower. Use PgBouncer if many services share one database.
