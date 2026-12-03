from prefect.runtime import deployment, flow_run

from prefect import flow
from vespa_feeder.slack_notify import SlackNotify
from vespa_feeder.stream.metrics import MetricsSink
from vespa_feeder.stream.operations import to_operation
from vespa_feeder.stream.progress import parse_stats
from vespa_feeder.stream.s3 import S3Source
from vespa_feeder.stream.stream import RUN_TIMEOUT_SECONDS, skip_failures
from vespa_feeder.stream.vespa import VespaFeed, only_if_changed
from vespa_feeder.telemetry import force_flush, shutdown, tracer


def feed_candidate_search_result(feed: VespaFeed, metrics: MetricsSink) -> None:
    """Feed the latest candidate search result export into Vespa."""
    source = S3Source(bucket="cpr-production-data-lake-fusion", prefix="vespa/vespa_candidate_search_result/")
    updates = source.chain(skip_failures(to_operation("candidate_search_result"))).chain(only_if_changed)
    updates.chain(feed.feed).chain(parse_stats).run(metrics.drain)


@flow(
    name="search-vespa-feeder-candidate-search-result",
    description="Feed candidate search results JSONL exported from fusion.published.vespa_candidate_search_result into Vespa",
    timeout_seconds=RUN_TIMEOUT_SECONDS,
    log_prints=True,
    on_completion=[SlackNotify.on_success],
    on_failure=[SlackNotify.on_failure],
    on_crashed=[SlackNotify.on_crashed],
    on_cancellation=[SlackNotify.on_cancellation],
)
def candidate_search_result_feeder_flow() -> None:
    try:
        with tracer.start_as_current_span("vespa_feeder"):
            feed = VespaFeed.create_from_ssm()
            metrics = MetricsSink(
                deployment_name=deployment.name or "local",
                run_name=flow_run.name or "unknown",
            )
            feed_candidate_search_result(feed=feed, metrics=metrics)
    finally:
        force_flush()
        shutdown()
