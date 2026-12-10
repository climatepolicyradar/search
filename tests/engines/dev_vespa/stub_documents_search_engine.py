from dataclasses import dataclass

from search.data_in_models import Document
from search.engines import ListResponse, OrderBy, Pagination, VespaError
from search.engines.dev_vespa import Filter


@dataclass
class AsearchRequest:
    query: str | None
    pagination: Pagination
    order_by: list[OrderBy]
    filters: Filter | None


@dataclass
class LabelCountsRequest:
    query: str | None
    filters: Filter | None
    label_types: list[str]
    msm: float


class StubDocumentSearchEngine:
    def __init__(self) -> None:
        self.asearch_requests: list[AsearchRequest] = []
        self._asearch_responses: list[ListResponse[Document] | VespaError] = []
        self.label_counts_requests: list[LabelCountsRequest] = []
        self._label_counts_responses: list[dict[str, int] | VespaError] = []

    def add_asearch_response(self, response: ListResponse[Document] | VespaError) -> None:
        self._asearch_responses.append(response)

    def add_label_counts_response(self, response: dict[str, int] | VespaError) -> None:
        self._label_counts_responses.append(response)

    async def asearch(
            self,
            query: str | None,
            pagination: Pagination,
            order_by: list[OrderBy],
            filters: Filter | None = None,
        ) -> ListResponse[Document]:
        self.asearch_requests.append(
            AsearchRequest(
                query=query,
                pagination=pagination,
                order_by=order_by,
                filters=filters,
            )
        )
        match self._asearch_responses.pop(0):
            case VespaError() as error:
                raise error
            case response:
                return response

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
        match self._label_counts_responses.pop(0):
            case VespaError() as error:
                raise error
            case response:
                return response
