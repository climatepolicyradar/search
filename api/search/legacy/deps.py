from typing import Annotated

from fastapi import Depends

from api.filters import FILTERS_GRAMMAR_DESCRIPTION, _filters_dependency
from api.search.legacy.service import LegacySearchService
from api.state import StateDep
from search.engines.vespa_query.filters import Filter


def _legacy_search_service(state: StateDep) -> LegacySearchService:
    return state.legacy_search_service


LegacySearchServiceDep = Annotated[
    LegacySearchService,
    Depends(_legacy_search_service),
]

LegacyFilterDep = Annotated[
    Filter | None,
    Depends(
        _filters_dependency(
            f"{FILTERS_GRAMMAR_DESCRIPTION}Supported: `id` (`contains`), `labels.value.id` and `labels.value.type` "
            "(`contains` / `not_contains`), and `attributes.published_date`. Anything else is a 400."
        )
    ),
]
