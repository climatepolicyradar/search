from datetime import date
from typing import Annotated

from fastmcp.tools import tool
from pydantic import Field

from api.mcp import descriptions
from api.mcp.filters import Category, Region, ResponseArea, build_filter
from api.mcp.tools import DEFAULT_LIMIT, READ_ONLY, Limit
from api.search.deps import SearchServiceDep
from api.search.schemas import MCPSearchResult, MCPSearchResults
from search.engines import OrderBy, Pagination


@tool(description=descriptions.SEARCH_DOCUMENTS, annotations=READ_ONLY)
async def search_documents(
    service: SearchServiceDep,
    query: Annotated[str, Field(description=descriptions.QUERY)],
    geographies: Annotated[list[str] | None, Field(description=descriptions.GEOGRAPHIES)] = None,
    regions: Annotated[list[Region] | None, Field(description=descriptions.REGIONS)] = None,
    categories: Annotated[list[Category] | None, Field(description=descriptions.CATEGORIES)] = None,
    response_areas: Annotated[list[ResponseArea] | None, Field(description=descriptions.RESPONSE_AREAS)] = None,
    topics: Annotated[list[str] | None, Field(description=descriptions.TOPICS)] = None,
    published_after: Annotated[date | None, Field(description=descriptions.PUBLISHED_AFTER)] = None,
    published_before: Annotated[date | None, Field(description=descriptions.PUBLISHED_BEFORE)] = None,
    limit: Annotated[Limit, Field(description=descriptions.DOCUMENT_LIMIT)] = DEFAULT_LIMIT,
    page: Annotated[int, Field(ge=1, description=descriptions.PAGE)] = 1,
) -> MCPSearchResults:
    found = await service.search(
        order_by=[OrderBy(field="relevance", direction="desc")],
        query=query,
        msm=0.0,
        bolding=False,
        pagination=Pagination(
            page_token=page,
            page_size=limit,
        ),
        filters=build_filter(
            published_before=published_before,
            published_after=published_after,
            response_areas=response_areas,
            geographies=geographies,
            categories=categories,
            regions=regions,
            topics=topics,
        ),
    )
    return MCPSearchResults(
        results=[MCPSearchResult.from_result(result) for result in found.results],
        has_more=found.total_size > page * limit,
    )
