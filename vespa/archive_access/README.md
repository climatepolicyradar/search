# Vespa Cloud Archive Access

This directory contains the IAM role configuration for accessing
[Vespa Cloud archive S3 buckets across all environments](https://docs.vespa.ai/en/cloud/archive-guide-aws)
using modern Pulumi IaC _and_ ECS.

## Overview

Vespa Cloud requires a single IAM role that can access archive buckets for all
environments (`production`, `staging`, `sandbox`). This role provides read-only
access to all `vespa-cloud-data-*` buckets and can only be assumed by the
production account.

### Available Archive Buckets

Get the actual S3 bucket names from your Vespa Cloud Console → Account → Archive
page.

## Setup

> [!NOTE] Replace `production` with your actual AWS profile name, for
> administrator access, throughout these commands—or remove it if you don't use
> profiles.

### Prerequisites

1. **Get Production Account ID**:

   First, get your production account ID:

   ```bash
   # Get the production account ID
   AWS_PROFILE=production aws sts get-caller-identity --query Account --output text
   ```

2. **Create Environment Definition from Template**:

   Copy the template and create your environment definition:

   ```bash
   # Copy the template to create your environment definition
   cp vespa-archive-access.yaml.tmpl vespa-archive-access.yaml
   ```

   Set the production account ID as a secret (replace with actual account ID
   from step 1).

3. **Create Pulumi ESC Environment with Secret**:

   Create the ESC environment and set the production account ID secret:

   ```bash
   # Create the ESC environment with correct namespace
   AWS_PROFILE=production pulumi env init climatepolicyradar/vespa-archive-access/shared --file vespa-archive-access.yaml
   ```

4. **Verify ESC Environment**:
   ```bash
   AWS_PROFILE=production pulumi env get climatepolicyradar/vespa-archive-access/shared
   ```

### Deployment

1. **Create and configure the stack**:

   ```bash
   AWS_PROFILE=production pulumi stack init shared

   AWS_PROFILE=production pulumi config env add vespa-archive-access/shared
   ```

   Set both account IDs as secrets. `aws:allowedAccountIds` makes the provider
   refuse credentials for any account other than production. The Vespa Cloud
   account ID is in the KMS key ARN of the policy shown on the Vespa Cloud
   Console archive page:

   ```bash
   AWS_PROFILE=production pulumi config set --secret --path 'aws:allowedAccountIds[0]' <production account id> --stack shared
   AWS_PROFILE=production pulumi config set --secret vespa-archive-access:vespaAccountId <vespa account id> --stack shared
   ```

2. **Deploy the IAM role**:

   ```bash
   AWS_PROFILE=production pulumi up --stack shared
   ```

3. **Get the role ARN**:

   ```bash
   AWS_PROFILE=production pulumi stack output vespa_archive_access_role_arn --stack shared
   ```

4. **Register the role ARN in Vespa Cloud Console**:
   - Navigate to your Vespa Cloud Console
   - Go to the "archive" tab
   - Enter the role ARN from step 2
   - The role already includes the correct Vespa policy for S3 and KMS access

## Accessing Archive Buckets via AWS CLI

> [!NOTE] Keep in mind that we pay for the S3 egress.

### Finding the bucket names

The S3 URIs are available in the _Archive_ section in the Vespa Console.

The pattern is `<S3_URI>/<Tenant>/<App>`.

For example:

```bash
aws --profile vespa-archive-access --request-payer=requester s3 ls s3://<BUCKET_NAME_FROM_VESPA_CONSOLE>/<TENANT>/<APP>/
                        PRE <INSTANCE>/
```

```bash
aws --profile vespa-archive-access --request-payer=requester s3 cp s3://<BUCKET_NAME_FROM_VESPA_CONSOLE>/<TENANT>/<APP>/<INSTANCE>/default/<HOST>/logs/access/JsonAccessLog.20250623130000.zst ~/Downloads/

download: s3://<BUCKET_NAME_FROM_VESPA_CONSOLE>/<TENANT>/<APP>/<INSTANCE>/default/<HOST>/logs/access/JsonAccessLog.20250623130000.zst to ../../../../Downloads/JsonAccessLog.20250623130000.zst
```

### Method 1: Assume Role Directly

1. **Assume the role**:

   ```bash
   aws sts assume-role \
     --role-arn $(AWS_PROFILE=production pulumi stack output vespa_archive_access_role_arn --stack shared) \
     --role-session-name vespa-archive-access
   ```

2. **Export the temporary credentials**:

   ```bash
   export AWS_ACCESS_KEY_ID=<AccessKeyId from assume-role output>
   export AWS_SECRET_ACCESS_KEY=<SecretAccessKey from assume-role output>
   export AWS_SESSION_TOKEN=<SessionToken from assume-role output>
   ```

3. **Access any archive bucket**:

   ```bash
   # List objects in any environment's archive bucket
   # Note: --request-payer=requester is REQUIRED by Vespa Cloud to ensure
   # data transfer costs are billed to your AWS account (not Vespa's)
   aws s3 ls s3://<BUCKET_NAME_FROM_VESPA_CONSOLE>/ --request-payer=requester

   # Download a specific file
   aws s3 cp s3://<BUCKET_NAME_FROM_VESPA_CONSOLE>/path/to/file.log . --request-payer=requester
   ```

### Method 2: Using AWS CLI Profile

1. **Create a profile with the role**:

   ```bash
   aws configure set role_arn $(AWS_PROFILE=production pulumi stack output vespa_archive_access_role_arn --stack shared) --profile vespa-archive-access
   aws configure set source_profile production --profile vespa-archive-access
   ```

2. **Use the profile to access any environment**:

   ```bash
   # List archive buckets for any environment
   # Note: --request-payer=requester is REQUIRED by Vespa Cloud
   aws s3 ls s3://<BUCKET_NAME_FROM_VESPA_CONSOLE>/ --profile vespa-archive-access --request-payer=requester

   # Download files from any environment
   aws s3 cp s3://<BUCKET_NAME_FROM_VESPA_CONSOLE>/path/to/file.log . --profile vespa-archive-access --request-payer=requester
   ```

## ⚠️ Danger Zone ⚠️

### Deleting Everything to Start Over

If you need to completely remove the infrastructure and ESC environment to start
fresh:

1. **Destroy the Pulumi stack**:

   ```bash
   AWS_PROFILE=production pulumi destroy --stack shared
   ```

2. **Remove the stack**:

   ```bash
   AWS_PROFILE=production pulumi stack rm shared
   ```

3. **Delete the ESC environment**:

   ```bash
   AWS_PROFILE=production pulumi env rm climatepolicyradar/vespa-archive-access/shared
   ```
