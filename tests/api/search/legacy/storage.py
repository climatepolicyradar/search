from dataclasses import dataclass

from api.search.legacy.models import LegacyDocumentFields, LegacyHit, LegacyPage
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


class StubLegacyDocumentStorage:
    def __init__(self) -> None:
        self._hits: list[LegacyHit] = []
        self._documents: dict[str, LegacyDocumentFields] = {}
        self._error: Exception | None = None
        self.requests: list[SearchRequest] = []

    def add(self, *hits: LegacyHit) -> None:
        self._hits.extend(hits)

    def store(self, document_id: str, fields: LegacyDocumentFields) -> None:
        self._documents[document_id] = fields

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
    ) -> LegacyPage:
        self.requests.append(
            SearchRequest(
                pagination=pagination,
                order_by=order_by,
                filters=filters,
                bolding=bolding,
                query=query,
                msm=msm,
            )
        )
        if self._error is not None:
            raise self._error
        return LegacyPage(hits=self._hits, total_size=len(self._hits))

    async def get(self, document_id: str) -> LegacyDocumentFields | None:
        if self._error is not None:
            raise self._error
        return self._documents.get(document_id)
