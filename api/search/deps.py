from typing import Annotated

from fastapi import Depends
from fastmcp.dependencies import Depends as McpDepends

from api.filters import FILTERS_GRAMMAR_DESCRIPTION, _filters_dependency
from api.search.service import SearchService
from api.search.storage import DocumentSearchStorage
from api.state import StateDep
from search.engines.vespa_query.filters import Filter


def _search_service(state: StateDep) -> SearchService:
    return state.search_service


def _document_search_storage(state: StateDep) -> DocumentSearchStorage:
    return state.document_search


DocumentSearchStorageDep = Annotated[
    DocumentSearchStorage,
    Depends(_document_search_storage),
]


SearchServiceDep = Annotated[
    SearchService,
    Depends(_search_service),
    McpDepends(_search_service),
]

SearchFilterDep = Annotated[
    Filter | None,
    Depends(
        _filters_dependency(
            f"{FILTERS_GRAMMAR_DESCRIPTION}Supported: `labels.value.id` and `labels.value.type` "
            "(`contains` / `not_contains`), and `attributes.published_date`. Anything else is a 400."
        )
    ),
]
