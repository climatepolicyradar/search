import time
from http import HTTPStatus

from fastapi import APIRouter, Depends, HTTPException, Query

from api.models import ItemResponse, SearchResponse
from api.responses import ITEM_RESPONSES, SEARCH_RESPONSES
from api.search.legacy.deps import LegacyFilterDep, LegacySearchServiceDep
from api.utils import MsmQuery, documents_order_by, pagination
from search.data_in_models import Document
from search.engines import OrderBy, Pagination

router = APIRouter(tags=["legacy"])


@router.get(
    "/documents/{document_id}",
    response_model=ItemResponse[Document],
    responses=ITEM_RESPONSES,
)
async def read_document(
    document_id: str,
    service: LegacySearchServiceDep,
) -> ItemResponse[Document]:
    """Fetches a document from the legacy documents schema by id."""
    document = await service.get(document_id)
    if document is None:
        raise HTTPException(
            status_code=HTTPStatus.NOT_FOUND,
            detail="Document not found",
        )
    return ItemResponse(data=document)


@router.get(
    "/documents",
    response_model=SearchResponse[Document],
    responses=SEARCH_RESPONSES,
)
async def read_documents(
    filters: LegacyFilterDep,
    service: LegacySearchServiceDep,
    query: str | None = Query(None, description="What are you looking for?"),
    page: Pagination = Depends(pagination),
    order_by: list[OrderBy] = Depends(documents_order_by),
    bolding: bool = False,
    msm: MsmQuery = 0.0,
) -> SearchResponse[Document]:
    """Searches the legacy documents schema."""
    start = time.perf_counter()
    results = await service.search(
        pagination=page,
        order_by=order_by,
        filters=filters,
        bolding=bolding,
        query=query,
        msm=msm,
    )
    return SearchResponse[Document](
        took_ms=int((time.perf_counter() - start) * 1000),
        total_size=results.total_size,
        results=results.results,
        total_pages=0,
        page_size=0,
        page=0,
    )
