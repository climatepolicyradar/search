from fastapi import APIRouter, Depends, Query
from fastapi.responses import StreamingResponse
from pydantic import HttpUrl

from api.download.deps import DownloadServiceDep
from api.download.schemas import Column
from api.responses import SEARCH_RESPONSES
from api.search.deps import SearchFilterDep
from api.utils import MsmQuery, documents_order_by
from search.engines import OrderBy

router = APIRouter(tags=["download"])


@router.get(
    "/documents:download",
    responses=SEARCH_RESPONSES,
)
async def download_documents(
    filters: SearchFilterDep,
    service: DownloadServiceDep,
    query: str | None = Query(None, description="What are you looking for?"),
    order_by: list[OrderBy] = Depends(documents_order_by),
    max_results: int = Query(
        500,
        gt=0,
        le=500,
        description=(
            "Maximum number of documents to include, most-relevant first. "
            "Defaults to 500, which is also the maximum."
        ),
    ),
    columns: list[Column] | None = Query(
        None,
        description=(
            "The columns to include, in the order given. Repeat the parameter "
            "per column. Omitted gives the default column set."
        ),
    ),
    base_url: HttpUrl | None = Query(
        None,
        description=(
            "Origin of the app the download is for, e.g. "
            "https://app.climatepolicyradar.org. Required when URL or "
            "BUNDLE_URL is among the columns."
        ),
    ),
    msm: MsmQuery = 0.0,
) -> StreamingResponse:
    """
    Download the current search's results as a CSV, one row per document.

    Path is `/documents:download` (an AIP-136 custom method on the
    `documents` resource, @see: https://google.aip.dev/136) rather than
    `/documents/download`, so it can never collide with `/documents/{document_id}`.
    """
    return StreamingResponse(
        media_type="text/csv",
        headers={"Content-Disposition": "attachment; filename=search-results.csv"},
        content=await service.csv(
            max_results=max_results,
            order_by=order_by,
            base_url=base_url,
            columns=columns,
            filters=filters,
            query=query,
            msm=msm,
        ),
    )
