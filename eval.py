import sys
import time
from rag import retrieve, answer

# ---------------------------------------------------------------
# 1. Your original questions (question, expected runbook file).
# ---------------------------------------------------------------
CASES = [
    ("Lambda is timing out after 900 seconds on large CSV files", "lambda_timeouts.md"),
    ("Getting AccessDenied when calling GetObject on S3", "s3_permission_errors.md"),
    ("Analytics tables have double row counts and duplicate key violations", "duplicate_loads.md"),
    ("LIMS job crashed with invalid input syntax for type numeric ND", "lims_etl_failures.md"),
    ("Our 2 AM EventBridge cron job didn't trigger at all last night", "eventbridge_missed_schedule.md"),
    ("Why did the nightly Snowflake COPY fail with a column count mismatch?", "schema_drift.md"),
    ("Postgres is throwing remaining connection slots are reserved errors", "rds_connection_pool.md"),
    ("Vendor API is throwing HTTP 429 Too Many Requests during sync", "api_rate_limits.md"),
    ("Glue Spark job died with Java heap space OutOfMemoryError", "glue_oom_errors.md"),
]

# ---------------------------------------------------------------
# 2. Vague questions with little keyword overlap with the runbooks.
# ---------------------------------------------------------------
VAGUE_CASES = [
    ("the job died halfway through the night and the logs show nothing useful", "lambda_timeouts.md"),
    ("my report numbers are doubled today", "duplicate_loads.md"),
    ("the scheduled run never kicked off this morning", "eventbridge_missed_schedule.md"),
    ("pipeline says access denied when reading the bucket", "s3_permission_errors.md"),
    ("new column from the vendor broke our table load", "schema_drift.md"),
    ("our database is rejecting new connections during peak runs", "rds_connection_pool.md"),
    ("the third-party service keeps telling us to slow down", "api_rate_limits.md"),
    ("spark workers keep crashing on skewed data", "glue_oom_errors.md"),
    ("lab file failed because of weird text values in number fields", "lims_etl_failures.md"),
]

# ---------------------------------------------------------------
# 3. Out-of-scope questions.
# ---------------------------------------------------------------
OUT_OF_SCOPE_EASY = [
    "How do I configure Kafka consumers?",
    "What's the capital of France?",
    "Write me a poem about autumn.",
]
OUT_OF_SCOPE_NEAR_MISS = [
    "What is the AWS Lambda pricing per GB-second?",
    "How do I set up S3 bucket lifecycle policies to archive old logs to Glacier?",
    "How do I tune Postgres autovacuum settings?",
    "How do I configure Glue job bookmarks in Terraform?",
]

# ---------------------------------------------------------------
# 4. Questions to read by hand (faithfulness check). Run with --spot
# ---------------------------------------------------------------
SPOT_CHECK = [
    "Lambda is timing out after 900 seconds on large CSV files",
    "my report numbers are doubled today",
    "the scheduled run never kicked off this morning",
]


def evaluate_retrieval(cases, label):
    ranks = []
    for q, expected in cases:
        sources = [h["source"] for h in retrieve(q)]
        ranks.append(sources.index(expected) + 1 if expected in sources else None)

    n = len(cases)
    print(f"\n[{label}] {n} questions")
    print(f"  hit@4: {sum(r is not None for r in ranks)}/{n}")
    print(f"  hit@1: {sum(r == 1 for r in ranks)}/{n}")
    print(f"  MRR:   {sum(1 / r for r in ranks if r) / n:.2f}")
    for (q, expected), r in zip(cases, ranks):
        if r != 1:
            print(f"  - rank {r}: {q}  (expected {expected})")


def evaluate_refusals(questions, label):
    refused = 0
    for q in questions:
        text, _ = answer(q)
        ok = "find this in the runbooks" in text.lower()
        refused += ok
        if not ok:
            print(f"  NOT refused: {q}\n    -> {text[:200]}")
        time.sleep(1)  # be gentle with the free-tier rate limit
    print(f"\n[{label}] refused: {refused}/{len(questions)}")


def spot_check(questions):
    for q in questions:
        text, hits = answer(q)
        print("=" * 70)
        print("QUESTION:", q)
        print("\nANSWER:\n", text)
        print("\nRETRIEVED:")
        for h in hits:
            print(f"  - {h['source']} > {h['section']} (distance {h['distance']:.2f})")
        time.sleep(1)

def evaluate_false_refusals(cases, label):
    bad = 0
    for q, expected in cases:
        text, _ = answer(q)
        if "find this in the runbooks" in text.lower():
            bad += 1
            print(f"  FALSE REFUSAL: {q}")
        time.sleep(5)
    print(f"\n[{label}] false refusals: {bad}/{len(cases)}")


if __name__ == "__main__":
    if "--spot" in sys.argv:
        spot_check(SPOT_CHECK)
    else:
        evaluate_retrieval(CASES, "Original questions")
        evaluate_retrieval(VAGUE_CASES, "Vague questions")
        evaluate_refusals(OUT_OF_SCOPE_EASY, "Out-of-scope (unrelated)")
        evaluate_refusals(OUT_OF_SCOPE_NEAR_MISS, "Out-of-scope (near-miss)")
        evaluate_false_refusals(CASES + VAGUE_CASES, "Answerable questions")
