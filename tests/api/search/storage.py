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


@dataclass(frozen=True)
class IdsRequest:
    query: str | None
    filters: Filter | None
    order_by: list[OrderBy]
    limit: int
    msm: float


@dataclass(frozen=True)
class LabelCountsRequest:
    query: str | None
    filters: Filter | None
    label_types: list[str]
    msm: float


class StubDocumentSearchStorage:
    def __init__(self) -> None:
        self._hits: list[SearchHit] = []
        self._error: Exception | None = None
        self.requests: list[SearchRequest] = []
        self.ids_requests: list[IdsRequest] = []
        self.label_counts_requests: list[LabelCountsRequest] = []
        self._label_counts: dict[str, int] = {}

    def add(self, *hits: SearchHit) -> None:
        self._hits.extend(hits)

    def fail_with(self, error: Exception) -> None:
        self._error = error

    def count_labels(self, counts: dict[str, int]) -> None:
        self._label_counts = counts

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

    async def ids(
        self,
        query: str | None,
        filters: Filter | None,
        order_by: list[OrderBy],
        limit: int,
        msm: float,
    ) -> list[str]:
        self.ids_requests.append(
            IdsRequest(
                query=query,
                filters=filters,
                order_by=order_by,
                limit=limit,
                msm=msm,
            )
        )
        if self._error is not None:
            raise self._error
        return [hit.id for hit in self._hits[:limit]]

    async def label_counts(
        self,
        query: str | None,
        filters: Filter | None,
        label_types: list[str],
        msm: float,
    ) -> dict[str, int]:
        self.label_counts_requests.append(
            LabelCountsRequest(
                query=query,
                filters=filters,
                label_types=label_types,
                msm=msm,
            )
        )
        if self._error is not None:
            raise self._error
        return self._label_counts
