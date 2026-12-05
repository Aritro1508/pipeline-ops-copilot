# S3 Permission Errors

## Symptoms: missing bucket or object IAM permissions
ETL pipeline fails with `botocore.exceptions.ClientError: An error occurred (AccessDenied) when calling the GetObject operation` or `ListObjectsV2` operation when reading from the landing bucket.

## Fix: missing bucket or object IAM permissions
1. Verify bucket and object ARNs in the Lambda or Glue IAM execution role policy: ensure `s3:ListBucket` targets the bucket ARN (`arn:aws:s3:::my-bucket`) while `s3:GetObject` and `s3:PutObject` target the object wildcard (`arn:aws:s3:::my-bucket/*`).
2. Run `aws sts get-caller-identity` and `aws s3api get-bucket-policy --bucket <bucket-name>` to confirm no explicit `Deny` statements block the VPC endpoint.

## Symptoms: KMS encryption key access denied
Reading or writing encrypted S3 objects fails with `AccessDenied` referencing `kms:Decrypt` or `kms:GenerateDataKey`, even though the IAM role has full `s3:*` permissions on the bucket.

## Fix: KMS encryption key access denied
1. Add the pipeline IAM role ARN to the customer-managed KMS Key Policy with `kms:Decrypt`, `kms:DescribeKey`, and `kms:GenerateDataKey` permissions.
2. Confirm the IAM role policy also grants those same KMS actions on the specific KMS key ARN (`arn:aws:kms:region:account-id:key/key-id`).

## Symptoms: cross-account object ownership lock
Cross-account `PutObject` succeeds, but downstream jobs in the destination account fail with `AccessDenied` when reading the newly uploaded files.

## Fix: cross-account object ownership lock
1. Enable **Bucket owner enforced** under S3 Object Ownership on the destination bucket so all uploaded objects automatically belong to the bucket owner.
2. If ACLs are enabled, include `ExtraArgs={'ACL': 'bucket-owner-full-control'}` in the `boto3` upload call.
