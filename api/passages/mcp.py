from collections.abc import Iterable, Mapping
from typing import Annotated

from fastmcp.exceptions import ToolError
from fastmcp.tools import tool
from pydantic import Field

from api.documents.deps import DocumentMetadataStorageDep
from api.documents.storage import DocumentMetadataStorage
from api.mcp import descriptions
from api.mcp.filters import (
    Category,
    FilterArgError,
    Region,
    build_filter,
    check_topics_exist,
)
from api.mcp.models import (
    PassageHit,
    PassageInContext,
    PassageResults,
    dedupe_passages,
    title_id,
    worth_quoting,
)
from api.mcp.tools import (
    DEFAULT_LIMIT,
    MAX_FILTER_VALUES,
    READ_ONLY,
    FilterValues,
    Limit,
    SearchQuery,
)
from api.passages.deps import PassageServiceDep
from api.passages.storage import DEFAULT_RANKING_PROFILE
from api.taxonomy.deps import TaxonomyServiceDep
from search.engines import OrderBy, Pagination
from search.passage import Passage

# Passages are fetched with headroom, so dropping repeats and headings still
# leaves `limit` results.
PASSAGE_OVERFETCH = 2
MAX_CONTEXT_PASSAGES = 3


async def document_titles(
    passages: Iterable[Passage],
    documents: DocumentMetadataStorage,
    known: Mapping[str, str] | None = None,
) -> dict[str, str]:
    """
    Titles for the documents these passages come from, in one query.

    Passages don't carry a title, and without one the model needs an extra
    call per document just to say what it's quoting.

    :param known: Titles already looked up, which aren't fetched again.
    """
    known = known or {}
    ids = list(dict.fromkeys(document_id for document_id in (title_id(passage) for passage in passages) if document_id not in known))
    if not ids:
        return dict(known)
    return {**known, **{document.id: document.title for document in await documents.documents(ids) if document.title is not None}}


async def check_documents_exist(document_ids: list[str], documents: DocumentMetadataStorage) -> dict[str, str]:
    """
    Raise for an id we don't have, which would otherwise just match nothing.

    :raises FilterArgError: When a document id isn't found
    :return: The documents' titles by id, so they needn't be fetched again
    """
    found = await documents.documents(list(dict.fromkeys(document_ids)))
    found_ids = {document.id for document in found}
    missing = [document_id for document_id in document_ids if document_id not in found_ids]
    if missing:
        raise FilterArgError(f"No document with id {', '.join(map(repr, missing))}. Use search_documents to find a document's id.")
    return {document.id: document.title for document in found if document.title is not None}


@tool(description=descriptions.SEARCH_PASSAGES, annotations=READ_ONLY)
async def search_passages(
    service: PassageServiceDep,
    documents: DocumentMetadataStorageDep,
    taxonomy: TaxonomyServiceDep,
    query: Annotated[SearchQuery, Field(description=descriptions.QUERY)],
    document_ids: Annotated[FilterValues | None, Field(description=descriptions.DOCUMENT_IDS)] = None,
    geographies: Annotated[FilterValues | None, Field(description=descriptions.GEOGRAPHIES)] = None,
    regions: Annotated[list[Region] | None, Field(max_length=MAX_FILTER_VALUES, description=descriptions.REGIONS)] = None,
    categories: Annotated[list[Category] | None, Field(max_length=MAX_FILTER_VALUES, description=descriptions.CATEGORIES)] = None,
    topics: Annotated[FilterValues | None, Field(description=descriptions.TOPICS)] = None,
    limit: Annotated[Limit, Field(description=descriptions.PASSAGE_LIMIT)] = DEFAULT_LIMIT,
) -> PassageResults:
    pagination = Pagination(page_token=1, page_size=limit * PASSAGE_OVERFETCH)
    order_by = [OrderBy(field="relevance", direction="desc")]
    known_titles: dict[str, str] = {}
    if document_ids:
        # `search_within` ORs filters with the query, so label filters
        # would widen the search. Raise so the model knows they weren't applied.
        if geographies or regions or categories or topics:
            raise FilterArgError(
                "document_ids can't be combined with geographies, regions, "
                "categories or topics. The documents are already chosen, "
                "so search within them using just the query."
            )
        known_titles = await check_documents_exist(document_ids, documents)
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
        check_topics_exist(topics, taxonomy)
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
    titles = await document_titles(kept[:limit], documents, known=known_titles)
    return PassageResults(
        results=[PassageHit.from_passage(passage, titles) for passage in kept[:limit]],
        has_more=len(kept) > limit or len(results.results) >= pagination.page_size,
    )


@tool(description=descriptions.GET_PASSAGE, annotations=READ_ONLY)
async def get_passage(
    service: PassageServiceDep,
    documents: DocumentMetadataStorageDep,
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
