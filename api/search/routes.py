from fastapi import APIRouter, Depends, Query

from api.models import SearchResponse
from api.responses import SEARCH_RESPONSES
from api.search import schemas
from api.search.deps import SearchFilterDep, SearchServiceDep
from api.utils import MsmQuery, documents_order_by, pagination
from search.engines import OrderBy, Pagination

router = APIRouter(tags=["search"])


@router.get(
    "/documents:search",
    response_model=SearchResponse[schemas.SearchResult],
    responses=SEARCH_RESPONSES,
)
async def search_documents(
    filters: SearchFilterDep,
    service: SearchServiceDep,
    query: str | None = Query(None, description="What are you looking for?"),
    page: Pagination = Depends(pagination),
    order_by: list[OrderBy] = Depends(documents_order_by),
    bolding: bool = False,
    msm: MsmQuery = 0.0,
) -> SearchResponse[schemas.SearchResult]:
    """Searches principals, one result per thing you'd see on the page."""
    return await service.search(
        pagination=page,
        order_by=order_by,
        filters=filters,
        bolding=bolding,
        query=query,
        msm=msm,
    )
