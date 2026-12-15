from api.labels.models import VespaLabel
from api.labels.schemas import LabelResults
from api.labels.storage import LabelStorage
from search.data_in_models import Label, LabelRelationship
from search.engines import Pagination
from search.engines.vespa_query.filters import Filter
from search.label import LabelSearchResult


def _result(label: VespaLabel) -> LabelSearchResult:
    return LabelSearchResult(
        id=label.id,
        type=label.type,
        value=label.value,
        description=label.description or None,
        alternative_labels=label.alternative_labels,
        labels=[
            LabelRelationship(
                type=relationship.relationship,
                value=Label(id=relationship.id, type=relationship.type, value=relationship.value),
                timestamp=relationship.timestamp,
            )
            for relationship in label.labels
        ],
    )


class LabelService:
    def __init__(self, storage: LabelStorage) -> None:
        self._storage = storage

    async def search(
        self,
        query: str | None,
        label_type: str | None,
        filters: Filter | None,
        pagination: Pagination,
    ) -> LabelResults:
        """Search the active labels, returning one page of those matching the query, the type and the filters."""
        page = await self._storage.search(
            pagination=pagination,
            label_type=label_type,
            filters=filters,
            query=query,
        )
        return LabelResults(
            results=[_result(hit) for hit in page.hits],
            total_size=page.total_size,
        )

    async def all(self) -> list[LabelSearchResult]:
        """Fetch every active label."""
        return [_result(label) for label in await self._storage.all()]
