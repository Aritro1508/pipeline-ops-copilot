# Third-Party API Rate Limits

## Symptoms
Data extraction jobs fail intermittently with `HTTP 429 Too Many Requests` or `requests.exceptions.HTTPError: Rate limit exceeded. Retry after 60 seconds`.

## Common causes
1. Parallel worker threads exceed the vendor API quota of `100 requests per minute`.
2. Retry logic immediately hammers the endpoint without reading the `Retry-After` response header.
3. Full historical backfills run concurrently with hourly incremental syncs using the same API key.

## Fix
1. Implement exponential backoff with jitter using the Python `tenacity` library (`@retry(wait=wait_exponential(multiplier=1, min=4, max=60))`).
2. Respect the HTTP `Retry-After` header explicitly before issuing subsequent requests.
3. Throttle concurrent workers using a token-bucket rate limiter or SQS queue with `MaximumConcurrency` capped at `5`.
