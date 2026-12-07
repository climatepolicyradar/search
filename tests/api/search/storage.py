from dataclasses import dataclass

from api.search.models import SearchHit, SearchPage
from search.engines import OrderBy, Pagination
from search.engines.vespa_query.filters import Filter


@dataclass(frozen=True)
class SearchRequest:
    query: str | None
    filters: Filter | None
    order_by: list[OrderBy]
    pagination: Pagination
    msm: float
    bolding: bool


class StubDocumentSearchStorage:
    def __init__(self) -> None:
        self._hits: list[SearchHit] = []
        self._error: Exception | None = None
        self.requests: list[SearchRequest] = []

    def add(self, *hits: SearchHit) -> None:
        self._hits.extend(hits)

    def fail_with(self, error: Exception) -> None:
        self._error = error

    async def search(
        self,
        query: str | None,
        filters: Filter | None,
        order_by: list[OrderBy],
        pagination: Pagination,
        msm: float,
        bolding: bool,
    ) -> SearchPage:
        self.requests.append(
            SearchRequest(
                query=query,
                filters=filters,
                order_by=order_by,
                pagination=pagination,
                msm=msm,
                bolding=bolding,
            )
        )
        if self._error is not None:
            raise self._error
        start = (pagination.page_token - 1) * pagination.page_size
        return SearchPage(
            hits=self._hits[start : start + pagination.page_size],
            total_size=len(self._hits),
        )
