"""
Vespa Cloud Archive Access Infrastructure.

This module creates an IAM role for accessing Vespa Cloud archive S3 buckets.
"""

import pulumi  # pyright: ignore[reportMissingImports]
from pulumi import Config  # pyright: ignore[reportMissingImports]
from vespa_archive_access_role import VespaArchiveAccessRole

# Get configuration from Pulumi ESC and stack config
config = Config()

# Basic configuration
target_environment = pulumi.get_stack()
project = pulumi.get_project()
NAME_PREFIX = f"{target_environment}-{project}"

# Get configuration from ESC
description = config.require("description")
tags = config.require_object("tags")
policy_fetched_date = config.require("policyFetchedDate")

# Get production account ID from ESC configuration
production_account_id = config.require("productionAccountId")

# Vespa Cloud account whose KMS keys encrypt the archive buckets
vespa_account_id = config.require_secret("vespaAccountId")

# Add environment-specific tags
if isinstance(tags, dict):
    tags["Environment"] = target_environment
    tags["PolicyFetchedDate"] = policy_fetched_date

# Create the Vespa archive role using our component resource
vespa_archive_access_role = VespaArchiveAccessRole(
    NAME_PREFIX,
    production_account_id=production_account_id,
    vespa_account_id=vespa_account_id,
    tags=tags,
    opts=pulumi.ResourceOptions(
        # Add any additional resource options here
        protect=False,  # Set to True for important shared resources
    ),
)

# Export the role ARN and name for consumption by other stacks or manual registration
pulumi.export("vespa_archive_access_role_arn", vespa_archive_access_role.role.arn)
pulumi.export("vespa_archive_access_role_name", vespa_archive_access_role.role.name)
pulumi.export("vespa_archive_access_policy_name", vespa_archive_access_role.policy.name)

# Export additional metadata for operational visibility
pulumi.export(
    "configuration",
    {
        "description": description,
        "tags": tags,
        "policy_fetched_date": policy_fetched_date,
        "environment": target_environment,
    },
)
