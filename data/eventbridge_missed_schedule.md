# EventBridge Missed Schedule

## Symptoms
Scheduled batch jobs configured to run at `cron(0 2 * * ? *)` do not trigger, leaving downstream dashboards stale with zero CloudWatch invocation logs for the target Lambda or Step Function.

## Common causes
1. The EventBridge rule state was accidentally toggled to `DISABLED` during maintenance or Terraform drift.
2. EventBridge lacks resource-based invocation permissions (`lambda:InvokeFunction`) on the target Lambda function.
3. Cron expression was written in local time instead of UTC, or uses invalid day-of-month/day-of-week syntax (`*` instead of `?`).

## Fix
1. Check rule status via CLI: `aws events describe-rule --name daily-etl-trigger` and ensure `"State": "ENABLED"`.
2. Verify the target Lambda's resource-based policy allows `https://amazonaws.com` with `aws:SourceArn` matching the EventBridge rule ARN.
3. Configure a Dead-Letter Queue (SQS DLQ) on the EventBridge target to capture failed delivery attempts and inspect `FailedInvocations` metrics in CloudWatch.
