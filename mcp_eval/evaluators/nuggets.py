from collections.abc import Sequence
from dataclasses import dataclass, field
from enum import StrEnum, auto

from pydantic_evals.evaluators import Evaluator, EvaluatorContext
from pydantic_evals.evaluators.evaluator import EvaluationScalar


class Importance(StrEnum):
    vital = auto()
    okay = auto()


@dataclass
class Nugget:
    name: str
    importance: Importance
    aliases: list[str] = field(default_factory=list)


def weight(nugget: Nugget) -> float:
    return 1.0 if nugget.importance == Importance.vital else 0.5


def mentioned(nugget: Nugget, text: str) -> bool:
    return any(name.casefold() in text.casefold() for name in [nugget.name, *nugget.aliases])


def recall(nuggets: Sequence[Nugget], found: Sequence[Nugget]) -> float:
    return sum(weight(n) for n in nuggets if n in found) / sum(weight(n) for n in nuggets)


@dataclass
class Nuggets(Evaluator[str, str, None]):
    nuggets: list[Nugget]

    def evaluate(self, ctx: EvaluatorContext[str, str, None]) -> dict[str, EvaluationScalar]:
        """Whether each nugget is mentioned, plus vital and weighted recall."""
        found = [n for n in self.nuggets if mentioned(n, ctx.output)]
        vital = [n for n in self.nuggets if n.importance == Importance.vital]
        return {
            **{n.name: n in found for n in self.nuggets},
            "weighted_recall": recall(self.nuggets, found),
            "vital_recall": recall(vital, found),
        }
