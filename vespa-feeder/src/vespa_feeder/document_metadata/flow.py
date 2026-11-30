from typing import Any

from prefect.runtime import deployment, flow_run

from prefect import flow
from vespa_feeder.slack_notify import SlackNotify
from vespa_feeder.stream.metrics import MetricsSink
from vespa_feeder.stream.progress import parse_stats
from vespa_feeder.stream.s3 import S3Source
from vespa_feeder.stream.stream import RUN_TIMEOUT_SECONDS, skip_failures
from vespa_feeder.stream.vespa import VespaFeed, only_if_changed
from vespa_feeder.telemetry import force_flush, shutdown, tracer


def document_metadata_update(row: dict[str, Any]) -> dict[str, Any]:
    """Turn a `fusion.published.vespa_document_metadata` row into a Vespa update."""
    document_id = row.get("id")

    if not document_id:
        raise ValueError(f"Fusion document_metadata row has no id: columns={sorted(row)}")

    return {
        "create": True,
        "update": f"id:document_metadata:document_metadata::{document_id}",
        "fields": {column: {"assign": value} for column, value in row.items()},
    }


def feed_document_metadata(feed: VespaFeed, metrics: MetricsSink) -> None:
    """Feed the latest document metadata export into Vespa."""
    source = S3Source(bucket="cpr-production-data-lake-fusion", prefix="vespa/vespa_document_metadata/")
    updates = source.chain(skip_failures(document_metadata_update)).chain(only_if_changed)
    updates.chain(feed.feed).chain(parse_stats).run(metrics.drain)


@flow(
    name="search-vespa-feeder-document-metadata",
    description="Feed document metadata JSONL exported from fusion.published.vespa_document_metadata into Vespa",
    timeout_seconds=RUN_TIMEOUT_SECONDS,
    log_prints=True,
    on_completion=[SlackNotify.on_success],
    on_failure=[SlackNotify.on_failure],
    on_crashed=[SlackNotify.on_crashed],
    on_cancellation=[SlackNotify.on_cancellation],
)
def document_metadata_feeder_flow() -> None:
    try:
        with tracer.start_as_current_span("vespa_feeder"):
            feed = VespaFeed.create_from_ssm()
            metrics = MetricsSink(
                deployment_name=deployment.name or "local",
                run_name=flow_run.name or "unknown",
            )
            feed_document_metadata(feed=feed, metrics=metrics)
    finally:
        force_flush()
        shutdown()
