from pathlib import Path

from pydantic_evals.reporting import EvaluationReport, EvaluationReportAdapter


def report(report: EvaluationReport[str, str, None], path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(EvaluationReportAdapter.dump_json(report, indent=2))
