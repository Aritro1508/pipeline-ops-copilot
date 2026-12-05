# Third-Party API Rate Limits

## Symptoms: HTTP 429 burst throttling
Data extraction jobs fail intermittently with `HTTP 429 Too Many Requests` or `requests.exceptions.HTTPError: Rate limit exceeded. Retry after 60 seconds` when parallel workers exceed the vendor quota of `100 requests per minute`.

## Fix: HTTP 429 burst throttling
1. Implement exponential backoff with jitter using the Python `tenacity` library (`@retry(wait=wait_exponential(multiplier=1, min=4, max=60))`) and explicitly inspect the `Retry-After` HTTP response header before retrying.
2. Throttle concurrent Lambda workers using an SQS event source mapping with `MaximumConcurrency` capped at `5`.

## Symptoms: historical backfill starving incremental syncs
Hourly incremental sync jobs fail with `HTTP 429` whenever a multi-month historical backfill runs simultaneously using the same vendor API key.

## Fix: historical backfill starving incremental syncs
1. Request a separate API key for backfill workloads or schedule backfills exclusively during off-peak maintenance windows (`00:00–05:00 UTC`).
2. Add a token-bucket rate limiter (`ratelimit` library) in the extraction client capped at `80%` of the vendor's published per-minute quota.
