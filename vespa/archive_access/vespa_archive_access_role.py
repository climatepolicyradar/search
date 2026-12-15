"""Component resource for Vespa Cloud archive access IAM role."""

import json

import pulumi  # type: ignore
import pulumi_aws as aws  # type: ignore


class VespaArchiveAccessRole(pulumi.ComponentResource):
    """
    A component resource for creating Vespa Cloud archive access IAM role.

    This role provides access to Vespa Cloud archive S3 buckets across all environments
    with the official Vespa-provided policy including S3 and KMS permissions.

    :param name: Unique name for the component
    :type name: str
    :param production_account_id: AWS account ID that can assume this role
    :type production_account_id: str
    :param vespa_account_id: Vespa Cloud account ID whose KMS keys the role can use
    :type vespa_account_id: pulumi.Input[str]
    :param tags: Optional tags to apply to resources
    :type tags: Optional[dict]
    :param opts: Resource options
    :type opts: Optional[pulumi.ResourceOptions]
    """

    def __init__(
        self,
        name: str,
        production_account_id: str,
        vespa_account_id: pulumi.Input[str],
        tags: dict | None = None,
        opts: pulumi.ResourceOptions | None = None,
    ):
        super().__init__("pkg:index:VespaArchiveAccessRole", name, None, opts)
        self.name = name

        # Build trust policy for production account access only
        # Note: Using :root allows any principal in the production account to assume this role.
        # This is appropriate here because:
        # 1. We're trusting our own production account (not external accounts)
        # 2. The role itself has limited permissions (only Vespa archive S3 read access)
        # 3. Additional access controls should be enforced via IAM policies on the principals
        # 4. This follows AWS best practices for cross-account access within the same organization
        trusted_principals = [f"arn:aws:iam::{production_account_id}:root"]

        self.role = aws.iam.Role(
            f"{self.name}-role",
            name=f"{self.name}-role",
            assume_role_policy=json.dumps(
                {
                    "Version": "2012-10-17",
                    "Statement": [
                        {
                            "Effect": "Allow",
                            "Principal": {"AWS": trusted_principals},
                            "Action": "sts:AssumeRole",
                        }
                    ],
                }
            ),
            description="IAM role for accessing all Vespa Cloud archive S3 buckets",
            tags=tags or {},
            opts=pulumi.ResourceOptions(parent=self),
        )

        self.policy = aws.iam.RolePolicy(
            f"{self.name}-policy",
            role=self.role.name,
            policy=pulumi.Output.from_input(vespa_account_id).apply(
                lambda account_id: json.dumps(
                    {
                        "Version": "2012-10-17",
                        "Statement": [
                            {
                                "Sid": "VisualEditor0",
                                "Effect": "Allow",
                                "Action": [
                                    "s3:ListBucket",
                                    "s3:GetObject",
                                    "kms:Decrypt",
                                ],
                                "Resource": [
                                    f"arn:aws:kms:*:{account_id}:key/*",
                                    "arn:aws:s3:::vespa-cloud-data-*",
                                ],
                            }
                        ],
                    }
                )
            ),
            name=f"{self.name}-policy",
            opts=pulumi.ResourceOptions(parent=self),
        )

        self.register_outputs(
            {
                "role_arn": self.role.arn,
                "role_name": self.role.name,
                "policy_name": self.policy.name,
            }
        )
