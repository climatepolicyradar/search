from dataclasses import dataclass

from api.labels.models import LabelPage, VespaLabel
from search.engines import Pagination
from search.engines.vespa_query.filters import Filter


@dataclass(frozen=True)
class SearchRequest:
    query: str | None
    label_type: str | None
    filters: Filter | None
    pagination: Pagination


class StubLabelStorage:
    def __init__(self) -> None:
        self._labels: list[VespaLabel] = []
        self._error: Exception | None = None
        self.requests: list[SearchRequest] = []
        self.all_calls = 0

    def add(self, *labels: VespaLabel) -> None:
        self._labels.extend(labels)

    def fail_with(self, error: Exception) -> None:
        self._error = error

    async def search(
        self,
        query: str | None,
        label_type: str | None,
        filters: Filter | None,
        pagination: Pagination,
    ) -> LabelPage:
        self.requests.append(
            SearchRequest(
                pagination=pagination,
                label_type=label_type,
                filters=filters,
                query=query,
            )
        )
        if self._error is not None:
            raise self._error
        start = (pagination.page_token - 1) * pagination.page_size
        return LabelPage(
            hits=self._labels[start : start + pagination.page_size],
            total_size=len(self._labels),
        )

    async def all(self) -> list[VespaLabel]:
        self.all_calls += 1
        if self._error is not None:
            raise self._error
        return list(self._labels)
