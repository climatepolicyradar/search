from collections.abc import Iterable
from typing import Annotated

from fastmcp.exceptions import ToolError
from fastmcp.tools import tool
from pydantic import Field

from api.mcp import descriptions
from api.mcp.filters import Category, FilterArgError, Region, build_filter
from api.mcp.models import (
    PassageHit,
    PassageInContext,
    PassageResults,
    dedupe_passages,
    title_id,
    worth_quoting,
)
from api.mcp.tools import DEFAULT_LIMIT, READ_ONLY, Limit
from api.passages.deps import DocumentSearchEngineDep, PassageServiceDep
from api.passages.storage import DEFAULT_RANKING_PROFILE
from search.engines import OrderBy, Pagination
from search.engines.dev_vespa.documents_search_engine import DocumentSearchEngine
from search.engines.vespa_query.filters import FieldFilter, Filter
from search.passage import Passage

# Passages are fetched with headroom, so dropping repeats and headings still
# leaves `limit` results.
PASSAGE_OVERFETCH = 2
MAX_CONTEXT_PASSAGES = 3


async def document_titles(passages: Iterable[Passage], documents: DocumentSearchEngine) -> dict[str, str]:
    """
    Titles for the documents these passages come from, in one query.

    Passages don't carry a title, and without one the model needs an extra
    call per document just to say what it's quoting.
    """
    ids = list(dict.fromkeys(title_id(passage) for passage in passages))
    if not ids:
        return {}
    results = await documents.asearch(
        query=None,
        pagination=Pagination(page_token=1, page_size=len(ids)),
        order_by=[],
        filters=Filter(
            op="or",
            filters=[FieldFilter(field="id", op="contains", value=document_id) for document_id in ids],
        ),
    )
    return {document.id: document.title for document in results.results}


@tool(description=descriptions.SEARCH_PASSAGES, annotations=READ_ONLY)
async def search_passages(
    service: PassageServiceDep,
    documents: DocumentSearchEngineDep,
    query: Annotated[str, Field(description=descriptions.QUERY)],
    document_ids: Annotated[list[str] | None, Field(description=descriptions.DOCUMENT_IDS)] = None,
    geographies: Annotated[list[str] | None, Field(description=descriptions.GEOGRAPHIES)] = None,
    regions: Annotated[list[Region] | None, Field(description=descriptions.REGIONS)] = None,
    categories: Annotated[list[Category] | None, Field(description=descriptions.CATEGORIES)] = None,
    topics: Annotated[list[str] | None, Field(description=descriptions.TOPICS)] = None,
    limit: Annotated[Limit, Field(description=descriptions.PASSAGE_LIMIT)] = DEFAULT_LIMIT,
) -> PassageResults:
    pagination = Pagination(page_token=1, page_size=limit * PASSAGE_OVERFETCH)
    order_by = [OrderBy(field="relevance", direction="desc")]
    if document_ids:
        # `search_within` ORs filters with the query, so label filters
        # would widen the search. Raise so the model knows they weren't applied.
        if geographies or regions or categories or topics:
            raise FilterArgError(
                "document_ids can't be combined with geographies, regions, "
                "categories or topics. The documents are already chosen, "
                "so search within them using just the query."
            )
        results = await service.search_within(
            ranking_profile=DEFAULT_RANKING_PROFILE,
            document_ids=document_ids,
            pagination=pagination,
            order_by=order_by,
            bolding=False,
            filters=None,
            query=query,
            msm=0.0,
        )
    else:
        results = await service.search(
            ranking_profile=DEFAULT_RANKING_PROFILE,
            pagination=pagination,
            order_by=order_by,
            bolding=False,
            query=query,
            filters=build_filter(
                geographies=geographies,
                categories=categories,
                for_passages=True,
                regions=regions,
                topics=topics,
            ),
        )
    quotable = [passage for passage in results.results if worth_quoting(passage)]
    kept = dedupe_passages(quotable)
    titles = await document_titles(kept[:limit], documents)
    return PassageResults(
        results=[PassageHit.from_passage(passage, titles) for passage in kept[:limit]],
        has_more=len(kept) > limit or len(results.results) >= pagination.page_size,
    )


@tool(description=descriptions.GET_PASSAGE, annotations=READ_ONLY)
async def get_passage(
    service: PassageServiceDep,
    documents: DocumentSearchEngineDep,
    text_block_id: Annotated[str, Field(description=descriptions.TEXT_BLOCK_ID)],
    context: Annotated[int, Field(ge=0, le=MAX_CONTEXT_PASSAGES, description=descriptions.CONTEXT)] = 1,
) -> PassageInContext:
    passages = await service.get_with_context(text_block_id, context)
    if passages is None:
        raise ToolError(f"No passage with id {text_block_id!r}. Use a text_block_id from search_passages.")
    position = [passage.text_block_id for passage in passages].index(text_block_id)
    titles = await document_titles(passages[position : position + 1], documents)
    hits = [PassageHit.from_passage(passage, titles, max_chars=None) for passage in passages]
    return PassageInContext(
        passage=hits[position],
        before=hits[:position],
        after=hits[position + 1 :],
    )
