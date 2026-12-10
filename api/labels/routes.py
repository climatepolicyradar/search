from fastapi import APIRouter, Depends, Query

from api.labels.deps import LabelFilterDep, LabelServiceDep
from api.models import SearchResponse
from api.responses import SEARCH_RESPONSES
from api.utils import pagination
from search.engines import Pagination
from search.label import LabelSearchResult

router = APIRouter(tags=["labels"])


@router.get(
    "/labels",
    response_model=SearchResponse[LabelSearchResult],
    responses=SEARCH_RESPONSES,
)
async def read_labels(
    filters: LabelFilterDep,
    service: LabelServiceDep,
    query: str | None = Query(None, description="What are you looking for?"),
    type: str | None = None,
    pagination: Pagination = Depends(pagination),
) -> SearchResponse[LabelSearchResult]:
    results = await service.search(
        pagination=pagination,
        filters=filters,
        label_type=type,
        query=query,
    )
    return SearchResponse[LabelSearchResult](
        total_size=results.total_size,
        results=results.results,
        previous_page=None,
        next_page=None,
        total_pages=0,
        page_size=0,
        page=0,
    )
