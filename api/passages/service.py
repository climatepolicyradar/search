from api.passages.models import PassagePage
from api.passages.schemas import PassageResults
from api.passages.storage import PassageStorage
from search.engines import OrderBy, Pagination
from search.engines.vespa_query.filters import Filter
from search.engines.vespa_query.query_text_modifiers import _parse_query
from search.passage import Passage
from search.query_rewrites import expansion_patterns


def _results(page: PassagePage, query: str | None, bolding: bool) -> PassageResults:
    free_text = _parse_query(query).free_text
    expansions = expansion_patterns(free_text) if bolding and free_text else []
    return PassageResults(
        results=[Passage.from_vespa_passage(vespa_passage=hit, rule_expansions=expansions, bolding=bolding) for hit in page.hits],
        total_size=page.total_size,
    )


class PassageService:
    def __init__(self, storage: PassageStorage) -> None:
        self._storage = storage

    async def search(
        self,
        query: str | None,
        filters: Filter | None,
        order_by: list[OrderBy],
        pagination: Pagination,
        bolding: bool,
        ranking_profile: str,
    ) -> PassageResults:
        """Search every passage, returning one page of those matching both the query and the filters."""
        page = await self._storage.search(
            ranking_profile=ranking_profile,
            pagination=pagination,
            order_by=order_by,
            filters=filters,
            bolding=bolding,
            query=query,
        )
        return _results(page=page, query=query, bolding=bolding)

    async def search_within(
        self,
        document_ids: list[str],
        query: str | None,
        filters: Filter | None,
        order_by: list[OrderBy],
        pagination: Pagination,
        msm: float,
        bolding: bool,
        ranking_profile: str,
    ) -> PassageResults:
        """Search the documents' passages, returning one page of those matching either the query or the filters."""
        page = await self._storage.search_within(
            ranking_profile=ranking_profile,
            document_ids=document_ids,
            pagination=pagination,
            order_by=order_by,
            filters=filters,
            bolding=bolding,
            query=query,
            msm=msm,
        )
        return _results(page=page, query=query, bolding=bolding)

    async def get_with_context(self, text_block_id: str, context: int) -> list[Passage] | None:
        """Fetch one passage with up to `context` passages either side of it, or None when there is no such passage."""
        passage = await self._storage.get(text_block_id)
        if passage is None:
            return None

        neighbours = await self._storage.neighbours(
            document_id=passage.document_id,
            idx=passage.idx,
            context=context,
        )
        return [Passage.from_vespa_passage(vespa_passage=hit) for hit in neighbours]
