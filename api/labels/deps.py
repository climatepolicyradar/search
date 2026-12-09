from typing import Annotated

from fastapi import Depends
from fastmcp.dependencies import Depends as McpDepends

from api.filters import FILTERS_GRAMMAR_DESCRIPTION, _filters_dependency
from api.labels.service import LabelService
from api.state import StateDep
from search.engines.vespa_query.filters import Filter


def _label_service(state: StateDep) -> LabelService:
    return state.label_service


LabelServiceDep = Annotated[
    LabelService,
    Depends(_label_service),
    McpDepends(_label_service),
]

LabelFilterDep = Annotated[
    Filter | None,
    Depends(
        _filters_dependency(
            f"{FILTERS_GRAMMAR_DESCRIPTION}Supported: `id`, `type`, `value`, `labels.type`, `labels.value.id`, "
            "`labels.value.type` and `labels.value.value` (`contains` / `not_contains`). Anything else is a 400."
        )
    ),
]
