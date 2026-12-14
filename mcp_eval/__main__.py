from datetime import datetime
from enum import StrEnum, auto
from functools import partial
from typing import Annotated

import typer

from mcp_eval.framework.agent import ask
from mcp_eval.reporters import json
from mcp_eval.suites.retrieval import dataset
from search.config import TEST_RESULTS_DIR

app = typer.Typer()


class Report(StrEnum):
    json = auto()


@app.command()
def run(
    url: Annotated[str | None, typer.Option()] = None,
    repeat: Annotated[int, typer.Option()] = 1,
    reports: Annotated[list[Report] | None, typer.Option("--report")] = None,
) -> None:
    report = dataset.evaluate_sync(
        partial(ask, url=url),
        max_concurrency=2,
        repeat=repeat,
    )
    if Report.json in (reports or []):
        json.report(report, (path := TEST_RESULTS_DIR / f"mcp_{datetime.now():%Y%m%d_%H%M}.json"))
        typer.echo(f"JSON report written to {path}")

    report.print(include_reasons=True)


if __name__ == "__main__":
    app()
