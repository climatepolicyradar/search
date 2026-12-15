from dataclasses import dataclass

from api.passages.models import PassagePage
from search.engines import OrderBy, Pagination
from search.engines.vespa_query.filters import Filter
from search.vespa.passage import VespaPassage


@dataclass(frozen=True)
class SearchRequest:
    query: str | None
    filters: Filter | None
    order_by: list[OrderBy]
    pagination: Pagination
    bolding: bool
    ranking_profile: str


@dataclass(frozen=True)
class SearchWithinRequest:
    document_ids: list[str]
    query: str | None
    filters: Filter | None
    order_by: list[OrderBy]
    pagination: Pagination
    msm: float
    bolding: bool
    ranking_profile: str


class StubPassageStorage:
    def __init__(self) -> None:
        self._passages: list[VespaPassage] = []
        self._error: Exception | None = None
        self.requests: list[SearchRequest | SearchWithinRequest] = []

    def add(self, *passages: VespaPassage) -> None:
        self._passages.extend(passages)

    def fail_with(self, error: Exception) -> None:
        self._error = error

    def _page(self, pagination: Pagination) -> PassagePage:
        if self._error is not None:
            raise self._error
        start = (pagination.page_token - 1) * pagination.page_size
        return PassagePage(
            hits=self._passages[start : start + pagination.page_size],
            total_size=len(self._passages),
        )

    async def search(
        self,
        query: str | None,
        filters: Filter | None,
        order_by: list[OrderBy],
        pagination: Pagination,
        bolding: bool,
        ranking_profile: str,
    ) -> PassagePage:
        self.requests.append(
            SearchRequest(
                ranking_profile=ranking_profile,
                pagination=pagination,
                order_by=order_by,
                filters=filters,
                bolding=bolding,
                query=query,
            )
        )
        return self._page(pagination)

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
    ) -> PassagePage:
        self.requests.append(
            SearchWithinRequest(
                ranking_profile=ranking_profile,
                document_ids=document_ids,
                pagination=pagination,
                order_by=order_by,
                filters=filters,
                bolding=bolding,
                query=query,
                msm=msm,
            )
        )
        return self._page(pagination)

    async def get(self, text_block_id: str) -> VespaPassage | None:
        if self._error is not None:
            raise self._error
        return next((passage for passage in self._passages if passage.id == text_block_id), None)

    async def neighbours(self, document_id: str, idx: int, context: int) -> list[VespaPassage]:
        if self._error is not None:
            raise self._error
        nearby = [
            passage
            for passage in self._passages
            if passage.document_id == document_id and abs(passage.idx - idx) <= context
        ]
        return sorted(nearby, key=lambda passage: passage.idx)
