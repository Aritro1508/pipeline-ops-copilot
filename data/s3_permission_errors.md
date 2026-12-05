# S3 Permission Errors

## Symptoms
ETL pipeline fails with `botocore.exceptions.ClientError: An error occurred (AccessDenied) when calling the GetObject operation` or `PutObject` fails when writing across AWS accounts.

## Common causes
1. The Lambda or Glue IAM execution role lacks `s3:GetObject`, `s3:PutObject`, or `s3:ListBucket` permissions on the target bucket ARN (`arn:aws:s3:::bucket-name/*`).
2. The S3 bucket uses Server-Side Encryption with AWS KMS (SSE-KMS), and the execution role lacks `kms:Decrypt` and `kms:GenerateDataKey` permissions on the customer-managed KMS key.
3. Cross-account object writes do not include bucket-owner-full-control ACL or bucket policy ownership enforcement.

## Fix
1. Verify bucket and object ARNs in the IAM policy: ensure `ListBucket` targets `arn:aws:s3:::my-bucket` while `GetObject` and `PutObject` target `arn:aws:s3:::my-bucket/*`.
2. Add the pipeline IAM role ARN to the KMS Key Policy with `kms:Decrypt`, `kms:DescribeKey`, and `kms:GenerateDataKey` actions.
3. Run `aws sts get-caller-identity` and `aws s3api get-bucket-policy --bucket <bucket-name>` to confirm no explicit `Deny` statements block the VPC endpoint.
