import json
from collections.abc import Iterable
from datetime import datetime
from typing import Any

import wandb
from pydantic import BaseModel
from pydantic_evals.reporting import EvaluationReport
from wandb import Run

from relevance.reporters import common
from search import config


def init(dataset_name: str) -> Run:
    return wandb.init(
        name=f"{common.branch()}-{datetime.now():%y-%m-%d-%H%M}",
        project=f"search_relevance_{dataset_name}",
        config={"dataset": dataset_name},
        entity=config.WANDB_ENTITY,
        mode="online",
    )


def _inputs(inputs: object) -> dict[str, Any]:
    return (
        inputs.model_dump(mode="json")
        if isinstance(inputs, BaseModel)
        else {"query": str(inputs)}
    )


def _cell(value: object) -> object:
    return json.dumps(value) if isinstance(value, list) else value


def _table(
    rows: list[dict[str, Any]],
    outputs: list[str],
    scores: list[str],
) -> wandb.EvalTable:
    present = list(dict.fromkeys(key for row in rows for key in row))
    inputs = [column for column in present if column not in [*outputs, *scores]]
    columns = [*inputs, *scores, *outputs]
    data: list[Iterable[Any]] = [[_cell(row.get(col)) for col in columns] for row in rows]
    return wandb.EvalTable(
        input_columns=inputs,
        score_columns=scores,
        columns=[*columns],
        data=data,
    )


def report[I, O](run: Run, report: EvaluationReport[I, O, dict[str, str]]) -> None:
    assertions: list[dict[str, Any]] = []
    scores: list[dict[str, Any]] = []
    errors: list[dict[str, Any]] = []

    for case in report.cases:
        inputs = {
            "case": case.name,
            **(case.metadata or {}),
            **_inputs(case.inputs),
        }
        for name, assertion in case.assertions.items():
            assertions.append(
                {
                    **inputs,
                    "assertion": name,
                    "passed": assertion.value,
                    "reason": assertion.reason,
                }
            )
        for name, score in case.scores.items():
            scores.append(
                {
                    **inputs,
                    "metric": name,
                    "value": score.value,
                    "reason": score.reason,
                }
            )

    for failure in report.failures:
        errors.append(
            {
                "case": failure.name,
                **(failure.metadata or {}),
                **_inputs(failure.inputs),
                "error": failure.error_message,
            }
        )

    if averages := report.averages():
        run.summary.update({**averages.scores, "pass rate": averages.assertions})

    run.summary["errored"] = len(report.failures)
    tables: dict[str, wandb.EvalTable] = {}

    if assertions:
        tables["assertions"] = _table(
            rows=assertions,
            outputs=["reason"],
            scores=["passed"],
        )

    if scores:
        tables["scores"] = _table(
            rows=scores,
            outputs=["reason"],
            scores=["value"],
        )

    if errors:
        tables["errors"] = _table(
            rows=errors,
            outputs=["error"],
            scores=[],
        )

    run.log(tables)
