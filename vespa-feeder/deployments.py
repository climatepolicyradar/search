"""
Prefect deployment for the vespa-feeder flows.

Run with: `just deploy` from vespa-feeder/
"""

from dataclasses import dataclass
from typing import Any, cast
from uuid import UUID

import boto3
from prefect.client.schemas.objects import (
    TERMINAL_STATES,
    ConcurrencyLimitConfig,
    ConcurrencyLimitStrategy,
)
from prefect.docker import DockerImage
from prefect.events import DeploymentEventTrigger
from prefect.events.schemas.automations import TriggerTypes
from prefect.events.schemas.deployment_triggers import DeploymentTriggerTypes
from prefect.schedules import Cron, Schedule
from prefect.types.entrypoint import EntrypointType
from prefect.variables import Variable
from vespa_feeder.candidate_search_result.flow import (
    candidate_search_result_feeder_flow,
)
from vespa_feeder.document_metadata.flow import document_metadata_feeder_flow
from vespa_feeder.documents.flow import documents_feeder_flow
from vespa_feeder.labels.flow import labels_feeder_flow
from vespa_feeder.passages.flow import passages_feeder_flow

from prefect import Flow

_WORK_POOL = "mvp-prod-ecs"

# A document or passages feed takes hours, so a run that degrades or
# hangs is still going when the next day's schedule fires. Two concurrent feeds
# double the connection load on Vespa and, because both feed the same
# documents from different export snapshots, and it's ambiguous which write wins.
# We ENQUEUE rather than CANCEL_NEW so we don't silently skip any day. A late run
# waits and starts when the one in flight finishes.
_CONCURRENCY_LIMIT = ConcurrencyLimitConfig(
    limit=1,
    collision_strategy=ConcurrencyLimitStrategy.ENQUEUE,
)


@dataclass
class VespaFeederDeployment:
    flow: Flow
    memory: int
    cpu: int


_FEEDS: list[VespaFeederDeployment] = [
    VespaFeederDeployment(flow=labels_feeder_flow, cpu=1024, memory=2048),
    VespaFeederDeployment(flow=document_metadata_feeder_flow, cpu=1024, memory=2048),
    VespaFeederDeployment(flow=documents_feeder_flow, cpu=1024, memory=2048),
    VespaFeederDeployment(flow=candidate_search_result_feeder_flow, cpu=1024, memory=2048),
    VespaFeederDeployment(flow=passages_feeder_flow, cpu=2048, memory=4096),
]


def _deploy(
    feed: VespaFeederDeployment,
    image: DockerImage,
    default_job_variables: dict[str, Any],
    schedules: list[Schedule],
    triggers: list[DeploymentTriggerTypes | TriggerTypes],
) -> UUID:
    deployment_id = cast(
        UUID,
        feed.flow.deploy(
            name=feed.flow.name,
            work_pool_name=_WORK_POOL,
            image=image,
            job_variables={
                **default_job_variables,
                "cpu": feed.cpu,
                "memory": feed.memory,
            },
            concurrency_limit=_CONCURRENCY_LIMIT,
            schedules=schedules,
            triggers=triggers,
            build=False,
            push=False,
            entrypoint_type=EntrypointType.MODULE_PATH,
        ),
    )
    print(f"Deployed {feed.flow.name}")
    return deployment_id


def _after(deployment_id: UUID) -> DeploymentEventTrigger:
    return DeploymentEventTrigger(
        expect={"prefect.flow-run.*"},
        match={"prefect.state-type": sorted(state.value for state in TERMINAL_STATES)},
        match_related={"prefect.resource.id": f"prefect.deployment.{deployment_id}"},
    )


_DEFAULT_JOB_VARIABLES_NAME = "ecs-default-job-variables-prefect-mvp-prod"

if __name__ == "__main__":
    sts = boto3.client("sts")
    account_id = sts.get_caller_identity()["Account"]
    region = boto3.session.Session().region_name
    image_name = f"{account_id}.dkr.ecr.{region}.amazonaws.com/search-vespa-feeder"

    default_job_variables = Variable.get(_DEFAULT_JOB_VARIABLES_NAME)
    if not isinstance(default_job_variables, dict):
        raise ValueError(
            f"Variable {_DEFAULT_JOB_VARIABLES_NAME} not found or is not a dict in Prefect"
        )

    image = DockerImage(
        name=image_name,
        tag="latest",
    )

    # These are and should be run after the other upstream pipeline deployments in ../deployments.py
    # at 3am
    upstream_id = _deploy(
        feed=_FEEDS[0],
        image=image,
        default_job_variables=default_job_variables,
        schedules=[Cron("30 8 * * *", slug=_FEEDS[0].flow.name)],
        triggers=[],
    )
    for feed in _FEEDS[1:]:
        upstream_id = _deploy(
            default_job_variables=default_job_variables,
            triggers=[_after(upstream_id)],
            schedules=[],
            image=image,
            feed=feed,
        )
