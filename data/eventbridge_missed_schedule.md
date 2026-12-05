# EventBridge Missed Schedule

## Symptoms: disabled rule or IAM invocation failure
Scheduled batch jobs configured to run at `cron(0 2 * * ? *)` do not trigger, leaving downstream dashboards stale with zero CloudWatch invocation logs for the target Lambda or Step Function.

## Fix: disabled rule or IAM invocation failure
1. Check rule status via CLI using `aws events describe-rule --name daily-etl-trigger` and re-enable it if `"State"` was accidentally toggled to `"DISABLED"` during maintenance or Terraform drift.
2. Verify the target Lambda's resource-based policy grants `lambda:InvokeFunction` to `https://amazonaws.com` with `aws:SourceArn` matching the EventBridge rule ARN.
3. Configure an SQS Dead-Letter Queue (DLQ) on the EventBridge target to capture failed delivery attempts and monitor `FailedInvocations` metrics in CloudWatch.

## Symptoms: timezone offset or invalid cron expression
Batch job runs hours earlier or later than expected, or Terraform deployment fails with `Parameter ScheduleExpression is not valid`.

## Fix: timezone offset or invalid cron expression
1. Convert local schedule times to UTC, as AWS EventBridge cron expressions evaluate strictly in UTC unless using EventBridge Scheduler with a specified time zone.
2. Ensure either the day-of-month or day-of-week field uses `?` instead of `*` (e.g., `cron(0 2 * * ? *)`), since AWS cron syntax forbids specifying `*` in both fields simultaneously.
