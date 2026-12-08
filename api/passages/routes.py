from typing import Annotated

from fastapi import APIRouter, Depends, Query

from api.filters import PassagesFilterDep
from api.models import SearchResponse
from api.passages.deps import PassageServiceDep, RankProfileDep
from api.responses import SEARCH_RESPONSES
from api.utils import pagination, passages_order_by
from search.engines import OrderBy, Pagination
from search.passage import Passage

router = APIRouter(tags=["passages"])

PassageMsmQuery = Annotated[
    float,
    Query(
        ge=0.0,
        le=1.0,
        description=(
            "Minimum Should Match for `query`: the fraction of its terms a passage "
            "must contain to match on the text. A passage matching `filters` is "
            "kept regardless. 0 (default) leaves every term optional; 1 requires all."
        ),
    ),
]


@router.get(
    "/passages",
    response_model=SearchResponse[Passage],
    responses=SEARCH_RESPONSES,
)
async def read_passages(
    filters: PassagesFilterDep,
    ranking_profile: RankProfileDep,
    service: PassageServiceDep,
    query: str | None = Query(None, description="What are you looking for?"),
    pagination: Pagination = Depends(pagination),
    order_by: list[OrderBy] = Depends(passages_order_by),
    bolding: bool = False,
) -> SearchResponse[Passage]:
    results = await service.search(
        ranking_profile=ranking_profile,
        pagination=pagination,
        order_by=order_by,
        filters=filters,
        bolding=bolding,
        query=query,
    )
    return SearchResponse[Passage](
        total_size=results.total_size,
        results=results.results,
        previous_page=None,
        next_page=None,
        total_pages=0,
        page_size=0,
        page=0,
    )


@router.get(
    "/passages:within",
    response_model=SearchResponse[Passage],
    responses=SEARCH_RESPONSES,
)
async def read_passages_within(
    filters: PassagesFilterDep,
    ranking_profile: RankProfileDep,
    service: PassageServiceDep,
    document_id: list[str] = Query(
        ...,
        min_length=1,
        description=(
            "Search the passages of these documents. A Principal's id covers "
            "every one of its members."
        ),
    ),
    query: str | None = Query(None, description="What are you looking for?"),
    msm: PassageMsmQuery = 0.0,
    pagination: Pagination = Depends(pagination),
    order_by: list[OrderBy] = Depends(passages_order_by),
    bolding: bool = False,
) -> SearchResponse[Passage]:
    results = await service.search_within(
        ranking_profile=ranking_profile,
        document_ids=document_id,
        pagination=pagination,
        order_by=order_by,
        filters=filters,
        bolding=bolding,
        query=query,
        msm=msm,
    )
    return SearchResponse[Passage](
        total_size=results.total_size,
        results=results.results,
        previous_page=None,
        next_page=None,
        total_pages=0,
        page_size=0,
        page=0,
    )
