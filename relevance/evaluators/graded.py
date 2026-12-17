from dataclasses import dataclass, field
from math import log2

from pydantic_evals.evaluators import EvaluationReason, Evaluator, EvaluatorContext

from relevance.evaluators.evaluator import HasId, HasResults


@dataclass(frozen=True)
class Judgments:
    three: dict[str, str] = field(default_factory=dict)
    two: dict[str, str] = field(default_factory=dict)
    one: dict[str, str] = field(default_factory=dict)

    def grades(self) -> dict[str, int]:
        """Each judged ID's grade."""
        return {
            **dict.fromkeys(self.one, 1),
            **dict.fromkeys(self.two, 2),
            **dict.fromkeys(self.three, 3),
        }

    def titles(self) -> dict[str, str]:
        """Each judged ID's title."""
        return {**self.one, **self.two, **self.three}


def dcg(grades: list[int]) -> float:
    """Discounted cumulative gain of grades in rank order."""
    return sum((2**grade - 1) / log2(rank + 2) for rank, grade in enumerate(grades))


@dataclass
class NDCG[I](Evaluator[I, HasResults[HasId], object]):
    judgments: Judgments
    k: int = 10

    def get_default_evaluation_name(self) -> str:
        """Name the metric after the cutoff it scores."""
        return f"ndcg@{self.k}"

    def evaluate(
        self,
        ctx: EvaluatorContext[I, HasResults[HasId], object],
    ) -> EvaluationReason:
        """Score the top k against the ideal ordering of the judged results; anything unjudged counts as irrelevant."""
        grades = self.judgments.grades()
        titles = self.judgments.titles()
        top_k = [result.id for result in ctx.output.results[: self.k]]
        ideal = sorted(grades, key=lambda id: -grades[id])[: self.k]
        missing = [f"{titles[id]} ({grades[id]})" for id in ideal if id not in top_k]
        gains = [grades.get(id, 0) for id in top_k]
        ideal_gains = [grades[id] for id in ideal]
        return EvaluationReason(
            value=dcg(gains) / dcg(ideal_gains),
            reason=f"missing from top {self.k}: {missing}" if missing else None,
        )
