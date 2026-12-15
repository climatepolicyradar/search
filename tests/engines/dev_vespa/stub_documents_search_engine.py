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


class StubDocumentSearchEngine:
    def __init__(self) -> None:
        self.asearch_requests: list[AsearchRequest] = []
        self._asearch_responses: list[ListResponse[Document] | VespaError] = []

    def add_asearch_response(self, response: ListResponse[Document] | VespaError) -> None:
        self._asearch_responses.append(response)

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
