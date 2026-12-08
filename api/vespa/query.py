import hashlib
from dataclasses import dataclass
from typing import Any


class UnsupportedFilter(Exception):
    def __init__(self, field: str) -> None:
        super().__init__(f"filtering on {field!r} is not supported")
        self.field = field


@dataclass(frozen=True)
class QueryPart:
    clause: str
    parameters: dict[str, Any]

    @classmethod
    def of(cls, template: str, value: str | int) -> "QueryPart":
        """Put `value` into `template`'s `{}` as a parameter named after the value."""
        name = "p" + hashlib.sha256(str(value).encode()).hexdigest()[:16]
        return cls(clause=template.format(f"@{name}"), parameters={name: value})

    @classmethod
    def join(cls, op: str, parts: list["QueryPart"]) -> "QueryPart":
        """Combine `parts` with `op`, bracketed, keeping every part's parameters."""
        return cls(
            clause="(" + f" {op} ".join(part.clause for part in parts) + ")",
            parameters={name: value for part in parts for name, value in part.parameters.items()},
        )

    def wrap(self, template: str) -> "QueryPart":
        """Put this clause into `template`'s `{}`, keeping its parameters."""
        return QueryPart(clause=template.format(self.clause), parameters=self.parameters)
