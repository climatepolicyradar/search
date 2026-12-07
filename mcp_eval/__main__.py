from functools import partial
from typing import Annotated

import typer

from mcp_eval.agent import ask
from mcp_eval.cases import dataset

app = typer.Typer()


@app.command()
def run(
    url: Annotated[str | None, typer.Option()] = None,
    repeat: Annotated[int, typer.Option()] = 1,
) -> None:
    report = dataset.evaluate_sync(
        partial(ask, url=url),
        max_concurrency=2,
        repeat=repeat,
    )
    report.print(include_input=True, include_output=True, include_reasons=True)


if __name__ == "__main__":
    app()
